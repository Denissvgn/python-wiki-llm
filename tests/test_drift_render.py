"""Drift delivery preserves verdicts and separates presentation limits."""

from copy import deepcopy
import json
from pathlib import Path
import re

import pytest

from llm_wiki_cli.services.drift_render import render_drift_reports
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report
from llm_wiki_engine.redaction import REDACTED_CREDENTIAL
from tests.test_drift_report import _example, _inputs


def test_source_preview_does_not_request_restoring_access_to_an_unchecked_wiki():
    inputs = _inputs(_example("clean-with-size-hold"))
    inputs["comparison"].update(mode="source-only", baseline="unavailable")
    inputs["writer"] = {"disposition": "not-evaluated", "reasons": []}
    report = build_drift_report(**inputs)
    rendered = render_drift_reports(report)
    assert rendered.exit_code == 2
    assert json.loads(rendered.json)["decision_digest"] == report["decision_digest"]
    for text in (rendered.markdown, rendered.annotations):
        assert "Run sync --check against the committed wiki" in text
        assert "Restore access" not in text


def test_missing_historical_baseline_does_not_request_a_second_bootstrap():
    inputs = _inputs(_example("drift-and-review"))
    inputs["comparison"]["baseline"] = "missing"
    report = build_drift_report(**inputs)
    rendered = render_drift_reports(report)
    assert rendered.exit_code == 2
    assert json.loads(rendered.json)["decision_digest"] == report["decision_digest"]
    for text in (rendered.markdown, rendered.annotations):
        assert "base commit" in text
        assert "Bootstrap the wiki" not in text


@pytest.mark.parametrize(
    "name, decision, code",
    [
        ("clean-with-size-hold", "clean", 0),
        ("no-wiki", "incomplete", 2),
        ("stale-baseline", "incomplete", 2),
        ("drift-and-review", "drift", 1),
        ("required-gap-and-proven-drift", "incomplete", 2),
        ("optional-gap-and-review", "clean", 0),
        ("complete-trace-clipped-display", "clean", 0),
        ("missing-effect-response", "incomplete", 2),
    ],
)
def test_all_formats_project_the_frozen_decision_and_evidence(name, decision, code):
    report = _example(name)
    before = deepcopy(report)
    rendered = render_drift_reports(report)
    assert rendered == render_drift_reports(report)
    assert (rendered.decision, rendered.exit_code) == (decision, code)
    payload = json.loads(rendered.json)
    validate_drift_report(payload)
    assert payload["display"].items() >= report["display"].items()
    assert {**payload, "display": report["display"]} == before == report
    for human in (rendered.markdown, rendered.annotations):
        assert f"Decision: {decision}. Exit: {code}." in human
        assert f"Mode: {report['comparison']['mode']}." in human
        assert f"Baseline: {report['comparison']['baseline']}." in human
    if name == "no-wiki":
        assert "Bootstrap the wiki only if it has not been initialized" in rendered.markdown
        assert rendered.annotations.startswith("::warning title=LLM Wiki drift baseline::")
    if name == "clean-with-size-hold":
        assert "Writer disposition: hold." in rendered.markdown
    if name == "complete-trace-clipped-display":
        assert "Presentation omissions (diagram): 10." in rendered.markdown
    if name in {"missing-effect-response", "required-gap-and-proven-drift"}:
        assert rendered.markdown.index("Required coverage gaps") < rendered.markdown.index("Findings")
        recovery = next(row["recovery"] for row in report["coverage"]
                        if row["status"] in {"unavailable", "partial"})
        assert recovery.removesuffix(".") in rendered.markdown.split("## Required coverage gaps", 1)[1]
        assert rendered.annotations.startswith("::warning title=LLM Wiki drift required coverage::")


def _many_findings(*, size):
    values = _inputs(_example("drift-and-review"))
    later_failure = deepcopy(values["findings"][1])
    later_failure.update(entity="zzzz_only_failure", source="last.py")
    template = values["findings"][0]
    values["findings"] = [dict(template, entity=f"case_{index:03d}", kind="review")
                          for index in range(size)]
    return values, later_failure


def test_last_required_violation_survives_fifty_annotation_limit():
    values, later_failure = _many_findings(size=50)
    for row in values["findings"]:
        row["rule"] = later_failure["rule"]
    report = build_drift_report(**{**values, "findings": [*values["findings"], later_failure]})
    assert report["findings"][-1]["source"] == "last.py"
    rendered = render_drift_reports(report)
    payload = json.loads(rendered.json)
    assert payload["findings"] == report["findings"]
    assert rendered.exit_code == payload["exit_code"] == 1
    assert len(re.findall(r"^::", rendered.annotations, re.MULTILINE)) == 50
    assert rendered.annotations.startswith("::error file=src/last.py,")
    assert payload["display"]["drift-annotations"] == {
        "observed": 51, "emitted": 50, "omitted": 1, "limit": 50,
    }
    for text in (rendered.markdown, rendered.annotations):
        assert "Annotations shown: 50, omitted: 1." in text


