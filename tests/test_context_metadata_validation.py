"""Mutation tests for the standalone v3 packet and its v4 budget envelope."""

from copy import deepcopy
from importlib.resources import files
import json

import pytest

from llm_wiki_cli.engine import (
    CONTEXT_BUDGET_RESPONSE_PROTOCOL,
    CONTEXT_BUDGET_RESPONSE_PROTOCOLS,
    CONTEXT_COMPACT_RESPONSE_PROTOCOL,
    BudgetedContextResponseError,
    validate_budgeted_context_response,
)
from llm_wiki_engine import context_packet as packets
from llm_wiki_engine.canonical_json import compact_bytes, compact_line_bytes, sha256_digest
from llm_wiki_engine.context_request_format import budget_request_identity
from llm_wiki_engine.source_metadata import SourceMetadataProjection, changes_digest


CASES = files("llm_wiki_cli.schemas").joinpath("conformance")
ZERO = "sha256:" + "0" * 64


def _case(contract, name):
    path = CASES.joinpath(f"llm-wiki-{contract}.cases.json")
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    return next(case["document"] for case in cases if case["name"] == name)


@pytest.fixture
def envelope():
    return _case("context-response-v4", "compact-packet-success")


def _body(packet):
    return {k: v for k, v in packet.items() if k not in {"schema_version", "packet_id", "path_policy"}}


def _seal(packet, *, receipt=True):
    if receipt:
        packet["path_policy"] = packets._path_policy_receipt(_body(packet))
    packet["packet_id"] = packets._packet_id({k: v for k, v in packet.items() if k != "packet_id"})
    return compact_line_bytes(packet)


def _rebind(envelope):
    packet = envelope["packet"]
    budget = packet["basis"]["budget"]
    envelope["request_id"] = budget["request_id"] = budget_request_identity(packet["request"])
    budget["changes_digest"] = changes_digest(envelope["changes"])
    _seal(packet)


def test_sealed_fixture_has_protocol_specific_digests_and_receipt(envelope):
    assert CONTEXT_BUDGET_RESPONSE_PROTOCOLS == (
        CONTEXT_BUDGET_RESPONSE_PROTOCOL, CONTEXT_COMPACT_RESPONSE_PROTOCOL,
    )
    packet = envelope["packet"]
    budget = packet["basis"]["budget"]
    assert budget["changes_digest"] == sha256_digest(
        b"llm-wiki-context-changes/v4\0" + compact_bytes(envelope["changes"])
    )
    assert packet["path_policy"]["field_counts"]["repository_relative_paths"] == 3
    assert packet["path_policy"] == packets._path_policy_receipt(_body(packet))
    original = compact_line_bytes(packet)
    result = packets.validate_context_packet(original)
    assert result.packet.to_bytes() == original
    assert not result.freshness_evaluated
    validate_budgeted_context_response(envelope)
    with pytest.raises(packets.ContextPacketMalformedError, match="exactly one LF"):
        packets.validate_context_packet(original.rstrip())
    duplicate = original.replace(b'{"assurance":', b'{"assurance":{},"assurance":', 1)
    with pytest.raises(packets.ContextPacketMalformedError, match="duplicate"):
        packets.validate_context_packet(duplicate)


@pytest.mark.parametrize("legacy", [1, 2])
def test_incompatible_packet_and_envelope_pairs(envelope, legacy):
    old = _case(f"qualified-context-packet-v{legacy}", "json-without-knowledge")
    new = envelope["packet"]
    envelope["packet"] = old
    with pytest.raises(BudgetedContextResponseError, match="schema_version"):
        validate_budgeted_context_response(envelope)
    envelope["packet"] = new
    envelope["protocol"] = CONTEXT_BUDGET_RESPONSE_PROTOCOL
    with pytest.raises(BudgetedContextResponseError, match="schema_version"):
        validate_budgeted_context_response(envelope)
    for packet, other in ((old, new), (new, old)):
        swapped = {**packet, "schema_version": other["schema_version"]}
        with pytest.raises(packets.ContextPacketMalformedError, match="protocol"):
            packets.validate_context_packet(_seal(swapped, receipt=False))


