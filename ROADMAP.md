# jcheng-interfaces roadmap

> Status: **v0.5.0** as of 2026-11-30. The `v0.5.0` annotated tag exists at
> `ffc2272`; `v0.4.0` was superseded before tagging and has no tag. The signed
> `v0.2.0` tag is GitHub-verified.
> `jcheng-system` pins v0.5.0 and the Studio/teleop/applications modules
> declare `interfaces >=0.5,<0.6`; cross-language bindings remain.

## Current state

| Item | State | Evidence |
|---|---|---|
| Contract audit (M2.1) | Complete (2026-11-23) | [docs/CONTRACT_AUDIT.md](docs/CONTRACT_AUDIT.md) |
| v0.1.0 ROS IDL, schemas, bindings | Complete (2026-11-23) | Tag `v0.1.0`; [CHANGELOG.md](CHANGELOG.md) |
| v0.2.0 stop-confirmation schema | Complete (2026-11-27) | Signed tag `v0.2.0`, GitHub-verified; `interface_manifest.json` |
| v0.3.0 multi-chain contract and robot-profile v2 | Complete (2026-11-28) | Annotated tag `v0.3.0`; `schemas/robot-profile.v2.schema.json` |
| v0.4.0 `intent_source` capability class | Complete, untagged (2026-11-30) | `schemas/capability-manifest.v1.schema.json`; superseded by v0.5.0 |
| v0.5.0 `SkillIntent` capability-plane message | Complete, tagged (2026-11-30) | Annotated tag `v0.5.0` → `ffc2272`; `msg/SkillIntent.msg`; manifest `sha256:d2185f40…` |
| Skill-intent surface proposal | Proposal merged (2026-11-30) | `docs/proposals/skill-intent-surface.md` (PR #25); message landed in PR #26 |
| Offline artifact contract v1 | Accepted (2026-11-28) | `docs/proposals/offline-artifact-contract-v1.md`; `tests/test_offline_artifact_contract.py` |
| Contract hash and manifest | Complete | `interface_manifest.json` (`sha256:d2185f40…`) |
| Contract CI | Complete | `.github/workflows/ci.yml` (`contract-ci`) |
| TypeScript bindings | Not started | — |
| Consumer adoption | In progress | `jcheng-system` pins v0.5.0 (`configs/contract.yaml`, `locks/ecosystem.lock.yaml`); the system lock records applications/studio/teleop at `>=0.5,<0.6`; devices/scenarios/mobile/perception were not re-checked in this pass |

## Milestones

| Milestone | Scope | State | Exit criterion | Evidence |
|---|---|---|---|---|
| M1 | Repository skeleton, scope and audit plan | Complete (2026-11-23) | No IDL before the audit | `docs/M1-SCOPE.md` |
| M2 | Contract audit; v0.1.0 IDL/schemas/bindings; CI; signed tag | Complete (2026-11-23) | Audit signed; tag verified | `docs/CONTRACT_AUDIT.md`; `v0.1.0` |
| M2.4 | Additive stop-confirmation schema | Complete (2026-11-27) | Signed tag `v0.2.0` verified; manifest rebuilt | `CHANGELOG.md` `[0.2.0]` |
| M2.5 | Multi-chain contract, robot-profile v2, gripper unit | Complete (2026-11-28) | `v0.3.0` tag; manifest rebuilt | `CHANGELOG.md` `[0.3.0]`; `schemas/robot-profile.v2.schema.json` |
| M2.6 | `intent_source` capability class | Complete, untagged (2026-11-30) | Manifest rebuilt; no IDL change | `CHANGELOG.md` `[0.4.0]` |
| M2.7 | `SkillIntent` capability-plane message and schema | Complete, tagged (2026-11-30) | Tag `v0.5.0`; manifest and schema-def test rebuilt | `CHANGELOG.md` `[0.5.0]`; `tests/test_schemas.py` |
| M2.3 | TypeScript bindings and cross-language examples | Planned | Generated types match the JSON Schema; parity test | — |
| M3 | Consumer adoption: system runtime, perception IDL promotion | In progress | Every runtime consumer declares the current hash; no provisional IDL remains | `jcheng-system` `configs/contract.yaml`, `locks/ecosystem.lock.yaml` |
| M8 | Ecosystem v1.0 contract freeze | Planned | v1.0.0 tag, compatibility matrix and deprecation policy | — |

## Next

1. **Close consumer adoption for v0.5.0.** `jcheng-system` already pins the tag
   and hash; move the remaining modules (devices, scenarios, mobile,
   perception) from their older ranges to `>=0.5,<0.6` before they hand-shake.
2. **M2.3 TypeScript bindings.** Generate TypeScript types from the JSON
   Schema and add a parity test.
3. **Collect the proposal backlog.** Named `MotionResult` measured facts, base
   intent/lease-holder semantics, the PiPER X robot profile and the skill-intent
   surface are proposals only; none changes the schema beyond v0.5.0.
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

- The current contract is v0.5.0 with hash
  `sha256:d2185f4036e1c246c51d916c98c601811b7b9f458abeb770a9f7dab36e972027`
  (tag `v0.5.0` → `ffc2272`). `jcheng-system` pins this version, tag, commit
  and hash in `configs/contract.yaml` and `locks/ecosystem.lock.yaml`.
- `jcheng-applications`, `jcheng-studio` and `jcheng-teleop` are recorded in
  the system lock at `interfaces >=0.5,<0.6`. `jcheng-mobile`, `jcheng-devices`,
  `jcheng-scenarios` and `jcheng-perception` were not re-checked in this pass;
  if they still declare an older range they must widen before hand-shaking with
  a v0.5.0 contract.
- Any contract change requires a new version and a manifest rebuild.
