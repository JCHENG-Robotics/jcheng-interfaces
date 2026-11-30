# Acceptance report — jcheng-interfaces

> Status: **pass** as of 2026-11-30 for the L0/L1 contract gates at v0.4.0
> (untagged); the last tagged release is `v0.3.0` (annotated, 2026-11-28).
> Operator: JerichoCheng. Reviewer: JerichoSwaine (audit and PR approval).
> Scope: contract package, schemas, Python bindings, manifest and CI.
> No runtime node, hardware access or motion command is involved.

## 1. Gates

| Gate | Command | Level | Result | Evidence |
|---|---|---|---|---|
| Repository gate | `bash scripts/check_repo_gate.sh` | L0 | pass | `contract-ci`; local run 2026-11-30 |
| Manifest freshness | `python3 tools/generate_manifest.py --check` | L0 | pass | `interface_manifest.json` (`sha256:476e5560…`) |
| Schema validation | `python3 tools/check_schemas.py` | L0 | pass (8 schemas, 52 error codes) | `schemas/` |
| No hardware primitives | `python3 tools/check_no_hardware.py` | L0 | pass | `tools/check_no_hardware.py` |
| Contract tests | `python3 -m pytest -q` | L1 | pass (26 tests) | `tests/`; local run 2026-11-30 |
| ROS interface build | `colcon build --packages-select jcheng_interfaces` | L0 | pass | `contract-ci` (Humble) |
| Interface smoke | `ros2 interface show jcheng_interfaces/msg/MotionCommand` | L0 | pass | `contract-ci` |
| Organization contract-check | `reusable-contract-check.yml@v1` | L0–L1 | pass | `contract-ci` (`org-contract-check`) |
| Organization security baseline | `reusable-security.yml@v1` | L0 | pass | `contract-ci` (`org-security`) |

## 2. Verified claims

| Claim | Level | Evidence |
|---|---|---|
| 14 msg / 10 srv / 1 action are defined and build | L0 | `ros2_ws/src/jcheng_interfaces/`; `interface_manifest.json` |
| IDL, JSON Schema, OpenAPI and error codes agree | L0–L1 | `tests/test_idl_parity.py`, `test_schemas.py`, `test_openapi.py` |
| The contract hash is reproducible from the files | L0 | `tests/test_manifest.py`; `generate_manifest.py --check` |
| The contract exposes no hardware primitives | L0 | `tests/test_no_hardware.py` |
| The v0.1.0 tag is signed and verified | L0 | `v0.1.0` tag on GitHub (`verified=true`) |
| The signed v0.2.0 tag is GitHub-verified | L0 | `v0.2.0` tag; `docs/CONTRACT_AUDIT.md` |
| `v0.3.0` is an annotated tag at the release commit | L0 | `git cat-file tag v0.3.0` → `9b643e2` |
| robot-profile v2 accepts the n-DoF chain profiles | L0 | `tests/test_schemas.py`; `schemas/robot-profile.v2.schema.json` |
| Offline artifact contract golden vectors pass | L0 | `tests/test_offline_artifact_contract.py` (4 tests) |
| The audit was signed before the IDL was defined | L0 | `docs/CONTRACT_AUDIT.md` |

## 3. Not verified

| Item | Reason | Risk |
|---|---|---|
| TypeScript bindings | Not generated | Web/Studio consumers cannot use generated types |
| `v0.3.0` signature | The tag is annotated but unsigned locally; no GitHub verification is recorded | The release provenance is weaker than `v0.2.0` |
| `v0.4.0` release | `VERSION` and the manifest are 0.4.0, but no `v0.4.0` tag exists | Consumers cannot pin a tagged v0.4.0 |
| Contract behavior inside a runtime | This repository has no nodes | Runtime semantics are covered by `jcheng-system` acceptance, not here |
| Compatibility with a later contract version | Only v0.1.0–v0.3.0 tags exist | The first breaking change has no prior-version test |
| Every consumer hand-shakes the hash | Consumers declare `>=0.3,<0.4`; none pins v0.4.0 | A drifted consumer may fail only at deployment |

## 4. Limitations

- The contract hash is the authoritative compatibility check; SemVer is
  explanatory only. A minor change can still alter the ROS 2 type hash.
- The `jcheng-perception` message package is provisional and not yet promoted
  into this contract.
- `intent_source` is a capability-manifest class only; it grants no motion
  authority and does not close teleop M2.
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
