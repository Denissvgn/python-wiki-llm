"""Public drift examples, semantic invariants and isolation from legacy reports."""

from copy import deepcopy
from hashlib import sha256
from importlib import resources
import json

import pytest

from llm_wiki_cli.services import ci_report, impact
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report


def _example(name):
    resource = resources.files("llm_wiki_cli.schemas").joinpath(
        "conformance", "llm-wiki-drift-v1.cases.json"
    )
    cases = json.loads(resource.read_text(encoding="utf-8"))["cases"]
    return next(case["document"] for case in cases if case["name"] == name)


def _inputs(document):
    values = deepcopy(document)
    for field in ("schema_version", "decision", "exit_code", "decision_digest"):
        del values[field]
    for row in values["findings"]:
        del row["id"]
    return values


def _reference_hash(value):
    raw = json.dumps(value, separators=(",", ":"), ensure_ascii=False, sort_keys=True)
    return "sha256:" + sha256(raw.encode("utf-8")).hexdigest()


@pytest.mark.parametrize("name", [
    "clean-with-size-hold", "no-wiki", "stale-baseline", "drift-and-review",
    "required-gap-and-proven-drift", "optional-gap-and-review",
    "complete-trace-clipped-display", "missing-effect-response",
])
def test_frozen_examples_reproduce_with_independent_hashes(name):
    expected = _example(name)
    for finding in expected["findings"]:
        assert finding["id"] == _reference_hash({
            key: finding[key] for key in ("rule", "entity", "before", "after", "target")
        })
    assert expected["decision_digest"] == _reference_hash({
        key: expected[key] for key in ("schema_version", "comparison", "rules", "coverage",
                                       "findings", "limitations", "decision", "exit_code")
    })
    values = _inputs(expected)
    values["findings"].reverse()
    values["coverage"].reverse()
    values["rules"] = dict(reversed(list(values["rules"].items())))
    before = deepcopy(values)
    assert build_drift_report(**values) == expected
    assert values == before


def test_decision_is_independent_of_runtime_display_writer_and_fallbacks():
    expected = _example("drift-and-review")
    values = _inputs(expected)
    values.update(
        runtime={"elapsed_ms": 5000, "cache_hits": 0, "delivery_id": "retry"},
        writer={"disposition": "hold", "reasons": ["large-refresh"]},
        display={"diagram": {"observed": 41, "emitted": 30, "omitted": 11, "limit": 30}},
        fallbacks=["cache-miss-full-recompute"],
    )
    result = build_drift_report(**values)
    for field in ("decision_digest", "decision", "exit_code", "findings", "coverage"):
        assert result[field] == expected[field]
    validate_drift_report(result)


def test_only_the_changed_fact_gets_a_new_identity():
    expected = _example("drift-and-review")
    values = _inputs(expected)
    values["findings"][1]["after"] = "lookup(id, currency)"
    changed = build_drift_report(**values)
    assert changed["decision_digest"] != expected["decision_digest"]
    assert changed["findings"][0] == expected["findings"][0]
    assert changed["findings"][1]["id"] != expected["findings"][1]["id"]
    values["comparison"]["policy_digest"] = _reference_hash("another accepted policy")
    rebound = build_drift_report(**values)
    assert rebound["findings"] == changed["findings"]
    assert rebound["decision_digest"] != changed["decision_digest"]


@pytest.mark.parametrize("required, code", [(True, 2), (False, 1)])
def test_missing_rule_response_preserves_proven_findings(required, code):
    expected = _example("required-gap-and-proven-drift")
    values = _inputs(expected)
    values["coverage"].pop()
    values["rules"]["flow"]["required"] = required
    result = build_drift_report(**values)
    assert result["exit_code"] == code
    assert result["findings"] == expected["findings"]
    gap = result["coverage"][-1]
    assert gap["status"] == "unavailable" and gap["unknown"] is True
    assert gap["observed"] is gap["omitted"] is None
    assert gap["reason"] and gap["recovery"]
    validate_drift_report(result)


@pytest.mark.parametrize("scope", ["whole-rule", "matching-projection", "reviewer-example"])
def test_inapplicable_evidence_cannot_support_a_finding_even_after_rehashing(scope):
    document = _example("drift-and-review")
    row = document["coverage"][0]
    if scope == "whole-rule":
        row.update(origin="analysis", source="scope")
    elif scope == "matching-projection":
        document["coverage"].append(dict(row, source="other.py"))
        document["coverage"].insert(0, dict(row, origin="extraction"))
    row.update(status="inapplicable", observed=0, emitted=0, reason="No rules apply to this source")
    document["decision_digest"] = _reference_hash({
        key: document[key] for key in ("schema_version", "comparison", "rules", "coverage",
                                       "findings", "limitations", "decision", "exit_code")
    })
    with pytest.raises(ValueError, match="inapplicable"):
        build_drift_report(**_inputs(document))
    with pytest.raises(ValueError, match="inapplicable"):
        validate_drift_report(document)


