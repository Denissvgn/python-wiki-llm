"""Section discovery on committed, multi-page wiki generations."""

from contextlib import contextmanager
from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import drift_lookups
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_sections import discover_sections, read_recorded_ownership
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_engine.knowledge_governance import load_governance
from llm_wiki_engine.knowledge_storage import ROOT_FILENAME
from llm_wiki_engine.section_ownership import observe_page_sections
from tests.test_change_selection import git
from tests.test_drift_snapshots import _protect, _state
from tests.test_exact_change_ranges import _commit, _write
from tests.test_knowledge_cmd import _run

_SOURCE = "pkg/src"
_WIKI = "docs/wiki"
_TARGET = "zz_target.py"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    _write(tmp_path, f"{_SOURCE}/{_TARGET}",
           "class User:\n    def fetch(self): pass\n\ndef main(): pass\n"
           "if __name__ == '__main__': main()\n")
    return tmp_path


@contextmanager
def _pair(repo):
    selection = select_diff_range(repo, "HEAD~..HEAD", source_root=_SOURCE)
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as snapshots:
        yield snapshots


def _discover(endpoint, paths=(_TARGET,), *, wiki=_WIKI, **kwargs):
    return discover_sections(endpoint, paths, wiki_dir=wiki, scope=endpoint.sha, **kwargs)


def test_governed_last_only_match_and_final_section_on_a_dirty_checkout(repo, monkeypatch):
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _run(["init", "--wiki-dir", _WIKI, "--bundle-id", "kb_section_fixture"])
    ledger = load_governance(repo / _WIKI).ledger
    uids = {item.locator: item.uid for item in ledger.concepts.values()}
    _commit(repo, "committed governance")
    _write(repo, f"{_SOURCE}/{_TARGET}", "class New: pass\n")
    _commit(repo, "new source with old wiki")
    _write(repo, f"{_WIKI}/{ROOT_FILENAME}", "dirty")
    _protect(monkeypatch)
    before = _state(repo)
    absent = [f"absent_{i:03}.py" for i in range(100)]
    with _pair(repo) as pair:
        result = _discover(pair.head, [*absent, _TARGET], page_size=1)
        repeated = _discover(pair.head, [_TARGET, *reversed(absent)])
        assert result.evidence.complete, result.evidence
        assert result.snapshot == repeated.snapshot
        assert result.work["selectors"] > 202 and result.work["result_pages"] == 101
        assert result.sections == repeated.sections
        assert result.missing == tuple(absent)
        assert {item.source for item in result.sections} == {_TARGET}
        assert {item.page_kind for item in result.sections} == {"modules", "entities", "flows"}
        for item in result.sections:
            assert item.uid == uids[item.page_locator]
            assert not item.retained
        user = [item for item in result.sections if item.path == "entities/User.md"]
        assert {(item.entity_name, item.occurrence) for item in user} == {("User", 1)}
        (methods,) = [item for item in user if item.heading_path == ("User", "Methods")]
        assert methods.locator == "llm-wiki://entities/User#section/User~1/Methods~1"
        assert methods.ownership == "mixed"
    assert before == _state(repo)


def test_real_101_sources_with_section_tail_and_cumulative_limits(repo):
    paths = [f"item_{i:03}.py" for i in range(100)]
    for path in paths:
        _write(repo, f"{_SOURCE}/{path}", "def run(): pass\n")
    _commit(repo, "all sources")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "all pages")
    with _pair(repo) as pair:
        all_paths = [*paths, _TARGET]
        found = _discover(pair.head, all_paths)
        assert found.evidence.complete, found.evidence
        assert found.work["result_pages"] > 2
        expected = set()
        for path in all_paths:
            stem = path.removesuffix(".py")
            markdown = (repo / _WIKI / "modules" / f"{stem}.md").read_text(encoding="utf-8")
            sections = observe_page_sections(markdown, f"llm-wiki://modules/{stem}", "modules").sections
            expected.update((path, s.locator) for s in sections)
        assert {(s.source, s.locator) for s in found.sections if s.page_kind == "modules"} == expected
        limited = _discover(pair.head, all_paths, limits=LookupLimits(pages=found.work["result_pages"] - 1))
        assert not limited.evidence.complete
        assert limited.evidence.coverage[0]["status"] == "partial"
        assert not limited.missing