@pytest.mark.parametrize("field", [
    "protocol", "ok", "budget", "used", "budget_tokens", "used_tokens", "focus", "filters",
    "format", "content", "source_priorities", "omitted_files", "accounting",
])
def test_compact_response_forbids_full_wire_fields(envelope, field):
    packet = envelope["packet"]
    packet["response"][field] = {}
    with pytest.raises(packets.ContextPacketPathPolicyError, match="classification"):
        packets._path_policy_receipt(_body(packet))
    with pytest.raises(packets.ContextPacketMalformedError, match=field):
        packets.validate_context_packet(_seal(packet, receipt=False))


@pytest.mark.parametrize("path", [
    "basis.budget", "request.changes", "response.source_metadata",
    "response.source_metadata.priority_counts", "response.source_metadata.omitted_priority_counts",
])
def test_new_record_fields_are_never_implicitly_opaque(envelope, path):
    packet = envelope["packet"]
    record = packet
    for part in path.split("."):
        record = record[part]
    record["unexpected"] = False
    with pytest.raises(packets.ContextPacketPathPolicyError, match="classification"):
        packets._path_policy_receipt(_body(packet))
    with pytest.raises(packets.ContextPacketMalformedError):
        packets.validate_context_packet(_seal(packet, receipt=False))


@pytest.mark.parametrize(("path", "value"), [
    ("basis.budget.request_id", ZERO),
    ("basis.budget.counter_id", ""),
    ("basis.budget.changes_digest", "sha256:AB"),
    ("basis.generator.context_protocol", "llm-wiki-context/v2"),
    ("basis.generator.component", []),
    ("basis.generator.policy_digest", packets._context_policy_digest(packets.CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION)),
    ("basis.knowledge.reason", "governance-missing"),
    ("basis.knowledge.availability", {}),
    ("basis.knowledge.reason", []),
    ("request.budget_tokens", 999),
    ("request.format", "json"),
    ("request.focus", ["neighbors", "changed"]),
    ("request.changes.paths", ["../outside.py"]),
    ("response.source_metadata.priority_counts.high", True),
    ("response.source_metadata.omitted_count", 38),
    ("response.source_metadata.native_only_priorities", ["low"]),
    ("response.knowledge.bounds.concepts.total", 10),
    ("response.knowledge.status", []),
    ("response.knowledge.availability", {}),
    ("response.knowledge.freshness_evaluated", True),
    ("response.graphs", []),
    ("delivery.bounds.files.returned", True),
    ("delivery.limitations", []),
    ("path_policy.field_counts.repository_relative_paths", 2),
])
def test_resealed_mutations_still_fail(envelope, path, value):
    packet = envelope["packet"]
    parent = packet
    *parts, field = path.split(".")
    for part in parts:
        parent = parent[part]
    parent[field] = value
    with pytest.raises(packets.ContextPacketError):
        packets.validate_context_packet(_seal(packet, receipt=False))


def test_classified_total_is_bounded_by_snapshot_inputs_after_filtering(envelope):
    packet = envelope["packet"]
    snapshot = packet["basis"]["source_snapshot"]
    total = packet["response"]["bounds"]["files"]["total"]
    snapshot["input_count"] = total + 1
    assert packets.validate_context_packet(_seal(packet)).valid
    snapshot["input_count"] = total - 1
    with pytest.raises(packets.ContextPacketMalformedError, match="response.bounds.files.total"):
        packets.validate_context_packet(_seal(packet))


def _detail_packet(envelope, priority, detail, reduced):
    """Make all counts, commitments and truncation agree with the claimed downgrade."""
    packet = envelope["packet"]
    response = packet["response"]
    path = "z_changed.py"
    response["files"][path].update(priority=priority, detail=detail)
    response["downgraded_files"] = {path: detail} if reduced else {}
    response["bounds"]["files"].update(total=1, truncated=False)
    response["truncated"] = reduced
    response["source_metadata"] = SourceMetadataProjection({path: priority}, packet["basis"]).project(
        response["files"], response["knowledge"],
    )
    packet["delivery"].update(
        bounds=deepcopy(response["bounds"]), truncated=reduced,
        limitations=packets._packet_limitations(response, packet["basis"]),
    )
    return _seal(packet)