@pytest.mark.parametrize("origin, source", [("effects", "accounts.py"), ("projection", "other.py")])
def test_unrelated_inapplicable_scope_preserves_findings(origin, source):
    document = _example("drift-and-review")
    values = _inputs(document)
    values["coverage"].append(dict(
        values["coverage"][0], origin=origin, source=source, status="inapplicable",
        observed=0, emitted=0, reason="Outside the selected scope",
    ))
    result = build_drift_report(**values)
    assert result["exit_code"] == 1
    assert result["findings"] == document["findings"]
    validate_drift_report(result)


@pytest.mark.parametrize("status", ["partial", "unavailable"])
def test_incomplete_matching_scope_retains_known_findings(status):
    document = _example("drift-and-review")
    values = _inputs(document)
    values["coverage"][0].update(
        status=status, observed=None, emitted=0 if status == "unavailable" else 2,
        omitted=None, unknown=True, reason="Interrupted read", recovery="Repeat the read",
    )
    result = build_drift_report(**values)
    assert result["exit_code"] == 2
    assert result["findings"] == document["findings"]
    validate_drift_report(result)


@pytest.mark.parametrize("kind, required, code", [
    ("policy", True, 1), ("review", True, 0), ("base-debt", True, 0),
    ("structural", False, 0), ("structural", True, 1),
])
def test_only_required_unresolved_violations_block(kind, required, code):
    values = _inputs(_example("drift-and-review"))
    values["rules"]["api"]["required"] = required
    values["findings"][1]["kind"] = kind
    assert build_drift_report(**values)["exit_code"] == code


@pytest.mark.parametrize("baseline", ["missing", "stale", "unsafe", "incompatible", "unavailable"])
def test_baseline_failure_precedes_structural_drift(baseline):
    values = _inputs(_example("drift-and-review"))
    values["comparison"]["baseline"] = baseline
    result = build_drift_report(**values)
    assert (result["decision"], result["exit_code"]) == ("incomplete", 2)
    assert len(result["findings"]) == 2


@pytest.mark.parametrize("mutation", [
    lambda d: d.update(exit_code=True),
    lambda d: d.update(decision_digest="sha256:" + "f" * 64),
    lambda d: d.update(bogus="extension"),
    lambda d: d["rules"].clear(),
    lambda d: d["coverage"].clear(),
    lambda d: d["findings"].reverse(),
    lambda d: d["findings"].append(d["findings"][0]),
    lambda d: d["coverage"].append(d["coverage"][0]),
    lambda d: d["coverage"][0].update(emitted=True),
    lambda d: d["coverage"][0].update(emitted=1, omitted=1),
    lambda d: d["coverage"][0].update(unknown=True),
    lambda d: d["findings"][1].update(actual_digest=d["findings"][1]["expected_digest"]),
    lambda d: d["findings"][1]["target"].update(path="../escape.md"),
    lambda d: d["comparison"].update(source_root="/tmp"),
    lambda d: d["comparison"].update(base_sha="1" * 64),
    lambda d: d["display"]["annotations"].update(omitted=0),
])
def test_malformed_or_noncanonical_reports_fail_closed(mutation):
    document = _example("drift-and-review")
    mutation(document)
    with pytest.raises(ValueError):
        validate_drift_report(document)


@pytest.mark.parametrize("disposition", ["draft", "eligible"])
def test_required_gap_precludes_write_eligibility(disposition):
    values = _inputs(_example("required-gap-and-proven-drift"))
    values["writer"]["disposition"] = disposition
    with pytest.raises(ValueError, match="Incomplete write evidence"):
        build_drift_report(**values)


def test_legacy_advisory_and_integrity_reports_keep_their_contracts(tmp_path, monkeypatch):
    from tests.test_health_details import _ci, _report

    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src/app.py").write_text("def run(): pass\n", encoding="utf-8")
    advisory = impact.build_impact(
        src_dir="src", wiki_dir="wiki", changes={"mode": "paths", "paths": ["app.py"]}
    )
    assert advisory["schema_version"] == "llm-wiki-impact/v1" and advisory["advisory"]
    with pytest.raises(ValueError):
        validate_drift_report(advisory)
    lint = _report(tmp_path / "wiki")
    for version in ("v1", "v2", "v3", "v4"):
        integrity = _ci(lint, schema=version)
        assert integrity["schema_version"] == f"llm-wiki-ci-check/{version}"
        ci_report.validate_ci_check_payload(integrity, cli_exit=0)
        with pytest.raises(ValueError):
            validate_drift_report(integrity)
    with pytest.raises(ci_report.CiCheckReportError):
        ci_report.validate_ci_check_payload(_example("clean-with-size-hold"), cli_exit=0)
