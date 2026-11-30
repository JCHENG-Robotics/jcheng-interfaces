# Proposal — Object-centric handoff observation and skill intent v1

> Status: **Draft for review**, 2026-11-29. No message file, schema, contract
> hash or runtime code is changed by this document. It records the shape of a
> future L1 contract; nothing here grants motion authority, device access or
> policy execution.
>
> Target platform: AgileX PiPER X fixed cell (ADR-0007). The numbers are
> placeholders until P3 calibration lands; every one of them is marked
> `unverified` where it matters.

## 1. Problem

A Vision-Language-Action policy needs three things that no current contract
provides:

1. **A stable object-centric observation.** `jcheng_perception_msgs/FusedTarget`
   carries a pose, a 6×6 covariance and a perception `phase`, but no
   interaction radius, no receptacle role, no calibration identity and no
   reference to the frame the policy would actually consume. It is a planner
   output, not a policy input.
2. **A handoff specification.** Nothing states where the geometric transport
   must deliver the end effector before a local policy takes over, how much
   position error is allowed there, or who rejects the handoff when the
   perception uncertainty is too large.
3. **A skill-intent shape.** `jcheng-applications` documents a `SkillProposal`
   with `action_chunk` as a **reserved** item (`TASK_ENGINE.md:57,496`); the
   proposal has no code or schema and no runtime path, and the repository
   records "Perception target or observation read" as out of scope
   (`TASK_ENGINE.md:589`). `jcheng-learning` produces a 7-dim joint action
   chunk that has no contract to publish through.

Today the two halves are disconnected: `/perception/targets` has never been
consumed by a policy, and no policy chunk has ever been converted into
`MotionCommand`. This proposal defines the seam, not the implementations.

## 2. What is borrowed from GloVLA — and what is not

GloVLA (arXiv:2609.06256, see
`jcheng-research/reports/20261125-glovla-hybrid-factorization-eval.md`) splits
object-centric pick-and-place into a deterministic geometric transport and a
local policy, with a **fixed handoff boundary**. Only three of its assets are
adopted here:

| GloVLA asset | Adopted as | Not adopted |
|---|---|---|
| Handoff inclusion condition `ε + η + ‖δ‖₂ ≤ r` | §10, a hard design gate computed before a policy is invoked | The specific offsets/radii; they are task and gripper dependent |
| Sphere-conditioned demonstration extraction | §9, offline phase annotation over recorded episodes | Two independently trained policies; this ecosystem keeps one policy per stage at most |
| Graded perturbation evaluation protocol | Referenced as the evaluation frame; owned by `jcheng-benchmark` | Success thresholds; none are defined here |

Two GloVLA properties are explicitly **rejected**:

- **Ground-truth or SAM3 object centers as the sole source.** The perception
  layer is the only advisory source of targets (AGENTS.md layer rules). The
  policy receives measured centers with an uncertainty, never truth.
- **Per-step 7-D OSC deltas.** PiPER X executes `JOINT_TRAJECTORY` through
  `ExecuteMotion`; the closed loop is at chunk boundaries, not every step.

## 3. Scope and non-goals

In scope:

- the shape and semantics of the object-target observation;
- the handoff specification and its arithmetic gate;
- the skill-intent envelope a policy may publish;
- the offline demonstration phase annotation used to slice capture episodes;
- versioning, rejection and error codes for the above.

Out of scope:

- ROS IDL files, `interface_manifest.json` regeneration and the contract-hash
  bump (a follow-up change set after review);
- any change to `FusedTargetArray`, `MotionCommand` or `ExecuteMotion`;
- lease, deadman, stop latch, workspace and collision checking;
- language grounding, prompt design, model choice, training and evaluation
  thresholds;
- authorizing policy motion on hardware.

## 4. Ownership

