"""Opt-in call inspection is independent of the legacy trace and data summary."""

from dataclasses import replace
from typing import Any

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import flow_inspection as inspection
from llm_wiki_cli.services.analysis_capture import _issued
from llm_wiki_cli.services.extraction_service import InventoryResult
from llm_wiki_cli.services.flow_inspection import FlowInspectionProfile
from llm_wiki_engine.canonical_json import compact_bytes


def _service(root, text, limit=100):
    (root / "app.py").write_text('__all__ = ["run"]\n' + text, encoding="utf-8")
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(root)
        return api.build_documentation_query_service(src_dir=".", wiki_dir="wiki", limit=limit)


def _chain(hops, leaf="leaf"):
    names = ["run", *(f"f{i}" for i in range(1, hops)), leaf]
    return "".join(f"def {left}(): {right}()\n" for left, right in zip(names, names[1:])) + f"def {leaf}(): pass\n"


def _collect(job, value="app.py:run"):
    rows = []
    cursor = None
    used = set()
    while True:
        response = job.page(value, continuation=cursor)
        steps = response["steps"]
        assert len(steps) <= response["effective"]["page_rows"]
        assert len(compact_bytes(steps)) <= response["effective"]["page_bytes"]
        rows.extend(steps)
        assert response["coverage"]["emitted"] == len(rows)
        cursor = response["continuation"]
        if cursor is None:
            return rows, response
        assert steps and cursor not in used
        assert response["coverage"]["observed"] is None
        used.add(cursor)


@pytest.mark.parametrize("hops", [5, 6, 7, 9])
def test_root_relative_hops_and_legacy_compatibility(tmp_path, hops):
    service = _service(tmp_path, _chain(hops))
    legacy = service.flow_segment("app.py:run")
    assert len(legacy["steps"]) == min(hops, 6) + 1
    limited, result = _collect(service.flow_inspection(profile=FlowInspectionProfile(max_hops=6)))
    assert [s["symbol"] for s in limited] == [s["symbol"] for s in legacy["steps"]]
    assert bool(result["coverage"]["gaps"]) == (hops > 6)
    rows, result = _collect(service.flow_inspection(profile=FlowInspectionProfile(page_rows=2)))
    assert [s["depth"] for s in rows] == list(range(hops + 1))
    assert rows[-1]["symbol"] == "leaf"
    assert result["coverage"]["observed"] == hops + 1
    assert result["coverage"]["runtime_completeness"] is False
    assert result["coverage"]["effects"] == "not-evaluated"
    assert service.flow_segment("app.py:run") == legacy
    if hops == 9:
        fresh = _service(tmp_path, _chain(hops, "changed"))
        assert fresh.flow_for_entrypoint("run")["flow"] == service.flow_for_entrypoint("run")["flow"]
        changed, end = _collect(fresh.flow_inspection(profile=FlowInspectionProfile()))
        assert changed[-1]["symbol"] == "changed"
        assert result["observations_digest"] != end["observations_digest"]


@pytest.mark.parametrize("calls", ["a(); shared(); shared()", "shared(); shared(); a()"])
def test_shorter_path_diamond_cycle_and_occurrences(tmp_path, calls):
    service = _service(tmp_path, (
        f"def run(): {calls}\ndef a(): b()\ndef b(): c()\ndef c(): d()\n"
        "def d(): e()\ndef e(): shared()\ndef shared(): leaf()\ndef leaf(): run()\n"
    ))
    profile = FlowInspectionProfile(max_hops=6)
    direct, end = _collect(service.flow_inspection(profile=profile))
    paged, last = _collect(service.flow_inspection(profile=replace(profile, page_rows=1)))
    assert direct == paged and last["observations_digest"] == end["observations_digest"]
    assert last["basis"] != end["basis"]
    assert last["coverage"]["observed"] == 11
    assert [s["depth"] for s in direct if s["symbol"] == "leaf"] == [2]
    assert [s["depth"] for s in direct if s["symbol"] == "shared"] == [1, 1, 6]
    assert [s["depth"] for s in direct if s["symbol"] == "run"] == [0, 3]


