"""Verify compact artifacts emitted by the CLI and bound to live Git state."""

import json
import sys
from importlib import resources
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from llm_wiki_cli import api, cli
from llm_wiki_engine.canonical_json import compact_bytes, compact_line_bytes
from llm_wiki_engine.context_budget_format import validate_budgeted_context_response
from llm_wiki_engine.context_packet import validate_context_packet
from llm_wiki_engine.source_metadata import (
    SourceMetadataError,
    validate_source_metadata_details,
    verify_source_metadata_details,
)
from llm_wiki_engine.token_counters import EstimatedCounter
from tests.context_metadata_fixtures import _git, build_metadata_fixture


_COMPACT: dict[str, Any] = {"protocol": "llm-wiki-context/v4", "source_metadata": "compact"}
_ROOT_FLAGS = ["--src-dir", "src", "--wiki-dir", "wiki"]


@pytest.fixture(scope="module")
def schemas():
    documents = {
        item.name.removeprefix("llm-wiki-").removesuffix(".schema.json"): json.loads(
            item.read_text(encoding="utf-8")
        )
        for item in resources.files("llm_wiki_cli.schemas").iterdir()
        if item.name.endswith(".schema.json")
    }
    registry = Registry().with_resources(
        (document["$id"], Resource.from_contents(document)) for document in documents.values()
    )
    return {
        name: Draft202012Validator(documents[name], registry=registry)
        for name in (
            "context-response-v4", "qualified-context-packet-v3", "context-metadata-details-v1"
        )
    }


def _cli(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["llm-wiki", *args, *_ROOT_FLAGS])
    cli.main()


def test_filtered_ready_cli_packet_export_and_refusal_match_packaged_schemas(
    tmp_path, monkeypatch, capsysbinary, schemas,
):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 5, ready=True, unicode=True)
    request = fixture.request(
        **_COMPACT,
        knowledge_mode="required",
        filters={"module": "application/components/area0[012]/*"},
    )
    request_file = tmp_path / "request.json"
    request_file.write_bytes(compact_line_bytes(request))
    _cli(monkeypatch, "context", "--request", "request.json", "--output", "packet.json")
    streams = capsysbinary.readouterr()
    assert streams.out == streams.err == b""

    packet_file = tmp_path / "packet.json"
    raw = packet_file.read_bytes()
    envelope = json.loads(raw)
    schemas["context-response-v4"].validate(envelope)
    validate_budgeted_context_response(envelope)
    assert raw == compact_line_bytes(envelope)
    assert "雪".encode("utf-8") in raw
    assert (len(raw) + 3) // 4 <= envelope["accounting"]["used_tokens"] <= request["budget_tokens"]
    assert api.validate_budgeted_context(raw.decode("utf-8"), request, counter=EstimatedCounter()) == envelope
    packet = envelope["packet"]
    schemas["qualified-context-packet-v3"].validate(packet)
    verdict = validate_context_packet(compact_line_bytes(packet))
    assert verdict.packet_id == packet["packet_id"]
    assert verdict.freshness == "unevaluated" and not verdict.freshness_evaluated

    response = packet["response"]
    assert packet["basis"]["source_snapshot"]["input_count"] == 5
    assert response["bounds"]["files"]["total"] == 3
    summary = response["source_metadata"]
    assert len(compact_bytes(summary)) <= 1024
    assert summary["priority_counts"] == {"high": 1, "medium": 1, "low": 1}
    changed = fixture.changed_paths[0]
    assert response["files"][changed]["priority"] == "high"
    knowledge = response["knowledge"]
    assert knowledge["availability"] == "ready" and knowledge["status"] == "selected"
    assert any(
        (concept["source_path"], concept["canonical_path"])
        == (page["source_path"], page["canonical_path"])
        and concept["source_path"] == changed
        for concept in knowledge["selection"]["concepts"]
        for page in knowledge["selection"]["pages"]
    )
    detail_file = tmp_path / "details.json"
    assert not detail_file.exists()
    _cli(monkeypatch, "context-metadata", "--input", "packet.json", "--output", "details.json")
    streams = capsysbinary.readouterr()
    assert streams.out == streams.err == b""
    detail_bytes = detail_file.read_bytes()
    record = json.loads(detail_bytes)
    schemas["context-metadata-details-v1"].validate(record)
    validate_source_metadata_details(detail_bytes)
    verify_source_metadata_details(packet, detail_bytes)
    priorities = fixture.expected_priorities()
    expected = {path: priorities[path] for path in fixture.source_paths[:3]}
    assert record["source_priorities"] == expected
    assert record["omitted_files"] == sorted(expected.keys() - response["files"].keys())
    assert record["details_digest"] == summary["details_digest"]

    request_file.write_bytes(compact_line_bytes({**request, "budget_tokens": 1}))
    with pytest.raises(SystemExit) as stopped:
        _cli(monkeypatch, "context", "--request", "request.json", "--output", "packet.json")
    assert stopped.value.code == 3
    streams = capsysbinary.readouterr()
    assert streams.out == b""
    assert len(streams.err) < 4096
    refusal = json.loads(streams.err)
    schemas["context-response-v4"].validate(refusal)
    validate_budgeted_context_response(refusal)
    assert refusal["error"] == "cannot-fit"
    assert refusal["diagnostics"]["emitted_context_bytes"] == 0
    assert refusal["diagnostics"]["native"]["status"] == "selected"
    assert 0 < refusal["diagnostics"]["component_bytes"]["source_metadata"] <= 1024
    assert packet_file.read_bytes() == raw
    assert detail_file.read_bytes() == detail_bytes