| Concern | Owner | Consumers |
|---|---|---|
| The four message/artifact shapes below | `jcheng-interfaces` | perception, applications, learning, teleop, system |
| Object centers, `eta`, roles, calibration id | `jcheng-perception` | applications, learning |
| Handoff parameters `r_j`, `delta_j`, `epsilon_j` per task | `jcheng-scenarios` (task declaration) + `jcheng-applications` (recipe) | learning |
| Chunk → `JointTrajectory` conversion and submission | `jcheng-applications` | system |
| Motion validation and execution | `jcheng-system` | none of this proposal |
| Phase annotation rule and dataset export | `jcheng-learning` | benchmark |
| Capture episodes with camera frames | `jcheng-teleop` | learning |

## 5. Terminology

| Term | Symbol | Meaning |
|---|---|---|
| Object target | `j = o` | the thing to be picked |
| Receptacle target | `j = b` | the place to put it; a basket, box or drop zone |
| Center estimate | `ĉ_j` | perception position in the robot base frame |
| Center uncertainty | `η_j` | 1-sigma position uncertainty of `ĉ_j`, scalar, metres |
| Interaction radius | `r_j` | task-declared sphere around `c_j` in which the local policy is expected to act |
| Handoff offset | `δ_j` | fixed vector from `ĉ_j` to the handoff point |
| Handoff point | `p_hj = ĉ_j + δ_j` | where transport must deliver the TCP |
| Handoff radius | `ε_j` | tolerance sphere around `p_hj` |
| Stage | — | `approach → grasp → transport → place → end`; **not** the perception `phase` |

`phase` in `FusedTarget` means acquisition state (search/coarse/acquire/fine/
drop-recheck). It must not be reused as a manipulation stage. A consumer that
sees `phase` on a target must not interpret it as a policy stage.

## 6. Contract A — Object target observation

A new message, proposed as `ObjectTarget.msg`, published by perception. The
intended consumers are the task layer in `jcheng-applications` and the policy
runtime; neither reads perception today (`TASK_ENGINE.md:589` records
"Perception target or observation read" as out of scope), so this is a new
consumer path, not a change to one.

Perception keeps publishing its repo-local `FusedTargetArray`; because nothing
subscribes to it, `ObjectTarget` can be published alongside it without a
dual-consumer migration and without retiring the local type.

```text
# draft — not in the repository
std_msgs/Header header            # prediction stamp, frame_id = frame of `center`
string target_id                  # stable within a run; never reused
string label
uint8 ROLE_OBJECT=0
uint8 ROLE_RECEPTACLE=1
uint8 role
geometry_msgs/Point center        # metres, in header.frame_id
float32 sigma_m                   # eta_j, 1-sigma scalar, metres
float32 confidence                # 0..1, source-model score
uint8 STATUS_TENTATIVE=0
uint8 STATUS_CONFIRMED=1
uint8 STATUS_COASTING=2
uint8 STATUS_LOST=3
uint8 status
uint64 capture_stamp_ns           # newest contributing frame's acquisition stamp
string calibration_id             # hand-eye + extrinsics set used to compute center
string[] source_cameras           # camera ids, at most two
```

`header.stamp` follows the existing `FusedTarget` convention: it is the
**prediction/publication time**, not an acquisition time. `capture_stamp_ns` is
the acquisition stamp of the newest contributing frame and is the only field a
policy may use to judge observation freshness. `Detection2DArray.header.stamp`
uses the opposite convention (acquisition time), so a consumer must not treat
the two headers uniformly.

Rules:

1. `sigma_m` is **required** and finite. A producer that cannot estimate it
   publishes `STATUS_TENTATIVE` with `sigma_m = 0` and the consumer must treat
   `0` as "unknown, do not use for a budget check", not as "exact". The
   producer documents how it derives `sigma_m` from its covariance; for the
   current fusion the position block is the 3×3 upper-left of the 6×6, whose
   `[3,3]` and `[4,4]` entries are the constant `1.0` sentinel for unobserved
   roll/pitch and must not enter the derivation.
2. `calibration_id` is required. It is the hash of the calibration record that
   produced the center (extrinsics, hand-eye, TCP). `jcheng-system`'s R39 rule
   already invalidates a calibration on mount change; the id carries that fact
   across the layer boundary.
