# Proposal — Skill Consumer Contract v1 (M4)

> Status: **Accepted**, 2026-12-07, by the interface owner. The schema is now
> `schemas/skill-consumer.v1.schema.json`; the manifest and contract hash are
> regenerated (`sha256:e2688e9370382127d5886f3d50bfae37caed244a1eb8ce24cf27e94be44cd74f`),
> and the repository version is `0.9.0`. No IDL, no runtime node and no motion
> authority changed. Consumers migrate only after the v0.9.0 tag exists.

## 1. Problem

`jcheng-skills` has a repository-local invocation/result model (PR #2/#3,
Generation-1/2 candidate). `jcheng-applications` has a recipe/tree engine and a
`GatewayPort`, but no reviewed way to consume a skill invocation or result. The
two repositories currently agree only in code and tests inside the skills
repository; there is no cross-repository contract for:

- the exact skill version and binding a run selected;
- what an observation is and how old it is (the skills invocation lets the
  caller assert `age_ms`);
- what was physically verified (one `physical` field cannot carry two
  postconditions, and a measurement skill uses the same `succeeded` word as an
  action skill);
- whether a result is current, simulated, offline-computed or a historical
  replay;
- how a provider/binding/version mismatch or a mixed mock/real run fails closed;
- how a replay record is identified and bounded.

Without a contract, applications would either parse the skills repository's
repository-local schemas directly (forbidden before an interfaces proposal) or
invent a second consumer format. Both would create a second source of truth.

## 2. Decision requested

Accept or reject one **JSON data contract** for the M4 consumer path:

- a skill invocation document;
- a skill result document;
- an observation reference;
- a provider/binding/evidence reference;
- run-level execution context and replay provenance;
- the status/claim/postcondition semantics.

The contract is intentionally **not** a ROS IDL message and **not** a
real-time control contract. `SkillIntent` remains the learned-policy action
chunk; `MotionCommand`/`ExecuteMotion` remain the system's runtime motion
contract. This contract describes what applications and skills exchange around
a skill call; the system remains the only motion authority.

## 3. Scope and non-goals

In scope:

- the data fields, units, frames, enums and invariants of an invocation and a
  result;
- observation identity, source timestamp, generation and consumer-computed age;
- claim scope (measurement / action / historical) and per-postcondition
  verification;
- exact skill version, binding identity/hash and provider identity resolution;
- evidence class and run-level evidence consistency;
- failure, timeout, cancellation, idempotency and unknown semantics;
- canonical serialization and golden vectors.

Out of scope:

- ROS IDL, DDS topics, QoS, transport, HTTP paths or WebSocket frames;
- motion execution, lease, deadman, limits, stop latch or arbitration;
- task sequencing, branching, retries or task success;
- device facts, calibration values or a second device profile;
- model weights, training or policy I/O;
- authorizing a hardware run.

`SkillIntent` is not redefined. It stays a bounded policy proposal on
`/jcheng/intent/skill`; the system `SkillIntake` and the lease remain its
consumers. `MotionCommand` and `ExecuteMotion` are not redefined either.

## 4. Relationship to existing contracts

| Contract | Owner | Relationship |
|---|---|---|
| `SkillIntent.msg` | interfaces, v0.5.0 | A learned-policy action chunk proposal. **Not** a skill invocation; this proposal does not import or extend it. |
| `MotionCommand` / `ExecuteMotion` | interfaces/system | The runtime execution request. The consumer contract never replaces it; a skill provider that needs motion submits intent to the system. |
| Gateway `/v1` OpenAPI | interfaces/system | The system control plane. The consumer contract is not a gateway route. |
| Offline artifact contract v1 | interfaces (accepted) | Defines device/scenario artifact hashes. This contract reuses the same canonical-hash principle for its own documents, not the artifact schemas. |
| `jcheng-skills` `skill-invocation.v1` / `skill-result.v1` | skills (repo-local) | The implementation source. This proposal defines the cross-repository shape and the stricter semantics; the skills schemas are not consumed by applications until this proposal is accepted. |

## 5. Ownership

| Concern | Owner |
|---|---|
| Contract lifecycle, version and canonical hash | `jcheng-interfaces` |
| Skill semantics, postcondition IDs, failure taxonomy and provider behaviour | `jcheng-skills` |
| Task sequencing, branching, run supervision and task-level recovery | `jcheng-applications` |
| Motion authority, lease, deadman, limits and stop | `jcheng-system` |
| Observation acquisition and scene state | `jcheng-perception` |
| Device identity and capability facts | `jcheng-devices` |
| Task goal and success conditions | `jcheng-scenarios` |
| Independent measurement | `jcheng-benchmark` |

