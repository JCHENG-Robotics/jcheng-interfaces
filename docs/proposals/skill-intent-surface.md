# Proposal — skill-intent surface for a policy capability (M3)

> Status: **Proposal only**, 2026-11-30. No IDL, schema, manifest, contract
> hash, tag or consumer is changed by this document. It asks the
> `jcheng-interfaces` maintainers to review one new capability-plane message
> and one reserved topic before `jcheng-learning` builds its M3 node.

## 1. Problem

`jcheng-learning` has a ROS-free inference core (2026-11-30) that turns an
observation into a bounded 50-step absolute-joint proposal. The next M3 step is
a thin ROS 2 Jazzy node that publishes that proposal on domain 42, but there is
no admitted message or topic for it:

- `MotionCommand` is the system's structured **execution request**
  (`ExecuteMotion`); it carries a `lease_id` and is bound to the privileged
  motion authority. A capability must not publish it.
- `TeleopCommand` is the reserved **high-rate teleoperator** stream
  (`/jcheng/intent/teleop`); velocity mode, operator input, a lease of its own.
- `RobotState`/`SafetyState` are observation topics, not intent.
- The `intent_source` capability class is on `main` for the unreleased 0.4.0
  (PR #17), but it is **not** in the pinned v0.3.0 tag; it also names only the
  teleop stream as an example and defines no policy intent.

Without a contract, the learning node would either publish an unadmitted
stream or claim `motion_source`, both of which the taxonomy forbids.

## 2. Decision requested

Add one message and reserve one topic:

- `jcheng_interfaces/msg/SkillIntent.msg` — a bounded policy proposal, **not**
  motion authority and **not** a trajectory command;
- `/jcheng/intent/skill` on domain 42, best-effort, depth 1, volatile;
- no change to `MotionCommand`, `TeleopCommand`, `ExecuteMotion`, and no
  further `capability-manifest.v1` schema change beyond the `intent_source`
  enum already merged on `main` for the unreleased 0.4.0.

The system-side consumer (`SkillIntake`) and the perception-side observation
relay are out of scope here but are prerequisites for a live node; §7 and §8
state what they must do.

## 3. Scope and non-goals

In scope:

- the message body, topic, QoS, rate/deadman, sequence and identity fields;
- the lease relationship (the policy holds no lease);
- model, profile and observation provenance;
- the failure matrix and the minimum consumer behavior;
- the learning-side manifest shape after acceptance.

Out of scope:

- implementing `SkillIntake` in `jcheng-system`;
- the domain-42 camera relay in `jcheng-perception`;
- closed-loop control, success rates or hardware validation;
- operator authorization, which remains per session and per motion.

## 4. Proposed `SkillIntent.msg`

```text
# A bounded skill proposal from a policy. Not motion authority.
std_msgs/Header header            # publication time; provenance only

uint64 seq                        # strictly increasing per source session
string intent_id                  # UUID per proposal
string idempotency_key            # source|model_sha256|observation_stamp
string source                     # "jcheng-learning"
ContractVersion contract

# Model and profile identity; both are checked by the intake.
string model_id                   # policy id, e.g. m2-formal-piper-x-v1
string model_sha256               # sha256:<hex> of model.safetensors
string profile_id
string profile_version
string profile_hash               # expected robot profile hash

# Observation provenance. Liveness uses arrival time, not this stamp.
builtin_interfaces/Time observation_stamp
uint32 observation_age_max_ms     # request; the intake may clamp

# Proposal body: a flat chunk in the profile's action order.
string chain_id                   # empty selects the profile default chain
string[] joint_names              # arm joints only, profile order (6)
uint32 steps                      # 50
float64[] positions               # row-major, steps * len(joint_names), rad
float64[] gripper_positions       # one per step, profile gripper unit
string gripper_unit               # "m" or "rad", matching the profile
float64 step_interval_s           # 1 / fps, e.g. 30 Hz -> 0.033333
float64 max_velocity_rad_s        # request; the system clamps
float64 duration_s                # steps * step_interval_s; system may clamp
bool require_measured_state       # the node only proposes from measured state
```

Why a flat chunk instead of `JointTrajectory`:

- it mirrors the policy output exactly (50 x 7 absolute positions) and avoids
  a nested `std_msgs/Header` with a second clock;
- the system must validate, resample and bound every step anyway; it builds its
  own `JointTrajectory` after clamping. The policy chunk is never executed raw.
- the gripper is a per-step array rather than a single `GripperCommand`, which
  keeps the 50-step proposal intact. A future v2 may replace the body with a
  typed trajectory if several capabilities need the same shape.

## 5. Stream properties

| Property | Proposal |
|---|---|
| Topic | `/jcheng/intent/skill` |
| Domain | 42 only |
| Type | `jcheng_interfaces/msg/SkillIntent` |
| QoS | Best effort, depth 1, volatile; the newest sample wins; a lost sample is a gap, not a queue |
| Rate | 2 Hz nominal, 1–5 Hz allowed; the intake samples the latest intent |
| Lease | **None.** The policy holds no lease. The intake admits an intent only while another authorized client holds a lease covering every proposed axis |
| Deadman | manifest `deadman_ms: 500`; no new intent within 500 ms stops the session. The 1.67 s chunk horizon overlaps, so chunks replace the active target |
| Stamp | outer `header.stamp` is the publication time; `observation_stamp` is provenance. Liveness uses host arrival monotonic time, `seq` and the deadman; a clock-sync bound is enforced only when one is measured |
| Sequence | `seq` strictly increasing per `(source, session)`; rollback/duplicate rejected |
| Identity | `model_sha256` and `profile_hash` must match an admitted artifact/profile; mismatch rejects |
| Stop | the learning node has no stop authority; the system lease, deadman, stop latch and mode changes stop the session independently |

## 6. Semantics and failure matrix

The intent is a **proposal**. The system decides; learning never publishes
motion and never holds authority.

| Condition | Intake behavior |
|---|---|
| No valid lease for the proposed scopes | Drop the intent; no motion |
| Contract hash or manifest mismatch | Reject; log |
| Unknown `source`/`kind`/field/enum | Reject (contract principle 7) |
| `model_sha256` not in the admitted policy-card set | Reject |
| `profile_hash` mismatch | Reject |
| `seq` rollback or duplicate with a different payload | Reject; duplicate with the same payload is idempotent |
| Non-finite, wrong length, wrong joint order, out-of-profile limit | Reject or clamp per the system limit policy; record limit events |
| Observation older than `observation_age_max_ms` | Reject; the node already refused it, the intake re-checks what it can |
| No new intent within `deadman_ms` | Stop/hold; latch where required |
| Lease loss, preemption, stop latch, internal error | Stop/hold; no fallback model or stale chunk |

The intake computes its own bounded step from fresh measured state; it never
executes the chunk's velocities or raw positions:

```text
step_max = max_velocity_rad_s * intake_dt
q_cmd    = q_measured + clamp(q_target - q_measured, +/- step_max)
```

The system remains the only origin of motion and records the applied step,
the model hash and the observation stamp.

## 7. Observation agreement (prerequisite, not part of this message)

The policy was trained on measured joint state and two 640x480 cameras
(`top`, `left_wrist`). For the node to run on domain 42:

- **State**: subscribe to `/jcheng/telemetry/state` (`RobotState`). The
  production `jcheng_telemetry` node publishes it at 10 Hz with
  `truth=measured` / `verification=bus`. The M5 runtime mock tap on the same
  topic labels the mock backend `commanded` / `timed`; the learning node must
  reject that, and the simulation bridge's `measured` / `simulated` label is
  acceptable only for mock integration, never as hardware evidence. The
  telemetry node currently runs on the privileged plane; a read-only domain-42
  relay is required.
- **Images**: perception runs end-to-end on domain 0 (the documented exception),
  and the uplink `/perception/uplink/<camera_id>/image_compressed` has no
  admitted domain-42 consumer contract. A domain-42 relay with the original
  acquisition stamps is required; the learning node may not join domain 0.
- **Stamps**: use the source acquisition stamp; never rewrite it. The learning
  core rejects observations older than 250 ms using its own clock. When the
  cameras and the inference host are not clock-synced, a measured bound is
  required before the 250 ms gate is meaningful.
- **TF**: not required for inference; the cameras are already in the training
  views and the state is joint-space.

Both relays are prerequisites for a live node and are out of scope for the
learning repository.

## 8. Consumer requirements (`jcheng-system` `SkillIntake`)

1. Admit by contract hash and `capability.yaml` (class `intent_source`, domain
   42, topic allow-list); unknown or mismatch rejects.
2. Require a valid lease held by an authorized client covering every proposed
   axis. The policy's lack of a lease is intentional; no silent lease creation.
3. Validate the message: contract, `seq`, model/profile hashes, joint
   count/order, finite values, profile limits, step interval.
4. Sample the latest intent at the intake tick, convert it to bounded steps
   from fresh measured state, clamp and record limit events.
5. On deadman, lease loss, stop latch, invalid sample or internal error:
   stop/hold, emit one terminal result, latch where required.
6. Log `intent_id`, `model_sha256`, `observation_stamp`, the applied steps and
   the limit events. No fallback model, no stale chunk replay.
7. Optional `SkillState` feedback (accepted/rejected/applied, last seq, last
   observation stamp) mirrors `TeleopState`; not required by this proposal.

## 9. Impact and compatibility

- A new message is an **additive minor** change under `docs/VERSIONING.md`; it
  requires a new tag, `interface_manifest.json` regeneration and matching
  `configs/contract.yaml` + `locks/ecosystem.lock.yaml` updates in consumers.
  The current tag and hash are not mutated.
- Release coordination: `intent_source` is already on `main` for the unreleased
  0.4.0 (PR #17), so the tag that carries `SkillIntent` should include #17 and
  release as 0.4.0 (or later). `jcheng-learning` currently pins v0.3.0; it must
  move to `>=0.4,<0.5` in the same change that enables its manifest. The pinned
  v0.3.0 tag and hash stay valid for every existing consumer.
- With the 0.4.0 schema, a manifest with `intent_source` declares
  `runtime.ros_domains: [42]`, `publishes: ["/jcheng/intent/skill"]`,
  `requires_lease: true`, `max_rate_hz` within the intake bound and
  `deadman_ms: 500`.
- Consumers: `jcheng-learning` (manifest + node after acceptance),
  `jcheng-system` (`SkillIntake`), `jcheng-perception` (domain-42 relay),
  `jcheng-ops`/`jcheng-studio` (observe only; no intent).
- No change to `MotionCommand`, `TeleopCommand`, `ExecuteMotion` or the
  privileged plane.

## 10. Interim state in `jcheng-learning`

Until this proposal is accepted and tagged:

- `capability.yaml` stays `safety.class: offline` with an empty `runtime`;
- the ROS-free core (`docs/m3/00-PLAN.md`) is the reference behavior but
  publishes nothing;
- no ROS node, topic, DDS configuration or lease adapter is built;
- no hardware claim is made.

## 11. Open questions

1. Topic name: `/jcheng/intent/skill` (generic) vs `/jcheng/intent/learning`
   (capability-specific). The generic name leaves room for an application-level
   skill source.
2. Body shape: flat chunk (proposed) vs `JointTrajectory` plus a parallel
   gripper array. The flat form avoids the nested header and mirrors the policy.
3. Lease holder for policy-driven motion: the operator/application client
   (proposed) or a dedicated arbiter session. The policy must not acquire one.
4. Nominal rate and deadman: 2 Hz / 500 ms vs the 1.67 s chunk horizon. Is
   overlapping chunk replacement the intended semantic?
5. Domain-42 camera relay: owner, compressed vs raw, rate and QoS. The learning
   node cannot join domain 0.
6. Model-hash trust: the intake should check against an admitted policy-card
   registry, not only log the message field.
7. Clock-sync bound between the perception host and the inference host: is a
   measured bound available, or is the observation stamp provenance only?
8. Uncertainty/confidence: not included in v1. A calibrated field would need a
   separate review; an uncalibrated scalar would be misleading.
9. Feedback: is a `SkillState` topic required for M3, or is logging enough?

## 12. Acceptance criteria

- Interface owner approves the message and the reserved topic.
- A new tag (0.4.0 or later) that includes PR #17 (`intent_source`), a
  regenerated manifest and updated consumer locks; `jcheng-learning` moves
  from the v0.3.0 pin in the same change that enables its manifest.
- `jcheng-system` mock intake tests: no lease, stale intent, hash mismatch,
  seq rollback, limit clamp, deadman and stop-latch behavior.
- The learning node is tested with a mock publisher/subscriber; the real
  hardware session remains separately authorized (M4).
