"""Drift consumes the trusted work plan and original static observations."""

from copy import deepcopy

import pytest

from llm_wiki_cli.api import _bounded_query_records
from llm_wiki_cli.services.data_flow import analyze_data_flow_detailed
from llm_wiki_cli.services.drift_evidence import (
    Collector, call_collector, call_evidence, discovery_evidence, display_counts,
    effect_collectors, effect_evidence, flow_display, lookup_evidence,
)
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report
from llm_wiki_cli.services.entrypoints import build_flow_detailed, get_detailed_entry_points
from llm_wiki_cli.services.extraction_service import build_extract_payload, resolve_call_observations
from llm_wiki_cli.services.flow_overview import select_flow_overview
from tests.test_drift_report import _example, _inputs, _reference_hash


def _inputs_with_plan(requests, *, required=True, findings=True):
    values = _inputs(_example("drift-and-review"))
    if not findings:
        values["findings"].clear()
    values["rules"]["api"]["collectors"] = [Collector("projection", "accounts.py").plan()]
    values["rules"]["flow"] = {
        "version": "1", "required": required, "collectors": [r.plan() for r in requests],
    }
    return values


def _extract(tmp_path, monkeypatch, source):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "app.py").write_text(source, encoding="utf-8")
    return build_extract_payload(".", deep=True, read_only=True, include_plugins=False)


@pytest.mark.parametrize("required, findings, complete, missing", [
    (True, True, 1, 2), (True, False, 0, 2), (False, True, 1, 1), (False, False, 0, 0),
])
def test_wide_trace_and_effect_beyond_summary(
    tmp_path, monkeypatch, required, findings, complete, missing,
):
    source = ('__all__ = ["root"]\ndef root():\n'
              + "".join(f"    leaf{i:02}()\n" for i in range(39))
              + "".join(f"def leaf{i:02}(): pass\n" for i in range(38))
              + "def leaf38(): print(1)\n")
    result = _extract(tmp_path, monkeypatch, source)
    capture = result.inventory_result
    assert capture is not None and capture.data_effect_observations is not None
    discovery = get_detailed_entry_points(capture.inventory, include_plugins=False)
    edges = resolve_call_observations(capture.inventory)["observations"]
    flow = build_flow_detailed(discovery["observations"][0]["entry"], edges)
    summary = result.payload["data_flow_details"]["flows"][0]
    assert len(flow["steps"]) == 41 and len(summary["steps"]) == 12
    assert summary["truncated"] is False and summary["coverage"]["steps"]["omitted"] == 29
    assert summary["boundaries"] == []
    detector = Collector("discovery", "head")
    trace = call_collector(discovery["observations"][0]["entry"], scope="head", requested=9, effective=6)
    effects = effect_collectors([flow], scope="head", kinds=["boundary_effects"],
                                requested=16, effective=8)
    values = _inputs_with_plan([trace, detector, *effects.values()],
                               required=required, findings=findings)
    values["coverage"].extend([discovery_evidence("flow", detector, discovery, scope="head"),
                               call_evidence("flow", trace, flow, scope="head")])
    base = deepcopy(values["coverage"])
    values["coverage"].extend(effect_evidence(
        "flow", effects, capture.inventory, capture.data_effect_observations, scope="head",
    ))
    responses = []
    for limit in (30, 2):
        overview = select_flow_overview(flow, [{}] * 40, limit=limit)
        values["display"] = flow_display(flow, summary, overview,
                                         requested_steps=48, requested_interactions=limit)
        report = build_drift_report(**values)
        validate_drift_report(report, trusted_rules=values["rules"])
        assert report["exit_code"] == complete
        assert report["display"]["diagram"]["omitted"] == 40 - limit
        assert report["display"]["steps"] == {
            "requested": 48, "limit": 12, "observed": 41, "emitted": 12, "omitted": 29,
        }
        assert sum(row["omitted"] for row in report["coverage"]) == 0
        responses.append(report)
    assert responses[0]["decision_digest"] == responses[1]["decision_digest"]
    tail = effects["app.py", "leaf38", "boundary_effects"].source
    row = next(row for row in values["coverage"] if row["source"] == tail)
    assert row["observed"] == row["emitted"] == 1
    # Loss at the report boundary despite many other complete rows for this rule.
    values["coverage"].remove(row)
    report = build_drift_report(**values)
    validate_drift_report(report, trusted_rules=values["rules"])
    assert report["exit_code"] == missing
    assert report["findings"] == responses[0]["findings"]
    gap, = [r for r in report["coverage"] if r["status"] != "complete"]
    assert gap["status"] == "unavailable" and gap["source"] == tail
    assert gap["limit"] == {"requested": 16, "effective": 8}
    assert gap["unknown"] and gap["observed"] is gap["omitted"] is None
    # Loss at the producer boundary, separately from a missing response row.
    for loss in ("callable", "kind", "value"):
        sidecar = deepcopy(capture.data_effect_observations)
        inventory = deepcopy(capture.inventory)
        owner = next(item for item in sidecar["callables"] if item["symbol"] == "leaf38")
        if loss == "callable":
            sidecar["callables"].remove(owner)
        elif loss == "kind":
            del owner["coverage"]["boundary_effects"]
        else:
            inventory["app.py"]["functions"][-1]["data_effects"].clear()
        values["coverage"] = base + effect_evidence("flow", effects, inventory, sidecar, scope="head")
        report = build_drift_report(**values)
        assert report["exit_code"] == missing and report["findings"] == responses[0]["findings"]
        gap, = [r for r in report["coverage"] if r["status"] != "complete"]
        assert gap["source"] == tail and gap["unknown"]
        assert gap["emitted"] == (0 if loss == "value" else 1)