The consumer contract does not become a device fact, a task-success definition
or a motion permission.

## 6. Contract model

Two document types share `schema_version: jcheng.skill-consumer.v1` and a
`document_type` discriminator.

```
Invocation
  invocation_id, run_id, idempotency_key
  skill {id, version}
  binding {id, profile_id, profile_version, content_hash}
  provider {id, version, kind, evidence_class}
  observation {source, source_stamp, received_stamp, generation, valid}
  inputs {name: {type, unit, frame?, value}}
  timeout_ms, cancellation
  execution_context {run_id, evidence_class, operator_authorization_ref?}
  replay? {record_id, record_sha256, dataset_id}
```

```
Result
  invocation_id, run_id
  skill, binding, provider
  claim_scope: measurement | action | historical
  status, execution, physical
  postcondition_results [{id, status, evidence, note?}]
  failure, outputs, evidence, replay?
  auto_retry: false, manual_recovery_required, reason
```

### 6.1 Identity and versioning

- `skill.id` is the dotted skill ID; `skill.version` is an exact SemVer.
  The consumer must resolve `(id, version)` exactly. A missing version or an
  unknown version is a resolution error; there is no silent fallback.
- A catalog must be able to hold more than one version of one skill ID. The
  Generation-1 `jcheng-skills` registry held one version per ID; this was
  recorded as audit finding H-04. The SGC multi-version catalog in
  `jcheng-skills` PR #5 now holds 10 active and 5 archived 0.1.0 versions and
  resolves `(id, version)` exactly. The contract requires that resolution; a
  consumer must not assume one version per ID or fall back to the highest.
- `binding.id` is the binding document ID; `binding.content_hash` is the
  canonical hash of the binding document (the current binding has no version
  field). `profile_id`/`profile_version` identify the embodiment profile the
  binding selects.
- `provider.id`, `provider.version` and `provider.kind` are resolved and must
  agree with the skill's declared providers. `provider.evidence_class` is the
  class the provider is allowed to emit.
- `invocation_id` identifies one call; `run_id` identifies the applications run
  that contains it; `idempotency_key` is stable for a repeated call with the
  same payload and must be rejected or deduplicated with a different payload.

### 6.2 Observation reference

`observation` carries:

| Field | Meaning |
|---|---|
| `source` | The observation owner and kind (for example `jcheng-perception scene_state`) |
| `source_stamp` | The acquisition timestamp from the source, in the source clock |
| `received_stamp` | The consumer's receive timestamp, in the consumer clock |
| `generation` | A monotonically increasing source generation; detects a stale or replaced sample |
| `valid` | The source's validity flag |
| `age_ms` | **Derived by the consumer** from the two stamps; the caller's value is advisory and must not be trusted |

The consumer computes the age with its own clock when the source and consumer
clocks are comparable; when they are not, the consumer must use the
`received_stamp` and a measured clock bound, or reject the observation. A
missing `source_stamp` or `generation` is invalid. The current skills invocation
lets the caller assert `age_ms`; this proposal removes that trust.

Schema validation is necessary but not sufficient: the consumer must recompute
the age from the stamps, reject `received_stamp < source_stamp`, and reject a
caller-supplied `age_ms` that disagrees with the stamps. The draft schema leaves
those inequalities to the consumer because JSON Schema cannot express clock
domain comparability.

### 6.3 Claim scope and postconditions

`claim_scope` is mandatory:

- `measurement`: the result is a measurement predicate (for example alignment,
  seating depth, close-travel consistency). `succeeded` means the predicate is
  verified, not that a robot action succeeded.
- `action`: the result claims a physical action postcondition (grasp,
  transport, place, insertion). `succeeded` requires every required
  postcondition to be verified with non-mock evidence.
- `historical`: the result is a replay of a recorded outcome. It is never a
  new execution and never `succeeded`.

`postcondition_results` maps each definition postcondition ID to a status
(`verified`, `not_verified`, `unknown`, `not_assessed`, `simulated`) and an
evidence reference. A result must not introduce a postcondition that the skill
definition does not declare; an unknown or extra ID is a rejection. The consumer
must check the resolved definition's required set, not only the JSON Schema. For `claim_scope: action`, every required
postcondition must be present and verified for `succeeded`; for
`claim_scope: measurement`, the measurement postcondition is the one that
matters.