3. `role` selects which sphere applies. A task that needs both publishes two
   targets with distinct `target_id`s.
4. The message carries **no** radius. `r_j` is a task property, not a
   perception property; see §7.
5. An empty array means "no confirmed target". It does **not** mean "keep the
   last target" or "hold pose"; a consumer must fail closed exactly as
   `docs/TOPICS.md:114` already requires for `FusedTargetArray`.
6. `/perception/targets` has **no consumer** in the workspace today. That makes
   the transition cheap: perception can publish `ObjectTarget` alongside
   `FusedTargetArray` without a dual-consumer migration, and no existing reader
   has to change.
7. The producer package `jcheng_perception_msgs` is repository-local at version
   `0.1.0` and pins no `contract_hash`. Publishing `ObjectTarget` from it is the
   point at which that package acquires a contract pin; until then it is a
   local type that happens to be stable.

Optionally, a second message `TargetImageRef.msg` binds the target to the exact
frames the policy will consume:

```text
std_msgs/Header header
string target_id
string camera_id
uint64 frame_seq
string optical_frame
string calibration_id
```

This replaces passing pixel geometry through the policy input. The policy
consumes the raw frames by `(camera_id, frame_seq)`; detections never become
pixels in the policy input.

## 7. Contract B — Handoff specification

Proposed `HandoffSpec.msg`, produced by the task layer (`jcheng-applications`)
and consumed by the policy runtime:

```text
# draft — not in the repository
std_msgs/Header header            # stamp of the ObjectTarget observation used
string task_id
string target_id
string language                   # fixed phrase for this stage, e.g. "pick up the target object"
uint8 STAGE_GRASP=0
uint8 STAGE_PLACE=1
uint8 stage
geometry_msgs/Point handoff_point # p_hj, base frame
float32 handoff_radius_m          # epsilon_j
float32 interaction_radius_m      # r_j
float32 sigma_m                   # eta_j, echoed from the observation
float32 offset_norm_m             # ||delta_j||, computed, not re-derived by the policy
float32 budget_slack_m            # r_j - ||delta_j|| - epsilon_j - eta_j
string calibration_id
```

Rules:

1. The task layer computes `budget_slack_m` and **must not publish a spec with
   a negative slack**. A policy that receives a negative slack must refuse.
2. `handoff_point`, `sigma_m` and `calibration_id` must match the observation
   the spec references; a consumer rejects on mismatch.
3. `language` is a fixed stage phrase. The task layer owns target selection;
   the policy does not choose which object to grasp from free text in v1.
4. Defaults for `delta_j` and `epsilon_j` are **profile parameters**, not
   constants in code. The GloVLA values are recorded only as a starting point:

| Stage | `delta_j` | `‖δ‖` | GloVLA `r_j` | GloVLA slack for `ε+η` |
|---|---|---:|---:|---:|
| grasp | `(0.040, 0.000, 0.080)` | 0.0894 m | 0.120 m | 30.56 mm |
| place | `(0.005, 0.005, 0.120)` | 0.1202 m | 0.180 m | 59.79 mm |

These are derived for a 39.4 mm block and a UR10e TCP. On PiPER X they are
`unverified` until the TCP offset is measured (`joint_map.yaml` records
`tcp.offset_xyz_m: [0,0,0]`, `status: unmeasured`) and the gripper geometry is
known.

## 8. Contract C — Policy skill intent

Proposed `PolicyActionChunk.msg`. A policy publishes this as an **intent**; it
is not executable and carries no lease.

```text
# draft — not in the repository
std_msgs/Header header            # observation stamp the chunk was computed from
string policy_id
string policy_version             # semantic version or artifact hash label
string chunk_id                   # unique per inference, e.g. uuid
uint32 action_seq                 # monotonically increasing within a run
uint32 horizon                    # H, chunk length
uint32 n_act                      # number of actions claimed executable before replan
string robot_profile_id
string calibration_id
float32 confidence
JointTrajectory trajectory        # absolute joint positions, 6 arm joints + gripper
```