@pytest.mark.parametrize(("priority", "detail", "reduced"), [
    ("high", "deep", False), ("high", "slim", True), ("high", "summary", True),
    ("medium", "slim", False), ("medium", "summary", True), ("low", "summary", False),
])
def test_preferred_and_reduced_details_require_exact_disclosure(envelope, priority, detail, reduced):
    assert packets.validate_context_packet(_detail_packet(envelope, priority, detail, reduced)).valid
    forged = _detail_packet(envelope, priority, detail, not reduced)
    with pytest.raises(packets.ContextPacketMalformedError, match="downgraded_files"):
        packets.validate_context_packet(forged)
    with pytest.raises(BudgetedContextResponseError, match="downgraded_files"):
        validate_budgeted_context_response(envelope)


@pytest.mark.parametrize(("priority", "detail"), [
    ("medium", "deep"), ("low", "slim"), ("low", "deep"), ("high", None), ("high", []),
])
def test_unsupported_detail_or_upgrade_is_rejected(envelope, priority, detail):
    with pytest.raises(packets.ContextPacketMalformedError, match="detail"):
        packets.validate_context_packet(_detail_packet(envelope, priority, detail, False))


@pytest.mark.parametrize("reduced", [True, False])
def test_compact_file_requires_detail_even_if_downgrade_is_removed(envelope, reduced):
    _detail_packet(envelope, "high", "slim", reduced)
    packet = envelope["packet"]
    del packet["response"]["files"]["z_changed.py"]["detail"]
    with pytest.raises(packets.ContextPacketMalformedError, match="detail"):
        packets.validate_context_packet(_seal(packet))


def test_cross_version_digest_and_missing_canonical_defaults(envelope):
    packet = envelope["packet"]
    other = b"llm-wiki-qualified-context-packet/v2\0"
    packet["packet_id"] = sha256_digest(other + compact_bytes(
        {key: value for key, value in packet.items() if key != "packet_id"}
    ))
    with pytest.raises(packets.ContextPacketMalformedError, match="packet_id"):
        packets.validate_context_packet(compact_line_bytes(packet))
    del packet["request"]["counter_id"]
    with pytest.raises(packets.ContextPacketMalformedError, match="canonical normalized"):
        packets.validate_context_packet(_seal(packet))


def test_explicit_change_paths_are_structural(envelope):
    packet = envelope["packet"]
    packet["request"]["changes"]["paths"] = ["~/private.py"]
    with pytest.raises(packets.ContextPacketPathPolicyError, match="repository-relative"):
        packets._path_policy_receipt(_body(packet))


@pytest.mark.parametrize(("entry", "value"), [
    ("budget_tokens", 9000), ("mode", "exact"), ("counter_id", "different/v1"),
    ("used_tokens", 8001), ("used_tokens", False),
])
def test_accounting_agrees_with_pinned_budget(envelope, entry, value):
    envelope["accounting"][entry] = value
    if entry == "mode":
        envelope["accounting"]["exact_compliance"] = True
    with pytest.raises(BudgetedContextResponseError, match="accounting"):
        validate_budgeted_context_response(envelope)


def test_explicit_counter_is_bound_even_after_resealing(envelope):
    envelope["packet"]["request"]["counter_id"] = "different-counter/v1"
    _rebind(envelope)
    with pytest.raises(BudgetedContextResponseError, match="counter_id"):
        validate_budgeted_context_response(envelope)


@pytest.mark.parametrize("name", ["json-range-changes", "packet-staged-changes"])
def test_resolved_git_evidence_bound_to_request_and_packet(envelope, name):
    changes = _case("context-response-v3", name)["changes"]
    envelope["changes"] = changes
    request = envelope["packet"]["request"]
    request["changes"] = {
        k: v for k, v in changes["request"].items() if k not in {"commits", "index_id"}
    }
    _rebind(envelope)
    validate_budgeted_context_response(envelope)
    if "commits" in changes["request"]:
        changes["request"]["commits"]["base"] = "f" * 40
    else:
        changes["request"]["index_id"] = ZERO
    with pytest.raises(BudgetedContextResponseError, match="digest"):
        validate_budgeted_context_response(envelope)
    request["changes"] = {"mode": "paths", "paths": []}
    _rebind(envelope)
    with pytest.raises(BudgetedContextResponseError, match="changes.request"):
        validate_budgeted_context_response(envelope)


