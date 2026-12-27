"""Exercise the deliverer at process, envelope, output and artifact boundaries."""

from copy import deepcopy
import json
from pathlib import Path
import runpy

import pytest

from llm_wiki_cli.services.drift_action import delivery_id
from llm_wiki_cli.services.drift_render import render_drift_reports
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report
from tests.test_drift_report import _example, _inputs


ACTION = Path(__file__).resolve().parents[1] / "integrations/wiki-integrity/drift"
BINDING = {
    "base_sha": "1" * 40, "head_sha": "2" * 40, "policy_sha": "3" * 40,
    "src_dir": "src", "wiki_dir": "wiki", "repository": "owner/repo", "base_ref": "refs/heads/main",
    "head_repository": "fork/repo", "head_ref": "docs/wiki-sync", "event_kind": "fork",
}


@pytest.fixture
def runner():
    return runpy.run_path(str(ACTION / "deliver.py"))


def _report(name, binding=BINDING, *, mutate=None):
    values = _inputs(_example(name))
    values["comparison"].update(mode="range", base_sha=binding["base_sha"], head_sha=binding["head_sha"],
                                source_root=binding["src_dir"], wiki_root=binding["wiki_dir"])
    values["runtime"] = {"delivery_id": delivery_id(**binding)}
    if mutate:
        mutate(values)
    return build_drift_report(**values)


def _raw(report):
    return render_drift_reports(report).json.encode("utf-8")


def _paths(tmp_path):
    runner = tmp_path / "runner"
    runner.mkdir()
    output, summary = tmp_path / "output", tmp_path / "summary"
    output.touch()
    summary.touch()
    return runner, output, summary


@pytest.mark.parametrize("name,code,step_status", [
    ("clean-with-size-hold", 0, 0), ("drift-and-review", 1, 0),
    ("required-gap-and-proven-drift", 2, 2), ("optional-gap-and-review", 0, 0),
    ("complete-trace-clipped-display", 0, 0), ("missing-effect-response", 2, 2),
])
def test_verified_reports_drive_advisory_status_and_artifact(tmp_path, runner, capsys, name, code, step_status):
    directory, output, summary = _paths(tmp_path)
    unrelated = directory / "unapproved.txt"
    unrelated.write_text("not a permitted artifact")
    report = _report(name)
    assert runner["_deliver"](_raw(report), code, BINDING, runner=directory,
                              output=output, summary=summary) == step_status
    values = dict(line.split("=", 1) for line in output.read_text().splitlines())
    uploaded = Path(values["report-path"])
    assert uploaded.name == "drift-report.json" and uploaded.parent.parent == directory.resolve()
    assert uploaded.is_file() and not uploaded.is_symlink() and list(uploaded.parent.iterdir()) == [uploaded]
    document = json.loads(uploaded.read_bytes())
    validate_drift_report(document)
    assert values["exit-code"] == str(code) and values["decision"] == document["decision"]
    assert values["decision-digest"] == report["decision_digest"] == document["decision_digest"]
    assert values["writer-disposition"] == report["writer"]["disposition"]
    assert values["required-coverage-complete"] == str(code != 2).lower()
    assert int(values["findings-count"]) == len(report["findings"])
    assert "Artifact: llm-wiki-drift-report." in summary.read_text()
    assert len(summary.read_bytes()) <= 64 * 1024
    assert runner["LINK_RESERVATION"] not in summary.read_text()
    assert len(summary.read_bytes()) + 450 <= 64 * 1024
    assert f"Decision: {report['decision']}" in capsys.readouterr().out
    if name == "complete-trace-clipped-display":
        assert values["presentation-omitted"] == "true"
        assert values["required-coverage-gaps"] == "0"
    if name == "optional-gap-and-review":
        assert values["advisory-coverage-gaps"] != "0"


@pytest.mark.parametrize("case", ["missing", "malformed", "duplicate", "nonstandard", "mixed-exit", "wrong-base",
                                     "wrong-root", "wrong-policy", "wrong-fork", "wrong-ref", "wrong-event", "wrong-mode",
                                     "unverified", "unknown-field", "oversized"])
def test_rejected_reports_cannot_create_output_or_artifact(tmp_path, runner, case, monkeypatch):
    directory, output, summary = _paths(tmp_path)
    report = _report("drift-and-review")
    raw, status, binding = _raw(report), 1, dict(BINDING)
    if case == "missing":
        raw = b""
    elif case == "malformed":
        raw = b"not JSON\n::error::not a valid report"
    elif case == "duplicate":
        raw = b'{"decision":"clean",' + raw.lstrip()[1:]
    elif case == "nonstandard":
        raw = b'{"bad":NaN}'
    elif case == "mixed-exit":
        status = 0
    elif case == "wrong-base":
        binding["base_sha"] = "4" * 40
    elif case == "wrong-root":
        binding["wiki_dir"] = "other"
    elif case == "wrong-policy":
        binding["policy_sha"] = "a" * 40
    elif case == "wrong-fork":
        binding["head_repository"] = BINDING["repository"]
    elif case == "wrong-ref":
        binding["head_ref"] = "different"
    elif case == "wrong-event":
        binding["event_kind"] = "merge-group"
    elif case == "wrong-mode":
        changed = _inputs(report)
        changed["comparison"].update(mode="snapshot", base_sha=None)
        raw = _raw(build_drift_report(**changed))
    elif case == "unverified":
        report["decision"] = "clean"
        raw = json.dumps(report).encode()
    elif case == "unknown-field":
        raw = json.dumps({**report, "report-path": "/etc/passwd"}).encode()
    else:
        monkeypatch.setitem(runner["_strict_json"].__globals__, "MAX_REPORT_BYTES", len(raw) - 1)
    with pytest.raises(ValueError):
        runner["_deliver"](raw, status, binding, runner=directory, output=output, summary=summary)
    assert not list(directory.iterdir()) and output.read_bytes() == summary.read_bytes() == b""