def test_wide_results_and_identical_sites_survive_byte_and_row_paging(tmp_path):
    source = "def run(): " + "first(); " * 39 + "last()\ndef first(): pass\ndef last(): print(42)\n"
    service = _service(tmp_path, source)
    assert len(service.data_flow_for_entrypoint("run")["data_flow"]["steps"]) == 12
    profile = FlowInspectionProfile()
    direct, end = _collect(service.flow_inspection(profile=profile))
    rows, last = _collect(service.flow_inspection(profile=replace(profile, page_rows=3, page_bytes=1024)))
    assert rows == direct and end["observations_digest"] == last["observations_digest"]
    assert len(rows) == 42 and rows[-1]["kind"] == "external"
    assert [s["occurrence"] for s in rows[1:41]] == list(range(1, 41))
    assert last["coverage"]["effects"] == "not-evaluated"
    assert last["work"]["edges"] == 41


def test_strict_continuation_and_shared_index(tmp_path, monkeypatch):
    service = _service(tmp_path, _chain(9))
    profile = FlowInspectionProfile(page_rows=1)
    job = service.flow_inspection(profile=profile)
    first = job.page("app.py:run")
    cursor = first["continuation"]
    assert cursor
    other = service.flow_inspection(profile=profile)
    assert other.page("app.py:run") == first
    with pytest.raises(ValueError, match="continuation"):
        job.page("app.py:f1", continuation=cursor)
    invalid_tokens: list[Any] = ["", "invented", True, 1, cursor + "x"]
    for invalid in invalid_tokens:
        with pytest.raises(ValueError, match="continuation"):
            job.page("app.py:run", continuation=invalid)
    second = job.page("app.py:run", continuation=cursor)
    assert second["continuation"] != cursor
    with pytest.raises(ValueError, match="continuation"):
        job.page("app.py:run", continuation=cursor)
    # A new root invalidates the previous walk, even if it is the same root.
    again = job.page("app.py:run")
    assert again["continuation"] != cursor
    with pytest.raises(ValueError, match="continuation"):
        job.page("app.py:run", continuation=second["continuation"])
    # The job owns the snapshot. No repeated inventory or graph reads.
    service.call_edges.clear()
    service.inventory.clear()
    monkeypatch.setattr(inspection, "build_flow_context", lambda *_: pytest.fail("rebuilt adjacency"))
    rows, result = _collect(job, "app.py:f1")
    assert len(rows) == 9 and result["basis"] == first["basis"]
    with pytest.raises(ValueError, match="continuation"):
        job.page("app.py:run", continuation=again["continuation"])


@pytest.mark.parametrize("change", ["source", "helper", "producer", "depth", "limit", "bytes", "selection"])
def test_cursor_rejected_even_at_same_offset_on_different_capture(tmp_path, change):
    source = _chain(9)
    profile = FlowInspectionProfile(page_rows=1)
    old = _service(tmp_path, source).flow_inspection(profile=profile).page("app.py:run")
    fresh = _service(tmp_path, source + ("# same graph\n" if change == "source" else ""),
                     limit=50 if change == "limit" else 100)
    receipt = fresh.inventory_result
    assert isinstance(receipt, InventoryResult) and receipt.source_snapshot is not None
    assert receipt.analysis_components is not None
    assert fresh.flow_inspection_binding is not None
    if change == "helper":
        components = dict(receipt.analysis_components)
        name = "llm-wiki/extractor/python"
        components[name] = {**components[name], "runtime": "sha256:" + "1" * 64}
        fresh.inventory_result = replace(receipt, analysis_components=_issued(components))
    if change == "producer":
        fresh.flow_inspection_binding = {**fresh.flow_inspection_binding, "flow_inspection.py": "sha256:" + "2" * 64}
    if change == "selection":
        fresh.inventory_result = replace(receipt, source_snapshot=replace(
            receipt.source_snapshot, only_files=frozenset({"app.py"})))
    if change == "depth":
        profile = replace(profile, max_hops=11)
    if change == "bytes":
        profile = replace(profile, page_bytes=12000)
    job = fresh.flow_inspection(profile=profile)
    assert job.page("app.py:run")["basis"] != old["basis"]
    with pytest.raises(ValueError, match="continuation"):
        job.page("app.py:run", continuation=old["continuation"])


def test_single_oversize_step_is_terminal_without_futile_cursor(tmp_path):
    service = _service(tmp_path, _chain(5))
    service.call_edges[0]["args"] = [{"value": "界" * 100_000}]
    result = service.flow_inspection(profile=FlowInspectionProfile(page_rows=1)).page("app.py:run")
    assert len(result["steps"]) == 1
    assert result["continuation"] is None
    assert result["coverage"]["observed"] is None
    assert "step-byte-limit" in result["coverage"]["gaps"]
    assert result["next_action"]


