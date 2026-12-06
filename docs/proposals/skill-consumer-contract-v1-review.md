# Review dossier — Skill Consumer Contract v1

> Status: **review preparation, not an acceptance record.** Prepared
> 2026-12-06 against the merged proposal `1233654` (PR #38) and the SGC
> multi-version catalog in `jcheng-skills` PR #5. The interface owner decides;
> this dossier does not approve the contract and does not change the manifest,
> `schemas/`, the tag or any consumer.

## 1. What is being reviewed

| Input | Identity |
|---|---|
| Proposal | `docs/proposals/skill-consumer-contract-v1.md` at `1233654` |
| Draft schema | `docs/proposals/skill-consumer-contract-v1.schema.json` at `1233654` |
| Golden vectors | `tests/fixtures/skill_consumer_contract_v1.json` (8 valid, 7 invalid, 1 mixed pair) |
| Tests | `tests/test_skill_consumer_contract.py` (21 cases) |
| Producer candidate | `jcheng-skills` PR #5: 10 active + 5 archived 0.1.0 definitions, exact `(id, version)` resolution |
| Consumer candidate | `jcheng-applications` adapter (separate branch; not wired to production) |
| Contract pin at review time | `sha256:bbaf1edc9142c928443609fb8845ef21c79d2d131cac4761ab5f24be7eb817e3` (v0.8.0) |

The proposal is additive: it does not change `SkillIntent`, `MotionCommand`,
`ExecuteMotion`, the gateway OpenAPI or the accepted offline artifact contract.

## 2. Decision requested

Accept, accept with conditions, or reject the five review axes below. The
recommendation is **accept with three conditions** (§8). Rejection is a valid
outcome and leaves the skills repository on its repo-local schemas for offline
work.

## 3. Per-postcondition results

**Question.** Can a result represent every postcondition a skill declares,
without inventing postconditions and without letting one `physical` field stand
for two different claims?

**Answer in the proposal.** Yes. `postcondition_results` is required with
`minItems: 1`; each entry has `id`, `status` (`verified`, `not_verified`,
`unknown`, `not_assessed`, `simulated`) and an `evidence` reference. For
`claim_scope: action`, every required postcondition must be present and
verified for `succeeded`; a mock evidence reference cannot be `verified`; a
`simulated` status requires `simulated: true`.

**Evidence.**

- Schema `$defs.postcondition_result` and the `succeeded` `allOf` branch.
- `tests/test_skill_consumer_contract.py` `REQUIRED_POSTCONDITIONS` pins nine
  skill → postcondition mappings, including the two that Generation-1 collapsed:
  `manipulation.pick` (`grasp_closed`, `grasp_established`) and
  `manipulation.transport` (`object_at_goal`, `object_held_at_goal`).
- Invalid vector `action_success_missing_retention` is schema-valid but
  consumer-invalid, proving the required-set check is not only a JSON Schema
  check.
- `jcheng-skills` PR #5 declares the same IDs in the active definitions.

**Residual risk.** The required postcondition set is hardcoded in the test, not
resolved from the skill definition at runtime. A consumer that validates only
the schema would accept a result that omits a required postcondition. The
adapter must perform the consumer check against the resolved skill version.

**Recommendation.** Keep the contract schema free of per-skill IDs (they belong
to the skill definition), but make the consumer rule normative in §6.3: a
result must be checked against the resolved definition's required set, and an
unknown postcondition ID is a rejection. Add one vector with an *extra*
postcondition ID (currently only the missing case is covered).

## 4. Trusted observation freshness

**Question.** Can a caller make a stale observation look fresh, and can the
consumer tell a missing stamp from a fresh sample?

**Answer in the proposal.** `source_stamp`, `received_stamp`, `generation` and
`valid: true` are required. `age_ms` is consumer-derived; a caller-supplied
value is advisory and untrusted. Missing `source_stamp` or `generation` is
invalid. Incomparable clocks require `received_stamp` plus a measured bound or
rejection. `max_age_ms` is optional (1..60000).

**Evidence.**

- Schema `$defs.observation`; `valid` is `const: true`.
- `_consumer_check` rejects `received_stamp < source_stamp`.
- Invalid vector `stale_observation` (explicit `age_ms` above the bound) is
  rejected by the consumer rule.
- The skills invocation still lets the caller assert `age_ms`; the proposal
  removes that trust and the consumer adapter must recompute.

**Residual risk.** The draft schema does not enforce `received_stamp >=
source_stamp`, `age_ms <= max_age_ms`, or the presence of `max_age_ms` when a
freshness claim is made. These are consumer rules today. A schema-only consumer
would accept an internally inconsistent observation.

**Recommendation.** Either add JSON Schema constraints for the comparable-clock
case (two `allOf`/`if` branches) or state explicitly that schema validation is
necessary but insufficient and the consumer check is normative. The adapter
implements the check; the contract should say so.

## 5. Historical result scope

**Question.** Can a replay be mistaken for a new execution, and can it satisfy
an action claim?

**Answer in the proposal.** A replay result must have `status: replayed`,
`claim_scope: historical`, `execution: not_attempted`, `physical` not verified,
`evidence.class: replay`, a replay block and no top-level failure. A replay is
never `succeeded`. A replay of a replay is rejected; the record hash and dataset
manifest must be verified.

**Evidence.**

- Schema `$defs.replay` requires `record_id`, `record_sha256`, `dataset_id`,
  `source_repo`, `source_commit`, `source_path`, `recorded_status`,
  `recorded_execution`, `recorded_physical`, `recorded_failure`, `note`.
- `result.replay.pick` is the positive vector; `replay_as_succeeded` is
  schema-invalid.
- `jcheng-skills` PR #5 keeps the archived 0.1.0 definitions resolvable so a
  historical replay target is not silently rewritten to 0.2.0.

**Residual risk.** The schema does not require `record_sha256` to equal a
manifest entry; it only requires the shape. That verification is a consumer
duty (and is implemented in the skills replay provider). The `claim_scope:
historical` enum also has no non-replay producer in v1; a future historical
measurement would need a new status or a clearly bounded `historical` result.

**Recommendation.** State that record-hash/manifest verification is a mandatory
consumer step, not an optional field check. Do not add a second historical
status in v1; record the future need in §11.

## 6. Version compatibility

**Question.** Can two versions of one skill coexist, and can a consumer tell
which contract, skill, binding and provider produced a result?

**Answer in the proposal and the producer.**

- Contract: `schema_version: jcheng.skill-consumer.v1`, `contract_version`
  `1.0.0` in the fixture; an unknown `schema_version` is a rejection.
- Skill: exact `(id, version)`; no silent fallback. PR #5 implements
  `Catalog.skill_versions[(id, version)]` with 10 active + 5 archived versions;
  `Catalog.skill(id)` selects the highest version; an unknown exact version is
  a `SkillResolutionError`.
- Binding: `binding.id`, `profile_id`, `profile_version`, `content_hash`
  (SHA-256 of the binding document).
- Provider: exact `(id, version, kind)`; `evidence_class` is the class the
  provider may emit.
- Migration: §8 maps the five changed 0.1.0 → 0.2.0 skills; the archived
  definitions run their historical contracts and a 0.2.0 invocation rejects
  0.1.0 inputs.

**Compatibility matrix at review time.**

| Layer | Version | Compatibility rule |
|---|---|---|
| Consumer contract | 1.0.0 (proposal) | exact `schema_version`; additive fields only in a minor |
| Skills catalog | 10 active, 5 archived 0.1.0 | exact `(id, version)`; no fallback |
| Binding | `binding.mock.*` (3 mock) | `content_hash` pins the document |
| Provider | mock 0.2.0, traditional 0.1.0, replay 0.1.0 | exact id/version/kind |
| Applications | 0.1.0 | adapter is offline and unaccepted; no production pin |

**Residual risk.** There is no compatibility statement for a *newer* contract
minor read by an older consumer (forward compatibility), and no rule for a
skill definition that adds a required input between versions. The proposal
requires exact versions, which fails closed, but the error taxonomy for
"contract minor too new" versus "skill version unknown" is not written.

**Recommendation.** Add a short §8.1: unknown major/minor → reject with a
distinct reason; a skill version change is a new exact resolution, never an
in-place edit; archived versions are read-only; a binding `content_hash`
mismatch is a rejection. Do not promise forward compatibility in v1.

## 7. Cross-repository evidence consistency

**Question.** Can a run mix mock, offline, replay and hardware evidence, or
carry evidence from a different run, and still look successful?

**Answer in the proposal.** `execution_context.evidence_class` is the run
class; a result may not be stronger than the run. The table allows only the
same class (`mock`→`mock`, `offline`→`offline`, `replay`→`replay`,
`hardware`→`hardware`), with one documented exception: an offline computation
over hardware observation is labelled `hardware`. A mixed run is a consumer
error. `evidence.sha256` is optional; `source` and `note` are required.

**Evidence.**

- `mixed_evidence_run` pair vector is rejected.
- `provider_evidence_mismatch` is schema-valid but consumer-invalid.
- `mock_as_succeeded` is schema-invalid; `mock` evidence forces
  `simulated: true`.
- The run-level `run_id` is repeated on the invocation and result, so a
  consumer can reject a result whose `run_id` differs from the invocation.

**Residual risk.** `evidence.sha256` is optional even for a hardware result,
and there is no required link from a postcondition evidence reference to a
specific source artifact. A hardware result could name a source without a
hash. The `run_id` equality check is a consumer rule, not a schema constraint.

**Recommendation.** Require `evidence.sha256` for `hardware` results and for
any postcondition marked `verified` with `hardware` evidence (or make the
absence an explicit `unknown`). Add a vector for a result whose `run_id`
differs from its invocation. Keep the single-class rule as written; it is the
strongest fail-closed choice.

## 8. Review result and conditions

| Axis | Verdict | Condition and disposition |
|---|---|---|
| Per-postcondition results | Satisfied | Consumer checks the resolved definition's required set; **implemented** in `_consumer_check` and the `extra_postcondition` vector |
| Trusted observation freshness | Satisfied | Schema validation is insufficient; consumer recomputes age and rejects inconsistent stamps; **normative text and tests added** |
| Historical result scope | Satisfied | Record-hash/manifest verification is mandatory; no second historical status in v1 |
| Version compatibility | Satisfied | §8.1 exact-version/unknown-version rules added; archived versions read-only |
| Cross-repository evidence consistency | Satisfied | `evidence.sha256` required for hardware results and hardware postcondition evidence; **schema and vectors updated**; `run_id_mismatch` vector added |

**Recommendation to the interface owner:** accept v1. The four conditions from
the first review are now implemented in the draft schema, the consumer rules
and the vectors. The `evidence.sha256` rule adds a required field for hardware
evidence in the *draft*; it changes no released contract, because none exists.
If the owner prefers a smaller v1, the rule can be deferred to v1.1, but then
the contract must not claim hardware evidence consistency without it.

**What acceptance would change.** The schema moves to
`schemas/skill-consumer.v1.schema.json`, the manifest and contract hash are
regenerated, a tag is created, and `jcheng-skills`/`jcheng-applications` adopt
the accepted tag in separate reviewed PRs. None of that has happened.

## 9. Evidence index

- Proposal: `docs/proposals/skill-consumer-contract-v1.md`.
- Draft schema: `docs/proposals/skill-consumer-contract-v1.schema.json`.
- Vectors: `tests/fixtures/skill_consumer_contract_v1.json`.
- Tests: `tests/test_skill_consumer_contract.py` (`python3 -m pytest -q
  tests/test_skill_consumer_contract.py` → 21 passed).
- Producer: `jcheng-skills` PR #5 (multi-version catalog), `234 passed`, gate
  OK; `docs/MIGRATION_0_1_TO_0_2.md`, `docs/ALGORITHM_OWNERSHIP.md`.
- Consumer candidate: `jcheng-applications` adapter branch (offline, not wired);
  see its PR for the contract tests.
- Benchmark: `jcheng-benchmark` PR #15, group-aware replay agreement report.

## Related

- [Skill consumer contract v1](skill-consumer-contract-v1.md)
- [Offline artifact contract v1](offline-artifact-contract-v1.md)
- [SkillIntent proposal](skill-intent-surface.md)
- [Compatibility](../COMPATIBILITY.md)
- [Versioning](../VERSIONING.md)