def test_only_redacted_safe_evidence_is_published_and_clipping_retains_drift(tmp_path, runner, capsys):
    directory, output, summary = _paths(tmp_path)
    secret = "ghp_" + "A1" * 18

    def mutate(values):
        later = deepcopy(values["findings"][1])
        later.update(entity="zzzz_only_failure", source="last.py", reason=f"Request failed: {secret}")
        first = deepcopy(values["findings"][0])
        first.update(rule=later["rule"], kind="review", source="source%,x.py",
                     before="é" * 290, after="🪴" * 153,
                     reason="[bait](https://bad.example)\r\n::error file=spoof.py::injected",
                     repair="調" * 211)
        values["findings"] = [{**first, "entity": f"case_{i:03d}"} for i in range(80)] + [later]

    report = _report("drift-and-review", mutate=mutate)
    raw = _raw(report)
    assert secret.encode() not in raw
    assert runner["_deliver"](raw, 1, BINDING, runner=directory, output=output, summary=summary) == 0
    annotations = capsys.readouterr().out
    assert len([line for line in annotations.splitlines() if line.startswith("::")]) == 50
    assert not any(line.startswith("::error file=spoof.py") for line in annotations.splitlines())
    assert annotations.startswith("::error file=src/last.py,")
    assert "[bait](https://bad.example)" not in summary.read_text()
    assert len(summary.read_bytes()) <= 64 * 1024
    values = dict(line.split("=", 1) for line in output.read_text().splitlines())
    artifact = Path(values["report-path"])
    assert secret.encode() not in artifact.read_bytes() and secret not in annotations
    assert runner["LINK_RESERVATION"] not in annotations
    assert len(json.loads(artifact.read_bytes())["findings"]) == 81
    assert values["annotations-omitted"] == "31" and values["presentation-omitted"] == "true"
    assert values["decision"] == "drift"


@pytest.mark.parametrize("case", ["missing", "malformed", "mismatched", "oversized"])
def test_invalid_provider_process_fails_with_no_report_or_raw_diagnostics(tmp_path, runner, monkeypatch, capsys, case):
    import sys

    directory, output, summary = _paths(tmp_path)
    provider = tmp_path / "repository"
    provider.mkdir()
    globals_ = runner["main"].__globals__
    report = _raw(_report("drift-and-review"))
    result = (1, report)
    if case == "missing":
        result = (2, b"")
    elif case == "malformed":
        result = (0, b"::error::UNAPPROVED DIAGNOSTIC")
    elif case == "mismatched":
        result = (0, report)
    else:
        monkeypatch.setitem(globals_, "MAX_REPORT_BYTES", len(report) - 1)
    monkeypatch.setitem(globals_, "_capture", lambda *args, **kwargs: result)
    monkeypatch.setitem(globals_, "_installed_provider", lambda: None)
    monkeypatch.setitem(globals_, "_prepare_helpers", lambda *args: tmp_path)
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("RUNNER_TEMP", str(directory))
    monkeypatch.setenv("GITHUB_TOKEN", "UNAPPROVED CREDENTIAL")
    monkeypatch.setattr(sys, "argv", ["deliver.py", f"--repo={provider}", "--deadline=9999999999",
                                     *(f"--{key.replace('_', '-')}={value}" for key, value in BINDING.items())])
    assert runner["main"]() == 2
    values = dict(line.split("=", 1) for line in output.read_text().splitlines())
    assert values == {"decision": "incomplete", "reason": "invalid-report", "required-coverage-complete": "false",
                      "report-path": ""}
    assert not list(directory.iterdir())
    logs = capsys.readouterr()
    assert "UNAPPROVED" not in logs.out + logs.err + summary.read_text()


@pytest.mark.parametrize("case", ["valid", "missing", "wrong-status", "outside", "extra-file", "wrong-decision"])
def test_binder_publishes_only_a_complete_private_delivery_receipt(tmp_path, runner, monkeypatch, case):
    bind = runpy.run_path(str(ACTION / "bind.py"))
    outer, output, summary = _paths(tmp_path)
    private = tmp_path / "private"
    private.mkdir()
    monkeypatch.setenv("RUNNER_TEMP", str(outer))
    assert runner["_deliver"](_raw(_report("drift-and-review")), 1, BINDING, runner=private,
                              output=output, summary=summary) == 0
    values = dict(line.split("=", 1) for line in output.read_text().splitlines())
    original = Path(values["report-path"])
    status = 0
    if case == "missing":
        output.write_bytes(b"")
    elif case == "wrong-status":
        status = 2
    elif case == "outside":
        values["report-path"] = str(tmp_path / "other.json")
        output.write_text("".join(f"{key}={value}\n" for key, value in values.items()))
    elif case == "extra-file":
        (original.parent / "unapproved.txt").write_text("not a permitted artifact")
    elif case == "wrong-decision":
        original.write_bytes(_raw(_report("clean-with-size-hold")))
    if case != "valid":
        with pytest.raises(bind["Incomplete"]):
            bind["_delivery_receipt"](private, status, output, summary)
        assert not list(outer.iterdir())
        return
    published, markdown = bind["_delivery_receipt"](private, status, output, summary)
    path = Path(published["report-path"])
    assert path.parent.parent == outer.resolve() and list(path.parent.iterdir()) == [path]
    assert not original.exists() and markdown == summary.read_text()