@pytest.mark.parametrize(("status", "paths_id"), [
    ("available", sha256_digest(b"[]")), ("unavailable", None),
])
def test_implicit_changes_distinguish_empty_from_unavailable(envelope, status, paths_id):
    del envelope["packet"]["request"]["changes"]
    changes = {"request": {"mode": "legacy-last-commit"}, "status": status, "paths_id": paths_id}
    envelope["changes"] = changes
    _rebind(envelope)
    validate_budgeted_context_response(envelope)
    changes["status"] = "available" if paths_id is None else "unavailable"
    _rebind(envelope)
    with pytest.raises(BudgetedContextResponseError, match="changes"):
        validate_budgeted_context_response(envelope)
    del changes["status"], changes["paths_id"]
    _rebind(envelope)
    with pytest.raises(BudgetedContextResponseError, match="changes"):
        validate_budgeted_context_response(envelope)


def _native_packet(envelope):
    """Reuse complete public native rows, making both of their source tiers native-only."""
    packet = envelope["packet"]
    response = packet["response"]
    basis = packet["basis"]
    ready = _case("qualified-context-packet-v2", "json-with-evaluated-freshness")["basis"]
    for field in ("knowledge", "repository", "freshness"):
        basis[field] = ready[field]
    knowledge = _case("context-response-v3", "json-native-knowledge")["context"]["knowledge"]
    for collection in ("concepts", "pages"):
        knowledge["selection"][collection][-1]["source_path"] = "a.py"
    priorities = {"src/accounts.py": "high", "a.py": "low", "hidden.py": "medium"}
    response.update(
        knowledge=knowledge, files={}, downgraded_files={},
        bounds={"files": {"total": len(priorities), "returned": 0, "truncated": True}},
        source_metadata=SourceMetadataProjection(priorities, basis).project({}, knowledge),
    )
    packet["delivery"]["bounds"] = deepcopy(response["bounds"])
    packet["delivery"]["limitations"] = packets._packet_limitations(response, basis)
    assert packets.validate_context_packet(_seal(packet)).valid
    return packet


@pytest.mark.parametrize("collection", ["concepts", "pages", "relationships"])
def test_native_order_is_checked_even_without_returned_source_rows(envelope, collection):
    packet = _native_packet(envelope)
    response = packet["response"]
    assert response["source_metadata"]["native_only_priorities"] == ["low", "high"]
    response["knowledge"]["selection"][collection].reverse()
    with pytest.raises(packets.ContextPacketMalformedError, match="canonical"):
        packets.validate_context_packet(_seal(packet))


@pytest.mark.parametrize("name", ["direction", "kind", "origin", "resolution"])
def test_invalid_relationship_enum_containers_are_packet_errors(envelope, name):
    packet = _native_packet(envelope)
    packet["response"]["knowledge"]["selection"]["relationships"][0][name] = []
    with pytest.raises(packets.ContextPacketMalformedError, match=name):
        packets.validate_context_packet(_seal(packet))


@pytest.mark.parametrize("tiers", [["low"], ["low", "low"], ["low", "HIGH"], ["high", "low"]])
def test_native_vector_is_complete_tiered_and_aligned(envelope, tiers):
    packet = _native_packet(envelope)
    packet["response"]["source_metadata"]["native_only_priorities"] = tiers
    with pytest.raises(packets.ContextPacketMalformedError):
        packets.validate_context_packet(_seal(packet))


def test_fully_visible_commitment_detects_swapped_packet_response(envelope):
    packet = envelope["packet"]
    response = packet["response"]
    projection = SourceMetadataProjection({"z_changed.py": "high"}, packet["basis"])
    response["source_metadata"] = projection.project(response["files"], response["knowledge"])
    response["bounds"]["files"].update(total=1, truncated=False)
    packet["delivery"]["bounds"] = deepcopy(response["bounds"])
    assert packets.validate_context_packet(_seal(packet)).valid
    # Another valid response has the same visible rows and a different snapshot.
    other = deepcopy(packet)
    other["basis"]["source_snapshot"]["identity"] = ZERO
    other["response"]["source_metadata"] = SourceMetadataProjection(
        {"z_changed.py": "high"}, other["basis"],
    ).project(response["files"], response["knowledge"])
    assert packets.validate_context_packet(_seal(other)).valid
    packet["response"] = other["response"]
    with pytest.raises(packets.ContextPacketMalformedError, match="digest"):
        packets.validate_context_packet(_seal(packet))