@pytest.mark.parametrize("size", [7, 8, 9, 20])
def test_count_effect_loss_once_despite_repeated_calls_and_rendering(tmp_path, monkeypatch, size):
    source = ('__all__ = ["root"]\ndef root():\n    emit()\n    emit()\ndef emit():\n'
              + "".join(f"    print({i})\n" for i in range(size)))
    result = _extract(tmp_path, monkeypatch, source)
    capture = result.inventory_result
    assert capture is not None
    flow = build_flow_detailed(result.payload["entrypoints"][0],
                               resolve_call_observations(capture.inventory)["observations"])
    effects = effect_collectors([flow, flow], scope="base", kinds=["boundary_effects"],
                                requested=8, effective=8)
    values = _inputs_with_plan(effects.values(), findings=False)
    rows = effect_evidence("flow", effects, capture.inventory, capture.data_effect_observations, scope="base")
    assert len(rows) == 2 and sum(row["observed"] for row in rows) == size
    assert sum(row["omitted"] for row in rows) == max(0, size - 8)
    values["coverage"].extend(rows)
    assert build_drift_report(**values)["exit_code"] == (2 if size > 8 else 0)


@pytest.mark.parametrize("size", [99, 100, 101])
def test_discovery_precedes_extract_clipping(tmp_path, monkeypatch, size):
    names = [f"f{i:03}" for i in range(size)]
    result = _extract(tmp_path, monkeypatch, f"__all__ = {names!r}\n" +
                      "".join(f"def {name}(): pass\n" for name in names))
    assert result.inventory_result is not None
    discovery = get_detailed_entry_points(result.inventory_result.inventory, include_plugins=False)
    detector = Collector("discovery", "head")
    values = _inputs_with_plan([detector], findings=False)
    values["coverage"].append(discovery_evidence("flow", detector, discovery, scope="head"))
    details = result.payload["data_flow_details"]
    values["display"]["flows"] = display_counts(
        observed=details["coverage"]["observed"], emitted=len(details["flows"]),
        requested=200, effective=details["coverage"]["limit"],
    )
    report = build_drift_report(**values)
    assert report["exit_code"] == 0 and report["coverage"][-1]["emitted"] == size
    assert report["display"]["flows"]["omitted"] == max(0, size - 100)
    discovery["coverage"]["limitations"].append("plugin-entrypoint-detectors-failed")
    values["coverage"][-1] = discovery_evidence("flow", detector, discovery, scope="head")
    report = build_drift_report(**values)
    assert report["exit_code"] == 2 and report["coverage"][-1]["unknown"]


def test_trusted_plan_rejects_rehashed_narrower_roster_and_removed_response():
    calls = Collector("calls", "head", 6, 6)
    lookup = Collector("lookup", "head", 100, 20)
    values = _inputs_with_plan([lookup, calls], findings=False)
    values["coverage"].append(calls.row("flow", observed=1, emitted=1))
    original = deepcopy(values["rules"])
    document = build_drift_report(**values)
    assert document["exit_code"] == 2
    document["coverage"].pop()
    document.update(decision="clean", exit_code=0)
    document["decision_digest"] = _reference_hash({
        key: document[key] for key in ("schema_version", "comparison", "rules", "coverage",
                                       "findings", "limitations", "decision", "exit_code")
    })
    with pytest.raises(ValueError, match="Inconsistent"):
        validate_drift_report(document, trusted_rules=original)
    values["rules"]["flow"]["collectors"].pop(0)
    narrowed = build_drift_report(**values)
    assert narrowed["exit_code"] == 0
    with pytest.raises(ValueError, match="trusted collectors"):
        validate_drift_report(narrowed, trusted_rules=original)
    with pytest.raises(ValueError, match="trusted collectors"):
        validate_drift_report(_example("drift-and-review"), trusted_rules=original)


