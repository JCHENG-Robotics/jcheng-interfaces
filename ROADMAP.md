# jcheng-interfaces roadmap

> Status: **v0.4.0** as of 2026-11-30. The `v0.3.0` annotated tag exists; the
> signed `v0.2.0` tag is GitHub-verified, while `v0.4.0` is untagged.
> Consumers declare `interfaces >=0.3,<0.4`; cross-language bindings remain.

## Current state

| Item | State | Evidence |
|---|---|---|
| Contract audit (M2.1) | Complete (2026-11-23) | [docs/CONTRACT_AUDIT.md](docs/CONTRACT_AUDIT.md) |
| v0.1.0 ROS IDL, schemas, bindings | Complete (2026-11-23) | Tag `v0.1.0`; [CHANGELOG.md](CHANGELOG.md) |
| v0.2.0 stop-confirmation schema | Complete (2026-11-27) | Signed tag `v0.2.0`, GitHub-verified; `interface_manifest.json` |
| v0.3.0 multi-chain contract and robot-profile v2 | Complete (2026-11-28) | Annotated tag `v0.3.0`; `schemas/robot-profile.v2.schema.json` |
| v0.4.0 `intent_source` capability class | Complete, untagged (2026-11-30) | `schemas/capability-manifest.v1.schema.json`; manifest `sha256:476e5560…` |
| Offline artifact contract v1 | Accepted (2026-11-28) | `docs/proposals/offline-artifact-contract-v1.md`; `tests/test_offline_artifact_contract.py` |
| Contract hash and manifest | Complete | `interface_manifest.json` |
| Contract CI | Complete | `.github/workflows/ci.yml` (`contract-ci`) |
| TypeScript bindings | Not started | — |
| Consumer adoption | In progress | `jcheng-system` pins v0.3.0 in `locks/ecosystem.lock.yaml`; devices/scenarios/studio declare `interfaces >=0.3,<0.4`; no consumer pins v0.4.0 |

## Milestones

| Milestone | Scope | State | Exit criterion | Evidence |
|---|---|---|---|---|
| M1 | Repository skeleton, scope and audit plan | Complete (2026-11-23) | No IDL before the audit | `docs/M1-SCOPE.md` |
| M2 | Contract audit; v0.1.0 IDL/schemas/bindings; CI; signed tag | Complete (2026-11-23) | Audit signed; tag verified | `docs/CONTRACT_AUDIT.md`; `v0.1.0` |
| M2.4 | Additive stop-confirmation schema | Complete (2026-11-27) | Signed tag `v0.2.0` verified; manifest rebuilt | `CHANGELOG.md` `[0.2.0]` |
| M2.5 | Multi-chain contract, robot-profile v2, gripper unit | Complete (2026-11-28) | `v0.3.0` tag; manifest rebuilt | `CHANGELOG.md` `[0.3.0]`; `schemas/robot-profile.v2.schema.json` |
| M2.6 | `intent_source` capability class | Complete, untagged (2026-11-30) | Manifest rebuilt; no IDL change | `CHANGELOG.md` `[0.4.0]` |
| M2.3 | TypeScript bindings and cross-language examples | Planned | Generated types match the JSON Schema; parity test | — |
| M3 | Consumer adoption: system runtime, perception IDL promotion | In progress | Every runtime consumer declares the current hash; no provisional IDL remains | `jcheng-system` `locks/ecosystem.lock.yaml` |
| M8 | Ecosystem v1.0 contract freeze | Planned | v1.0.0 tag, compatibility matrix and deprecation policy | — |

## Next

1. **Tag v0.4.0 and widen the consumer ranges.** Create the `v0.4.0` tag, then
   move `jcheng-system`'s lock pin from the v0.3.0 hash
   (`sha256:8bc92d18…`) to `sha256:476e5560…` and widen the `>=0.3,<0.4`
   constraints declared by the capability repositories.
2. **M2.3 TypeScript bindings.** Generate TypeScript types from the JSON
   Schema and add a parity test.
3. **Review the remaining proposals.** Named `MotionResult` measured facts,
   base intent/lease-holder semantics and the PiPER X robot profile are
   proposals only; none changes the schema yet.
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

- `jcheng-system` currently pins v0.3.0 with hash
  `sha256:8bc92d18a503ec54db443596eec232b5117f4c6d510f7493d4e107b93a5d3358`;
  it must move to the v0.4.0 hash
  `sha256:476e5560a885217526648b6ecba10f5ba22b2f77d220f6c65170710e6ad34d8e`.
- `jcheng-mobile`, `jcheng-teleop`, `jcheng-applications`, `jcheng-devices`,
  `jcheng-scenarios` and `jcheng-studio` declare `interfaces >=0.3,<0.4`; the
  range must widen before any of them can hand-shake with a v0.4.0 contract.
- Any contract change requires a new version and a manifest rebuild.
