"""Completeness checks for one bounded, committed drift lookup."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any, cast

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import drift_lookups
from llm_wiki_cli.services.drift_evidence import Collector
from llm_wiki_cli.services.drift_facts import RuleFacts
from llm_wiki_engine import knowledge_storage_access
from llm_wiki_engine.knowledge_storage import ROOT_FILENAME, KnowledgeStorageError

_SCOPE = "head/sections"
_REQUEST = Collector("lookup", _SCOPE)
_PATH = "zz_target.py"


@pytest.fixture
def wiki(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source = tmp_path / "src"
    source.mkdir()
    (source / _PATH).write_text(
        "class Account:\n"
        "    def deposit(self, amount: int) -> int:\n"
        "        return amount + 1\n\n"
        "def lookup(value: int) -> int:\n"
        "    return value * 2\n",
        encoding="utf-8",
    )
    api.bootstrap_wiki("src", "wiki")
    return tmp_path / "wiki"


def _collect(wiki: Path, paths, **options):
    return drift_lookups.collect_drift_lookups(
        wiki, paths, rule="structure", request=_REQUEST, scope=_SCOPE, **options
    )


@pytest.mark.parametrize(
    ("path_count", "batch_sizes"),
    [
        (49, [98]),
        (50, [100]),
        (51, [100, 2]),
        (101, [100, 100, 2]),
    ],
)
def test_final_source_selector_batch_and_section_page_are_covered(
    wiki,
    monkeypatch,
    path_count,
    batch_sizes,
):
    capture = knowledge_storage_access.capture_knowledge_slice
    sizes = []

    def observe(*args, **kwargs):
        if kwargs["collections"] == ("concepts", "relationships"):
            sizes.append(len(args[1]))
        return capture(*args, **kwargs)

    monkeypatch.setattr(knowledge_storage_access, "capture_knowledge_slice", observe)
    paths = [*(f"absent_{index:03d}.py" for index in range(path_count - 1)), _PATH]
    result = _collect(wiki, paths, page_size=1)

    assert sizes == batch_sizes
    assert {row["path"] for row in result.records["paths"]} == set(paths)
    assert [row["path"] for row in result.records["paths"] if row["mapped"]] == [_PATH]
    assert len(result.records["sections"]) > 1
    assert result.work["result_pages"] >= len(paths)
    assert result.work["selectors"] >= 2 * len(paths)
    assert result.evidence["status"] == "complete"
    assert result.evidence["emitted"] == result.work["result_records"]
    assert result.fallback is None


def test_last_section_on_the_terminal_result_page(wiki):
    capture = drift_lookups.capture_impact_lookup(wiki, [_PATH], include_sections=True)
    total = len(capture.records["sections"])
    assert total > max(
        len(rows) for name, rows in capture.records.items() if name != "sections"
    )
    last_locator = capture.records["sections"][-1]["locator"]
    observed = []

    def read(offset, size):
        page = capture.page(offset, size)
        observed.append(offset)
        if page.next_offset is not None:
            assert all(
                row["locator"] != last_locator for row in page.records["sections"]
            )
        return page

    records, work = drift_lookups.exhaust_lookup_pages(
        read,
        snapshot=capture.snapshot,
        expected_records=capture.records,
        paths=[_PATH],
        page_size=1,
        limits=drift_lookups.LookupLimits(),
    )
    assert observed == list(range(total))
    assert records["sections"][-1]["locator"] == last_locator
    assert work["result_pages"] == total


@pytest.mark.parametrize(
    "kind",
    ["duplicate", "skipped", "missing", "out-of-order", "mixed", "totals", "early-end"],
)
def test_invalid_pages_do_not_return_complete_coverage(wiki, kind):
    capture = drift_lookups.capture_impact_lookup(wiki, [_PATH], include_sections=True)

    def damaged(offset, size):
        page = capture.page(offset, size)
        if offset != 1:
            return page
        if kind == "duplicate":
            return capture.page(0, size)
        if kind == "skipped":
            return capture.page(2, size)
        if kind == "missing":
            return replace(page, records={**page.records, "sections": []})
        if kind == "out-of-order":
            prior = capture.page(0, size).records["sections"]
            return replace(page, records={**page.records, "sections": prior})
        if kind == "mixed":
            return replace(page, snapshot=replace(page.snapshot, root_hash="changed"))
        if kind == "totals":
            return replace(
                page, totals={**page.totals, "sections": page.totals["sections"] + 1}
            )
        return replace(page, next_offset=None)

    with pytest.raises(KnowledgeStorageError) as caught:
        drift_lookups.exhaust_lookup_pages(
            damaged,
            snapshot=capture.snapshot,
            expected_records=capture.records,
            paths=[_PATH],
            page_size=1,
            limits=drift_lookups.LookupLimits(),
        )
    assert caught.value.code == (
        "storage-mixed-generation" if kind == "mixed" else "lookup-pagination-invalid"
    )
    assert (
        drift_lookups.lookup_gap("structure", _REQUEST, caught.value)["status"]
        == "unavailable"
    )


@pytest.mark.parametrize(
    "kind",
    [
        "shorter-capture",
        "changed-locator",
        "blank-locator",
        "changed-mapping",
        "non-boolean-mapping",
        "mutated-mapping-in-place",
        "float-total",
        "missing-totals",
        "missing-records",
        "missing-collection-rows",
    ],
)
def test_drift_rejects_pages_that_do_not_match_the_capture(wiki, monkeypatch, kind):
    original_page = drift_lookups.ImpactLookup.page

    def damaged(capture, offset, limit):
        if kind == "shorter-capture":
            capture = replace(
                capture,
                records={
                    **capture.records,
                    "sections": capture.records["sections"][:-1],
                },
            )
        page = original_page(capture, offset, limit)
        if kind in {"changed-mapping", "non-boolean-mapping"} and page.records["paths"]:
            mapped = False if kind == "changed-mapping" else 1
            return replace(
                page,
                records={**page.records, "paths": [{"path": _PATH, "mapped": mapped}]},
            )
        if kind == "mutated-mapping-in-place" and page.records["paths"]:
            cast(dict, page.records["paths"][0])["mapped"] = False
        if offset != 1:
            return page
        if kind in {"changed-locator", "blank-locator"}:
            row = {
                **page.records["sections"][0],
                "locator": "invented" if kind == "changed-locator" else "",
            }
            return replace(page, records={**page.records, "sections": [row]})
        if kind == "float-total":
            return replace(page, totals={**page.totals, "paths": cast(Any, 1.0)})
        if kind == "missing-totals":
            return replace(page, totals=cast(Any, None))
        if kind == "missing-records":
            return replace(page, records=cast(Any, None))
        if kind == "missing-collection-rows":
            return replace(page, records={**page.records, "sections": cast(Any, None)})
        return page

    monkeypatch.setattr(drift_lookups.ImpactLookup, "page", damaged)
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, [_PATH], page_size=1)
    assert caught.value.code == "lookup-pagination-invalid"
    evidence = drift_lookups.lookup_gap("structure", _REQUEST, caught.value)
    assert evidence["status"] == "unavailable"
    assert not RuleFacts("structure", "v1", (_REQUEST,), (dict(evidence),)).complete


@pytest.mark.parametrize("change_content", [False, True])
def test_replacement_generation_between_real_batches_is_rejected(
    wiki, monkeypatch, change_content
):
    root_path = wiki / ROOT_FILENAME
    capture = knowledge_storage_access.capture_knowledge_slice
    calls = []

    def mutate(*args, **kwargs):
        calls.append(tuple(args[1]))
        if len(calls) == 2:
            replacement = root_path.with_name("replacement.json")
            replacement.write_bytes(
                root_path.read_bytes() + (b"\n" if change_content else b"")
            )
            replacement.replace(root_path)
        return capture(*args, **kwargs)

    monkeypatch.setattr(knowledge_storage_access, "capture_knowledge_slice", mutate)
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, [*(f"absent_{index:03d}.py" for index in range(50)), _PATH])

    assert caught.value.code == "storage-mutation"
    assert len(calls) == 2


def test_flat_fallback_verifies_the_same_targets_and_consumes_one_budget(
    wiki, tmp_path
):
    selected = _collect(wiki, [_PATH])
    api.bootstrap_wiki("src", "flat", knowledge_format="v1")
    flat = tmp_path / "flat"
    fallback = _collect(flat, [_PATH])

    assert fallback.fallback == "flat-native-adoption-required"
    assert fallback.snapshot.root_hash != selected.snapshot.root_hash
    for name in ("paths", "pages", "sections"):
        assert fallback.records[name] == selected.records[name]
    assert fallback.work["bytes_read"] > 0
    assert fallback.evidence["status"] == "complete"
    with pytest.raises(KnowledgeStorageError) as limited:
        _collect(
            flat,
            [_PATH],
            limits=drift_lookups.LookupLimits(
                records=fallback.work["records_read"] - 1
            ),
        )
    assert limited.value.code == "storage-budget-exhausted"


def test_failed_middle_batch_has_at_most_one_compatible_fallback(wiki, monkeypatch):
    capture = knowledge_storage_access.capture_knowledge_slice
    selected_calls = []
    full_calls = []
    full = drift_lookups.validate_knowledge_artifacts

    def exhaust(*args, **kwargs):
        selected_calls.append(tuple(args[1]))
        if len(selected_calls) == 2:
            raise KnowledgeStorageError(
                "read", "injected selected quota", code="storage-budget-exhausted"
            )
        return capture(*args, **kwargs)

    def observe_full(**kwargs):
        full_calls.append(kwargs)
        return full(**kwargs)

    monkeypatch.setattr(knowledge_storage_access, "capture_knowledge_slice", exhaust)
    monkeypatch.setattr(drift_lookups, "validate_knowledge_artifacts", observe_full)
    baseline = _collect(
        wiki, [*(f"absent_{index:03d}.py" for index in range(50)), _PATH]
    )

    assert len(selected_calls) == 2
    assert len(full_calls) == 1
    assert baseline.fallback == "storage-budget-exhausted"
    assert baseline.records["sections"]
    assert baseline.evidence["status"] == "complete"


def test_corrupt_storage_does_not_fall_back(wiki, monkeypatch):
    def fail(*args, **kwargs):
        raise KnowledgeStorageError(
            "lookup", "injected damaged index", code="storage-invalid"
        )

    def unexpected_fallback(**kwargs):
        pytest.fail("corrupt storage triggered full fallback")

    monkeypatch.setattr(knowledge_storage_access, "capture_knowledge_slice", fail)
    monkeypatch.setattr(
        drift_lookups, "validate_knowledge_artifacts", unexpected_fallback
    )
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, [_PATH])
    assert caught.value.code == "storage-invalid"


@pytest.mark.parametrize("flat", [False, True])
def test_undecodable_markdown_is_typed_unavailable_without_retry(
    wiki, tmp_path, monkeypatch, flat
):
    if flat:
        api.bootstrap_wiki("src", "flat", knowledge_format="v1")
        wiki = tmp_path / "flat"
    captured = _collect(wiki, [_PATH])
    damaged = captured.records["concepts"][0]["canonical_path"]
    (wiki / damaged).write_bytes(b"\x81")

    selected = knowledge_storage_access.capture_knowledge_slice
    full = drift_lookups.validate_knowledge_artifacts
    attempts = []

    def observe_selected(*args, **kwargs):
        attempts.append("selected")
        return selected(*args, **kwargs)

    def observe_full(**kwargs):
        attempts.append("full")
        return full(**kwargs)

    monkeypatch.setattr(
        knowledge_storage_access, "capture_knowledge_slice", observe_selected
    )
    monkeypatch.setattr(drift_lookups, "validate_knowledge_artifacts", observe_full)
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, [_PATH])

    assert caught.value.code == "storage-invalid"
    assert caught.value.field == damaged
    assert attempts == (["full"] if flat else ["selected"])
    evidence = drift_lookups.lookup_gap("structure", _REQUEST, caught.value)
    assert evidence["status"] == "unavailable"
    assert not RuleFacts("structure", "v1", (_REQUEST,), (dict(evidence),)).complete


@pytest.mark.parametrize(
    "limits",
    [
        drift_lookups.LookupLimits(selectors=1),
        drift_lookups.LookupLimits(bytes=1),
        drift_lookups.LookupLimits(records=1),
        drift_lookups.LookupLimits(pages=1),
    ],
)
def test_exhausted_required_lookup_is_partial(wiki, limits):
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, [_PATH], limits=limits, page_size=1)

    assert caught.value.code == "storage-budget-exhausted"
    evidence = drift_lookups.lookup_gap("structure", _REQUEST, caught.value)
    assert evidence["status"] == "partial"
    assert evidence["unknown"] is True


def test_source_impact_reads_only_inbound_relationships_and_reuses_nodes(wiki, monkeypatch):
    # A module links to its entity. That outbound edge must not consume the
    # source-impact allowance. Both source and section batches need its concept.
    expanded = []
    observed_readers = []
    select = drift_lookups.KnowledgeStoreReader.select

    def observe(reader, *args, **kwargs):
        selected = select(reader, *args, **kwargs)
        observed_readers.append(reader)
        expanded.extend(row["value"]["kind"] for row in selected.to_payload()["records"]["relationships"])
        return selected

    monkeypatch.setattr(drift_lookups.KnowledgeStoreReader, "select", observe)
    paths = [*(f"absent_{i}.py" for i in range(50)), _PATH]
    result = _collect(wiki, paths)
    assert expanded and set(expanded) == {"derived_from"}
    assert len({id(reader) for reader in observed_readers}) == 1
    assert result.work["decoded_bytes"] == observed_readers[0].bytes_read
    assert result.work["expanded_bytes"] == observed_readers[0].expanded_bytes
    assert result.work["recheck_bytes"] > 0
    assert result.work["bytes_read"] >= 2 * result.work["recheck_bytes"]
    assert result.work["records_read"] >= len(result.records["sections"])
    exact = drift_lookups.LookupLimits(
        records=max(result.work["records_read"], result.work["result_records"]),
        bytes=result.work["bytes_read"],
        expanded_bytes=result.work["expanded_bytes"], selectors=result.work["selectors"],
    )
    assert _collect(wiki, paths, limits=exact).records == result.records
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, paths, limits=replace(exact, bytes=exact.bytes - 1))
    assert caught.value.code == "storage-budget-exhausted"


def test_infeasible_full_retry_keeps_first_dimension_and_actual_charges(wiki, monkeypatch):
    def exhaust(*args, **kwargs):
        raise KnowledgeStorageError("value", "expanded data budget exhausted", code="storage-budget-exhausted")

    def unexpected(*args, **kwargs):
        pytest.fail("attempted full validation outside the remaining record budget")

    monkeypatch.setattr(knowledge_storage_access, "capture_knowledge_slice", exhaust)
    monkeypatch.setattr(drift_lookups._Capture, "full", unexpected)
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, [_PATH], limits=drift_lookups.LookupLimits(records=10))
    error = caught.value
    assert isinstance(error, drift_lookups.LookupBudgetError)
    assert error.code == "storage-budget-exhausted"
    assert error.field == "expanded_bytes"
    assert error.fallback == "skipped-record-limit"
    assert error.work["fallback_records_required"] > 10
    assert 0 < error.work["records_read"] < 10
    assert error.work["bytes_read"] > 0
    assert "expanded_bytes" in drift_lookups.lookup_gap("structure", _REQUEST, error)["reason"]


def test_reused_markdown_is_checked_again_after_the_last_slice(wiki, monkeypatch):
    capture = knowledge_storage_access.capture_knowledge_slice
    touched = []

    def replace_before_sections(*args, **kwargs):
        if kwargs["collections"] == ("sections",):
            path = wiki / "modules" / "zz_target.md"
            replacement = path.with_suffix(".replacement")
            replacement.write_bytes(path.read_bytes())
            replacement.replace(path)
            touched.append(path)
        return capture(*args, **kwargs)

    monkeypatch.setattr(knowledge_storage_access, "capture_knowledge_slice", replace_before_sections)
    with pytest.raises(KnowledgeStorageError) as caught:
        _collect(wiki, [_PATH])
    assert touched
    assert caught.value.code == "storage-mutation"


def test_continuation_does_not_reset_expansion_or_reuse_another_session(wiki):
    capture = knowledge_storage_access.capture_knowledge_slice
    args = (wiki, ["source:" + _PATH])
    size = capture(*args, collections=("concepts",)).reader.expanded_bytes
    first = capture(*args, collections=("concepts",), max_expanded_bytes=size + 1, max_selected_records=100)
    locator = first.slice.to_payload()["records"]["concepts"][0]["id"]
    with pytest.raises(KnowledgeStorageError) as wrong:
        capture(wiki, ["concept:" + locator], previous=first, max_selected_records=100)
    assert wrong.value.field == "session"
    with pytest.raises(KnowledgeStorageError) as limited:
        capture(wiki, ["concept:" + locator], session=first.session, previous=first,
                collections=("sections",), max_selected_records=100)
    assert limited.value.code == "storage-budget-exhausted"
    assert first.reader.expanded_bytes <= size + 1
    with pytest.raises(KnowledgeStorageError) as slice_limit:
        capture(*args, collections=("concepts",), max_slice_expanded_bytes=1)
    assert slice_limit.value.field == "slice_expanded_bytes"
