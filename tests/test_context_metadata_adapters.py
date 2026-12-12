"""Compact CLI/Python/MCP parity and the explicit detail export boundary."""

import io
import json
import sys
from typing import TypedDict

import pytest

from llm_wiki_cli import api, cli
from llm_wiki_cli.services import context_budget, context_metadata_export
from llm_wiki_cli.services.mcp_server import McpWikiError, McpWikiService
from llm_wiki_engine.canonical_json import compact_line_bytes
from llm_wiki_engine.context_budget_format import validate_budgeted_context_response
from llm_wiki_engine.source_metadata import verify_source_metadata_details
from llm_wiki_engine.token_counters import EstimatedCounter
from tests.context_metadata_fixtures import _git, build_metadata_fixture
from tests.test_context_budget import ByteCounter
from tests.test_context_metadata_validation import _seal


class _CompactOptions(TypedDict):
    protocol: str
    source_metadata: str


class _WorkspaceRoots(TypedDict):
    src_dir: str
    wiki_dir: str


_COMPACT: _CompactOptions = {"protocol": "llm-wiki-context/v4", "source_metadata": "compact"}
_ROOTS: _WorkspaceRoots = {"src_dir": "src", "wiki_dir": "wiki"}
_ROOT_FLAGS = ["--src-dir", "src", "--wiki-dir", "wiki"]


def _cli(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["llm-wiki", *args])
    cli.main()


def _save_envelope(tmp_path, request):
    result = api.build_budgeted_context(request=request, **_ROOTS)
    assert result.ok
    packet_path = tmp_path / "packet.json"
    packet_path.write_bytes(result.rendered.encode("utf-8"))
    return packet_path, json.loads(result.rendered)


@pytest.mark.parametrize("mode,counter,budget", [
    ("estimated", EstimatedCounter(), 1_800),
    ("exact", ByteCounter(), 7_200),
])
def test_compact_adapters_emit_identical_counted_text_and_recover_details(
    tmp_path, monkeypatch, capsysbinary, mode, counter, budget,
):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 32, unicode=True)
    changed = fixture.changed_paths[0]
    request = fixture.request(
        **_COMPACT, knowledge_mode="off", budget_mode=mode, budget_tokens=budget,
        changes={"mode": "paths", "paths": [changed, "./" + changed]},
    )
    expected = api.build_budgeted_context(request=request, counter=counter, **_ROOTS)
    assert expected.ok
    raw = expected.rendered.encode("utf-8")
    envelope = api.validate_budgeted_context(expected.rendered, request, counter=counter)
    packet = envelope["packet"]
    assert packet["request"]["changes"]["paths"] == [changed]
    assert packet["response"]["source_metadata"]["omitted_count"] > 0
    mcp = McpWikiService(counter=counter, **_ROOTS)
    assert mcp.build_budgeted_context(request).encode("utf-8") == raw
    counter_flags = []
    if mode == "exact":
        counter_flags = ["--tokenizer", "host-counter.json"]
        monkeypatch.setattr(context_budget, "LocalTokenizerCounter", lambda _path: counter)
    _cli(monkeypatch, "context", *_ROOT_FLAGS, "--source-metadata", "compact",
         "--format", "packet", "--budget-mode", mode, "--budget", str(budget),
         "--changed-path", changed, *counter_flags)
    cli_result = capsysbinary.readouterr()
    assert cli_result.out == raw and cli_result.err == b""
    request_path = tmp_path / "request.json"
    request_path.write_bytes(compact_line_bytes(request))
    _cli(monkeypatch, "context", *_ROOT_FLAGS, "--request", str(request_path), *counter_flags)
    assert capsysbinary.readouterr().out == raw
    assert not list(tmp_path.glob("*details*"))

    def forbid_refit(*args, **kwargs):
        pytest.fail("detail recovery must not fit a packet")

    monkeypatch.setattr(context_budget, "build_budgeted_context", forbid_refit)
    input_path = tmp_path / "packet.json"
    input_path.write_bytes(raw)
    output_path = tmp_path / "api-details.json"
    details = api.export_context_metadata(input_path, output_path, **_ROOTS)
    assert details["source_priorities"] == fixture.expected_priorities()
    assert details["omitted_files"] == sorted(set(fixture.source_paths) - set(packet["response"]["files"]))
    written = output_path.read_bytes()
    assert written == compact_line_bytes(details)
    verify_source_metadata_details(packet, written)

    inside_source = fixture.source_root / "cli-details.json"
    _cli(monkeypatch, "context-metadata", *_ROOT_FLAGS, "--input", str(input_path), "--output", str(inside_source))
    result = capsysbinary.readouterr()
    assert result.out == result.err == b""
    assert inside_source.read_bytes() == written
    assert input_path.read_bytes() == raw


