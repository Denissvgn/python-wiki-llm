"""Compact projection, counters and mutation guards at the budget fitter."""

import json
from unittest.mock import Mock

import pytest

from llm_wiki_cli.services import context_budget as budget
from llm_wiki_cli.services import context_packet_builder as builder
from llm_wiki_cli.services import context_service
from llm_wiki_engine import source_metadata
from llm_wiki_engine.canonical_json import compact_bytes, compact_line_bytes, sha256_digest
from llm_wiki_engine.context_budget_format import validate_budgeted_context_response
from llm_wiki_engine.token_counters import EstimatedCounter
from tests.context_metadata_fixtures import (
    OVERSIZED_GROUP_BUDGET,
    REQUIRED_SYMBOL,
    build_metadata_fixture,
)
from tests.test_context_budget import ByteCounter


def _request(fixture, **options):
    return fixture.request(
        protocol="llm-wiki-context/v4", source_metadata="compact", **options,
    )


def test_joint_fit_reuses_capture_basis_and_projection_across_counter_passes(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 5, unicode=True)
    capture = Mock(wraps=builder.capture_context_read)
    basis = Mock(wraps=builder._packet_basis)
    priorities = Mock(wraps=source_metadata._priorities_digest)
    monkeypatch.setattr(builder, "capture_context_read", capture)
    monkeypatch.setattr(builder, "_packet_basis", basis)
    monkeypatch.setattr(source_metadata, "_priorities_digest", priorities)
    project = source_metadata.SourceMetadataProjection.project
    projections = []

    def observe(*args):
        summary = project(*args)
        projections.append(summary)
        return summary

    monkeypatch.setattr(source_metadata.SourceMetadataProjection, "project", observe)
    observations = []

    class NonMonotonicCounter:
        identity = "two-file-window/v1"
        exact = True

        def count(self, text):
            envelope = json.loads(text)
            assert compact_line_bytes(envelope) == text.encode()
            packet = envelope["packet"]
            response = packet["response"]
            assert packet["basis"]["budget"]["counter_id"] == self.identity
            assert response["source_metadata"] == projections[-1]
            assert "omitted_files" not in response and "source_priorities" not in response
            size = len(response["files"])
            observations.append((size, packet["packet_id"], text))
            return 1 if size == 2 else 1000

    request = _request(fixture, budget_mode="exact", budget_tokens=1)
    result = budget.build_budgeted_context("src", "wiki", request, counter=NonMonotonicCounter())
    assert result.ok and result.accounting["used_tokens"] == 1
    assert observations[-1][2] == observations[-2][2] == result.rendered
    assert {row[0] for row in observations} == {5, 4, 3, 2}
    assert len(projections) == len({row[1] for row in observations}) == 4
    assert capture.call_count == basis.call_count == priorities.call_count == 1
    packet = json.loads(result.rendered)["packet"]
    assert packet["request"] == budget.validate_request(request)
    assert packet["request"]["counter_id"] is None
    details = source_metadata.recover_source_metadata(packet, fixture.expected_priorities())
    assert details["omitted_files"] == sorted(fixture.source_paths[2:])


def test_irreducible_utf8_candidate_fits_exactly_including_lf(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 1)
    request = _request(fixture, budget_mode="exact", filters={"symbol": "雪"})
    observed = []

    class RecordingCounter(ByteCounter):
        def count(self, text):
            observed.append(text)
            return super().count(text)

    def fit(limit):
        return budget.build_budgeted_context(
            "src", "wiki", {**request, "budget_tokens": limit}, counter=RecordingCounter(),
        )

    probe = fit(1000)
    assert not probe.ok
    limit = probe.accounting["used_tokens"]
    exact = fit(limit)
    assert exact.ok and exact.accounting["exact_compliance"]
    assert exact.rendered.endswith("\n") and "雪" in exact.rendered
    assert len(exact.rendered.encode()) == exact.accounting["used_tokens"] == limit
    refused = fit(limit - 1)
    assert not refused.ok and refused.rendered == ""
    assert not refused.accounting["exact_compliance"]
    assert refused.accounting["used_tokens"] == len(observed[-1].encode()) == limit
    rejected = json.loads(observed[-1])["packet"]
    assert rejected["request"]["budget_tokens"] == limit - 1
    assert rejected["packet_id"] != json.loads(exact.rendered)["packet"]["packet_id"]
    assert refused.diagnostics is not None
    response = rejected["response"]
    assert refused.diagnostics["component_bytes"] == {
        "measurement": "canonical-json-fragments-not-additive-token-costs",
        "source_entries": len(compact_bytes(response["files"])),
        "native_knowledge": len(compact_bytes(response["knowledge"])),
        "source_metadata": len(compact_bytes(response["source_metadata"])),
    }