def test_unicode_byte_ceiling_and_finding_omissions_are_independent():
    values, later_failure = _many_findings(size=80)
    for row in values["findings"]:
        row.update(before="é" * 290, after="🪴" * 153,
                   reason="改" * 211, repair="調" * 211)
    report = build_drift_report(**{**values, "findings": [*values["findings"], later_failure]})
    rendered = render_drift_reports(report)
    payload = json.loads(rendered.json)
    shown = payload["display"]["drift-markdown-findings"]["emitted"]
    encoded = rendered.markdown.encode("utf-8")
    assert 60 * 1024 <= len(encoded) <= 64 * 1024
    assert "�" not in rendered.markdown
    assert 0 < shown < 50
    assert f"Findings shown: {shown}, omitted: {81 - shown}." in rendered.markdown
    assert "Annotations shown: 50, omitted: 31." in rendered.markdown
    assert payload["findings"] == report["findings"]
    validate_drift_report(payload)
    assert render_drift_reports(payload) == rendered


def test_fake_markdown_and_workflow_commands_remain_text():
    values = _inputs(_example("drift-and-review"))
    unsafe = "[bait](https://bad.example) <img> ~~strike~~ `code` | @someone #33"
    values["findings"][1].update(
        source="source%,x.py",
        reason=f"{unsafe}\r\n::error file=spoof.py::injected\u0085next\u0007\u202e",
        repair="Visit www.bad.example",
    )
    values["findings"][1]["target"]["section"] = unsafe
    report = build_drift_report(**values)
    rendered = render_drift_reports(report, json_report_path="output)/(injected)#report.json")
    assert unsafe not in rendered.markdown
    assert "[bait](" not in rendered.markdown
    assert "<img>" not in rendered.markdown
    assert "www.bad.example" not in rendered.markdown
    assert "&#91;bait&#93;&#40;https&#58;" in rendered.markdown
    assert "[Full drift JSON](./output%29/%28injected%29%23report.json)" in rendered.markdown
    assert "file=src/source%25%2Cx.py,title=" in rendered.annotations
    assert "%0D%0A::error file=spoof.py::injected\\u0085next\\u0007\\u202e" in rendered.annotations
    assert len(rendered.annotations.splitlines()) == 4
    assert json.loads(rendered.json)["findings"] == report["findings"]


def test_annotation_message_is_bounded_after_command_encoding():
    values = _inputs(_example("drift-and-review"))
    values["findings"][1].update(before="🪴" * 100, after="%" * 2000)
    rendered = render_drift_reports(build_drift_report(**values))
    annotation = rendered.annotations.splitlines()[0]
    text = annotation.split("::", 2)[2]
    assert len(text.encode("utf-8")) <= 2048
    assert "�" not in text
    assert text.endswith("… [see full drift JSON]")
    assert not re.search(r"%(?:[0-9A-F]?(?=…)|[^0-9A-F])", text)


def test_redaction_is_shared_and_keeps_distinct_facts_and_paths():
    values = _inputs(_example("required-gap-and-proven-drift"))
    first_token, second_token = ("ghp_" + part * 36 for part in ("A", "B"))
    path = f"{first_token}.py"
    original = deepcopy(values["findings"][0])
    original.update(source=path, before=f"password={first_token}", after=f"password={second_token}")
    other = {**original, "before": f"password={second_token}"}
    values["findings"] = [original, other]
    values["comparison"]["provider"] = f"caller-{first_token}"
    values["comparison"]["helpers"][second_token] = values["comparison"]["scope_digest"]
    values["runtime"]["delivery_id"] = first_token
    values["coverage"][-1]["recovery"] = f"Retry without Basic {second_token}"
    report = build_drift_report(**values)
    before = deepcopy(report)
    rendered = render_drift_reports(report)
    assert report == before
    for surface in (rendered.json, rendered.markdown, rendered.annotations):
        assert first_token not in surface and second_token not in surface
        assert "REDACTED" in surface
    payload = json.loads(rendered.json)
    assert len(payload["findings"]) == 2
    assert len({row["id"] for row in payload["findings"]}) == 2
    assert payload["decision_digest"] != report["decision_digest"]
    assert "file=" not in rendered.annotations
    assert (payload["decision"], payload["exit_code"]) == (report["decision"], report["exit_code"])
    validate_drift_report(payload)
    assert render_drift_reports(payload) == rendered