def test_lookup_budget_exclusion_and_unknown_totals_are_independent():
    lookup = Collector("lookup", "sections", 200, 2)
    budget = Collector("budget", "unvisited-owners", 20, 10)
    excluded = Collector("effects", "external", applicable=False)
    values = _inputs_with_plan([lookup, budget, excluded])
    records, bound = _bounded_query_records(({"id": i} for i in range(5)), limit=2)
    values["coverage"].extend([
        lookup_evidence("flow", lookup, records, bound, source="sections", continuation="offset=2"),
        budget.exhausted("flow", emitted=10),
        excluded.row("flow", observed=0, emitted=0, reason="External target"),
    ])
    report = build_drift_report(**values)
    assert report["exit_code"] == 2 and report["findings"]
    _, work, external, pages = report["coverage"]
    assert work["status"] == "partial" and work["unknown"] and work["omitted"] is None
    assert external["status"] == "inapplicable" and not external["unknown"]
    assert pages["omitted"] == 3 and pages["continuation"] == "offset=2"
    assert pages["limit"] == {"requested": 200, "effective": 2}
    with pytest.raises(ValueError, match="lookup"):
        lookup_evidence("flow", lookup, records[:-1], bound, source="sections")
    values["coverage"].reverse()
    values["rules"]["flow"]["collectors"].reverse()
    assert build_drift_report(**values) == report


@pytest.mark.parametrize("mutation", [
    lambda v: v["rules"]["api"].pop("collectors"),
    lambda v: v["rules"]["flow"]["collectors"].clear(),
    lambda v: v["rules"]["flow"]["collectors"].append(v["rules"]["flow"]["collectors"][0]),
    lambda v: v["coverage"][-1].update(origin="other"),
    lambda v: v["coverage"][-1].update(status="inapplicable", reason="Bypass"),
    lambda v: v["coverage"][-1].update(continuation="offset=2"),
    lambda v: v["coverage"][-1]["limit"].update(effective=5),
    lambda v: v["rules"]["flow"]["collectors"][0].update(applicable=1),
])
def test_plan_and_responses_must_agree(mutation):
    request = Collector("lookup", "pages", 100, 4)
    values = _inputs_with_plan([request])
    values["coverage"].append(request.row("flow", observed=0, emitted=0))
    mutation(values)
    with pytest.raises(ValueError):
        build_drift_report(**values)


@pytest.mark.parametrize("hops", [5, 6, 7, 9])
def test_depth_omissions_do_not_reappear_as_display_omissions(hops):
    def owner(i):
        return {"file": "app.py", "symbol": f"f{i}"}

    edges = [{"from": owner(i), "to": owner(i + 1), "kind": "internal"} for i in range(hops)]
    flow = build_flow_detailed(owner(0), edges)
    trace = call_collector(owner(0), scope="head", requested=9, effective=6)
    values = _inputs_with_plan([trace], findings=False)
    values["coverage"].append(call_evidence("flow", trace, flow, scope="head"))
    summary = analyze_data_flow_detailed({}, flow, edges)
    overview = select_flow_overview(flow, [{}] * (len(flow["steps"]) - 1))
    values["display"] = flow_display(flow, summary, overview, requested_steps=12, requested_interactions=30)
    report = build_drift_report(**values)
    assert report["coverage"][-1]["omitted"] == max(0, hops - 6)
    assert report["display"]["steps"]["omitted"] == 0
    assert report["exit_code"] == (2 if hops > 6 else 0)


def test_shared_owner_order_and_hidden_ninth_hop_cannot_claim_clean():
    def owner(name):
        return {"file": "app.py", "symbol": name}

    def edge(a, b):
        return {"from": owner(a), "to": owner(b), "kind": "internal"}

    def assess(edges):
        flow = build_flow_detailed(owner("f0"), edges)
        request = call_collector(owner("f0"), scope="head", requested=6, effective=6)
        values = _inputs_with_plan([request], findings=False)
        values["coverage"].append(call_evidence("flow", request, flow, scope="head"))
        return flow, build_drift_report(**values)

    chain = [edge(f"f{i}", f"f{i + 1}") for i in range(9)]
    before, initial = assess(chain)
    after, changed = assess([*chain[:-1], edge("f8", "changed")])
    assert before == after and initial["exit_code"] == changed["exit_code"] == 2
    direct = edge("f0", "f6")
    shared = [*chain[:6], edge("f6", "leaf")]
    long_first, gap = assess([*shared, direct])
    short_first, complete = assess([direct, *shared])
    assert "leaf" not in {step["symbol"] for step in long_first["steps"]}
    assert "leaf" in {step["symbol"] for step in short_first["steps"]}
    assert gap["exit_code"] == 2 and complete["exit_code"] == 0
    _, cycle = assess([edge("f0", "f1"), edge("f1", "f0")])
    assert cycle["coverage"][-1]["observed"] == 3 and cycle["exit_code"] == 0
    _, uncertain = assess([dict(edge("f0", "unknown"), kind="unresolved")])
    assert uncertain["exit_code"] == 2 and uncertain["coverage"][-1]["omitted"] == 0


