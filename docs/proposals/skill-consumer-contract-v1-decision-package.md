# Owner decision package — skill consumer contract v1

> Status: **decision package**, 2026-12-06. The contract remains a proposal.
> This package is the final technical audit for the interface owner; it does not
> accept, tag or publish anything.

## 1. Recommendation

**Accept** the skill consumer contract v1 as a data contract, with the four
review conditions now implemented in the draft. Do not accept it as a motion
contract: `ExecuteMotion`, the lease, deadman, limits and stop latch remain the
system's authority.

Rejection is a valid outcome. The skills repository keeps its repo-local
schemas for offline work; applications stays in the isolated adapter.

## 2. What is being accepted

- invocation and result documents (`jcheng.skill-consumer.v1`);
- observation reference and consumer-derived freshness;
- `claim_scope` (`measurement`/`action`/`historical`) and per-postcondition
  results;
- exact skill/binding/provider identity;
- run-level evidence consistency;
- replay provenance and hashes.

Not accepted: ROS IDL, DDS topics, transport, HTTP paths, task sequencing,
motion authority, device facts or a safety certification.

## 3. Technical audit

| Axis | Result | Evidence |
|---|---|---|
| Per-postcondition verification | Pass | required set checked against the resolved definition; extra ID rejected; `extra_postcondition` vector |
| Trusted observation freshness | Pass | consumer recomputes age; inverted stamps and caller-asserted age rejected; normative §6.2 |
| Historical claim scope | Pass | `replayed` + `historical` + `not_attempted`; replay hash and dataset identity; replay-of-replay rejected |
| Measurement/action distinction | Pass | `claim_scope` enum; measurement-only and action-only skill sets; vocabulary test |
| Run-level evidence consistency | Pass | mixed evidence rejected; `run_id` equality; `run_id_mismatch` vector |
| Version compatibility | Pass | exact `(id, version)`; unknown minor rejected; archived versions read-only; §8.1 |
| Evidence integrity | Pass with condition | `evidence.sha256` required for hardware results and hardware postconditions; the producer supplies hashes; a consumer still verifies the manifest |

## 4. Skills #6 compatibility audit

Skills #6 changes the v1 result/invocation schemas. The first revision made
`record_sha256` and `dataset_sha256` **required**, which would have broken
existing v1 documents. The final revision makes them **optional additive
properties**:

- an existing `jcheng.skill.result.v1` replay document still validates;
- an existing invocation without `dataset_sha256` still validates;
- the producer always emits both fields for a new replay;
- the consumer contract requires them for a replay, so the check moved from
  schema validity to the consumer rule.

This is a backwards-compatible v1 addition, not an in-place breaking change.
The regression is `tests/test_replay.py::test_v1_schema_additions_are_backward_compatible`.

Residual: the field `dataset_sha256` existed in v1 result but was populated
with the record hash before this branch; the value is corrected to the manifest
hash. Consumers that compared it to the record hash must update. That is a
semantic fix in an unreleased v0.2.0 candidate, not a released contract.

## 5. Compatibility and migration

| Layer | Before | After acceptance |
|---|---|---|
| Schema location | `docs/proposals/...` | `schemas/skill-consumer.v1.schema.json` |
| Manifest | 38 files, `sha256:bbaf1edc…` | new file enters the manifest; hash regenerated |
| Tag | none | new tag |
| Skills | repo-local `skill-result.v1`/`skill-invocation.v1` | adopts the accepted schema in a separate PR; v1 additions stay optional |
| Applications | isolated candidate | implements the adapter against the accepted tag |
| System | no change | no change; motion authority unchanged |

Migration steps:

1. Owner accepts PR #41 and records the acceptance.
2. Interfaces moves the schema, regenerates the manifest, updates
   `docs/CONTRACT.md`/`COMPATIBILITY.md`, tags the contract.
3. Skills adopts the tag in a separate PR; its result/invocation v1 remains
   readable.
4. Applications re-points the adapter at the tag and adds the production
   composition only after a separate review.
5. A consumer pin is updated only after the tag exists.

## 6. Acceptance tests

- `python3 -m pytest -q tests/test_skill_consumer_contract.py` → 23 passed.
- Draft schema is a valid Draft 2020-12 document.
- Eight valid vectors, nine invalid vectors, two pairs.
- Negative coverage: mock success, replay success, extra/missing postcondition,
  stale/inverted/asserted observation, provider/binding/run mismatch, hardware
  evidence without sha, mixed evidence.
- `bash scripts/check_repo_gate.sh` → gate OK.
- Cross-repo: skills 262 tests; applications 25 consumer tests; E2E 4/4.
- Manifest check unchanged before acceptance; changes only after the schema
  moves.

## 7. Risks

| Risk | Severity | Mitigation |
|---|---|---|
| The schema does not enforce observation ordering or age inequalities | Medium | normative consumer rule + adapter tests |
| The required postcondition set lives in the skill definition, not the contract | Medium | consumer checks the resolved definition; extra-ID vector |
| `evidence.sha256` is a new requirement for hardware evidence | Medium | draft-only; vectors updated; no released consumer |
| The producer's `dataset_sha256` semantic fix | Medium | documented; v0.2.0 is unreleased; consumers re-pin |
| No independent consumer implementation yet | High | applications adapter is the candidate; external conformance only after acceptance |
| A hardware result can still name a source without a hash if a consumer ignores the rule | Medium | schema + consumer check; acceptance condition |
| The contract has no canonical tag until acceptance | High | explicit migration gate |

## 8. Rollback

- Before acceptance: close PR #41; the proposal stays in `docs/proposals/`;
  skills/applications keep their repo-local/isolated forms; no manifest, hash,
  tag or consumer changes.
- After acceptance: revert the tag and manifest change in a reviewed PR;
  consumers keep the previous pin; no motion or hardware path is involved.

## 9. Decision

| Question | Recommendation |
|---|---|
| Accept the contract? | **Yes**, as a data contract with the four conditions implemented |
| Accept as a motion contract? | **No** |
| Move the schema now? | **No** — only after the owner's recorded acceptance |
| Admit a real binding? | **No** — separate v2 schema and measurement work |

## Related

- [Skill consumer contract v1](skill-consumer-contract-v1.md)
- [Review dossier](skill-consumer-contract-v1-review.md)
- [Draft schema](skill-consumer-contract-v1.schema.json)
- [Compatibility](../COMPATIBILITY.md)
- [Versioning](../VERSIONING.md)
