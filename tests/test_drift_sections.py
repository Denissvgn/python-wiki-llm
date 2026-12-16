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
        assert {"left.py", "moved.py", _TARGET} <= prior.modules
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
