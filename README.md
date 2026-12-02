# jcheng-interfaces

**English** | [简体中文](README.zh-CN.md)

The canonical contract repository for JCHENG Robotics.

> Status: **Experimental** — v0.6.0 is tagged (annotated `v0.6.0` → `29fc545`,
> 2026-12-01); **v0.7.0 is unreleased**. The contract audit is signed, the
> contract test suite passes in CI, and the signed `v0.2.0` tag is
> GitHub-verified. v0.3.0 (annotated tag, 2026-11-28) added the multi-chain
> contract and robot-profile v2; v0.4.0 added the `intent_source` capability
> class; v0.5.0 added the `SkillIntent` capability-plane message (PR #26)
> after the skill-intent proposal (PR #25) and is tagged at `ffc2272`; v0.6.0
> added the additive `robot-profile.v2` kind `ethernet_arm` for vendor
> Ethernet realtime arms (ROKAE xCore AR5), which are neither CAN nor
> EtherCAT. v0.7.0 adds the additive `MotionCommand.kind: SERVO`, a bounded
> one-tick joint setpoint (not a raw servo/register command) that reuses the
> `pose` profile; no tag is created until the Board release review.
> `v0.4.0` was superseded before tagging. No runtime nodes, hardware access or
> vendor dependencies.
> English canonical; the Chinese README is a translation.

## 1. Responsibility

- One ROS 2 package, `jcheng_interfaces`: 15 msg / 10 srv / 1 action.
- JSON Schema, OpenAPI `/v1`, WebSocket `/v1` and the error-code registry.
- Pure Python contract bindings, `jcheng_contracts`.
- The `contract_hash` and `interface_manifest.json`.
- Compatibility checks and contract documentation.

**Not included:** nodes, hardware access, vendor dependencies, business logic.

## 2. Why audit first

The baseline already carried a scattered interface surface:

- `arm_interfaces/action/ArmMove.action` and `srv/ValidateTrajectory.srv`.
- Studio backend `/api/*` (preview, execute, stop, lease, events).
- Gateway `/motion/*`, `/chassis/*`, `/state`, `/safety_stop`.
- `armpi_safety`'s consumption of `ValidateTrajectory` and `/safety_stop`.

Defining a new contract directly would risk duplicate names, changed
units/frames, broken compatibility or lost safety semantics. The M1/M2 gate was
therefore: **audit first, define second**.

- [Contract audit plan](docs/CONTRACT_AUDIT_PLAN.md)
- [Contract audit (M2.1, signed)](docs/CONTRACT_AUDIT.md)
- [M1 scope](docs/M1-SCOPE.md)
- [M2 scope](docs/M2-SCOPE.md)
- [Contract principles (v0.1)](docs/CONTRACT.md)
- [Version policy](docs/VERSIONING.md)
- [Compatibility matrix](docs/COMPATIBILITY.md)

## 3. v0.6 layout

```text
ros2_ws/src/jcheng_interfaces/    # 15 msg / 10 srv / 1 action
schemas/                          # JSON Schema / OpenAPI / WS / error codes
python/jcheng_contracts/          # Python bindings and manifest tooling
tests/                            # contract / compatibility / parity tests
tools/                            # manifest / schema / hardware-primitive checks
interface_manifest.json           # per-file hashes + contract hash
```

v0.2 was the additive stop-confirmation release: `StopResponse` gained
`confirmation` (`request_accepted` / `backend_confirmed`),
`physical_stop=unverified` and the optional `requested_at` timestamp. v0.3.0
added `robot-profile.v2` (bus-agnostic n-DoF profiles with per-chain
workspace/tip, `kind` and a typed gripper), `chain_id` on `MotionCommand`,
`TeleopCommand` and `ControlLease` (empty = default chain), `RobotState.chain_ids`
and a profile-driven `GripperCommand.unit`, removing the fixed 2.22 rad upper
bound. v0.4.0 changed only `schemas/capability-manifest.v1.schema.json`:
`intent_source` joins the `safety.class` enum and grants no motion authority;
the system lease, deadman, limits and stop latch still decide. v0.5.0 adds
`SkillIntent.msg`: a bounded 50-step absolute-joint plus gripper proposal from a
policy, with model/profile hashes, observation provenance, `seq` and deadman
fields. It carries no lease, is not motion authority and is not a trajectory
command; the reserved topic is `/jcheng/intent/skill` on domain 42
(best-effort, depth 1). The JSON Schema definition and the schema-def test
land in the same change. v0.6.0 adds `ethernet_arm` to the `robot-profile.v2`
`kind` enum for vendor Ethernet realtime arms (ROKAE xCore AR5); it requires
`joints[].index`, the same cross-field rule as `can_arm` / `ethercat_arm`, and
changes no existing profile.

The IDL and ROS message set changed in v0.5.0 (14 → 15 msg); the srv and action
sets are unchanged since v0.1 (15 msg / 10 srv / 1 action). The current
contract hash is `sha256:60e9afd2…`; v0.3.0 changed it because the IDL and
schemas changed, v0.4.0 because the capability-manifest schema is covered by
the hash, v0.5.0 because `SkillIntent.msg` and its schema entry are covered,
and v0.6.0 because the robot-profile v2 schema is covered too. Consumers
pinned to an older hash must re-pin. TypeScript bindings are still planned for
M2.3.

The `v0.5.0` annotated tag was created at `ffc2272` (the `SkillIntent` commit)
and the `v0.6.0` annotated tag at `29fc545` (the `ethernet_arm` commit). The
v0.5.0 change enables no consumer by itself — the system `SkillIntake`, the
domain-42 state and camera relays, and the learning node follow in their own
repositories. On 2026-12-01 `jcheng-system`, `jcheng-studio`,
`jcheng-applications` and `jcheng-teleop` re-pinned to v0.6.0;
`jcheng-learning` remains on v0.5.0, and the older capability repositories
(mobile, devices, scenarios, simulation) remain on v0.3.0.

## 4. Requirements

- ROS 2 Jazzy on Ubuntu 24.04 (ecosystem and CI baseline since 2026-12-02).
- Python ≥ 3.12 with `jsonschema`, `PyYAML` and `pytest` for the test layer.
- No hardware, devices or runtime nodes.

## 5. Quick start

```bash
# Contract tests (pure Python, no ROS)
python3 -m pytest -q

# Contract gates
python3 tools/generate_manifest.py --check
python3 tools/check_schemas.py
python3 tools/check_no_hardware.py

# Build the ROS interface package
source /opt/ros/jazzy/setup.bash
colcon build --base-paths ros2_ws/src --packages-select jcheng_interfaces
source install/setup.bash
ros2 interface show jcheng_interfaces/msg/MotionCommand
```

`tools/generate_manifest.py --write` rebuilds the manifest after a contract
change; CI uses `--check` and rejects a stale manifest.

## 6. Constraints

- The contract exposes no raw servo registers, arbitrary duty cycle or direct
  vendor-topic primitives.
- Motion is expressed only through `ExecuteMotion`; state must carry `truth`
  and `verification`.
- Contract changes precede consumer changes; runtimes hand-shake on the
  contract hash.
- The `jcheng-manipulation v1.0.0` tags, evidence and experiment history are
  never modified.

## 7. Validation status

| Claim | Status | Evidence |
|---|---|---|
| IDL / Schema / OpenAPI / error-code parity | Verified (L0–L1) | 26 contract tests; `contract-ci` |
| Manifest and contract hash match the files | Verified (L0) | `interface_manifest.json`; `generate_manifest.py --check` |
| No hardware primitives, no runtime nodes | Verified (L0) | `check_no_hardware.py`; repository gate |
| robot-profile v2 and offline artifact contract | Verified (L0) | `tests/test_schemas.py`, `tests/test_offline_artifact_contract.py` |
| `SkillIntent` message and JSON Schema definition | Verified (L0) | `ros2_ws/src/jcheng_interfaces/msg/SkillIntent.msg`; `tests/test_schemas.py`; manifest `sha256:d2185f40…` |
| TypeScript bindings | Not provided | Planned for M2.3 |

Full report: [ACCEPTANCE.md](ACCEPTANCE.md).

## 8. Related repositories

- [`jcheng-system`](https://github.com/JCHENG-Robotics/jcheng-system) — the main runtime consumer.
- [`jcheng-mobile`](https://github.com/JCHENG-Robotics/jcheng-mobile) and
  [`jcheng-perception`](https://github.com/JCHENG-Robotics/jcheng-perception) — capability repositories.
- [`.github`](https://github.com/JCHENG-Robotics/.github) — ecosystem roadmap, changelog and acceptance.

## 9. License

The license review is in progress; this repository has no `LICENSE` and all
rights are reserved. See [LICENSE-REVIEW.md](LICENSE-REVIEW.md) and the full
inventory in `.github`.
