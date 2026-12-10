# Changelog

All notable changes to this project are documented here. Format based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); this project follows
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- Documentation sync through 2026-12-10: the roadmap, README pair and acceptance
  report now record v0.9.0 as the current contract (annotated tag → `0dc7f73`,
  `sha256:e2688e93…`) and the consumer pins as of 2026-12-10. No IDL, schema,
  manifest, tag or contract hash changed; the repository gate, schema check and
  54-test suite pass on the synced tree.

### Added

- Skill consumer contract v1 **accepted** (2026-12-07): the schema moves to
  `schemas/skill-consumer.v1.schema.json`, the manifest and contract hash are
  regenerated (`sha256:e2688e93…`), and the repository version is `0.9.0`.
  The contract is a data contract only; no IDL, DDS, transport, motion
  authority or device fact changes. The annotated [v0.9.0](https://github.com/JCHENG-Robotics/jcheng-interfaces/tree/v0.9.0) tag points to
  the accepted commit `0dc7f73`.
- Owner decision package for the skill consumer contract
  (`docs/proposals/skill-consumer-contract-v1-decision-package.md`, 2026-12-06):
  recommendation, technical audit, skills v1 compatibility audit, migration,
  acceptance tests, risks and rollback. Docs-only; the contract remains a
  proposal.
- Review dossier
  `docs/proposals/skill-consumer-contract-v1-review.md` (2026-12-06) for the
  skill consumer contract: per-postcondition results, trusted observation
  freshness, historical result scope, version compatibility and cross-repository
  evidence consistency, with five conditions for acceptance. The proposal gains
  §8.1 exact-version compatibility rules and the corrected multi-version
  catalog statement. Docs-only: no IDL, `schemas/` file, manifest, contract
  hash, tag or consumer change.
- Proposal `docs/proposals/skill-consumer-contract-v1.md` for the M4 skill
  consumer path, with a draft JSON Schema
  (`docs/proposals/skill-consumer-contract-v1.schema.json`), golden
  vectors (`tests/fixtures/skill_consumer_contract_v1.json`) and
  `tests/test_skill_consumer_contract.py`. The proposal is additive: no IDL,
  `schemas/` file, manifest, contract hash, tag or consumer changes. It does
  not redefine `SkillIntent` or `MotionCommand`.

### Changed

- Skill consumer contract draft revision (2026-12-06): the four review
  conditions are implemented in the draft — extra postcondition rejection,
  normative consumer freshness, `evidence.sha256` required for hardware
  evidence, and a `run_id` mismatch vector. The draft schema gains the
  hardware-evidence rule; the proposal gains the normative text. Still a
  proposal: no manifest, contract hash, tag or consumer change.
- Contract CI moved to Jazzy (2026-12-05): `contract-ci` builds and checks the
  package in `ros:jazzy-ros-base` on Ubuntu 24.04 with Python 3.12, and the
  Humble image is retired. `scripts/humble_ci.sh` is renamed to `ros2_ci.sh`
  and the local wrapper points at the Jazzy image. The contract hash is
  unchanged (`sha256:bbaf1edc…`); no IDL, schema or manifest byte changed.

### Fixed

- `pyproject.toml` declared `0.2.0` while `VERSION`, `interface_manifest.json`
  and CHANGELOG were at `0.8.0`. Reconciled to `0.8.0`; no IDL, schema or
  contract hash changed. (REVR-01 version reconciliation)

## [0.8.0] — 2026-12-02

Additive safety/lease contract release (roadmap R4, C1/C2). A control lease can
now be bound to a safety generation, and the safety state can carry a
generation and a classified stop kind.

- `ControlLease.generation` (`uint64`, optional, default 0). 0 means "generation
  not enabled" and preserves the pre-generation behavior for one minor version;
  a generation-aware system always issues leases with `generation >= 1`. A lease
  whose generation does not match `SafetyState.safety_generation` is stale and
  must be rejected. A stop or reset invalidates every lease issued before it.
- `SafetyState.safety_generation` (`uint64`, optional, default 0) and
  `SafetyState.stop_kind` (`uint8`, optional, enum 0..5 with named constants).
  The five stop terms are `HOLD`, `CANCEL`, `CONTROLLED`, `PROTECTIVE` and
  `EMERGENCY`; `NONE` means no stop recorded. `stop_latched` is independent:
  `HOLD`/`CANCEL` are non-latching, `PROTECTIVE`/`EMERGENCY` latch, and
  `CONTROLLED` covers the software-stop path.
- New canonical error code `LEASE_GENERATION_STALE` (lease category, HTTP 409).
- Both message additions are optional in `schemas/messages.v1.schema.json`, so
  old producers/fixtures remain valid for this minor version.

The contract hash changes and consumers must re-pin. No tag is created by this
change (Board release authority).

## [0.7.0] — 2026-12-02

Additive IDL/schema release: `MotionCommand.kind` gains `SERVO`, a bounded
one-tick joint setpoint for real-time end-effector servoing. It reuses the
existing `joint_names`, `target_positions`, `duration_s` and
`max_velocity_rad_s` fields and the `pose` profile; it adds no fields and no
profile enum value, so the closed robot/safety profile schemas are unchanged.
`SERVO` is **not** a raw bus-servo/register command: the system lease, measured
start state, per-tick step/velocity limits and stop latch still decide.

The same release adds an optional `chains[].backend` object to
`robot-profile.v2` for `kind: ethernet_arm` (ROKAE xCore): `control_mode` and
the per-joint impedance block are site truth copied from the commissioned
hardware configuration. They are **not** a motion authorization: the runtime
still requires the system lease, measured start state, limits and the
vendor-confirmation flag before starting a realtime session. Existing profiles
remain valid; `backend` is rejected for non-`ethernet_arm` kinds.

The contract hash changes and consumers must re-pin; no tag is created by this
change (Board release authority).

### Added

- `MotionCommand.kind: SERVO` in the IDL comment and
  `schemas/messages.v1.schema.json`, with a `kind: SERVO` fixture. The command
  carries joint setpoints (`joint_names` + `target_positions`), `duration_s`
  and `max_velocity_rad_s`; the client owns the Cartesian-to-joint mapping.
- `robot-profile.v2` `chains[].backend` for `ethernet_arm`: vendor
  `rokae_xcore`, `control_mode` (`joint_position` / `joint_impedance`) and an
  optional 7-joint `impedance` block (`joint_stiffness`, `joint_damping`,
  `max_position_deviation_rad` within ROKAE's 2..15 degrees,
  `joint_filter_cutoff_hz`, `confirmed`). `joint_impedance` requires the
  `impedance` block; the fixture records the ti5robot site values
  (stiffness 100/100/100/80/80/80/80, deviation 0.0698 rad, confirmed true).

## [0.6.0] — 2026-12-01

Additive schema release: `robot-profile.v2` `kind` gains `ethernet_arm` for
vendor Ethernet realtime arms (ROKAE xCore AR5), which are neither CAN nor
EtherCAT. `ethernet_arm` requires `joints[].index`, the same cross-field rule
as `can_arm`/`ethercat_arm`; no existing profile changes. The manifest hash
changes and consumers must re-pin.

### Added
- `robot-profile.v2` `kind: ethernet_arm` (v2 schema only; v1 is unchanged).

## [0.5.0] — 2026-11-30

Additive IDL release: the `SkillIntent` capability-plane message for policy
proposals (proposal merged in `d3a50e1`, PR #25; message merged in `ffc2272`,
PR #26). `interface_manifest.json` is `sha256:d2185f40…`; the contract hash
changes and consumers must re-pin. The annotated tag `v0.5.0` was created at
`ffc2272`; `v0.4.0` was superseded before tagging and has no tag. This release
enables no consumer by itself: the system `SkillIntake`, the domain-42 state
and camera relays, and the learning node are separate prerequisites and are
recorded as such in `jcheng-system` and `jcheng-learning`.

### Added

- `jcheng_interfaces/msg/SkillIntent.msg`: a bounded 50-step absolute-joint
  proposal with per-step gripper positions, model/profile hashes, observation
  provenance, `seq` and deadman fields. It carries no lease and is not motion
  authority; the system lease, deadman, limits and stop latch still decide.
- The `SkillIntent` JSON Schema definition in `schemas/messages.v1.schema.json`,
  the CMake entry and the schema-def test
  (`ros2_ws/src/jcheng_interfaces/CMakeLists.txt`, `tests/test_schemas.py`).
- Proposal `docs/proposals/skill-intent-surface.md`: the reserved topic
  `/jcheng/intent/skill` on domain 42 (best effort, depth 1, 2 Hz nominal),
  fail-closed intake behavior and the lease relationship. Proposal only; no
  IDL, schema or consumer change in that document.

## [0.4.0] — 2026-11-30

Additive `capability-manifest` release: the `intent_source` capability class.
`interface_manifest.json` is `sha256:476e5560…`; the schema changed, so the
contract hash changes and consumers must re-pin. No IDL or message change.
`VERSION` and the package version are 0.4.0; no `v0.4.0` tag exists (v0.5.0
superseded it and is the tagged release).

### Changed

- Added `intent_source` to the `safety.class` enum in
  `schemas/capability-manifest.v1.schema.json`, implementing
  `docs/proposals/capability-intent-source.md`. The class grants no motion
  authority; the system lease, deadman, limits and stop latch still decide.
  This does not close teleop M2: a `TeleopCommand` v0.2 message and a real
  input/lease adapter are still required.

### Added

- **Accepted** `docs/proposals/offline-artifact-contract-v1.md` for the offline
  artifact contract only (contract 1.0.0; PR #20 review approval, merge
  `a142641`). No IDL/schema/runtime change.
- Proposal `docs/proposals/offline-artifact-contract-v1.md`: cross-repository
  semantics for device snapshots, scenario requirements, cell composition,
  capability-match results, hash rules and units. Status Proposed; vocabulary
  remains `local_draft`. Golden vectors and their test are included. No IDL,
  schema relocation or contract-hash change.
- `scripts/humble_ci.sh`: local Humble build and contract-check wrapper in the
  `armpi-humble-moveit` image, mirroring the `m2-contract` CI job with a
  disposable workspace copy.
- Proposal `docs/proposals/measured-facts.md`: additive named
  `measured_joints`/`measured_gripper_rad` fields for `MotionResult`, populated
  only from a verified bus read. No schema or contract-hash change.
- Proposal `docs/proposals/piper-x-robot-profile.md`: PiPER X profile and
  joint-limit contract for a simulation-only arm. No schema or contract-hash
  change.

## [0.3.0] — 2026-11-28

Additive multi-chain and gripper-unit contract release for the fixed-cell
pivot. `interface_manifest.json` is `sha256:8bc92d18…`; the VERSION bump is
required because the IDL and schemas changed.

### Added

- `robot-profile.v2.schema.json`: bus-agnostic n-DoF profiles with per-chain
  workspace/tip, `kind` (`bus_servo` / `can_arm`), an optional base chain and a
  typed gripper.
- `MotionCommand.chain_id`, `TeleopCommand.chain_id` and `ControlLease.chain_id`
  (empty = default chain) so one arm of a dual-arm cell can be addressed and
  leased independently.
- `RobotState.chain_ids` parallel to `joint_names`.
- `GripperCommand.unit` (`rad` / `m`, empty = profile) with profile-driven
  bounds; the 2.22 rad upper bound is removed from the contract.

### Changed

- `robot-profile.v2` makes `chains[].workspace` optional so an unmeasured cell
  fails closed instead of inventing bounds.

## [0.2.0] — 2026-11-27

Additive stop-confirmation contract release; no IDL or ROS message change.
Signed tag `v0.2.0` is GitHub-verified.

### Added

- `StopResponse.confirmation` with `request_accepted` (S1) and
  `backend_confirmed` (S2), required in v0.2.0.
- `StopResponse.physical_stop` fixed to `unverified`; S3 is not measurable on
  this platform.
- `StopResponse.requested_at` as an optional ISO 8601 timestamp, matching the
  existing system response.
- OpenAPI test for the required fields, enum and const.

### Changed

- `VERSION` is `0.2.0`; the contract hash is
  `sha256:afca22a42f7163e0351d185d5a8577b0b51f2f3da4b92278f161a4a7d2c35b1c`.
- Consumers pinned to `interfaces >=0.1,<0.2` or to the v0.1.0 hash must adopt
  the v0.2.0 hash before their runtime handshake can pass.

## [0.1.0] — 2026-11-23

First contract release; signed tag `v0.1.0`.

### Added

- `jcheng_interfaces` ROS 2 package: 14 messages, 10 services and the
  `ExecuteMotion` action.
- v0.1 JSON Schemas, OpenAPI `/v1`, WebSocket `/v1` protocol and the
  52-entry error-code registry.
- `jcheng_contracts` Python bindings, manifest generator and the contract
  hash `sha256:0b8d72ced7f54d444d6851d8b99a51a78e2bed3f687324f51a15f76557f24b42`.
- Contract CI (`contract-ci`): manifest, schema, parity, no-hardware and
  repository gates; the M2 execution record also reports a local Jazzy build
  with the same checks.
- Contract audit and scope documents (`docs/CONTRACT_AUDIT.md`,
  `docs/M2-SCOPE.md`).

## Version policy

- `0.y.z`: initial development; any IDL structure change raises the minor
  version and changes the contract hash.
- From `1.0.0`: breaking changes raise major; new fields/messages raise minor;
  documentation or generator fixes are patch.
- The full rules are in `docs/VERSIONING.md`.