def test_required_native_group_cannot_be_dropped_for_compact_fit(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 4, ready=True, oversized=True)
    request = _request(
        fixture, knowledge_mode="required", filters={"symbol": REQUIRED_SYMBOL},
        budget_tokens=OVERSIZED_GROUP_BUDGET,
    )
    result = budget.build_budgeted_context("src", "wiki", request)
    assert not result.ok and result.rendered == "" and result.error == "cannot-fit"
    diagnostics = result.diagnostics
    assert diagnostics is not None and diagnostics["emitted_context_bytes"] == 0
    assert diagnostics["schema_version"] == "llm-wiki-context-budget-refusal/v2"
    assert diagnostics["native"]["status"] == "selected"
    assert diagnostics["native"]["bounds"]["concepts"]["returned"] >= 1
    assert diagnostics["native"]["bounds"]["pages"]["returned"] >= 1
    assert diagnostics["component_bytes"]["native_knowledge"] > 4 * OVERSIZED_GROUP_BUDGET
    assert diagnostics["component_bytes"]["source_metadata"] <= 1024
    validate_budgeted_context_response({
        "protocol": request["protocol"], "ok": False, "error": result.error,
        "accounting": result.accounting, "diagnostics": diagnostics,
    })


def test_implicit_changes_distinguish_empty_from_unavailable_and_refuse_legacy_replay(
    tmp_path, monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 0)
    request = _request(fixture)
    del request["changes"]
    packets = []
    for changed in (None, []):
        monkeypatch.setattr(context_service, "_selected_git_changed_files", lambda *_: changed)
        result = budget.build_budgeted_context("src", "wiki", request)
        envelope = json.loads(result.rendered)
        assert envelope["changes"] == {
            "request": {"mode": "legacy-last-commit"},
            "status": "available" if changed == [] else "unavailable",
            "paths_id": sha256_digest(b"[]") if changed == [] else None,
        }
        packets.append(envelope["packet"])
    assert packets[0]["basis"]["budget"] != packets[1]["basis"]["budget"]
    assert packets[0]["response"]["source_metadata"] != packets[1]["response"]["source_metadata"]
    monkeypatch.setattr(builder, "capture_context_read", lambda *_a, **_kw: pytest.fail("live read"))
    with pytest.raises(context_service.ProtocolRequestError):
        builder.build_qualified_context(request=request)
    with pytest.raises(builder.ContextPacketUnavailableError, match="trusted counter"):
        builder.reconcile_context_packet(compact_line_bytes(packets[0]))
    with pytest.raises(builder.ContextPacketUnavailableError, match="trusted counter"):
        builder._reconcile_packet_views(packets[0], packets[0])


@pytest.mark.parametrize("facet", ["source", "wiki", "source-selection"])
def test_compact_read_rechecks_live_inputs_after_counting(tmp_path, monkeypatch, facet):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 2)
    request = _request(fixture)
    del request["changes"]
    changed = list(fixture.changed_paths)
    monkeypatch.setattr(context_service, "_selected_git_changed_files", lambda *_: changed)

    class MutatingCounter(EstimatedCounter):
        def count(self, text):
            if facet == "source":
                (fixture.source_root / fixture.source_paths[-1]).write_text("# drift\n")
            elif facet == "wiki":
                fixture.wiki_root.mkdir(exist_ok=True)
                (fixture.wiki_root / "index.md").write_text("Drift\n")
            else:
                changed.clear()
            return super().count(text)

    with pytest.raises(builder.ContextPacketSourceMutationError) as error:
        budget.build_budgeted_context("src", "wiki", request, counter=MutatingCounter())
    assert error.value.facet == facet