Rules:

1. `trajectory` uses the same joint ordering and units as the runtime robot
   profile. On PiPER X that is `joint1..joint6` in rad plus a linear gripper in
   metres (`jcheng-learning/src/jcheng_learning/profiles/piper_x.yaml`).
2. `header.stamp` is the **observation** stamp, not the inference-completion
   time. A consumer compares it against the current telemetry stamp and rejects
   an observation older than the configured tolerance.
3. `n_act ≤ horizon`. Execution stops at `n_act` and a new chunk is required;
   the executor does not extrapolate.
4. `calibration_id` must equal the `HandoffSpec` it was conditioned on. A
   mismatch is a rejection, not a warning.
5. The chunk contains no `lease_id`, no `verify_bus` and no motion flags. Those
   belong to `MotionCommand` and are added by `jcheng-applications` after
   validation, then executed only through `ExecuteMotion`.
6. A policy may publish `confidence`, but no consumer may use it to skip
   validation.

### 8.1 Conversion to motion

`jcheng-applications` converts one chunk into one `MotionCommand` with
`kind = JOINT_TRAJECTORY` and submits it through the system gateway. This
mirrors the existing teach → replay → supervised-execution path: the same
`SafetySupervisor`, the same lease, the same stop latch. The closed loop is at
chunk boundaries only.

### 8.2 Change set this implies

`jcheng-applications/docs/TASK_ENGINE.md:57,496` records `pose`,
`joint_target` and `action_chunk` as **reserved**: each requires an
`jcheng-interfaces` schema, a safety review, a contract bump and a revision of
that document. Accepting this proposal therefore commits to:

1. new message files plus a regenerated `interface_manifest.json` and a
   `0.4.0` contract tag. A message is not "added" by one file: it needs the
   `CMakeLists.txt` entry, the `package.xml` dependency, a matching
   `schemas/messages.v1.schema.json` `$defs` entry (field names must equal the
   `.msg` exactly, `Header` excepted — enforced by `tests/test_idl_parity.py`),
   and the hard-coded expected-definition set in `tests/test_schemas.py`;
2. a safety review that states what a policy chunk may **not** do (no lease, no
   stop override, no workspace bypass);
3. a `TASK_ENGINE.md` revision in the same change set;
4. a status change in `jcheng-learning/docs/ARCHITECTURE.md` for the planned
   M3 inference plane, which today is "planned" and has no runtime node.

New field names must also survive `tools/check_no_hardware.py`: tokens such as
`servo_id`, `target_pulse`, `raw_position`, `register` and `duty_raw` are
rejected on sight. The fields proposed here do not hit that list.

None of these are done by this document.

## 9. Contract D — Demonstration phase annotation

An offline artifact, proposed as `jcheng.teleop.capture.phase.v1`, produced by
`jcheng-learning` from a sealed capture. It is a sibling of the capture
manifest, not a modification of it.

```yaml
schema: jcheng.teleop.capture.phase.v1
capture_id: <the sealed capture id>
rule_version: glovla-sphere-v1
calibration_id: <same id as the targets used>
targets:
  - {target_id: obj-1, role: object, center_m: [x, y, z], sigma_m: 0.004, radius_m: 0.12}
  - {target_id: bin-1, role: receptacle, center_m: [x, y, z], sigma_m: 0.006, radius_m: 0.18}
segments:
  - {stage: approach,  t_start_ns: ..., t_end_ns: ...}
  - {stage: grasp,     t_start_ns: ..., t_end_ns: ..., target_id: obj-1}
  - {stage: transport, t_start_ns: ..., t_end_ns: ..., target_id: bin-1}
  - {stage: place,     t_start_ns: ..., t_end_ns: ..., target_id: bin-1}
```

Extraction rules, transcribed from GloVLA §III and fixed by `rule_version`:

