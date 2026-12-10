# jcheng-interfaces roadmap

> Status: **v0.9.0** is tagged as of 2026-12-07 (annotated tag at `0dc7f73`);
> `v0.8.0` is tagged at `a88d261`; `v0.7.0` is tagged at `63e21a0`; `v0.6.0` at
> `29fc545`; `v0.5.0` at `ffc2272`; `v0.4.0` was superseded before tagging and
> has no tag. The signed `v0.2.0` tag is GitHub-verified. On 2026-12-03 the
> `pyproject.toml` version was reconciled from `0.2.0` to `0.8.0`, so all
> version sources agree and no contract artifact changed. On 2026-12-05
> `contract-ci` moved to `ros:jazzy-ros-base` (Ubuntu 24.04, Python 3.12) and
> the Humble image was retired; the contract hash is unchanged. As of
> 2026-12-10 `jcheng-system`, `jcheng-studio`, `jcheng-applications`,
> `jcheng-teleop` and `jcheng-skills` pin v0.9.0 (`>=0.9,<0.10`) and
> `sha256:e2688e93…`; `jcheng-learning` remains on v0.5.0, `jcheng-mobile` on
> v0.8.0, and devices, scenarios and simulation on v0.3.0; cross-language
> bindings remain.

## Current state

| Item | State | Evidence |
|---|---|---|
| Contract audit (M2.1) | Complete (2026-11-23) | [docs/CONTRACT_AUDIT.md](docs/CONTRACT_AUDIT.md) |
| v0.1.0 ROS IDL, schemas, bindings | Complete (2026-11-23) | Tag `v0.1.0`; [CHANGELOG.md](CHANGELOG.md) |
| v0.2.0 stop-confirmation schema | Complete (2026-11-27) | Signed tag `v0.2.0`, GitHub-verified; `interface_manifest.json` |
| v0.3.0 multi-chain contract and robot-profile v2 | Complete (2026-11-28) | Annotated tag `v0.3.0`; `schemas/robot-profile.v2.schema.json` |
| v0.4.0 `intent_source` capability class | Complete, untagged (2026-11-30) | `schemas/capability-manifest.v1.schema.json`; superseded by v0.5.0 |
| v0.5.0 `SkillIntent` capability-plane message | Complete, tagged (2026-11-30) | Annotated tag `v0.5.0` → `ffc2272`; `msg/SkillIntent.msg`; manifest `sha256:d2185f40…` |
| v0.6.0 `ethernet_arm` profile kind | Complete, tagged (2026-12-01) | Annotated tag `v0.6.0` → `29fc545`; `schemas/robot-profile.v2.schema.json`; manifest `sha256:60e9afd2…` |
| v0.7.0 `SERVO` motion kind and `ethernet_arm` backend | Complete, tagged (2026-12-02) | Annotated tag `v0.7.0` → `63e21a0`; `MotionCommand.kind: SERVO`; `schemas/robot-profile.v2.schema.json` backend block; manifest `sha256:fe6b9b98…` |
| v0.8.0 lease/safety generation and stop kinds | Complete, tagged (2026-12-02) | Annotated tag `v0.8.0` → `a88d261`; `ControlLease.generation`, `SafetyState.safety_generation`/`stop_kind`, `LEASE_GENERATION_STALE`; manifest `sha256:bbaf1edc…` |
| v0.9.0 skill consumer contract v1 (data contract) | Complete, tagged (2026-12-07) | Annotated [v0.9.0](https://github.com/JCHENG-Robotics/jcheng-interfaces/tree/v0.9.0) → `0dc7f73`; `schemas/skill-consumer.v1.schema.json`; manifest `sha256:e2688e93…`; no IDL change |
| Skill-intent surface proposal | Proposal merged (2026-11-30) | `docs/proposals/skill-intent-surface.md` (PR #25); message landed in PR #26 |
| Offline artifact contract v1 | Accepted (2026-11-28) | `docs/proposals/offline-artifact-contract-v1.md`; `tests/test_offline_artifact_contract.py` |
| Skill consumer contract v1 (M4) | **Accepted** (2026-12-07) | `schemas/skill-consumer.v1.schema.json`; `docs/proposals/skill-consumer-contract-v1.md`; contract hash `sha256:e2688e93…`; annotated [v0.9.0](https://github.com/JCHENG-Robotics/jcheng-interfaces/tree/v0.9.0) → `0dc7f73` |
| Contract hash and manifest | Complete | `interface_manifest.json` (`sha256:e2688e93…`, v0.9.0) |
| Version-source reconciliation | Complete (2026-12-07) | `VERSION`, `pyproject.toml`, `interface_manifest.json` and CHANGELOG all at `0.9.0`; `scripts/check_repo_gate.sh` |
| Contract CI | Complete; Jazzy/Ubuntu 24.04/Python 3.12 since 2026-12-05 (Humble image retired) | `.github/workflows/ci.yml` (`contract-ci`); `scripts/ros2_ci.sh` |
| TypeScript bindings | Not started | — |
| Consumer adoption | In progress — five runtime/offline consumers on v0.9.0 | `jcheng-system`, `jcheng-studio`, `jcheng-applications`, `jcheng-teleop` and `jcheng-skills` pin v0.9.0 (`>=0.9,<0.10`) and `sha256:e2688e93…`; learning is on `>=0.5,<0.6`; mobile on `>=0.8,<0.9`; devices, scenarios and simulation remain on `>=0.3,<0.4`; perception has a recorded runtime waiver |

## Milestones

| Milestone | Scope | State | Exit criterion | Evidence |
|---|---|---|---|---|
| M1 | Repository skeleton, scope and audit plan | Complete (2026-11-23) | No IDL before the audit | `docs/M1-SCOPE.md` |
| M2 | Contract audit; v0.1.0 IDL/schemas/bindings; CI; signed tag | Complete (2026-11-23) | Audit signed; tag verified | `docs/CONTRACT_AUDIT.md`; `v0.1.0` |
| M2.4 | Additive stop-confirmation schema | Complete (2026-11-27) | Signed tag `v0.2.0` verified; manifest rebuilt | `CHANGELOG.md` `[0.2.0]` |
| M2.5 | Multi-chain contract, robot-profile v2, gripper unit | Complete (2026-11-28) | `v0.3.0` tag; manifest rebuilt | `CHANGELOG.md` `[0.3.0]`; `schemas/robot-profile.v2.schema.json` |
| M2.6 | `intent_source` capability class | Complete, untagged (2026-11-30) | Manifest rebuilt; no IDL change | `CHANGELOG.md` `[0.4.0]` |
| M2.7 | `SkillIntent` capability-plane message and schema | Complete, tagged (2026-11-30) | Tag `v0.5.0`; manifest and schema-def test rebuilt | `CHANGELOG.md` `[0.5.0]`; `tests/test_schemas.py` |
| M2.8 | `robot-profile.v2` `ethernet_arm` kind | Complete, tagged (2026-12-01) | Tag `v0.6.0`; manifest rebuilt; no existing profile changes | `CHANGELOG.md` `[0.6.0]`; `schemas/robot-profile.v2.schema.json` |
| M2.9 | `SERVO` motion kind and `ethernet_arm` backend block | Complete, tagged (2026-12-02) | Tag `v0.7.0`; manifest rebuilt; fixtures pass | `CHANGELOG.md` `[0.7.0]`; `tests/fixtures/motion_command_servo.json`; `tests/fixtures/robot_profile_v2_ar5_impedance.json` |
| M2.10 | Lease/safety generation and classified stop kinds (R4 C1/C2) | Complete, tagged (2026-12-02) | Tag `v0.8.0`; manifest rebuilt; old payloads remain valid | `CHANGELOG.md` `[0.8.0]`; `msg/ControlLease.msg`; `msg/SafetyState.msg` |
| M2.11 | Skill consumer contract v1 (M4, data contract) | Complete, tagged (2026-12-07) | Tag `v0.9.0`; schema, manifest and golden vectors pass; no IDL change | `CHANGELOG.md` `[0.9.0]`; `schemas/skill-consumer.v1.schema.json`; `tests/test_skill_consumer_contract.py` |
| M2.3 | TypeScript bindings and cross-language examples | Planned | Generated types match the JSON Schema; parity test | — |
| M3 | Consumer adoption: system runtime, perception IDL promotion | In progress | Every runtime consumer declares the current hash; no provisional IDL remains | `jcheng-system` `configs/contract.yaml`, `locks/ecosystem.lock.yaml` |
| M8 | Ecosystem v1.0 contract freeze | Planned | v1.0.0 tag, compatibility matrix and deprecation policy | — |

## Progress through 2026-12-10

No contract artifact changed after the v0.9.0 acceptance: `VERSION`,
`pyproject.toml` and `interface_manifest.json` remain at `0.9.0` with
`sha256:e2688e93…`, and no IDL, schema, tag or contract hash moved. The
repository gate, manifest freshness, schema check (9 schemas, 53 error codes)
and the 54-test suite pass locally on the 2026-12-10 `origin/main` tree. The
remaining adoption gap is `jcheng-mobile` (v0.8.0) plus the declarative
repositories (v0.3.0) and learning (v0.5.0); none of them imports a message
that changed between its pin and v0.9.0.

## Next

1. **Close consumer adoption for v0.9.0.** `jcheng-system`, `jcheng-studio`,
   `jcheng-applications`, `jcheng-teleop` and `jcheng-skills` already pin the
   tag and hash; `jcheng-learning` is still on v0.5.0, `jcheng-mobile` on
   v0.8.0, and devices, scenarios and simulation remain on v0.3.0. Move each
   consumer before it hand-shakes with a v0.9.0 contract; perception keeps its
   recorded waiver until its provisional messages are promoted.
2. **M2.3 TypeScript bindings.** Generate TypeScript types from the JSON
   Schema and add a parity test.
3. **Collect the proposal backlog.** Named `MotionResult` measured facts, base
   intent/lease-holder semantics, the PiPER X robot profile and the skill-intent
   surface are proposals only; none changes the schema beyond v0.9.0.
4. **Promote `jcheng-perception` messages.** The perception package still uses
   provisional `jcheng_perception_msgs`; promoting them is a contract change
   and must follow the audit and version rules.
5. **Second-consumer hand-shake.** Add a contract-hash check to each capability
   repository's CI so a drifted hash fails before deployment.

## Out of scope

- Nodes, runtime services, hardware access or vendor dependencies.
- Defining application-layer workflows; those belong to L4 repositories.
- Changing the frozen `jcheng-manipulation v1.0.0` tags or evidence.

## Dependencies

- The current contract is v0.9.0 with hash
  `sha256:e2688e9370382127d5886f3d50bfae37caed244a1eb8ce24cf27e94be44cd74f`
  (tag `v0.9.0` → `0dc7f73`). `jcheng-system` pins this version, tag, commit
  and hash in `configs/contract.yaml` and `locks/ecosystem.lock.yaml`;
  `jcheng-studio`, `jcheng-applications`, `jcheng-teleop` and `jcheng-skills`
  declare `>=0.9,<0.10` and the same hash.
- `jcheng-learning` declares `>=0.5,<0.6`; `jcheng-mobile` declares
  `>=0.8,<0.9`; `jcheng-devices`, `jcheng-scenarios` and `jcheng-simulation`
  declare `>=0.3,<0.4`; all must widen or re-pin before hand-shaking with a
  v0.9.0 contract.
- Any contract change requires a new version and a manifest rebuild.