def test_removed_and_relocated_pages_keep_former_coordinates(repo):
    for name in ("left", "right", "filler", "unused", "other", "more", "extra"):
        _write(repo, f"{_SOURCE}/{name}.py", f"class {name.title()}: pass\n")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "old destinations")
    (repo / _SOURCE / "left.py").unlink()
    (repo / _SOURCE / "right.py").rename(repo / _SOURCE / "moved.py")
    api.sync_wiki(_SOURCE, _WIKI)
    _commit(repo, "drop left and move right")
    with _pair(repo) as pair:
        paths = ["left.py", "right.py", "moved.py"]
        old = _discover(pair.base, paths)
        new = _discover(pair.head, paths)
        prior = read_recorded_ownership(pair.head, _WIKI)
        assert prior and prior.occupants(["entities/Left.md"]) == {"left.py"}
        assert {"moved.py", _TARGET} <= prior.modules and "left.py" not in prior.modules
        assert new.snapshot is not None and prior.manifest_hash == new.snapshot.manifest_hash
        assert read_recorded_ownership(pair.head, _WIKI, limits=LookupLimits(bytes=1)) is None
    assert old.evidence.complete and new.evidence.complete, (old.evidence, new.evidence)
    assert old.snapshot != new.snapshot
    assert old.missing == ("moved.py",)
    assert {(s.source, s.path) for s in old.sections if s.page_kind == "entities"} == {
        ("left.py", "entities/Left.md"), ("right.py", "entities/Right.md"),
    }
    assert {s.path for s in new.sections if s.source == "left.py" and s.retained} == {
        "modules/left.md", "entities/Left.md",
    }
    assert {s.path for s in new.sections if s.source == "moved.py" and not s.retained} == {
        "modules/moved.md", "entities/Right.md",
    }


def test_full_flat_fallback_and_exact_record_budget(repo):
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "selected")
    api.bootstrap_wiki(_SOURCE, "flat", knowledge_format="v1")
    _commit(repo, "compatible full storage")
    with _pair(repo) as pair:
        selected = _discover(pair.base)
        flat = _discover(pair.head, wiki="flat")
        assert selected.evidence.complete and flat.evidence.complete, (selected.evidence, flat.evidence)
        assert flat.fallback == "flat-native-adoption-required"
        assert selected.sections == flat.sections
        records = max(flat.work["records_read"], flat.work["result_records"])
        assert _discover(pair.head, wiki="flat", limits=LookupLimits(records=records)).evidence.complete
        over = _discover(pair.head, wiki="flat", limits=LookupLimits(records=records - 1))
        assert not over.evidence.complete and not over.missing


def test_missing_corrupt_or_unbound_wiki_is_not_a_negative_lookup(repo):
    _commit(repo, "absent wiki")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _write(repo, f"{_WIKI}/entities/User.md", "# changed outside generation\n")
    _commit(repo, "uncommitted page hash")
    with _pair(repo) as pair:
        empty = _discover(pair.base, [])
        assert empty.evidence.complete and empty.evidence.coverage[0]["status"] == "inapplicable"
        missing = _discover(pair.base)
        assert read_recorded_ownership(pair.base, _WIKI) is None
        broken = _discover(pair.head)
        assert missing.evidence.coverage[0]["reason"] == "storage-missing"
        assert broken.evidence.coverage[0]["reason"] == "storage-markdown-mismatch"
        for result in (missing, broken, _discover(pair.head, wiki=str(repo / _WIKI)),
                       _discover(pair.base, wiki="../head/docs/wiki"),
                       _discover(pair.head, wiki="docs/WIKI")):
            assert not result.evidence.complete
            assert not result.sections and not result.missing
            assert result.snapshot is None


@pytest.mark.parametrize("damage", ["none", "page", "capture", "owner", "uid", "root", "provenance"])
def test_missing_and_inconsistent_lookup_responses_fail_closed(repo, monkeypatch, damage):
    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "verified pages")
    original = drift_lookups.collect_drift_lookups
    page = drift_lookups.ImpactLookup.page

    def incomplete(capture, offset, size):
        if offset == 1:
            return None
        return page(capture, offset, size)

    def inconsistent(*args, **kwargs):
        if damage == "none":
            return None
        result = original(*args, **kwargs)
        if damage == "root":
            return replace(result, snapshot=replace(result.snapshot, root_hash="another"))
        records = dict(result.records)
        if damage in {"capture", "provenance"}:
            # A row missing at capture time can still give matching page totals.
            if damage == "capture":
                records["sections"] = tuple(s for s in records["sections"]
                                            if s["heading_path"] != ["User", "Methods"])
            else:
                records["relationships"] = tuple(r for r in records["relationships"]
                                                 if r["from"] != "llm-wiki://entities/User")
            count = result.work["result_records"] - 1
            return replace(result, records=records, work={**result.work, "result_records": count},
                           evidence={**result.evidence, "observed": count, "emitted": count})
        field = "source_path" if damage == "owner" else "uid"
        records["concepts"] = tuple({**r, field: "foreign"} if r["page_kind"] == "entities" else r
                                    for r in records["concepts"])
        return replace(result, records=records)

    if damage == "page":
        monkeypatch.setattr(drift_lookups.ImpactLookup, "page", incomplete)
    else:
        monkeypatch.setattr(drift_lookups, "collect_drift_lookups", inconsistent)
    with _pair(repo) as pair:
        result = _discover(pair.head, page_size=1)
    assert not result.evidence.complete and not result.missing
    if damage in {"capture", "owner", "uid", "provenance"}:
        assert {s.page_kind for s in result.sections} == {"flows", "modules"}
    else:
        assert not result.sections