def test_compact_mcp_enforces_explicit_changes_and_host_counter(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 1)
    service = McpWikiService(**_ROOTS)
    request = fixture.request(**_COMPACT, budget_mode="exact")
    implicit = {key: value for key, value in request.items() if key != "changes"}
    with pytest.raises(McpWikiError) as missing_changes:
        service.build_budgeted_context(implicit)
    assert missing_changes.value.code == "invalid-request"
    assert missing_changes.value.data == {"field": "changes"}
    with pytest.raises(McpWikiError) as missing_counter:
        service.build_budgeted_context(request)
    assert missing_counter.value.code == "counter-unavailable"

    pinned = McpWikiService(counter=ByteCounter(), **_ROOTS)
    with pytest.raises(McpWikiError, match="does not match the trusted counter"):
        pinned.build_budgeted_context({**request, "counter_id": "foreign-counter"})
    with pytest.raises(McpWikiError) as local_only:
        pinned.build_budgeted_context({**request, "output": "details.json"})
    assert local_only.value.code == "invalid-request"
    assert not (tmp_path / "details.json").exists()


@pytest.mark.parametrize("flags", [
    ["--source-metadata", "compact"],
    ["--format", "packet"],
    ["--budget-mode", "estimated"],
    ["--changed-path", "app.py"],
])
def test_compact_request_conflicts_fail_before_capture(tmp_path, monkeypatch, capsys, flags):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 1)
    request_file = tmp_path / "request.json"
    request_file.write_bytes(compact_line_bytes(fixture.request(**_COMPACT)))
    monkeypatch.setattr(context_budget, "capture_budget_read", lambda *_a, **_kw: pytest.fail("capture started"))
    with pytest.raises(SystemExit) as stopped:
        _cli(monkeypatch, "context", *_ROOT_FLAGS, "--request", str(request_file), *flags)
    assert stopped.value.code == 1
    streams = capsys.readouterr()
    assert streams.out == ""
    response = json.loads(streams.err)
    assert response["error"]["code"] == "invalid_request"
    validate_budgeted_context_response(response)


@pytest.mark.parametrize("old,new", [
    ('"budget_tokens": 8000', '"budget_tokens": 1, "budget_tokens": 8000'),
    ('"budget_mode": "estimated"', '"budget_mode": "exact", "budget_mode": "estimated"'),
    ('"paths": [', '"paths": ["private/path.py"], "paths": ['),
    ('"protocol": "llm-wiki-context/v4"', '"protocol": "llm-wiki-context/v3", "protocol": "llm-wiki-context/v4"'),
    ('"protocol": "llm-wiki-context/v4"', '"protocol": "llm-wiki-context/v4", "protocol": "llm-wiki-context/v3"'),
])
def test_compact_request_rejects_duplicate_members_before_capture(tmp_path, monkeypatch, capsys, old, new):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 1)
    raw = json.dumps(fixture.request(**_COMPACT))
    assert old in raw
    monkeypatch.setattr(sys, "stdin", io.StringIO(raw.replace(old, new, 1)))
    monkeypatch.setattr(context_budget, "capture_budget_read", lambda *_a, **_kw: pytest.fail("capture started"))

    with pytest.raises(SystemExit) as stopped:
        _cli(monkeypatch, "context", *_ROOT_FLAGS, "--request", "-")

    assert stopped.value.code == 1
    streams = capsys.readouterr()
    assert streams.out == ""
    response = json.loads(streams.err)
    assert response == {
        "protocol": _COMPACT["protocol"],
        "ok": False,
        "error": {"code": "invalid_request", "message": "Duplicate JSON field", "field": "request"},
    }
    validate_budgeted_context_response(response)


def test_compact_request_does_not_echo_invalid_field_name(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 1)
    private = str(tmp_path / "private-config.json")
    request = fixture.request(**_COMPACT, **{private: True})
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(request)))

    with pytest.raises(SystemExit) as stopped:
        _cli(monkeypatch, "context", *_ROOT_FLAGS, "--request", "-")

    assert stopped.value.code == 1
    streams = capsys.readouterr()
    assert streams.out == "" and private not in streams.err
    response = json.loads(streams.err)
    assert response["error"]["code"] == "invalid_request"
    validate_budgeted_context_response(response)