def test_planned_projection_exclusion_cannot_be_hidden_by_missing_evidence():
    values = _inputs_with_plan([Collector("calls", "head", 6, 6)])
    values["rules"]["api"]["collectors"][0]["applicable"] = False
    values["coverage"].clear()
    with pytest.raises(ValueError, match="inapplicable"):
        build_drift_report(**values)


def test_each_call_response_must_match_its_preplanned_root_and_endpoint(tmp_path, monkeypatch):
    source = '__all__ = ["alpha", "beta"]\ndef alpha(): return 1\ndef beta(): unbound()\n'
    result = _extract(tmp_path, monkeypatch, source)
    capture = result.inventory_result
    assert capture is not None
    roots = get_detailed_entry_points(capture.inventory, include_plugins=False)
    entries = {item["entry"]["symbol"]: item["entry"] for item in roots["observations"]}
    alpha, beta = [call_collector(entries[name], scope="head", requested=6, effective=6)
                   for name in ("alpha", "beta")]
    values = _inputs_with_plan([alpha, beta], findings=False)
    trusted = deepcopy(values["rules"])
    edges = resolve_call_observations(capture.inventory)["observations"]
    first = build_flow_detailed(entries["alpha"], edges)
    second = build_flow_detailed(entries["beta"], edges)
    values["coverage"].append(call_evidence("flow", alpha, first, scope="head"))
    assert values["coverage"][-1]["status"] == "complete"
    assert build_drift_report(**values)["exit_code"] == 2  # Absent beta
    values["coverage"].append(call_evidence("flow", beta, second, scope="head"))
    assert values["coverage"][-1]["status"] == "partial"
    assert build_drift_report(**values)["exit_code"] == 2

    other_file = build_flow_detailed(dict(entries["beta"], file="other.py"), [])
    other_id = build_flow_detailed(dict(entries["beta"], id="api-other"), [])
    for response, scope in (
        (first, "head"), (dict(first, entry=second["entry"]), "head"),
        (other_file, "head"), (other_id, "head"), (build_flow_detailed(entries["beta"], []), "base"),
    ):
        values["coverage"][-1] = call_evidence("flow", beta, response, scope=scope)
        report = build_drift_report(**values)
        validate_drift_report(report, trusted_rules=trusted)
        assert report["exit_code"] == 2
        gap, = [row for row in report["coverage"] if row["status"] != "complete"]
        assert gap["status"] == "unavailable" and gap["source"] == beta.source
        assert gap["observed"] is None and gap["emitted"] == 0


def test_other_stages_do_not_relabel_foreign_evidence(tmp_path, monkeypatch):
    result = _extract(tmp_path, monkeypatch, '__all__ = ["handle"]\ndef handle(): return 1\n')
    capture = result.inventory_result
    assert capture is not None and capture.data_effect_observations is not None
    roots = get_detailed_entry_points(capture.inventory, include_plugins=False)
    discovery = Collector("discovery", "head")
    assert discovery_evidence("flow", discovery, roots, scope="base")["status"] == "unavailable"
    flow = build_flow_detailed(roots["observations"][0]["entry"], [])
    effects = effect_collectors([flow], scope="head", kinds=["returns"], requested=8, effective=8)
    request, = effects.values()
    sidecar = capture.data_effect_observations
    changed = deepcopy(sidecar)
    changed["callables"][0]["line"] += 1
    for requests, observations, scope in (
        (effects, sidecar, "base"), (effects, changed, "head"),
        ({("app.py", "handle", "reads"): request}, sidecar, "head"),
    ):
        row, = effect_evidence("flow", requests, capture.inventory, observations, scope=scope)
        assert row["source"] == request.source and row["status"] == "unavailable"
    records, bound = _bounded_query_records([{"id": 0}], limit=2)
    lookup = Collector("lookup", "head/pages", 2, 2)
    row = lookup_evidence("flow", lookup, records, bound, source="head/sections")
    assert row["status"] == "unavailable"