| Boundary | Rule |
|---|---|
| `t0g` | first frame inside the object sphere with both commanded and observed gripper open |
| `tcg` | first close command after `t0g` |
| `t1g` | first frame leaving the object sphere, plus one frame |
| `t0p` | first frame after the grasp segment inside the receptacle sphere with commanded or observed gripper closed |
| `trp` | first release command |
| `t1p` | `trp` plus 9 frames |

Rules:

1. The annotation is **recomputable**: same capture, same targets, same
   `rule_version` must produce byte-identical segments.
2. A capture without camera frames cannot be annotated; the artifact declares
   `annotatable: false` and the dataset export refuses to label it.
3. Segments never overwrite the capture. The capture stays immutable; the
   phase file is a separate artifact with its own hash.
4. These stage names are policy-side. They are not `FusedTarget.phase`.

## 10. Handoff budget gate

The gate is a pure function with no ROS dependency, so it can be tested
offline:

```text
slack(r, delta_norm, epsilon, eta) = r - delta_norm - epsilon - eta
accept  iff slack >= 0
```

Requirements:

1. `eta` is a **measured** quantity. Until a Piper X target-center validation
   exists, `eta` is `unverified` and no hardware handoff may be accepted on the
   strength of a number copied from another platform. Cross-view agreement
   (1.55–10.03 mm on ArmPi) is not a center-error measurement.
2. `r_j`, `delta_j` and `epsilon_j` come from the task declaration and the
   gripper geometry. They are not tuned to make a test pass.
3. The gate runs **before** a policy is invoked and again on the spec the
   policy receives. A policy-side refusal is not a substitute for a task-side
   refusal.
4. The gate result is recorded with the run (`handoff_slack_m`), so a later
   failure can be attributed to geometry rather than to the policy.

## 11. Freshness, calibration and rejection

| Condition | Required behavior |
|---|---|
| `capture_stamp_ns` beyond the task's `max_target_age` | task layer does not publish a spec |
| `calibration_id` differs between target, spec and chunk | reject the chunk; do not execute |
| `sigma_m` unknown (`0` or non-finite) | no budget pass; no hardware handoff |
| `status` is `LOST` at handoff | task layer falls back to re-observation; never guesses |
| observation stamp older than tolerance at execution | system rejects the motion as stale |
| `n_act > horizon` or trajectory joint count mismatch | reject the chunk |

Tolerances are profile parameters, not constants. The existing perception
defaults (400–500 ms detection age, 50–80 ms frame match) are the starting
point for perception; the policy tolerance is a separate, narrower value that
must be justified per task.

## 12. Versioning and compatibility

### 12.1 Where the version pins actually are

| Consumer | Pin | Effect on `0.4.0` |
|---|---|---|
| `jcheng-interfaces` | `0.3.0`, hash `sha256:8bc92d18…` (`interface_manifest.json:2,49`) | source of truth |
| `jcheng-system` | `0.2.0`, hash `afca22…` (`configs/contract.yaml:3-10`) | must move to `0.3.0` first, then to `0.4.0` |
| `jcheng-applications` | `>=0.2,<0.3` (`capability.yaml:20`, `model.py:24-34`) | **rejects `0.4.0` outright** |
| `learning`, `teleop`, `devices`, `scenarios`, `studio` | `>=0.2,<0.3` (`capability.yaml`) | reject `0.4.0` outright |
| root `AGENTS.md:146-147` | claims `0.3.0`, hash `sha256:8120c5…` | stale; the real hash is `8bc92d18…` |

The order is therefore fixed: **align the consumers to `0.3.0` first, then land
`0.4.0` in one change set.** Adding this contract while the pin chain still
says `0.2.0` produces a schema nobody can depend on.

### 12.2 Compatibility rules

- The current `jcheng-interfaces` version is `0.3.0`; this proposal targets
  **`0.4.0`** because it adds messages, not fields to existing ones. Under
  `0.y.z`, any IDL structure change bumps the minor and changes the hash
  (`docs/VERSIONING.md:3`).
