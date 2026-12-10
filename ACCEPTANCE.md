# Acceptance report — jcheng-interfaces

> **0.9.0 accepted and tagged (2026-12-07):** the skill consumer contract v1
> is accepted by the interface owner; schema `schemas/skill-consumer.v1.schema.json`,
> contract hash `sha256:e2688e93…`, annotated [v0.9.0](https://github.com/JCHENG-Robotics/jcheng-interfaces/tree/v0.9.0) → `0dc7f73`, main CI passed. This is a
> data contract only; no motion authority. The tag-specific 0.8.0 notes below
> remain a historical record.
>
> Status: **pass** as of 2026-12-10 for the L0/L1 contract gates: v0.9.0
> (annotated tag → `0dc7f73`, `sha256:e2688e93…`) on the current `origin/main`
> tree, with `v0.8.0` (`a88d261`) and `v0.7.0` (`63e21a0`) retained as tagged
> records. The last GitHub-verified tag remains `v0.2.0`; `v0.4.0` was
> superseded before tagging.
>
> **2026-12-10 re-verification (local, same tree):** repository gate OK (26 IDL
> files), manifest OK (`sha256:e2688e93…`), schema check OK (9 schemas, 53 error
> codes), 54 tests pass. No contract artifact changed after the v0.9.0 tag.
>
> **0.7.0 (tagged, 2026-12-02):** `MotionCommand.kind: SERVO`, a bounded
> one-tick joint setpoint using the `pose` profile, plus the optional
> `ethernet_arm` `chains[].backend` control-mode/impedance block. Local gates
> pass (`pytest`, `generate_manifest.py --check` with `sha256:bbaf1edc…`,
> `check_schemas.py`, `check_no_hardware.py`).
>
> **0.8.0 (tagged, 2026-12-02):** `ControlLease.generation`,
> `SafetyState.safety_generation`/`stop_kind` and `LEASE_GENERATION_STALE`.
> Local gates pass; the manifest hash is `sha256:bbaf1edc…`.
> Operator: JerichoCheng. Reviewer: JerichoSwaine (audit and PR approval).
> Scope: contract package, schemas, Python bindings, manifest and CI.
> No runtime node, hardware access or motion command is involved.

## 1. Gates

| Gate | Command | Level | Result | Evidence |
|---|---|---|---|---|
| Repository gate | `bash scripts/check_repo_gate.sh` | L0 | pass (26 IDL files) | `contract-ci`; local run 2026-11-30 |
| Manifest freshness | `python3 tools/generate_manifest.py --check` | L0 | pass | `interface_manifest.json` (`sha256:e2688e93…`) |
| Schema validation | `python3 tools/check_schemas.py` | L0 | pass (9 schemas, 53 error codes) | `schemas/` |
| No hardware primitives | `python3 tools/check_no_hardware.py` | L0 | pass | `tools/check_no_hardware.py` |
| Contract tests | `python3 -m pytest -q` | L1 | pass (54 tests) | `tests/`; local run 2026-12-10 |
| VERSION / package.xml agreement | `scripts/check_repo_gate.sh` | L0 | pass (0.9.0) | `VERSION`; `ros2_ws/src/jcheng_interfaces/package.xml` |
| Version sources agree | `grep -E '^version' pyproject.toml`; `cat VERSION` | L0 | pass (0.9.0) | `VERSION`, `pyproject.toml`, `interface_manifest.json`, `CHANGELOG.md` |
| ROS interface build | `colcon build --packages-select jcheng_interfaces` | L0 | pass | `contract-ci` (`ros:jazzy-ros-base`, Ubuntu 24.04, Python 3.12; Humble image retired 2026-12-05) |
| Interface smoke | `ros2 interface show jcheng_interfaces/msg/MotionCommand` | L0 | pass | `contract-ci` |
| Organization contract-check | `reusable-contract-check.yml@v1` | L0–L1 | pass | `contract-ci` (`org-contract-check`) |
| Organization security baseline | `reusable-security.yml@v1` | L0 | pass | `contract-ci` (`org-security`) |

## 2. Verified claims

| Claim | Level | Evidence |
|---|---|---|
| 15 msg / 10 srv / 1 action are defined and build | L0 | `ros2_ws/src/jcheng_interfaces/`; `interface_manifest.json` |
| IDL, JSON Schema, OpenAPI and error codes agree | L0–L1 | `tests/test_idl_parity.py`, `test_schemas.py`, `test_openapi.py` |
| The contract hash is reproducible from the files | L0 | `tests/test_manifest.py`; `generate_manifest.py --check` |
| Contract CI runs on Jazzy/Ubuntu 24.04 with Python 3.12 | L0 | `.github/workflows/ci.yml`; `scripts/ros2_ci.sh`; contract hash `sha256:e2688e93…` |
| The contract exposes no hardware primitives | L0 | `tests/test_no_hardware.py` |
| The v0.1.0 tag is signed and verified | L0 | `v0.1.0` tag on GitHub (`verified=true`) |
| The signed v0.2.0 tag is GitHub-verified | L0 | `v0.2.0` tag; `docs/CONTRACT_AUDIT.md` |
| `v0.3.0` is an annotated tag at the release commit | L0 | `git cat-file tag v0.3.0` → `9b643e2` |
| `v0.5.0` is an annotated tag at the `SkillIntent` commit | L0 | `git cat-file tag v0.5.0` → `ffc2272`; `git ls-remote --tags origin` |
| `v0.6.0` is an annotated tag at the `ethernet_arm` commit | L0 | `git cat-file tag v0.6.0` → `29fc545`; `git ls-remote --tags origin` |
| `v0.7.0` is an annotated tag at the `SERVO`/backend commit | L0 | `git cat-file tag v0.7.0` → `63e21a0`; `git ls-remote --tags origin` |
| `v0.8.0` is an annotated tag at the safety-generation commit | L0 | `git cat-file tag v0.8.0` → `a88d261`; `git ls-remote --tags origin` |
| `v0.9.0` is an annotated tag at the skill-consumer acceptance commit | L0 | `git cat-file tag v0.9.0` → `0dc7f73`; `git ls-remote --tags origin` |
| The skill consumer data contract v1 schema and vectors pass | L0–L1 | `schemas/skill-consumer.v1.schema.json`; `tests/test_skill_consumer_contract.py` (23 tests) |
| `SkillIntent` has an IDL definition and a JSON Schema entry | L0 | `msg/SkillIntent.msg`; `schemas/messages.v1.schema.json`; `tests/test_schemas.py` |
| robot-profile v2 accepts the n-DoF chain profiles | L0 | `tests/test_schemas.py`; `schemas/robot-profile.v2.schema.json` |
| robot-profile v2 accepts the `ethernet_arm` kind | L0 | `schemas/robot-profile.v2.schema.json`; `tests/test_schemas.py` |
| `SERVO` is a bounded joint setpoint, not a register command | L0 | `msg/MotionCommand.msg`; `tests/fixtures/motion_command_servo.json`; `tests/test_schemas.py` |
| The `ethernet_arm` backend block validates and is rejected for other kinds | L0 | `schemas/robot-profile.v2.schema.json`; `tests/fixtures/robot_profile_v2_ar5_impedance.json`; `tests/test_schemas.py` |
| Lease/safety generation and stop kinds validate | L0 | `msg/ControlLease.msg`; `msg/SafetyState.msg`; `schemas/error-codes.v1.json`; `tests/test_schemas.py` |
| Old payloads remain valid without the new optional fields | L0 | `tests/fixtures/control_lease.json`, `tests/fixtures/safety_state.json`; `schemas/messages.v1.schema.json` |
| Offline artifact contract golden vectors pass | L0 | `tests/test_offline_artifact_contract.py` (4 tests) |
| The audit was signed before the IDL was defined | L0 | `docs/CONTRACT_AUDIT.md` |
| The `pyproject.toml` version matches `VERSION` and the manifest at 0.9.0 | L0 | `pyproject.toml`; `VERSION`; `interface_manifest.json` |

## 3. Not verified

| Item | Reason | Risk |
|---|---|---|
| TypeScript bindings | Not generated | Web/Studio consumers cannot use generated types |
| `v0.3.0` / `v0.5.0` / `v0.6.0` / `v0.7.0` / `v0.8.0` / `v0.9.0` signature | All six tags are annotated but unsigned; no GitHub verification is recorded | Release provenance is weaker than `v0.2.0` |
| `v0.4.0` release | Superseded by v0.5.0 before tagging; no `v0.4.0` tag exists | Consumers cannot pin a tagged v0.4.0 |
| Contract behavior inside a runtime | This repository has no nodes | Runtime semantics are covered by `jcheng-system` acceptance, not here |
| Compatibility with a later contract version | Only v0.1.0, v0.2.0, v0.3.0, v0.5.0, v0.6.0, v0.7.0, v0.8.0 and v0.9.0 tags exist | The first breaking change has no prior-version test |
| Every consumer hand-shakes the hash | system, studio, applications, teleop and skills pin v0.9.0 and the v0.9.0 hash; learning is on `>=0.5,<0.6`; mobile on `>=0.8,<0.9`; devices/scenarios/simulation remain on `>=0.3,<0.4`; perception is waived | A drifted consumer may fail only at deployment |
| `SkillIntent` at runtime | No consumer is enabled by this release; the system intake, domain-42 relays and the learning node are separate changes | The message has no end-to-end runtime evidence yet |
| Generation-gated lease enforcement | The contract defines the fields and the stale error; no runtime enforces them in this repository | A non-generation-aware system may accept a stale lease |

## 4. Limitations

- The contract hash is the authoritative compatibility check; SemVer is
  explanatory only. A minor change can still alter the ROS 2 type hash.
- The `jcheng-perception` message package is provisional and not yet promoted
  into this contract.
- `intent_source` is a capability-manifest class only; it grants no motion
  authority and does not close teleop M2.
- `SkillIntent` is a proposal vocabulary only: it carries no lease, is not
  motion authority and no consumer is enabled by the contract alone.
- `ethernet_arm` is a profile kind only: it describes a vendor Ethernet
  realtime arm (ROKAE xCore AR5) and grants no backend, calibration or motion
  authorization. The v0.7.0 `backend` block records site truth; it is not a
  motion authorization.
- `SERVO` is not a raw bus-servo/register command; the lease, measured start
  state, per-tick limits and stop latch remain the authority.
- Safety generation and stop kinds are vocabulary only here; no runtime
  generation check, stop arbitration or timing behavior is verified by this
  repository.
- No safety or timing behavior is verified by this repository; it defines the
  vocabulary for those checks.

## 5. Sign-off

| Role | Name | Date |
|---|---|---|
| Operator | JerichoCheng | 2026-11-23 |
| Reviewer | JerichoSwaine | 2026-11-23 |

## 6. Machine-readable report

None. Per-repository reports, when produced, must validate against
[`acceptance-report.v1.schema.json`](schemas/acceptance-report.v1.schema.json).
