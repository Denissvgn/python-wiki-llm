"""Full metadata consumes budget even when source and native evidence fit."""

import json
import sys

import pytest

from llm_wiki_cli import api, cli
from llm_wiki_cli.services.token_counting import EstimatedCounter
from tests.context_metadata_fixtures import (
    METADATA_BUDGET,
    OVERSIZED_GROUP_BUDGET,
    REQUIRED_SYMBOL,
    build_metadata_fixture,
)


@pytest.mark.parametrize("ready", [False, True])
def test_full_metadata_small_control(tmp_path, monkeypatch, ready):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 4 if ready else 32, ready=ready, unicode=True)
    request = fixture.request()

    result = api.build_budgeted_context("src", "wiki", request)

    assert result.ok
    raw = result.rendered.encode("utf-8")
    assert raw.endswith(b"\n") and "雪".encode("utf-8") in raw
    assert (len(raw) + 3) // 4 <= result.accounting["used_tokens"] <= METADATA_BUDGET
    envelope = api.validate_budgeted_context(result.rendered, request, counter=EstimatedCounter())
    response = envelope["packet"]["response"]
    priorities = fixture.expected_priorities()
    assert set(priorities.values()) == {"high", "medium", "low"}
    assert response["source_priorities"] == priorities
    assert set(fixture.changed_paths) <= response["files"].keys()
    assert response["omitted_files"] == sorted(priorities.keys() - response["files"].keys())

    knowledge = response["knowledge"]
    if ready:
        assert knowledge["availability"] == "ready" and knowledge["status"] == "selected"
        concept = next(
            row for row in knowledge["selection"]["concepts"]
            if row["source_path"] in fixture.changed_paths
        )
        assert any(
            row["source_path"] == concept["source_path"]
            and row["canonical_path"] == concept["canonical_path"]
            for row in knowledge["selection"]["pages"]
        )
    else:
        assert knowledge["availability"] == "absent" and knowledge["status"] == "fallback"
        assert knowledge["fallback"]["used"]


def test_full_metadata_follows_filtered_inventory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 32)
    request = fixture.request(filtered=True)

    result = api.build_budgeted_context("src", "wiki", request)

    assert result.ok
    packet = json.loads(result.rendered)["packet"]
    response = packet["response"]
    assert packet["basis"]["source_snapshot"]["input_count"] == len(fixture.source_paths)
    assert response["source_priorities"] == fixture.expected_priorities(filtered=True)
    assert response["bounds"]["files"] == {"total": 2, "returned": 2, "truncated": False}


def assert_full_metadata_refusal(refusal, fixture):
    """Check the exact irreducible metadata against the authored inventory."""
    accounting = refusal["accounting"]
    diagnostics = refusal["diagnostics"]
    priorities = fixture.expected_priorities()
    omitted = sorted(priorities.keys() - set(fixture.changed_paths))

    assert refusal["error"] == "cannot-fit" and refusal["ok"] is False
    assert diagnostics["schema_version"] == "llm-wiki-context-budget-refusal/v1"
    assert diagnostics["emitted_context_bytes"] == 0
    assert diagnostics["source"] == {
        "total": len(priorities),
        "returned": len(fixture.changed_paths),
        "omitted": len(omitted),
    }
    assert diagnostics["native"]["availability"] == "absent"
    assert diagnostics["native"]["status"] == "fallback"
    components = diagnostics["component_bytes"]
    metadata_bytes = 0
    for key, value in [("omitted_files", omitted), ("source_priorities", priorities)]:
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        byte_count = len(encoded.encode("utf-8"))
        assert components[key] == byte_count
        metadata_bytes += byte_count
    assert metadata_bytes > 4 * accounting["budget_tokens"]
    assert accounting["used_tokens"] >= (metadata_bytes + 3) // 4
    assert accounting["exact_compliance"] is False


def test_full_metadata_400_path_cli_refusal(tmp_path, monkeypatch, capsysbinary):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 400, unicode=True)
    request_file = tmp_path / "request.json"
    request_file.write_text(json.dumps(fixture.request()), encoding="utf-8")
    output = tmp_path / "context.json"
    output.write_bytes(b"existing context\n")
    monkeypatch.setattr(sys, "argv", [
        "llm-wiki", "context", "--src-dir", "src", "--wiki-dir", "wiki",
        "--request", str(request_file), "--output", str(output),
    ])

    with pytest.raises(SystemExit) as stopped:
        cli.main()

    captured = capsysbinary.readouterr()
    assert stopped.value.code == 3
    assert captured.out == b""
    assert output.read_bytes() == b"existing context\n"
    assert_full_metadata_refusal(json.loads(captured.err), fixture)


def test_full_metadata_refuses_oversized_required_native_group(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 4, ready=True, oversized=True)
    request = fixture.request(
        budget_tokens=OVERSIZED_GROUP_BUDGET,
        knowledge_mode="required",
        filters={"symbol": REQUIRED_SYMBOL},
    )

    result = api.build_budgeted_context("src", "wiki", request)

    assert not result.ok and result.error == "cannot-fit" and result.rendered == ""
    diagnostics = result.diagnostics
    assert diagnostics is not None
    native = diagnostics["native"]
    assert native["mode"] == "required" and native["availability"] == "ready"
    assert native["status"] == "selected"
    assert native["bounds"]["concepts"]["returned"] >= 1
    assert native["bounds"]["pages"]["returned"] >= 1
    assert diagnostics["component_bytes"]["native_knowledge"] > 4 * request["budget_tokens"]