@pytest.mark.parametrize("surface", ["runtime", "display"])
@pytest.mark.parametrize("value", [REDACTED_CREDENTIAL, "ghp_" + "A" * 32])
def test_supplementary_redaction_cannot_change_decision_aliases(surface, value):
    values = _inputs(_example("drift-and-review"))
    credential = "ghp_" + "H" * 32
    values["findings"][0]["before"] = credential
    values["runtime"]["delivery_id"] = "run"
    original = build_drift_report(**values)
    if surface == "runtime":
        values["runtime"]["delivery_id"] = value
    else:
        values["display"][value] = {"observed": 1, "emitted": 1, "omitted": 0, "limit": 1}
    changed = build_drift_report(**values)
    assert original["decision_digest"] == changed["decision_digest"]

    before = json.loads(render_drift_reports(original).json)
    rendered = render_drift_reports(changed)
    after = json.loads(rendered.json)
    assert before["decision_digest"] == after["decision_digest"]
    assert before["findings"] == after["findings"]
    assert credential not in rendered.json
    if value != REDACTED_CREDENTIAL:
        assert value not in rendered.json
    validate_drift_report(after)


@pytest.mark.parametrize("surface", ["writer", "fallbacks"])
def test_metadata_only_redaction_canonicalizes_label_order(surface):
    values = _inputs(_example("drift-and-review"))
    credential = "ghp_" + "H" * 32
    labels = ["aaa", credential]
    if surface == "writer":
        values["writer"]["reasons"] = labels
    else:
        values["fallbacks"] = labels
    report = build_drift_report(**values)
    before = deepcopy(report)

    rendered = render_drift_reports(report)
    payload = json.loads(rendered.json)
    redacted_labels = payload["writer"]["reasons"] if surface == "writer" else payload["fallbacks"]
    assert redacted_labels == [REDACTED_CREDENTIAL, "aaa"]
    assert report == before
    assert payload["findings"] == report["findings"]
    assert payload["decision_digest"] == report["decision_digest"]
    assert render_drift_reports(payload) == rendered
    validate_drift_report(payload)


def test_invalid_report_is_rejected_before_rendering():
    document = _example("required-gap-and-proven-drift")
    document.update(decision="clean", exit_code=0)
    with pytest.raises(ValueError, match="Invalid drift report"):
        render_drift_reports(document)


@pytest.mark.parametrize("path", ["https://example.com/report.json", "../drift.json", "x\ny.json"])
def test_artifact_links_require_a_portable_relative_path(path):
    with pytest.raises(ValueError):
        render_drift_reports(_example("drift-and-review"), json_report_path=path)


@pytest.mark.parametrize("path_type", [str, Path])
def test_credential_bearing_artifact_paths_are_rejected_without_disclosure(path_type):
    credential = "ghp_" + "Z" * 30
    with pytest.raises(ValueError, match="^Invalid drift JSON artifact path$"):
        render_drift_reports(
            _example("drift-and-review"),
            json_report_path=path_type(f"reports/{credential}/drift.json"),
        )


@pytest.mark.parametrize("ownership, source, target, expected", [
    ("generated", "index.md", "index.md", "wiki/index.md"),
    ("generated", "dependencies.md", "dependencies.md", "wiki/dependencies.md"),
    ("generated", "app.py", "modules/app.md", "src/app.py"),
    ("source-only", "app.py", "app.py", "src/app.py"),
    ("team", ".llm-wiki/team.json", ".llm-wiki/team.json", ".llm-wiki/team.json"),
])
def test_annotation_uses_the_root_of_the_reported_location(ownership, source, target, expected):
    values = _inputs(_example("drift-and-review"))
    row = values["findings"][0]
    row.update(source=source, ownership=ownership)
    row["target"]["path"] = target
    report = build_drift_report(**values)
    rendered = render_drift_reports(report)
    assert f"file={expected},title=" in rendered.annotations
    assert json.loads(rendered.json)["decision_digest"] == report["decision_digest"]

@pytest.mark.parametrize("owner", ["team", "generated", "docs"])
def test_narrative_owner_cannot_override_source_location(owner):
    values = _inputs(_example("drift-and-review"))
    values["rules"]["narrative"] = {"version": "1", "required": False}
    values["coverage"].append({**values["coverage"][0], "rule": "narrative"})
    # A narrative may use a reserved-looking owner name. Even identical
    # source and target paths must resolve relative to the source root.
    finding = values["findings"][0]
    finding.update(rule="narrative", source="reader.py", ownership=owner)
    finding["target"]["path"] = "reader.py" if owner == "generated" else "guides/operator.md"
    report = build_drift_report(**values)
    rendered = render_drift_reports(report)
    assert "file=src/reader.py,title=" in rendered.annotations
    assert json.loads(rendered.json)["decision_digest"] == report["decision_digest"]