@pytest.mark.parametrize("mode", ["range", "staged"])
def test_compact_change_binding_detects_git_drift_with_unchanged_paths(
    tmp_path, monkeypatch, schemas, mode,
):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 4, git_history=True)
    changed = fixture.changed_paths[0]
    changes = {"mode": mode}
    if mode == "range":
        _git(fixture.source_root, "tag", "initial", "HEAD^")
        changes.update(base="initial", head="HEAD")
    else:
        path = fixture.source_root / changed
        path.write_text(path.read_text(encoding="utf-8").replace("return 1", "return 2"), encoding="utf-8")
        _git(fixture.source_root, "add", changed)
    request = fixture.request(**_COMPACT, changes=changes)

    def build():
        result = api.build_budgeted_context("src", "wiki", request)
        assert result.ok
        envelope = api.validate_budgeted_context(result.rendered, request, counter=EstimatedCounter())
        schemas["context-response-v4"].validate(envelope)
        return result.rendered.encode("utf-8"), envelope

    raw, original = build()
    source = tmp_path / "packet.json"
    source.write_bytes(raw)
    detail_file = tmp_path / "details.json"
    api.export_context_metadata(source, detail_file, src_dir="src", wiki_dir="wiki")
    verify_source_metadata_details(original["packet"], detail_file.read_bytes())

    if mode == "range":
        _git(fixture.source_root, "commit", "--allow-empty", "-qm", "Advance comparison head")
        anchor = "commits"
    else:
        # Alter the index entry without touching the working tree or diff paths.
        _git(fixture.source_root, "update-index", "--chmod=+x", changed)
        anchor = "index_id"
    _, updated = build()
    assert original["request_id"] == updated["request_id"]
    assert original["changes"]["paths"] == updated["changes"]["paths"] == [changed]
    assert original["changes"]["paths_id"] == updated["changes"]["paths_id"]
    assert original["changes"]["request"][anchor] != updated["changes"]["request"][anchor]
    before, after = original["packet"], updated["packet"]
    assert before["basis"]["source_snapshot"] == after["basis"]["source_snapshot"]
    assert before["basis"]["budget"]["changes_digest"] != after["basis"]["budget"]["changes_digest"]
    assert before["response"]["files"] == after["response"]["files"]
    before_details = before["response"]["source_metadata"]["details_digest"]
    after_details = after["response"]["source_metadata"]["details_digest"]
    assert before_details != after_details
    assert before["packet_id"] != after["packet_id"]
    with pytest.raises(SourceMetadataError):
        verify_source_metadata_details(after, detail_file.read_bytes())
    rejected = tmp_path / "stale-details.json"
    with pytest.raises(api.WorkspaceStateError, match="differs from the compact envelope"):
        api.export_context_metadata(source, rejected, src_dir="src", wiki_dir="wiki")
    assert not rejected.exists()