This closes the Generation-1 ambiguity where `manipulation.pick` named a
close-travel check as the verifier of a physical grasp, and where one
`physical` field could not represent two transport postconditions.

### 6.4 Status derivation

The contract keeps the existing vocabulary and adds the claim dimension:

| Condition | Result |
|---|---|
| `status: succeeded` | `execution: completed`, `physical: verified`, evidence class not `mock`, `claim_scope` in `measurement/action`, no failure, and the postconditions required by the claim are verified |
| `status: simulated_success` | `evidence.simulated: true`, `physical: simulated`, no physical claim |
| `status: replayed` | `claim_scope: historical`, `execution: not_attempted`, `evidence.class: replay`, a replay block, no top-level failure |
| `status: unknown` | `manual_recovery_required: true`, a failure or an explicit unknown reason |
| `status: rejected` | `execution: not_attempted`, `physical: not_assessed`, a failure |
| `status: failed` | a failure; `physical` is not `verified` |
| `auto_retry` | always `false`; an unknown result is never retried automatically |

A mock result can never be `succeeded`. An offline measurement result can be
`succeeded` only for a measurement claim, with `evidence.class: offline` and
the provenance that produced it. A replay can never be `succeeded`.

### 6.5 Run-level evidence consistency

`execution_context.evidence_class` is the run's declared evidence class. A
consumer must reject a result whose evidence class is stronger than the run:

| Run class | Allowed result classes |
|---|---|
| `mock` | `mock` only |
| `offline` | `offline` only |
| `replay` | `replay` only |
| `hardware` | `hardware` only |

A hardware run must not contain a mock or replay result; a mock run must not
contain a hardware result. A provider may compute an offline measurement from
hardware data; that result is labelled `hardware` because its observation is
hardware. A mixed run is a consumer error, not a warning. A hardware result and
every postcondition evidence reference with `class: hardware` must carry
`sha256`; a hardware claim without a hash is rejected.

### 6.6 Replay

A replay invocation carries `record_id`, `record_sha256` and `dataset_id`. The
consumer must verify the record hash and the dataset manifest. A replay of a
replay is not an independent observation and is rejected. A replay result
carries the recorded source repo, commit, path, recorded status/execution/
physical and failure; it is never counted as a new execution.

### 6.7 Failure, timeout and cancellation

- A failure carries `code`, `stage` and `message`; the code must be in the
  skill's failure taxonomy or a documented consumer code.
- `timeout` is a failure stage; the consumer computes the deadline and
  downgrades a late result to `unknown`.
- Cancellation is a request with a reason; the result is `cancelled` with a
  `cancel` failure. Cancellation does not imply a safe object state.
- `idempotency_key` with a different payload is a conflict, not a retry.

## 7. Serialization and hashing

- JSON only; no YAML on the consumer wire.
- Numbers are finite; NaN and Infinity are rejected.
- Canonical hash: sorted keys, `separators=(",", ":")`, `ensure_ascii=True`,
  `allow_nan=False`, with the hash field removed. This mirrors the accepted
  offline artifact contract's canonical rule.
- The schema uses Draft 2020-12 with local `$ref`s only.
- Stable keys and deterministic serialization; no timestamp is part of the
  hash unless it is a semantic field.

## 8. Compatibility and migration

The Generation-1 skills candidate changed several 0.1.0 → 0.2.0 fields. This
proposal does not hide that change:

| Skill | 0.1.0 | 0.2.0 / consumer contract |
|---|---|---|
| `precision.align` | `current`/`target` pose pair | `tray_points[5]`/`slot_points[5]`, `point_source`, per-point residuals |
| `precision.insert` | `clearance_m`/`residual_m` | slot/object sizes; per-axis clearance/residual, yaw and corner sweep |
| `verification.verify_insertion` | depth-only | `verification_mode` + verdict enum |
| `manipulation.pick` | one physical postcondition | `grasp_closed` + `grasp_established`; operator/retention evidence |
| `manipulation.transport` | provider policy | operator policy; retention postcondition |
| result | one `physical` field | `claim_scope` + `postcondition_results` + evidence class |

The consumer contract version is `1.0.0` for the proposal. On acceptance, the
schema moves to `schemas/skill-consumer.v1.schema.json`, the manifest and
contract hash are regenerated, a tag is created, and consumers re-pin. The
skills repository keeps its repo-local schemas as the implementation source
until it adopts the accepted contract in a separate reviewed change.