@pytest.mark.parametrize("option,reason", [
    ({"max_edges": 2}, "edge-limit"), ({"max_nodes": 2}, "node-limit"),
    ({"max_work": 3}, "work-limit"), ({"max_bytes": 128}, "byte-limit"),
])
def test_cumulative_hard_bounds_are_not_reset_by_paging_or_new_roots(tmp_path, option, reason):
    service = _service(tmp_path, _chain(9))
    job = service.flow_inspection(profile=FlowInspectionProfile(page_rows=1, **option))
    rows, result = _collect(job)
    assert 0 < len(rows) < 10 and reason in result["coverage"]["gaps"]
    assert result["coverage"]["observed"] is None and result["next_action"]
    _, more = _collect(job)
    assert reason in more["coverage"]["gaps"]
    assert more["work"][next(iter(option)).removeprefix("max_")] <= next(iter(option.values()))


def test_fanout_and_uncertainty_are_visible(tmp_path):
    service = _service(tmp_path, "def run(cb): cb(); b(); b()\ndef b(): pass\n")
    rows, result = _collect(service.flow_inspection(profile=FlowInspectionProfile(max_fanout=2)))
    assert len(rows) == 3
    assert result["coverage"]["gaps"] == {"fanout-limit": 1, "unresolved": 1}
    assert result["coverage"]["observed"] is None
    for value in ("run", "../app.py:run"):
        with pytest.raises(ValueError):
            service.flow_inspection(profile=FlowInspectionProfile()).page(value)


def test_require_bound_unique_owner_and_bounded_index(tmp_path):
    service = _service(tmp_path, "def run(): pass\ndef run(): pass\n")
    job = service.flow_inspection(profile=FlowInspectionProfile())
    for value, reason in (("app.py:run", "owner-ambiguous"), ("app.py:x", "owner-not-found")):
        rows, result = _collect(job, value)
        assert not rows and reason in result["coverage"]["gaps"]
    with pytest.raises(ValueError, match="index-byte-limit"):
        service.flow_inspection(profile=FlowInspectionProfile(max_index_bytes=1))
    service.flow_inspection_binding = None
    with pytest.raises(ValueError, match="binding"):
        service.flow_inspection(profile=FlowInspectionProfile())


@pytest.mark.parametrize("value", [0, -1, True, 1.1, 10**12])
def test_profile_is_versioned_and_bounded(value):
    profile = FlowInspectionProfile()
    with pytest.raises(ValueError):
        replace(profile, schema_version="unrecognized")
    for field in vars(profile).keys() - {"schema_version"}:
        with pytest.raises(ValueError):
            replace(profile, **{field: value})


def test_time_budget_covers_active_work_and_does_not_change_identity(tmp_path, monkeypatch):
    service = _service(tmp_path, _chain(5))
    profile = FlowInspectionProfile(page_rows=1, max_milliseconds=5)
    clock = [0]
    monkeypatch.setattr(inspection, "monotonic_ns", lambda: clock[0])
    job = service.flow_inspection(profile=profile)
    first = job.page("app.py:run")
    clock[0] += 12_000_000_000  # idle time is outside the job
    assert service.flow_inspection(profile=profile).page("app.py:run") == first
    second = job.page("app.py:run", continuation=first["continuation"])
    assert second["continuation"]

    def advance():
        clock[0] += 6_000_000
        return clock[0]

    monkeypatch.setattr(inspection, "monotonic_ns", advance)
    last = job.page("app.py:run", continuation=second["continuation"])
    assert not last["continuation"] and last["coverage"]["gaps"] == {"time-limit": 1}
    with pytest.raises(ValueError, match="index-time-limit"):
        service.flow_inspection(profile=profile)


def test_partial_capture_cannot_prove_absence(tmp_path):
    service = _service(tmp_path, _chain(9))
    receipt = service.inventory_result
    assert isinstance(receipt, InventoryResult) and receipt.source_snapshot is not None
    service.inventory_result = replace(receipt, source_snapshot=replace(
        receipt.source_snapshot, captured_content_hashes={}))
    with pytest.raises(ValueError, match="binding"):
        service.flow_inspection(profile=FlowInspectionProfile())
    service.inventory_result = receipt
    service.call_edges.pop()
    with pytest.raises(ValueError, match="occurrences"):
        service.flow_inspection(profile=FlowInspectionProfile())