@pytest.mark.parametrize("request_input", [False, True])
def test_compact_required_knowledge_reports_sanitized_stderr_only(
    tmp_path, monkeypatch, capsys, request_input,
):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 1)
    output = tmp_path / "packet.json"
    output.write_bytes(b"existing output")
    if request_input:
        request = fixture.request(**_COMPACT, knowledge_mode="required")
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(request)))
        args = ["--request", "-"]
    else:
        args = ["--source-metadata", "compact", "--format", "packet", "--budget-mode",
                "estimated", "--budget", "8000", "--knowledge-mode", "required"]

    with pytest.raises(SystemExit) as stopped:
        _cli(
            monkeypatch, "context", *args, "--src-dir", str(fixture.source_root),
            "--wiki-dir", str(fixture.wiki_root), "--output", str(output),
        )

    assert stopped.value.code == 1
    streams = capsys.readouterr()
    assert streams.out == ""
    assert json.loads(streams.err) == {
        "protocol": _COMPACT["protocol"],
        "ok": False,
        "error": {
            "code": "knowledge-required-unavailable",
            "field": "knowledge_mode",
            "mode": "required",
            "availability": "absent",
            "reason": "knowledge-projection-not-present",
            "mutation_permitted": False,
        },
    }
    assert output.read_bytes() == b"existing output"


@pytest.mark.parametrize("flags", [[], ["--format", "packet"], ["--budget-mode", "estimated"]])
def test_compact_flag_requires_complete_explicit_options(tmp_path, monkeypatch, capsys, flags):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(context_budget, "capture_budget_read", lambda *_a, **_kw: pytest.fail("capture started"))
    with pytest.raises(SystemExit) as stopped:
        _cli(monkeypatch, "context", "--budget", "8000", "--source-metadata", "compact", *flags)
    assert stopped.value.code == 1
    streams = capsys.readouterr()
    assert streams.out == ""
    assert "requires --budget-mode and --format packet" in streams.err


@pytest.mark.parametrize("facet", ["source", "wiki", "index", "range", "selection"])
def test_export_refuses_drift_before_writing(tmp_path, monkeypatch, facet):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(
        tmp_path, 4, ready=facet == "wiki", git_history=facet in {"index", "range"},
    )
    request = fixture.request(**_COMPACT)
    if facet == "index":
        request["changes"] = {"mode": "staged"}
    elif facet == "range":
        _git(fixture.source_root, "tag", "comparison-base", "HEAD^")
        request["changes"] = {"mode": "range", "base": "comparison-base", "head": "HEAD"}
    input_path, _ = _save_envelope(tmp_path, request)
    output = tmp_path / "details.json"
    if facet == "source":
        (fixture.source_root / fixture.source_paths[-1]).write_text("class Different: pass\n", encoding="utf-8")
    elif facet == "wiki":
        page = next(fixture.wiki_root.rglob("*.md"))
        with page.open("a", encoding="utf-8") as stream:
            stream.write("\nLocal wiki edit\n")
    elif facet == "index":
        (fixture.source_root / "Notes.md").write_text("Changed staging area\n", encoding="utf-8")
        _git(fixture.source_root, "add", "Notes.md")
    elif facet == "range":
        _git(fixture.source_root, "update-ref", "refs/tags/comparison-base", "HEAD")
    else:
        profile = fixture.source_root / "selection.json"
        profile.write_bytes(compact_line_bytes({
            "schema_version": "llm-wiki-source-selection/v1",
            "include": ["application"],
            "exclude": ["application/components/area03"],
        }))
        with pytest.raises(api.WorkspaceStateError, match="differs from the compact envelope"):
            api.export_context_metadata(input_path, output, source_selection="selection.json", **_ROOTS)
        assert not output.exists()
        return
    with pytest.raises(api.WorkspaceStateError, match="differs from the compact envelope"):
        api.export_context_metadata(input_path, output, **_ROOTS)
    assert not output.exists()


@pytest.mark.parametrize("tamper", ["digest", "count"])
def test_export_rejects_resealed_hidden_classification_changes(tmp_path, monkeypatch, tamper):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 32)
    request = fixture.request(**_COMPACT, knowledge_mode="off", budget_tokens=1_800)
    input_path, envelope = _save_envelope(tmp_path, request)
    packet = envelope["packet"]
    response = packet["response"]
    metadata = response["source_metadata"]
    assert metadata["omitted_priority_counts"]["low"] > 0
    if tamper == "digest":
        metadata["details_digest"] = "sha256:" + "0" * 64
    else:
        metadata["priority_counts"]["low"] -= 1
        metadata["priority_counts"]["medium"] += 1
        metadata["omitted_priority_counts"]["low"] -= 1
        metadata["omitted_priority_counts"]["medium"] += 1
    _seal(packet)
    validate_budgeted_context_response(envelope)
    input_path.write_bytes(compact_line_bytes(envelope))
    with pytest.raises(api.ArtifactIntegrityError, match="classification does not match"):
        api.export_context_metadata(input_path, tmp_path / "details.json", **_ROOTS)
    assert not (tmp_path / "details.json").exists()