### 8.1 Version compatibility rules

| Input | Rule | Failure |
|---|---|---|
| `schema_version` | Must equal `jcheng.skill-consumer.v1` | Reject: unsupported contract |
| Contract minor | A newer minor is not accepted by a v1 consumer | Reject: contract too new |
| `skill.id`/`skill.version` | Exact resolution in the catalog | Reject: unknown skill version |
| Archived skill version | Read-only; never silently upgraded | Resolve only when requested exactly |
| `binding.content_hash` | Must equal the resolved binding document hash | Reject: binding mismatch |
| `provider.id`/`version`/`kind` | Must match the skill's declared provider | Reject: provider mismatch |
| `execution_context.evidence_class` | Result class may not be stronger than the run | Reject: mixed evidence |
| Replay `record_sha256` | Must match the manifest entry; replay of a replay rejected | Reject: replay integrity |

A skill definition version change is a new exact version, never an in-place
edit. The contract does not promise forward compatibility: a v1 consumer
rejects an unknown contract minor instead of guessing. The review dossier
(`skill-consumer-contract-v1-review.md`) records the evidence for these rules.

## 9. Golden vectors and tests

The proposal includes:

- `docs/proposals/skill-consumer-contract-v1.schema.json` — the draft schema.
- `tests/fixtures/skill_consumer_contract_v1.json` — valid and invalid
  invocation/result vectors.
- `tests/test_skill_consumer_contract.py` — schema validation, negative
  vectors, canonical serialization, claim/postcondition rules, replay and
  evidence-consistency rules.

The vectors cover: a measurement result, an action result with two
postconditions, a replay, an unknown, a cancelled result, a mock result, a
stale/missing observation, a provider/binding mismatch, an action success from
a measurement, a mock action success, a mixed-evidence run, an extra
postcondition, a hardware evidence reference without a hash and a run-id
mismatch.

## 10. Rollout and acceptance criteria

### 10.1 Acceptance record

| Field | Value |
|---|---|
| Decision | **Accepted** |
| Date | 2026-12-07 |
| Owner | JCHENG Robotics interface owner |
| Contract | Skill consumer contract v1, `jcheng.skill-consumer.v1`, version `1.0.0` |
| Schema | `schemas/skill-consumer.v1.schema.json` |
| Manifest / contract hash | `sha256:e2688e9370382127d5886f3d50bfae37caed244a1eb8ce24cf27e94be44cd74f` |
| Repository version | `0.9.0` (tag pending the acceptance PR merge) |
| Scope | data contract only; no ROS IDL, DDS, transport, motion authority or device fact |
| Conditions | the four review conditions are implemented in the draft and tests |



1. The interface owner reviews the semantics, the schema and the negative
   vectors.
2. On acceptance: move the schema under `schemas/`, regenerate
   `interface_manifest.json`, tag the contract, and update the compatibility
   document.
3. `jcheng-skills` adopts the accepted schema in a separate PR; it keeps its
   repository-local implementation until then.
4. `jcheng-applications` implements the consumer adapter against the accepted
   tag, not against a branch.
5. No hardware/motion permission is granted by this contract. The system
   `ExecuteMotion`, lease, deadman, limits and stop latch remain the only
   authority.

Rejection is a valid outcome: the proposal then records the objections and the
skills repository continues to use its repo-local schemas for offline work only.

## 11. Open questions

1. Should `binding` carry a binding-document version in addition to the content
   hash, or is the content hash the version?
2. Should `execution_context` be one document per run, or repeated in every
   invocation/result?
3. Does a hardware run allow an `offline` measurement computed from hardware
   data, or must every result be labelled `hardware`?
4. Is the claim vocabulary (`measurement/action/historical`) sufficient for
   composite skills in Generation-3?
5. Should the contract carry a per-step trajectory or remain a skill-level
   result only? (The current answer is skill-level only; `SkillIntent` and
   `MotionCommand` own the trajectory.)

## Related

- [Review dossier](skill-consumer-contract-v1-review.md)
- [SkillIntent proposal](skill-intent-surface.md)
- [Offline artifact contract v1](offline-artifact-contract-v1.md)
- [Versioning policy](../VERSIONING.md)
- [Compatibility](../COMPATIBILITY.md)
- `jcheng-skills` PR #2 (Generation-1), PR #3 (audit/fixes), PR #5 (multi-version catalog)
- `jcheng-applications` recipe/tree engine and `GatewayPort`