def test_exact_utf8_step_boundary_and_unchanged_delivery(tmp_path):
    service = _service(tmp_path, _chain(5), limit=1)
    service.call_edges[0]["args"] = [{"value": "界" * 100}]
    profile = FlowInspectionProfile()
    direct, end = _collect(service.flow_inspection(profile=profile))
    assert end["effective"]["page_rows"] == 1
    size = len(compact_bytes([direct[1]]))
    rows, _ = _collect(service.flow_inspection(profile=replace(profile, page_bytes=size)))
    assert rows == direct
    partial, result = _collect(service.flow_inspection(profile=replace(profile, page_bytes=size - 1)))
    assert partial == direct[:1] and result["coverage"]["gaps"] == {"step-byte-limit": 1}
    assert not result["coverage"]["complete"]


def test_interrupted_root_cannot_skip_a_row_or_restore_work(tmp_path):
    service = _service(tmp_path, _chain(9))
    job = service.flow_inspection(profile=FlowInspectionProfile(max_edges=2, page_rows=1))
    first = job.page("app.py:run")
    assert first["continuation"]
    replacement = job.page("app.py:f1")
    assert replacement["continuation"] and replacement["work"]["edges"] == 2
    with pytest.raises(ValueError, match="continuation"):
        job.page("app.py:run", continuation=first["continuation"])
    end = job.page("app.py:f1", continuation=replacement["continuation"])
    assert [row["symbol"] for row in end["steps"]] == ["f2"]
    assert end["continuation"] is None and end["coverage"]["gaps"] == {"edge-limit": 1}
    with pytest.raises(ValueError, match="continuation"):
        job.page("app.py:f1", continuation=replacement["continuation"])


def test_too_small_for_entry_and_profile_validation_do_not_stall(tmp_path):
    service = _service(tmp_path, _chain(5))
    response = service.flow_inspection(profile=FlowInspectionProfile(page_bytes=2)).page("app.py:run")
    assert response["steps"] == [] and response["continuation"] is None
    assert response["coverage"]["gaps"] == {"step-byte-limit": 1}
    bad: Any = {"max_hops": 9}
    with pytest.raises(ValueError, match="FlowInspectionProfile"):
        service.flow_inspection(profile=bad)


@pytest.mark.parametrize("damage", [
    "agent-wiki-cli", "llm-wiki/extractor/python", "llm-wiki/extractor/infrastructure",
    "implementation", "runtime", "diagnostic", "unissued", "executor", "mislabeled",
])
def test_incomplete_analysis_cannot_issue_an_inspection_cursor(tmp_path, damage):
    service = _service(tmp_path, _chain(5))
    receipt = service.inventory_result
    assert isinstance(receipt, InventoryResult) and receipt.analysis_components is not None
    components = dict(receipt.analysis_components)
    registry = dict(receipt.extractor_registry)
    diagnostic = None
    if damage in components:
        del components[damage]
    elif damage in {"implementation", "runtime"}:
        name = "llm-wiki/extractor/python"
        components[name] = {**components[name], damage: "invalid"}
    elif damage == "diagnostic":
        diagnostic = {"status": "unavailable", "reason": "analysis-inputs-unavailable"}
    elif damage == "executor":
        registry["python"] = "different:Extractor"
    elif damage == "mislabeled":
        service.inventory["app.py"]["language"] = "typescript"
    service.inventory_result = replace(
        receipt, extractor_registry=registry,
        analysis_components=components if damage == "unissued" else _issued(components, diagnostic),
    )
    # A legacy segment still uses its existing source and producer contract.
    assert service.flow_segment("app.py:run")["steps"]
    with pytest.raises(ValueError, match="producer"):
        service.flow_inspection(profile=FlowInspectionProfile(page_rows=1))