- All four shapes are new, so v1 has no migration burden. Additive optional
  fields are allowed inside v1; removing or renaming a field, changing a unit
  or changing the slack formula is a v2 change.
- `FusedTargetArray` is not deprecated and must not be reinterpreted.
- The contract hash changes only when message files are added. Note that
  **editing comments does not change `contract_hash` but does change the
  per-file hashes in `interface_manifest.json`**, which still fails
  `generate_manifest.py --check`; a comment-only edit to an IDL file is not a
  free change.

### 12.3 Release checklist

1. `VERSION` minor bump; `CHANGELOG.md` entry.
2. `.msg` files + `CMakeLists.txt` + `package.xml` + `messages.v1.schema.json`
   `$defs` + `tests/test_schemas.py` expected set.
3. `python3 tools/generate_manifest.py --write`; `--check` passes.
4. `jcheng-system/configs/contract.yaml` and `locks/ecosystem.lock.yaml` updated
   together (they are compared field by field by `tools/verify_lock.py`).
5. Consumer `capability.yaml` ranges widened; applications' hard-coded
   `CONTRACT_HASH`/version constants updated.
6. Signed `v0.4.0` tag.

## 13. Error registry additions

| Code | Meaning | Producer |
|---|---|---|
| `HANDOFF_BUDGET_NEGATIVE` | `slack < 0` for the selected target and stage | task layer |
| `TARGET_UNCERTAINTY_UNKNOWN` | `sigma_m` missing or non-finite for a hardware handoff | task layer |
| `CALIBRATION_ID_MISMATCH` | target/spec/chunk disagree on `calibration_id` | policy runtime, applications |
| `POLICY_CHUNK_STALE` | observation stamp older than tolerance | applications |
| `POLICY_CHUNK_SHAPE_INVALID` | joint count, ordering, `n_act > horizon` | applications |

These are proposal-level names. The registry entry is written when the
messages are added.

## 14. Golden vectors and tests

Required before acceptance:

1. A canonical `ObjectTarget` + `HandoffSpec` fixture with a known slack, and a
   negative case that must be rejected.
2. A chunk fixture with a 7-joint trajectory and an invalid 6-joint variant.
3. A phase-annotation fixture over a synthetic capture, asserting the six
   boundary rules and byte-identical recomputation.
4. A test that a `FusedTarget.phase` value is never accepted as a stage.
5. A test that no chunk can be turned into motion without passing
   `MotionCommand` validation.

## 15. Open decisions

| # | Decision | Options | Recommendation |
|---|---|---|---|
| D1 | Where `ObjectTarget` is produced | perception publishes it natively; or an adapter in applications | perception natively: applications has no perception-read path and lists it out of scope, so an adapter there would need that scope changed first |
| D2 | Policy input images | raw frames by `(camera_id, frame_seq)`; or an annotated frame | raw frames; annotations stay out of the policy input |
| D3 | Stage count | one policy for grasp and place; or two stage policies | one policy first, two only if the ablation shows a gain |
| D4 | `eta` measurement | checkerboard target at N poses measured by TCP; or cross-view agreement | TCP-measured target, N ≥ 20, per platform |
| D5 | Tolerance values | inherit perception defaults; or task-specific | task-specific, recorded in the task declaration |

## 16. Related

Same repository:

- [PiPER X robot profile proposal](piper-x-robot-profile.md)
- [Offline artifact contract v1](offline-artifact-contract-v1.md)
- [Contract](../CONTRACT.md)

Other repositories in the workspace (paths, not URLs, because the ecosystem is
a multi-repository checkout):

- `jcheng-teleop/docs/proposals/SYSTEM_TELEOP_INTAKE.md`
- `jcheng-teleop/docs/proposals/CAPTURE_MEDIA_V1.md`
- `jcheng-teleop/docs/M7_PLAN.md`
- `jcheng-perception/docs/TOPICS.md`
- `jcheng-design/docs/ecosystem/17-platform-pivot.md`
- `jcheng-research/reports/20261125-glovla-hybrid-factorization-eval.md`