def test_export_checks_input_before_capture_and_preserves_output_aliases(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 2)
    input_path, _ = _save_envelope(tmp_path, fixture.request(**_COMPACT))
    raw = input_path.read_bytes()
    output = tmp_path / "details.json"
    alias = tmp_path / "alias.json"
    alias.hardlink_to(input_path)
    invalid = tmp_path / "invalid.json"
    with monkeypatch.context() as patch:
        patch.setattr(context_metadata_export, "capture_budget_read", lambda *_a, **_kw: pytest.fail("capture started"))
        for bad in [raw[:-1], raw.replace(b'"ok":true', b'"ok":true,"ok":true', 1)]:
            invalid.write_bytes(bad)
            with pytest.raises(api.ArtifactIntegrityError, match="canonical UTF-8 JSON"):
                api.export_context_metadata(invalid, output, **_ROOTS)
        invalid.write_bytes(raw)
        patch.setattr(context_metadata_export, "MAX_METADATA_ENVELOPE_BYTES", len(raw) - 1)
        with pytest.raises(api.ArtifactIntegrityError, match="envelope limit"):
            api.export_context_metadata(invalid, output, **_ROOTS)
        patch.setattr(context_metadata_export, "MAX_METADATA_ENVELOPE_BYTES", len(raw))
        for destination in (input_path, alias):
            with pytest.raises(api.InvalidRequestError, match="new file"):
                api.export_context_metadata(input_path, destination, **_ROOTS)
    assert not output.exists()
    assert input_path.read_bytes() == alias.read_bytes() == raw


@pytest.mark.parametrize("destination", ["src/added.py", "wiki/details.json", "src/.git/details.json"])
def test_export_protects_live_input_directories(tmp_path, monkeypatch, destination):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 2, git_history=True)
    fixture.wiki_root.mkdir()
    input_path, _ = _save_envelope(tmp_path, fixture.request(**_COMPACT))
    with pytest.raises(api.InvalidRequestError, match="output"):
        api.export_context_metadata(input_path, destination, **_ROOTS)
    assert not (tmp_path / destination).exists()


def test_export_protects_sources_from_the_active_selection_override(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source = tmp_path / "src"
    for folder in ("api", "lib"):
        root = source / folder
        root.mkdir(parents=True)
        (root / "app.py").write_text("class Example: pass\n", encoding="utf-8")
    (source / ".llm-wiki").mkdir()
    for profile, folder in ((".llm-wiki/source-selection.json", "lib"), ("custom.json", "api")):
        (source / profile).write_bytes(compact_line_bytes({
            "schema_version": "llm-wiki-source-selection/v1",
            "include": [folder],
            "exclude": [],
        }))
    request = {
        **_COMPACT, "format": "packet", "budget_mode": "estimated", "budget_tokens": 8_000,
        "changes": {"mode": "paths", "paths": ["api/app.py"]},
    }
    packet = api.build_budgeted_context(request=request, source_selection="custom.json", **_ROOTS)
    assert packet.ok
    input_path = tmp_path / "packet.json"
    input_path.write_bytes(packet.rendered.encode("utf-8"))
    rejected = source / "api/details.py"
    with pytest.raises(api.InvalidRequestError, match="would become a bootstrap source input"):
        api.export_context_metadata(input_path, rejected, source_selection="custom.json", **_ROOTS)
    assert not rejected.exists()
    output = source / "api/details.json"
    details = api.export_context_metadata(input_path, output, source_selection="custom.json", **_ROOTS)
    assert details["source_priorities"] == {"api/app.py": "high"}
    assert output.read_bytes() == compact_line_bytes(details)


def test_export_rechecks_live_anchors_after_encoding(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = build_metadata_fixture(tmp_path, 2)
    input_path, _ = _save_envelope(tmp_path, fixture.request(**_COMPACT))
    recover = context_metadata_export.recover_source_metadata

    def recover_then_mutate(*args):
        details = recover(*args)
        (fixture.source_root / fixture.source_paths[-1]).write_text("class Different: pass\n", encoding="utf-8")
        return details

    monkeypatch.setattr(context_metadata_export, "recover_source_metadata", recover_then_mutate)
    output = tmp_path / "details.json"
    with pytest.raises(api.WorkspaceStateError, match="changed"):
        api.export_context_metadata(input_path, output, **_ROOTS)
    assert not output.exists()