def test_selected_javascript_needs_the_registered_typescript_producer_even_without_rows(tmp_path):
    service = _service(tmp_path, _chain(5))
    receipt = service.inventory_result
    assert isinstance(receipt, InventoryResult) and receipt.analysis_components is not None
    snapshot = receipt.source_snapshot
    assert snapshot is not None
    js = replace(snapshot.files_by_language["python"][0], rel_path="empty.js",
                 abs_path=tmp_path / "empty.js", suffix=".js", language="typescript")
    snapshot = replace(
        snapshot, files_by_language={**snapshot.files_by_language, "typescript": (js,)},
        all_source_paths=(*snapshot.all_source_paths, js.rel_path),
        captured_content_hashes={**snapshot.captured_content_hashes, js.rel_path: "sha256:" + "3" * 64},
        captured_input_kinds={**snapshot.captured_input_kinds, js.rel_path: ("source",)},
    )
    ts = "llm-wiki/extractor/typescript"
    js_role = "llm-wiki/extractor/javascript"
    rows = {**receipt.analysis_components, js_role: {
        "implementation": "sha256:" + "4" * 64, "runtime": "sha256:" + "5" * 64,
    }}
    statuses = {**receipt.statuses, "typescript": replace(receipt.statuses["typescript"], state="ok", files_found=1)}
    receipt = replace(receipt, extraction_cache_hashes={**receipt.extraction_cache_hashes,
                                                       js.rel_path: "sha256:" + "7" * 64})
    for providers in (rows, {**rows, ts: {**rows[js_role], "runtime": "sha256:" + "6" * 64}}):
        service.inventory_result = replace(receipt, source_snapshot=snapshot,
                                           statuses=statuses, analysis_components=_issued(providers))
        with pytest.raises(ValueError, match="producer"):
            service.flow_inspection(profile=FlowInspectionProfile())
    service.inventory_result = replace(receipt, source_snapshot=snapshot, statuses=statuses,
                                       analysis_components=_issued({**rows, ts: rows[js_role]}))
    assert _collect(service.flow_inspection(profile=FlowInspectionProfile()))[1]["coverage"]["complete"]


def test_selected_provider_needs_per_file_extraction_even_when_language_succeeds(tmp_path):
    provider = tmp_path / "provider.py"
    source = "from provider import leaf\ndef run(): return leaf()\n"
    valid = "def leaf(): return 17\n"
    profile = FlowInspectionProfile(page_rows=1)

    for contents in ("", "# comment only\n", valid, valid + "def failed(:\n", valid):
        provider.write_text(contents, encoding="utf-8")
        service = _service(tmp_path, source)
        receipt = service.inventory_result
        assert isinstance(receipt, InventoryResult)
        assert receipt.statuses["python"].state == "ok" and receipt.statuses["python"].files_found == 2
        legacy = service.flow_segment("app.py:run")
        if "failed(" in contents:
            assert "provider.py" not in receipt.extraction_cache_hashes
            assert legacy["steps"][-1]["kind"] == "external"
            with pytest.raises(ValueError, match="extraction"):
                service.flow_inspection(profile=profile)
        else:
            assert set(receipt.extraction_cache_hashes) == {"app.py", "provider.py"}
            rows, result = _collect(service.flow_inspection(profile=profile))
            assert result["coverage"]["complete"]
            assert rows[-1]["kind"] == ("internal" if contents == valid else "external")
            assert ("provider.py" in service.inventory) == (contents == valid)
        assert service.flow_segment("app.py:run") == legacy


@pytest.mark.parametrize("damage", ["missing", "extra", "malformed", "absent", "status", "message", "inventory"])
def test_inspection_rejects_damaged_per_file_receipts(tmp_path, damage):
    (tmp_path / "provider.py").write_text("def leaf(): pass\n", encoding="utf-8")
    service = _service(tmp_path, "from provider import leaf\ndef run(): leaf()\n")
    receipt = service.inventory_result
    assert isinstance(receipt, InventoryResult)
    hashes: Any = dict(receipt.extraction_cache_hashes)
    statuses: Any = dict(receipt.statuses)
    if damage == "missing":
        hashes.pop("provider.py")
    elif damage == "extra":
        hashes["unselected.py"] = hashes["provider.py"]
    elif damage == "malformed":
        hashes["provider.py"] = "invalid"
    elif damage == "absent":
        hashes = None
    elif damage == "status":
        statuses["python"] = {"state": "ok"}
    elif damage == "message":
        statuses["python"] = replace(statuses["python"], message="Partial extraction")
    else:
        service.inventory.pop("provider.py")
    service.inventory_result = replace(receipt, extraction_cache_hashes=hashes, statuses=statuses)
    with pytest.raises(ValueError, match="extraction|producer"):
        service.flow_inspection(profile=FlowInspectionProfile())


def test_changed_extraction_commitment_invalidates_a_cursor(tmp_path):
    service = _service(tmp_path, _chain(5))
    profile = FlowInspectionProfile(page_rows=1)
    first = service.flow_inspection(profile=profile).page("app.py:run")
    receipt = service.inventory_result
    assert isinstance(receipt, InventoryResult)
    service.inventory_result = replace(receipt, extraction_cache_hashes={"app.py": "sha256:" + "7" * 64})
    new = service.flow_inspection(profile=profile)
    assert new.page("app.py:run")["basis"] != first["basis"]
    with pytest.raises(ValueError, match="continuation"):
        new.page("app.py:run", continuation=first["continuation"])