def test_compact_packet_inherits_native_packet_size_and_json_limits(envelope):
    packet = envelope["packet"]
    inventory = next(iter(packet["response"]["files"].values()))
    inventory["data"] = "x" * (2 * 1024 * 1024)
    with pytest.raises(packets.ContextPacketMalformedError, match="2097152 bytes"):
        packets.validate_context_packet(_seal(packet))
    inventory["data"] = []
    for _ in range(65):
        inventory["data"] = [inventory["data"]]
    with pytest.raises(packets.ContextPacketMalformedError, match="depth"):
        packets.validate_context_packet(_seal(packet))


@pytest.mark.parametrize(("path", "value"), [
    ("protocol", CONTEXT_BUDGET_RESPONSE_PROTOCOL),
    ("diagnostics.selection_policy", "source-tail-reduction/v1"),
    ("diagnostics.schema_version", "llm-wiki-context-budget-refusal/v1"),
    ("diagnostics.component_bytes.source_metadata", 1025),
    ("diagnostics.component_bytes.source_metadata", 0),
    ("diagnostics.component_bytes.source_priorities", 123),
    ("diagnostics.emitted_context_bytes", 1),
    ("diagnostics.source.omitted", 0),
    ("diagnostics.native.bounds", {}),
    ("diagnostics.native.status", "selected"),
    ("diagnostics.native.bounds.concepts", {"total": 21, "returned": 21, "truncated": False}),
    ("accounting.exact_compliance", True),
    ("accounting.budget_tokens", 0),
    ("accounting.used_tokens", 5),
])
def test_cannot_fit_never_claims_output_or_legacy_diagnostics(path, value):
    envelope = _case("context-response-v4", "compact-cannot-fit")
    validate_budgeted_context_response(envelope)
    parent = envelope
    *parts, field = path.split(".")
    for part in parts:
        parent = parent[part]
    parent[field] = value
    with pytest.raises(BudgetedContextResponseError):
        validate_budgeted_context_response(envelope)


@pytest.fixture
def unavailable():
    return {
        "protocol": CONTEXT_COMPACT_RESPONSE_PROTOCOL, "ok": False,
        "error": {
            "code": "knowledge-required-unavailable", "field": "knowledge_mode",
            "mode": "required", "availability": "absent", "reason": "knowledge-projection-not-present",
            "mutation_permitted": False,
        },
    }


@pytest.mark.parametrize("availability", ["absent", "ready", "degraded", "unsupported"])
def test_required_knowledge_unavailable_is_a_closed_v4_error(unavailable, availability):
    unavailable["error"]["availability"] = availability
    validate_budgeted_context_response(unavailable)
    with pytest.raises(BudgetedContextResponseError, match="code"):
        validate_budgeted_context_response({**unavailable, "protocol": CONTEXT_BUDGET_RESPONSE_PROTOCOL})
    with pytest.raises(BudgetedContextResponseError, match="accounting"):
        validate_budgeted_context_response({**unavailable, "accounting": {}})
    for key in unavailable["error"]:
        incomplete = deepcopy(unavailable)
        del incomplete["error"][key]
        with pytest.raises(BudgetedContextResponseError):
            validate_budgeted_context_response(incomplete)


@pytest.mark.parametrize(("field", "value"), [
    ("field", "knowledge"), ("mode", "auto"), ("availability", "not-evaluated"),
    ("availability", []), ("mutation_permitted", 0), ("mutation_permitted", True),
    ("reason", "some prose"), ("reason", "not-canonical-"), ("reason", ""),
    ("recovery_command", "example"), ("fallback_evidence", []), ("message", "unavailable"),
])
def test_invalid_required_knowledge_error_is_rejected(unavailable, field, value):
    unavailable["error"][field] = value
    with pytest.raises(BudgetedContextResponseError):
        validate_budgeted_context_response(unavailable)