@pytest.mark.parametrize("dimension", ["bytes", "records", "selectors", "result_pages", "expanded_bytes"])
def test_endpoint_preserves_actual_budget_failure_and_counters(repo, dimension):
    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    field = "pages" if dimension == "result_pages" else dimension
    with _pair(repo) as pair:
        result = _discover(pair.head, page_size=1, limits=LookupLimits(**{field: 1}))
    assert not result.evidence.complete and not result.missing and not result.sections
    assert result.exhausted == dimension
    assert dimension in result.evidence.coverage[0]["reason"]
    assert result.work["records_read"] <= (1 if field == "records" else 10_000)
    if dimension == "records":
        assert result.work["records_denied"] > 1
    if dimension == "result_pages":
        assert result.work["result_pages"] == 1
        assert result.work["result_bytes"] > 0
        assert result.work["read_operations"] > 0
    if dimension == "expanded_bytes":
        assert result.fallback == "skipped-expanded-limit"


def test_resumes_only_the_exact_partition_and_reports_missing_at_the_end(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections

    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    paths = [*(f"absent_{i:03}.py" for i in range(50)), _TARGET]
    with _pair(repo) as pair:
        owner = read_recorded_ownership(pair.head, _WIKI)
        assert owner
        assert any(row["entry_point"]["source_path"] == _TARGET for row in owner.flows.values())
        monkeypatch.setattr(drift_sections, "_PARTITION_SOURCES", 50)
        monkeypatch.setattr(drift_sections, "_owners", lambda *_: pytest.fail("reloaded owner roster"))
        uninterrupted = _discover(pair.head, paths, recorded=owner)
        first = _discover(pair.head, paths, recorded=owner, pause_after=1)
        assert first.continuation and not first.evidence.complete and not first.missing
        assert first.work["partitions"] == 1 and not first.sections
        for stale in (
            replace(first.continuation, offset=0),
            replace(first.continuation, offset=51),
            replace(first.continuation, binding="different"),
        ):
            rejected = _discover(pair.head, paths, continuation=stale)
            assert not rejected.evidence.complete and not rejected.missing
        for endpoint, selectors in (
            (pair.base, paths), (pair.head, paths[:-1]), (replace(pair.head, sha="different"), paths),
            (replace(pair.head, profile="another-policy"), paths),
            (replace(pair.head, helpers={"python": "different"}), paths),
        ):
            rejected = _discover(endpoint, selectors, continuation=first.continuation)
            assert not rejected.evidence.complete and not rejected.missing
        resumed = _discover(pair.head, reversed(paths), continuation=first.continuation, page_size=1)
        assert resumed.evidence.complete and resumed.sections == uninterrupted.sections
        assert resumed.completion == uninterrupted.completion and resumed.completion
        assert resumed.missing == tuple(paths[:-1])
        assert resumed.work["partitions"] == 2
        assert resumed.work["records_read"] == uninterrupted.work["records_read"]
        assert resumed.work["owner_records"] > 0
        assert resumed.work["recheck_operations"] > 0
        replayed = _discover(pair.head, paths, continuation=first.continuation)
        assert not replayed.evidence.complete and not replayed.missing


def test_resume_rechecks_an_earlier_partition_before_returning_absence(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections

    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    with _pair(repo) as pair:
        monkeypatch.setattr(drift_sections, "_PARTITION_SOURCES", 1)
        paths = [_TARGET, "zzz_absent.py"]
        endpoint = replace(pair.head, root=repo)
        first = _discover(endpoint, paths, pause_after=1)
        assert first.continuation and not first.evidence.complete
        target = repo / _WIKI / "entities/User.md"
        target.write_bytes(target.read_bytes() + b"\n")
        failed = _discover(endpoint, paths, continuation=first.continuation)
        assert not failed.evidence.complete and not failed.missing and not failed.completion


def test_cumulative_limits_include_earlier_partitions_and_join(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections

    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    monkeypatch.setattr(drift_sections, "_PARTITION_SOURCES", 1)
    paths = ["absent.py", _TARGET]
    with _pair(repo) as pair:
        result = _discover(pair.head, paths)
        assert result.evidence.complete and result.work["partitions"] == 2
        for field, measured in (
            ("total_records", "records_read"), ("total_bytes", "bytes_read"),
            ("recheck_bytes", "recheck_bytes"), ("recheck_operations", "recheck_operations"),
            ("total_decoded_bytes", "decoded_bytes"),
            ("total_expanded_bytes", "expanded_bytes"), ("memory_bytes", "peak_bytes"),
        ):
            value = result.work[measured]
            exact = _discover(pair.head, paths, limits=LookupLimits(**{field: value}))
            assert exact.evidence.complete, (field, exact)
            limited = _discover(pair.head, paths, limits=LookupLimits(**{field: value - 1}))
            assert not limited.evidence.complete and not limited.missing and not limited.completion
            assert limited.exhausted == field and limited.work[measured] < value


def test_single_source_over_capture_limit_stays_unknown(repo):
    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    with _pair(repo) as pair:
        found = _discover(pair.head)
        assert found.evidence.complete
        assert found.work["records_read"] > 2 * found.work["owner_records"]
        limited = _discover(pair.head, limits=LookupLimits(records=found.work["owner_records"]))
        assert not limited.evidence.complete and limited.exhausted == "records"
        assert not limited.missing and not limited.completion


@pytest.mark.parametrize("records", [9_999, 10_000, 10_001])
def test_join_charges_the_last_observation_to_the_same_capture(tmp_path, records):
    from llm_wiki_cli.services.drift_section_budget import SectionBudget
    from llm_wiki_cli.services.drift_sections import _check_budget

    ledger = SectionBudget(tmp_path, LookupLimits(total_records=20_000))
    # Each window has its own 10,000-record allowance, shared by selected
    # storage validation and recomputed observations. The third is residual.
    for expected in (10_000, 10_000, 2):
        allowance, _ = ledger.begin()
        assert allowance.records == expected
        part = {"records_read": 0}
        if expected == 2:
            break
        _check_budget(part, "records_read", 5_000, allowance.records)
        if records == 10_001:
            with pytest.raises(drift_lookups.LookupBudgetError, match="records"):
                _check_budget(part, "records_read", 5_001, allowance.records)
            assert part["records_read"] == 5_000
            return
        _check_budget(part, "records_read", records - 5_000, allowance.records)
        ledger.account(part)
        if ledger.work["records_read"] == 20_000:
            with pytest.raises(drift_lookups.LookupBudgetError, match="total_records"):
                ledger.begin()
            return
    assert ledger.work["records_read"] == 19_998


def test_partition_response_replay_mixed_generation_and_cumulative_timeout(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections, drift_section_budget

    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    monkeypatch.setattr(drift_sections, "_PARTITION_SOURCES", 1)
    paths = ["absent.py", _TARGET]
    with _pair(repo) as pair:
        owner = read_recorded_ownership(pair.head, _WIKI)
        assert owner
        collect = drift_lookups.collect_drift_lookups
        for damage in ("replay", "generation", "skip"):
            previous = []

            def damaged(*args, **kwargs):
                response = collect(*args, **kwargs)
                if previous:
                    if damage == "replay":
                        return previous[0]
                    if damage == "generation":
                        return replace(response, snapshot=replace(response.snapshot, surface_hash="other"))
                    return replace(response, partition="next")
                previous.append(response)
                return response

            monkeypatch.setattr(drift_lookups, "collect_drift_lookups", damaged)
            failed = _discover(pair.head, paths, recorded=owner)
            assert not failed.evidence.complete and not failed.missing and not failed.completion

        monkeypatch.setattr(drift_lookups, "collect_drift_lookups", collect)
        paused = _discover(pair.head, paths, recorded=owner, pause_after=1)
        assert paused.continuation
        now = drift_section_budget.time.monotonic()
        with monkeypatch.context() as m:
            m.setattr(drift_section_budget.time, "monotonic", lambda: now + 121)
            failed = _discover(pair.head, paths, continuation=paused.continuation)
        assert failed.exhausted == "milliseconds" and failed.work["partitions"] == 1
        assert not failed.evidence.complete and not failed.missing


def test_failed_owner_attempt_is_not_repeated_with_a_fresh_allowance(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections

    _commit(repo, "source")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    with _pair(repo) as pair:
        limits = LookupLimits(records=1)
        failed = []
        assert read_recorded_ownership(pair.head, _WIKI, limits=limits, on_failure=failed.append) is None
        monkeypatch.setattr(drift_sections, "_owners", lambda *_: pytest.fail("retried unavailable owner read"))
        lookup = _discover(pair.head, recorded=failed[0], limits=limits)
        assert not lookup.evidence.complete and lookup.exhausted == "records"
        assert lookup.work["records_denied"] > 1 and lookup.work["bytes_read"] > 0


def test_uncommitted_authority_never_yields_an_owner_or_proven_absence(repo, monkeypatch):
    import shutil
    from llm_wiki_cli.services import drift_sections
    from llm_wiki_engine.knowledge_governance import GOVERNANCE_FILENAME
    from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME

    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "adopted generation")
    wiki = repo / _WIKI
    spare = repo / "governed"
    shutil.copytree(wiki, spare)
    _run(["init", "--wiki-dir", str(spare), "--bundle-id", "kb_section_fixture"])
    monkeypatch.setattr(drift_sections, "_PARTITION_SOURCES", 1)
    paths = [_TARGET, "zzz_absent.py"]
    with _pair(repo) as pair:
        endpoint = replace(pair.head, root=repo)
        for file in (GOVERNANCE_FILENAME, ADOPTION_FILENAME):
            owner = read_recorded_ownership(endpoint, _WIKI)
            assert owner
            paused = _discover(endpoint, paths, recorded=owner, pause_after=1)
            assert paused.continuation
            path = wiki / file
            if file == GOVERNANCE_FILENAME:
                shutil.copyfile(spare / file, path)
            else:
                path.rename(repo / file)
            assert read_recorded_ownership(endpoint, _WIKI) is None
            for failed in (_discover(endpoint, []), _discover(endpoint, [], recorded=owner),
                           _discover(endpoint, paths), _discover(endpoint, paths, recorded=owner),
                           _discover(endpoint, paths, continuation=paused.continuation)):
                assert not failed.evidence.complete and not failed.completion and not failed.missing
            if file == GOVERNANCE_FILENAME:
                path.unlink()
            else:
                (repo / file).rename(path)


def test_owner_reserves_each_catalog_and_authority_before_decoding(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections
    from llm_wiki_engine import manifest_storage

    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    with _pair(repo) as pair:
        owner = read_recorded_ownership(pair.head, _WIKI)
        assert owner and owner._verified
        work = owner._verified.budget.work
        assert work["decoded_bytes"] >= work["bytes_read"] - work["recheck_bytes"] + work["expanded_bytes"]
        for field in ("decoded_bytes", "expanded_bytes"):
            exact = LookupLimits(**{"total_" + field: work[field]})
            assert read_recorded_ownership(pair.head, _WIKI, limits=exact)
            errors = []
            short = replace(exact, **{"total_" + field: work[field] - 1})
            assert not read_recorded_ownership(pair.head, _WIKI, limits=short, on_failure=errors.append)
            assert errors[0].field == "total_" + field and errors[0].work[field] < work[field]
        with monkeypatch.context() as m:
            m.setattr(drift_sections, "_decode_json_object", lambda *_: pytest.fail("overspent decoded bytes"))
            result = _discover(pair.head, limits=LookupLimits(total_decoded_bytes=1))
            assert result.exhausted == "total_decoded_bytes" and result.work["decoded_bytes"] == 0
            assert result.work["decoded_bytes_denied"] > 1
        decode = manifest_storage.decode_bytes

        def guarded(raw, *, limit, field):
            assert field != "manifest.page_source_mappings", "materialized denied owner rows"
            return decode(raw, limit=limit, field=field)

        monkeypatch.setattr(manifest_storage, "decode_bytes", guarded)
        refused = _discover(pair.head, limits=LookupLimits(records=1))
        assert refused.exhausted == "records" and refused.work["records_denied"] >= 2


def test_splittable_record_exhaustion_preserves_all_charges(repo, monkeypatch):
    from llm_wiki_engine.manifest_storage import ManifestStoreReader

    paths = ["first.py", "middle.py", "last.py"]
    for i, path in enumerate(paths):
        _write(repo, f"{_SOURCE}/{path}", f"class User{i}:\n    def fetch(self): pass\n\ndef worker{i}(): pass\n")
    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    with _pair(repo) as pair:
        normal = _discover(pair.head, paths)
        cap = max(_discover(pair.head, [p]).work["largest_capture"] for p in paths)
        limited = LookupLimits(records=cap)
        assert normal.work["largest_capture"] > cap
        read_field = ManifestStoreReader.field
        expanded = []

        def observe(reader, name):
            if name in reader.root["catalogs"]:
                expanded.append(reader.root["catalogs"][name]["expanded_bytes"])
            return read_field(reader, name)

        with monkeypatch.context() as m:
            m.setattr(ManifestStoreReader, "field", observe)
            result = _discover(pair.head, paths, limits=limited)
        assert result.evidence.complete and set(result.sections) == set(normal.sections)
        assert result.work["largest_capture"] <= cap
        assert result.work["partitions"] == len(paths)
        assert result.work["attempts"] > result.work["partitions"]
        assert result.work["metadata_expanded_bytes"] == sum(expanded)
        assert result.work["records_read"] > normal.work["records_read"]
        assert result.evidence.coverage[0]["observed"] == normal.evidence.coverage[0]["observed"]
        paused = _discover(pair.head, paths, limits=limited, pause_after=1)
        assert paused.continuation and not paused.missing
        resumed = _discover(pair.head, paths, limits=limited, continuation=paused.continuation)
        assert resumed.completion == result.completion and resumed.work == result.work
        fewer = replace(limited, partitions=result.work["attempts"] - 1)
        refused = _discover(pair.head, paths, limits=fewer)
        assert refused.exhausted == "partitions" and refused.work["attempts"] == fewer.partitions
        assert not refused.missing and not refused.completion
        for field, measured in (("total_records", "records_read"), ("total_expanded_bytes", "expanded_bytes"),
                                ("total_decoded_bytes", "decoded_bytes"), ("total_bytes", "bytes_read")):
            at = replace(limited, **{field: result.work[measured]})
            assert _discover(pair.head, paths, limits=at).evidence.complete
            short = replace(at, **{field: result.work[measured] - 1})
            failed = _discover(pair.head, paths, limits=short)
            assert not failed.evidence.complete and not failed.missing and not failed.completion
            assert failed.exhausted == field and failed.work[measured] < result.work[measured]


def test_unexpected_adoption_after_a_verified_legacy_partition(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections
    from llm_wiki_engine.knowledge_storage_lifecycle import migrate_knowledge_storage
    from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME

    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI, knowledge_format="v1")
    migrate_knowledge_storage(repo / _WIKI, to="sharded-v2", recovery_dir=repo / "recovery")
    _commit(repo, "legacy generation")
    api.bootstrap_wiki(_SOURCE, "adopted")
    monkeypatch.setattr(drift_sections, "_PARTITION_SOURCES", 1)
    paths = [_TARGET, "zzz_absent.py"]
    with _pair(repo) as pair:
        endpoint = replace(pair.head, root=repo)
        owner = read_recorded_ownership(endpoint, _WIKI)
        assert owner
        paused = _discover(endpoint, paths, recorded=owner, pause_after=1)
        assert paused.continuation
        (repo / _WIKI / ADOPTION_FILENAME).write_bytes((repo / "adopted" / ADOPTION_FILENAME).read_bytes())
        assert not read_recorded_ownership(endpoint, _WIKI)
        for failed in (_discover(endpoint, paths), _discover(endpoint, paths, recorded=owner),
                       _discover(endpoint, paths, continuation=paused.continuation)):
            assert not failed.evidence.complete and not failed.completion and not failed.missing


@pytest.mark.parametrize("damage", ["surface", "envelope", "maintenance"])
def test_owner_receipt_requires_the_evaluated_store_generation(repo, damage):
    import json
    from llm_wiki_engine.knowledge_storage import digest
    from llm_wiki_engine.manifest_storage import build_manifest_store
    from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME, SyncManifest
    from llm_wiki_engine.wiki_surface_index import SURFACE_INDEX_FILENAME

    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "matching generation")
    wiki = repo / _WIKI
    logical = SyncManifest.load(wiki).to_payload()
    hashes = logical["artifact_hashes"]
    assert isinstance(hashes, dict)
    if damage == "surface":
        path = wiki / SURFACE_INDEX_FILENAME
        surface = json.loads(path.read_bytes())
        surface["flows"][0]["entry_point"]["symbol"] = "User.fetch"
        data = (json.dumps(surface, indent=2, sort_keys=True) + "\n").encode()
        path.write_bytes(data)
        hashes["surface_index_hash"] = digest(data)
    elif damage == "maintenance":
        from llm_wiki_engine.maintenance_state import maintenance_state_hash

        state = logical["maintenance_state"]
        assert isinstance(state, dict)
        state["generation"] += 1
        logical["maintenance_state_hash"] = maintenance_state_hash(state)
    else:
        hashes["evaluated_envelope_hash"] = "sha256:" + "0" * 64
    updated = build_manifest_store(logical)
    for name, data in updated.objects.items():
        (wiki / name).parent.mkdir(parents=True, exist_ok=True)
        (wiki / name).write_bytes(data)
    (wiki / MANIFEST_FILENAME).write_bytes(updated.root_bytes)
    SyncManifest.load(wiki)
    _commit(repo, "manifest and evaluated store disagree")
    with _pair(repo) as pair:
        owner = read_recorded_ownership(pair.base, _WIKI)
        assert owner and list(owner.flow_entries.values()) == [(_TARGET, "main", "process")]
        assert _discover(pair.base, [], recorded=owner).evidence.complete
        assert read_recorded_ownership(pair.head, _WIKI) is None
        for selectors in ([], ["missing.py"], [_TARGET]):
            rejected = _discover(pair.head, selectors)
            assert not rejected.evidence.complete and not rejected.completion and not rejected.missing


@pytest.mark.parametrize("storage", ["v1", "sharded-v2", "packed-v4-fine-deflate"])
def test_measured_json_and_markdown_fit_the_cumulative_decode_allowance(repo, monkeypatch, storage):
    import json
    from llm_wiki_cli.services import drift_sections
    from llm_wiki_engine import knowledge_storage_access

    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI, knowledge_format=storage)
    _commit(repo, "pages")
    with _pair(repo) as pair:
        normal = _discover(pair.head)
        assert normal.evidence.complete
        measured = 0

        def meter(decode):
            def counted(data, *args, **kwargs):
                nonlocal measured
                measured += len(data.encode("utf-8") if isinstance(data, str) else data)
                return decode(data, *args, **kwargs)
            return counted

        monkeypatch.setattr(json, "loads", meter(json.loads))
        for module in (knowledge_storage_access, drift_lookups, drift_sections):
            monkeypatch.setattr(module, "decode_markdown_bytes", meter(module.decode_markdown_bytes))
        for short in (0, 1):
            measured = 0
            cap = normal.work["decoded_bytes"] - short
            result = _discover(pair.head, limits=LookupLimits(total_decoded_bytes=cap))
            assert measured <= result.work["decoded_bytes"] <= cap
            if short:
                assert result.exhausted == "total_decoded_bytes"
                assert not result.completion and not result.missing and not result.evidence.complete
            else:
                assert result.evidence.complete and result.sections == normal.sections


@pytest.mark.parametrize("field,dimension", [("bytes", "decoded_bytes"), ("expanded_bytes", "expanded_bytes")])
def test_byte_limited_windows_split_without_renewing_work(repo, monkeypatch, field, dimension):
    from llm_wiki_cli.services import drift_sections
    from llm_wiki_cli.services.drift_section_budget import SectionBudget

    paths = ["first.py", "middle.py", "last.py"]
    for i, path in enumerate(paths):
        _write(repo, f"{_SOURCE}/{path}", f"class User{i}:\n    def fetch(self): pass\n\ndef worker{i}(): pass\n")
    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    slices = []
    account = SectionBudget.account

    def observe(self, part):
        slices.append(part[dimension])
        return account(self, part)

    with _pair(repo) as pair:
        with monkeypatch.context() as m:
            m.setattr(drift_sections, "_PARTITION_SOURCES", 1)
            m.setattr(SectionBudget, "account", observe)
            expected = _discover(pair.head, paths)
            limits = LookupLimits(**{field: max(slices)})
            assert _discover(pair.head, paths, limits=limits).evidence.complete
        result = _discover(pair.head, paths, limits=limits)
        assert result.evidence.complete and set(result.sections) == set(expected.sections)
        assert result.work["attempts"] > result.work["partitions"] > 1
        short = replace(limits, **{"total_" + dimension: result.work[dimension] - 1})
        refused = _discover(pair.head, paths, limits=short)
        assert refused.exhausted == "total_" + dimension and not refused.completion
        assert not refused.missing and not refused.evidence.complete


def test_physical_read_and_reserved_recheck_split_without_losing_failed_work(repo, monkeypatch):
    from llm_wiki_cli.services import drift_sections
    from llm_wiki_engine import knowledge_storage_access

    paths = ["first.py", "middle.py", "last.py"]
    for path in paths:
        _write(repo, f"{_SOURCE}/{path}", "def worker(): pass\n")
    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    # Force physical reads to dominate decoding. Each additional captured
    # dependency costs its bytes and one shared final recheck.
    for path in paths:
        (repo / _WIKI / (path + ".extra")).write_bytes(b"x" * 100_000)
    _commit(repo, "pages")
    capture = knowledge_storage_access.capture_knowledge_slice

    def with_dependencies(wiki, keys, **options):
        for key in keys:
            if key.startswith("source:"):
                options["session"].read(key.removeprefix("source:") + ".extra", 100_000)
        return capture(wiki, keys, **options)

    monkeypatch.setattr(knowledge_storage_access, "capture_knowledge_slice", with_dependencies)
    limits = LookupLimits(bytes=350_000)
    with _pair(repo) as pair:
        with monkeypatch.context() as m:
            m.setattr(drift_sections, "_PARTITION_SOURCES", 1)
            singleton = _discover(pair.head, paths, limits=limits)
        result = _discover(pair.head, paths, limits=limits)
        assert singleton.evidence.complete and result.evidence.complete
        assert set(result.sections) == set(singleton.sections)
        assert result.work["attempts"] > result.work["partitions"] > 1
        assert result.work["recheck_bytes"] == singleton.work["recheck_bytes"]
        assert result.work["bytes_read"] > singleton.work["bytes_read"]
        denied = _discover(pair.head, paths, limits=replace(limits, bytes=190_000))
        assert not denied.evidence.complete and not denied.missing and not denied.completion
        assert denied.exhausted == "bytes"


def test_rejected_markdown_preserves_attempted_decode_work(repo):
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "matching wiki")
    (repo / _WIKI / "entities/User.md").write_bytes(b"unexpected content")
    _commit(repo, "broken page hash")
    with _pair(repo) as pair:
        owner = read_recorded_ownership(pair.head, _WIKI)
        assert owner and owner._verified
        result = _discover(pair.head, recorded=owner)
        assert not result.evidence.complete and not result.completion and not result.missing
        assert result.work["decoded_bytes"] > owner._verified.budget.work["decoded_bytes"]


def test_memory_limited_windows_split_and_preserve_the_retained_basis(repo):
    paths = ["a.py", "b.py", "c.py"]
    (repo / _SOURCE / _TARGET).unlink()
    for i, path in enumerate(paths):
        _write(repo, f"{_SOURCE}/{path}", f"class User{i}:\n    def fetch(self): pass\n\ndef worker{i}(): pass\n")
    _commit(repo, "sources")
    api.bootstrap_wiki(_SOURCE, _WIKI)
    _commit(repo, "pages")
    with _pair(repo) as pair:
        wide = _discover(pair.head, paths)
        assert wide.evidence.complete and wide.work["attempts"] == wide.work["partitions"] == 1
        limits = LookupLimits(memory_bytes=wide.work["peak_bytes"] - 1)
        result = _discover(pair.head, paths, limits=limits)
        assert result.evidence.complete and result.completion
        assert set(result.sections) == set(wide.sections) and not result.missing
        assert result.work["peak_bytes"] <= limits.memory_bytes
        assert result.work["attempts"] > result.work["partitions"] > 1
        assert result.work["records_read"] > wide.work["records_read"]
        assert result.work["recheck_bytes"] == wide.work["recheck_bytes"] > 0
        paused = _discover(pair.head, paths, limits=limits, pause_after=1)
        assert paused.continuation and paused.work["attempts"] > 1
        resumed = _discover(pair.head, paths, limits=limits, continuation=paused.continuation)
        assert resumed.completion == result.completion and resumed.work == result.work

        owner = _discover(pair.head, [])
        single = _discover(pair.head, paths[:1])
        assert owner.evidence.complete and single.evidence.complete
        assert single.work["peak_bytes"] > owner.work["peak_bytes"]
        for selectors, peak, attempts in ((paths, owner.work["peak_bytes"], 0),
                                         (paths[:1], single.work["peak_bytes"], 1)):
            refused = _discover(pair.head, selectors, limits=LookupLimits(memory_bytes=peak - 1))
            assert refused.exhausted == "memory_bytes" and refused.work["peak_bytes"] < peak
            assert refused.work["attempts"] == attempts
            assert not refused.evidence.complete and not refused.completion and not refused.missing
        for field, measured in (("partitions", "attempts"), ("recheck_bytes", "recheck_bytes"),
                                ("total_records", "records_read")):
            short = replace(limits, **{field: result.work[measured] - 1})
            failed = _discover(pair.head, paths, limits=short)
            assert failed.exhausted == field and failed.work[measured] < result.work[measured]
            assert failed.work["peak_bytes"] <= limits.memory_bytes
            assert not failed.evidence.complete and not failed.completion and not failed.missing
