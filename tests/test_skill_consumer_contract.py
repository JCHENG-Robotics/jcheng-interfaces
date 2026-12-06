"""Golden vectors for the proposed skill consumer contract v1.

The proposal is not an accepted contract. These tests validate the draft
schema, the claim/postcondition rules and the fail-closed consumer rules over
the committed vectors; they do not authorize a runtime or a hardware run.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "docs" / "proposals" / "skill-consumer-contract-v1.schema.json"
FIXTURE = ROOT / "tests" / "fixtures" / "skill_consumer_contract_v1.json"

ACTION_SKILLS = {
    "manipulation.pick",
    "manipulation.transport",
    "manipulation.move_to_pose",
    "manipulation.place",
    "precision.insert",
    "recovery.retreat",
}
MEASUREMENT_SKILLS = {
    "precision.align",
    "verification.verify_insertion",
    "verification.verify_grasp",
    "verification.verify_retention",
}
REQUIRED_POSTCONDITIONS = {
    "manipulation.pick": ["grasp_closed", "grasp_established"],
    "manipulation.transport": ["object_at_goal", "object_held_at_goal"],
    "manipulation.place": ["object_released_at_target"],
    "manipulation.move_to_pose": ["pose_requested", "pose_reached"],
    "precision.align": ["alignment_measured"],
    "precision.insert": ["inserted_to_depth"],
    "verification.verify_insertion": ["insertion_verdict_recorded"],
    "verification.verify_grasp": ["grasp_width_consistent"],
    "verification.verify_retention": ["retention_observed"],
}


def _load() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def _schema() -> dict:
    return json.loads(SCHEMA.read_text(encoding="utf-8"))


def _validator() -> Draft202012Validator:
    return Draft202012Validator(_schema())


def _consumer_check(document: dict) -> str | None:
    """Apply the consumer rules the schema cannot express alone."""

    if document["document_type"] == "invocation":
        observation = document["observation"]
        if observation["source_stamp"] > observation["received_stamp"]:
            return "source_stamp is after received_stamp"
        if document["execution_context"]["run_id"] != document["run_id"]:
            return "execution_context.run_id differs from run_id"
        if document["provider"]["kind"] == "mock" and document["execution_context"]["evidence_class"] != "mock":
            return "a mock provider in a non-mock run"
        if "replay" in document and document["execution_context"]["evidence_class"] != "replay":
            return "a replay invocation in a non-replay run"
        return None
    if document["provider"]["evidence_class"] != document["evidence"]["class"]:
        return "provider evidence_class does not match the result evidence class"
    if document["auto_retry"] is not False:
        return "auto_retry must be false"
    required = REQUIRED_POSTCONDITIONS.get(document["skill"]["id"])
    if required is None:
        return "no required postconditions known for the skill"
    got = {item["id"]: item for item in document["postcondition_results"]}
    extra = sorted(set(got) - set(required))
    if extra:
        return f"unexpected postcondition {extra[0]}"
    if (
        document["evidence"]["class"] == "hardware"
        and "sha256" not in document["evidence"]
    ):
        return "hardware evidence requires sha256"
    for postcondition_id, item in got.items():
        evidence = item["evidence"]
        if (
            isinstance(evidence, dict)
            and evidence.get("class") == "hardware"
            and "sha256" not in evidence
        ):
            return f"postcondition {postcondition_id} hardware evidence requires sha256"
    if document["status"] == "succeeded":
        if document["claim_scope"] == "action":
            if document["skill"]["id"] not in ACTION_SKILLS:
                return "an action claim on a measurement-only skill"
            for postcondition_id in required:
                if postcondition_id not in got:
                    return f"missing postcondition {postcondition_id}"
                if got[postcondition_id]["status"] != "verified":
                    return f"postcondition {postcondition_id} is not verified"
                evidence = got[postcondition_id]["evidence"]
                if evidence is None or evidence["class"] == "mock":
                    return f"postcondition {postcondition_id} has mock evidence"
        elif document["claim_scope"] == "measurement":
            if document["skill"]["id"] not in MEASUREMENT_SKILLS:
                return "a measurement claim on an action-only skill"
            for postcondition_id in required:
                if postcondition_id not in got or got[postcondition_id]["status"] != "verified":
                    return f"measurement postcondition {postcondition_id} is not verified"
        else:
            return "a historical claim cannot be succeeded"
    if document["status"] == "replayed":
        if document["claim_scope"] != "historical":
            return "replayed requires a historical claim scope"
        if "replay" not in document:
            return "replayed requires a replay block"
    if document["status"] == "unknown" and document["manual_recovery_required"] is not True:
        return "unknown requires manual recovery"
    if document["status"] == "rejected":
        if document["execution"] != "not_attempted" or document["physical"] != "not_assessed":
            return "rejected requires not_attempted/not_assessed"
    return None


def _pair_check(invocation: dict, result: dict) -> str | None:
    if invocation["execution_context"]["evidence_class"] != result["provider"]["evidence_class"]:
        return "evidence_class differs between the invocation context and the result provider"
    if invocation["skill"] != result["skill"]:
        return "skill reference differs"
    if invocation["binding"] != result["binding"]:
        return "binding reference differs"
    if invocation["run_id"] != result["run_id"]:
        return "run_id differs"
    return None


def test_schema_is_valid_draft_2020_12() -> None:
    schema = _schema()
    Draft202012Validator.check_schema(schema)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert "skill-consumer-contract-v1" in schema["$id"]


def test_contract_identity_and_vectors() -> None:
    payload = _load()
    assert payload["contract"] == "jcheng.skill-consumer.v1"
    assert payload["contract_version"] == "1.0.0"
    assert payload["schema"] == "docs/proposals/skill-consumer-contract-v1.schema.json"
    assert len(payload["valid"]) >= 6
    assert len(payload["invalid"]) >= 5


@pytest.mark.parametrize("vector", _load()["valid"], ids=lambda item: item["name"])
def test_valid_vectors_validate_and_pass_the_consumer_rules(vector: dict) -> None:
    validator = _validator()
    assert validator.is_valid(vector["document"]), list(validator.iter_errors(vector["document"]))
    assert _consumer_check(vector["document"]) is None


@pytest.mark.parametrize("vector", _load()["invalid"], ids=lambda item: item["name"])
def test_invalid_vectors_fail_the_schema_or_the_consumer_rules(vector: dict) -> None:
    validator = _validator()
    schema_valid = validator.is_valid(vector["document"])
    if vector["schema_valid"]:
        assert schema_valid
        error = _consumer_check(vector["document"])
        assert error is not None
        assert vector["expected"] in error
    else:
        assert not schema_valid


def test_mixed_evidence_pair_is_rejected() -> None:
    for pair in _load()["pairs"]:
        error = _pair_check(pair["invocation"], pair["result"])
        assert error is not None
        assert pair["expected"] in error


def test_canonical_serialization_is_deterministic() -> None:
    document = _load()["valid"][0]["document"]
    first = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    second = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    assert first == second
    assert ", " not in first
    assert '": ' not in first


def test_non_finite_numbers_are_rejected_by_canonical_serialization() -> None:
    with pytest.raises(ValueError):
        json.dumps({"value": float("nan")}, sort_keys=True, allow_nan=False)
    with pytest.raises(ValueError):
        json.dumps({"value": float("inf")}, sort_keys=True, allow_nan=False)


def test_measurement_and_action_vocabulary_are_distinct() -> None:
    payload = _load()
    measurement = next(item["document"] for item in payload["valid"] if item["name"] == "result.measurement.align")
    action = next(item["document"] for item in payload["valid"] if item["name"] == "result.action.pick")
    assert measurement["claim_scope"] == "measurement"
    assert action["claim_scope"] == "action"
    assert _consumer_check(measurement) is None
    assert _consumer_check(action) is None
