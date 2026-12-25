"""Structural verification against committed ranges, including existing debt."""

import json
from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import drift_content, drift_view_projection, plugins
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_content import verify_generated_content
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_python import PythonExport
from llm_wiki_cli.services.drift_reachability import GraphLimits
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.source_retirement import SOURCE_MEMBER_REMOVED_HEADER
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME
from tests.test_change_selection import git
from tests.test_drift_report import _example, _inputs
from tests.test_drift_snapshots import _protect, _state
from tests.test_exact_change_ranges import _commit, _write
from tests.test_plugins import _write_plugin

_SRC = "project/src"
_WIKI = "docs/wiki"
_PATH = "modules/app.md"
_OLD = "def run(value: int) -> int:\n    return value\n"
_NEW = "def run(value: str) -> str:\n    return value\n"
# No static analysis can name the module, the attribute or the callback.
_DYNAMIC = (
    "import importlib\n__all__ = ['launch']\n\nclass Registry:\n"
    "    def __init__(self, source): self.source = source\n"
    "    def start(self, name): return getattr(self.source, name)()\n\n"
    "def launch(name, callback):\n"
    "    return callback(Registry(importlib.import_module(name)).start('main'))\n"
)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    _write(tmp_path, f"{_SRC}/app.py", _OLD)
    return tmp_path


def _check(repo, *, base="HEAD~", **options):
    selected = select_diff_range(repo, f"{base}..HEAD", source_root=_SRC)
    with open_drift_snapshots(repo, selected, policy_sha=selected.base_sha, allow_partial=True) as snapshots:
        return verify_generated_content(
            snapshots, wiki_dir=_WIKI, public_api=[PythonExport("entry", "run", ("app.py",))], **options,
        )


def _errors(check):
    return [(rule.rule, r["reason"]) for rule in check.rules for r in rule.coverage
            if r["status"] in ("partial", "unavailable")]


def _decide(check, *, required=()):
    """Let the report contract turn the verified evidence into an exit code."""
    rules = check.definitions()
    for rule in required:
        rules[rule]["required"] = True
    values = _inputs(_example("clean-with-size-hold"))
    values.update(
        rules=rules, limitations=[],
        coverage=[row for facts in (*check.rules, *check.analysis) for row in facts.coverage],
        findings=[{
            "rule": "generated-head", "entity": item.path, "kind": "structural",
            "before": None, "after": item.path, "source": item.source or item.path,
            "target": {"path": item.path, "section": item.difference.locator},
            "ownership": "generated", "expected_digest": item.difference.expected_hash,
            "actual_digest": item.difference.actual_hash, "reason": item.difference.reason,
            "repair": "Refresh the generated section",
        } for item in check.introduced],
    )
    report = build_drift_report(**values)
    validate_drift_report(report, trusted_rules=rules)
    return report["decision"], report["exit_code"]


def _edit(repo, path, old, new):
    page = repo / _WIKI / path
    md = page.read_text(encoding="utf-8")
    assert old in md
    page.write_text(md.replace(old, new), encoding="utf-8")


def _functions(rows):
    return [r for r in rows if r.path == _PATH and r.difference.heading_path[-1:] == ("Functions",)]


def test_ambiguous_committed_destination_prevents_a_clean_verdict(repo, monkeypatch):
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "current wiki")
    _write(repo, "note.txt", "no source changes")
    _commit(repo, "unrelated change")
    collect = drift_content.collect_wiki_pages

    def colliding(root):
        pages = collect(root)
        module = next(page for page in pages if page.relative_path == _PATH)
        return [*pages, replace(module, relative_path="modules/App.md")]

    monkeypatch.setattr(drift_content, "collect_wiki_pages", colliding)
    result = _check(repo)
    assert not result.complete
    assert any("Ambiguous committed wiki" in reason for _, reason in _errors(result))


def test_comparison_reuses_the_section_join_owner_capture(repo, monkeypatch):
    from llm_wiki_cli.services import drift_content, drift_sections

    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "current wiki")
    _write(repo, f"{_SRC}/app.py", _NEW)
    _commit(repo, "source change")
    captures = []
    original = drift_sections._owners

    def observe(session, *args, **kwargs):
        captures.append(session.root)
        return original(session, *args, **kwargs)

    monkeypatch.setattr(drift_sections, "_owners", observe)
    monkeypatch.setattr(drift_content, "_owners", observe, raising=False)
    result = _check(repo)
    assert _functions(result.introduced)
    assert len(captures) == len(set(captures)) == 2
    for side in result.mapping.base, result.mapping.head:
        assert side.manifest is not None
        assert side.lookup.work["owner_records"] > 0


def test_hidden_leaf_has_verifiable_evidence_even_when_markdown_is_unchanged(repo):
    source = "__all__ = ['run']\ndef run(): step1()\n" + "".join(
        f"def step{i}(): step{i + 1}()\n" for i in range(1, 9)
    )
    _write(repo, f"{_SRC}/app.py", source + "def step9(): print('old')\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "display prefix")
    _write(repo, f"{_SRC}/app.py", source + "def step9(): open('new')\n")
    _commit(repo, "hidden leaf changes")
    result = _check(repo)
    path = "flows/api-run.md"
    before, after = result.base_flows[path], result.head_flows[path]
    assert before.depth_truncated and after.depth_truncated
    assert before.scoped == after.scoped
    assert before.digest != after.digest
    assert before.traversal.emitted == after.traversal.emitted == 11
    assert before.reachable.emitted and after.reachable.emitted
    assert not any(row.path == path for row in result.introduced)


def test_unresolvable_source_behavior_cannot_block_a_verified_comparison(repo):
    _write(repo, f"{_SRC}/plugins.py", _DYNAMIC)
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "current wiki")
    page = (repo / _WIKI / "flows/api-launch.md").read_text(encoding="utf-8")
    assert "| unresolved_call | `launch` | `callback` |" in page
    _write(repo, f"{_SRC}/app.py", _NEW)
    _commit(repo, "change a signature without refreshing the wiki")
    stale = _check(repo)
    assert stale.complete and _functions(stale.introduced), _errors(stale)
    assert _decide(stale) == ("drift", 1)

    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh the wiki")
    repaired = _check(repo, base=start)
    assert repaired.complete and not repaired.introduced, _errors(repaired)
    assert _decide(repaired) == ("clean", 0)
    # The gaps stay on record. Only these rules describe behavior that no
    # generated page claims, and a policy can still insist on any of them.
    unresolved = {facts.rule for facts in repaired.analysis if not facts.complete}
    assert unresolved == {"section-dependents", "flow-closure-base", "flow-closure-head"}
    assert not {facts.rule for facts in repaired.analysis} & {facts.rule for facts in repaired.rules}
    for rule in unresolved:
        assert _decide(repaired, required=[rule]) == ("incomplete", 2)
    # Evidence about the pages themselves still fails closed.
    unread = _check(repo, base=start, lookup_limits=LookupLimits(pages=2))
    assert not unread.complete and _decide(unread) == ("incomplete", 2)


def test_losing_the_analysis_widens_the_inspection_and_keeps_the_verdict(repo, monkeypatch):
    _write(repo, f"{_SRC}/app.py", "__all__ = ['run']\n" + _OLD)
    other = "__all__ = ['keep']\ndef keep(value: {0}): return value\n"
    _write(repo, f"{_SRC}/other.py", other.format("int"))
    api.bootstrap_wiki(_SRC, _WIKI)
    _write(repo, f"{_SRC}/other.py", other.format("str"))
    _commit(repo, "an unrelated module is already stale")
    _write(repo, f"{_SRC}/app.py", "__all__ = ['run']\n" + _NEW)
    _commit(repo, "introduce a mismatch")
    narrow = _check(repo)
    assert narrow.complete and all(facts.complete for facts in narrow.analysis), _errors(narrow)
    assert {"modules/app.md", "flows/api-run.md"} <= {row.path for row in narrow.introduced}
    assert narrow.mapping.head.paths == {"app.py"} and not narrow.base_debt

    # Without a call graph every page is inspected, so older debt shows up
    # next to exactly the same introduced mismatches.
    exhaustive = _check(repo, graph_limits=GraphLimits(nodes=1))
    assert exhaustive.complete and not exhaustive.mapping.analysis[0].complete
    assert exhaustive.mapping.head.paths == {"app.py", "other.py"}
    assert exhaustive.introduced == narrow.introduced and not exhaustive.unclassified
    assert {"modules/other.md", "flows/api-keep.md"} <= {row.path for row in exhaustive.base_debt}

    def unavailable(*args, **kwargs):
        raise ValueError("no evidence")

    monkeypatch.setattr(drift_view_projection, "build_flow_verifier", unavailable)
    lost = _check(repo)
    assert not lost.head_flows and {facts.rule for facts in lost.analysis if not facts.complete} == {
        "flow-closure-base", "flow-closure-head",
    }
    assert lost.complete and lost.introduced == narrow.introduced
    assert _decide(lost) == _decide(exhaustive) == _decide(narrow) == ("drift", 1)


def test_stale_touched_repaired_and_existing_debt_keep_distinct_evidence(repo, monkeypatch):
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "current wiki")
    _write(repo, f"{_SRC}/app.py", _NEW)
    _commit(repo, "change the signature")
    stale = _check(repo, page_size=1)
    assert stale.complete, _errors(stale)
    issue, = stale.introduced
    assert _functions(stale.introduced) == [issue]
    assert issue.source == "app.py" and issue.difference.reason == "stale-section"
    assert not stale.base_debt and not stale.resolved and not stale.unclassified

    _edit(repo, _PATH, "## Description", "## Description\n\nWritten by an owner.")
    _write(repo, "docs/guide.md", "# Human guide\n")
    _commit(repo, "touch the page and edit an unrelated guide")
    assert _check(repo, base=start).introduced == (issue,)
    previous = _check(repo)
    assert previous.base_debt == (issue,) and not previous.introduced

    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "regenerate and preserve prose")
    repaired = _check(repo, base=start)
    assert repaired.complete, _errors(repaired)
    assert not repaired.introduced and not repaired.base_debt and not repaired.unclassified
    assert "Written by an owner." in (repo / _WIKI / _PATH).read_text(encoding="utf-8")
    repair_only = _check(repo)
    assert issue in repair_only.resolved and not repair_only.introduced
    _write(repo, f"{_SRC}/app.py", "broken(")
    _write(repo, f"{_WIKI}/{_PATH}", "changed after commit")
    _protect(monkeypatch)
    before = _state(repo)
    assert _check(repo, base=start).introduced == repaired.introduced
    assert _state(repo) == before


def test_manifest_and_renamed_heading_cannot_discharge_a_signature(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "source and old manifest")
    previous = (repo / _WIKI / _PATH).read_text(encoding="utf-8")
    _write(repo, f"{_SRC}/app.py", _NEW)
    api.sync_wiki(_SRC, _WIKI)
    _write(repo, f"{_WIKI}/{_PATH}", previous)
    _commit(repo, "current manifest but stale Markdown")
    stale = _check(repo)
    assert _functions(stale.introduced)
    _edit(repo, _PATH, "## Functions", "## Human function notes")
    _commit(repo, "rename the required heading")
    renamed = _check(repo, base=start)
    missing, = _functions(renamed.introduced)
    assert missing.difference.reason == "missing-section"

    _write(repo, f"{_WIKI}/{MANIFEST_FILENAME}", json.dumps({"sources": {}}))
    _commit(repo, "rewrite ownership metadata")
    untrusted = _check(repo, base=start)
    assert not untrusted.complete and missing in untrusted.introduced
    assert not untrusted.resolved


@pytest.mark.parametrize("old_state, new_state, stale", [
    ("absent", "invalid", False), ("absent", "invalid", True),
    ("invalid", "current", False), ("invalid", "current", True),
    ("current", "invalid", False), ("current", "invalid", True),
])
def test_unverified_ownership_cannot_prove_repairs_or_carried_debt(repo, old_state, new_state, stale):
    api.bootstrap_wiki(_SRC, _WIKI)
    _write(repo, f"{_SRC}/app.py", _NEW)
    manifest = repo / _WIKI / MANIFEST_FILENAME
    valid = manifest.read_bytes()
    if old_state == "absent":
        manifest.unlink()
    elif old_state == "invalid":
        manifest.write_text("{", encoding="utf-8")
    base = _commit(repo, "stale table")
    manifest.write_bytes(valid)
    if not stale:
        api.sync_wiki(_SRC, _WIKI)
    if new_state == "invalid":
        manifest.write_text("{", encoding="utf-8")
    _commit(repo, "change only metadata or repair the table")
    check = _check(repo, base=base, full_scope=True)
    assert not check.complete
    assert not check.resolved and not check.base_debt and not check.introduced
    assert bool(_functions(check.unclassified)) == stale


def test_wiki_only_change_to_generated_link_is_a_regression(repo):
    _write(repo, f"{_SRC}/app.py", _OLD + "\nclass Entry: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "has entity link")
    _edit(repo, _PATH, "../entities/Entry.md", "../entities/Other.md")
    _commit(repo, "change only a generated destination")
    check = _check(repo)
    assert any(r.path == _PATH and r.difference.heading_path[-1:] == ("Classes",)
               for r in check.introduced)


def test_missing_page_and_incomplete_lookup_cannot_erase_proven_drift(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "owns module")
    _write(repo, f"{_SRC}/app.py", _NEW)
    (repo / _WIKI / _PATH).unlink()
    _commit(repo, "missing committed module")
    missing = _check(repo, page_size=1, lookup_limits=LookupLimits(pages=2))
    assert not missing.complete
    assert any(i.path == _PATH and i.difference.reason == "missing-page" for i in missing.introduced)
    assert not missing.resolved


def test_deleted_module_and_entity_need_real_retirement_or_removal(repo):
    _write(repo, f"{_SRC}/gone.py", "class Gone: pass\n")
    for n in range(6):
        _write(repo, f"{_SRC}/kept{n}.py", f"class Other{n}: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "formerly live")
    (repo / _SRC / "gone.py").unlink()
    _commit(repo, "deleted declaration")
    stale = _check(repo)
    paths = {"modules/gone.md", "entities/Gone.md"}
    assert paths == {r.path for r in stale.introduced if r.difference.reason == "obsolete-page"}
    page = repo / _WIKI / "entities/Gone.md"
    original = page.read_text(encoding="utf-8")
    page.write_text(STALE_HEADER + original, encoding="utf-8")
    _commit(repo, "unauthenticated marker")
    assert any(r.path == "entities/Gone.md" for r in _check(repo, base=start).introduced)
    page.write_text(original, encoding="utf-8")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "sync records the removal")
    retired = _check(repo, base=start)
    assert not retired.introduced, retired.introduced
    assert not retired.unclassified and not retired.base_debt


def test_current_page_without_committed_metadata_is_not_clean(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "current wiki")

    def metadata():
        return {path: path.read_bytes() for path in (repo / _WIKI).rglob("*")
                if path.is_file() and path.suffix != ".md"}

    committed = metadata()
    _write(repo, f"{_SRC}/added.py", "class Added: pass\n")
    api.sync_wiki(_SRC, _WIKI)
    for path in metadata().keys() - committed.keys():
        path.unlink()
    for path, content in committed.items():
        path.write_bytes(content)
    _commit(repo, "add a module and only the refreshed Markdown")
    check = _check(repo, base=start)
    assert not check.introduced and _decide(check) == ("incomplete", 2)
    (rule, reason), = _errors(check)
    assert rule == "generated-head"
    for path in ("modules/added.md", "entities/Added.md"):
        assert f"Current page without a recorded owner at {path}" in reason


def test_removed_class_in_a_surviving_module_needs_its_recorded_retirement(repo):
    _write(repo, f"{_SRC}/app.py", "class Gone: pass\n\nclass Kept: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "two classes")
    _write(repo, f"{_SRC}/app.py", "class Kept: pass\n")
    _commit(repo, "remove one class")
    page = repo / _WIKI / "entities/Gone.md"

    def obsolete():
        check = _check(repo, base=start)
        return check, [r.path for r in check.introduced if r.difference.reason == "obsolete-page"]

    assert obsolete()[1] == ["entities/Gone.md"]
    original = page.read_text(encoding="utf-8")
    page.write_text(SOURCE_MEMBER_REMOVED_HEADER + original, encoding="utf-8")
    _commit(repo, "paste the marker without a record")
    assert obsolete()[1] == ["entities/Gone.md"]
    page.write_text(original, encoding="utf-8")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "sync records the retirement")
    assert page.read_text(encoding="utf-8").startswith(SOURCE_MEMBER_REMOVED_HEADER)
    retired, paths = obsolete()
    assert not paths and retired.complete and not retired.introduced, retired.introduced
    assert _decide(retired) == ("clean", 0)


@pytest.mark.parametrize("changes", [
    {"app.py": _NEW},
    {"app.py": _OLD + "\nclass Added: pass\n"},
    {"added.py": "__all__ = ['added']\nclass Added: pass\ndef added(): pass\n"},
    {"store.py": None, "pkg/shelf.py": "class Store: pass\n"},
    {"store.py": "def unrelated(): pass\n", "shelf.py": "class Store: pass\n"},
    {"entry.py": "VALUE = 1\n", "main.py": "__all__ = ['launch']\ndef launch(): pass\n"},
    {"pkg/app.py": "class Other: pass\n"},
    {"store.py": None},
], ids=["signature", "class added", "module added", "module moved", "class moved", "entry point moved",
        "page name collision", "module deleted"])
def test_unrefreshed_change_is_drift_until_a_sync_clears_it(repo, changes):
    _write(repo, f"{_SRC}/store.py", "class Store: pass\n")
    _write(repo, f"{_SRC}/entry.py", "__all__ = ['launch']\ndef launch(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "current wiki")
    for path, text in changes.items():
        if text is None:
            (repo / _SRC / path).unlink()
        else:
            _write(repo, f"{_SRC}/{path}", text)
    _commit(repo, "change the source only")
    stale = _check(repo, base=start)
    # A new or moved page has no owner on record yet. That is the drift, not
    # a reason to withhold it.
    assert _decide(stale) == ("drift", 1), _errors(stale)
    # Whatever the call graph excluded, an exhaustive inspection agrees.
    exhaustive = _check(repo, base=start, graph_limits=GraphLimits(nodes=1))
    assert exhaustive.introduced == stale.introduced
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh the wiki")
    fresh = _check(repo, base=start)
    assert _decide(fresh) == ("clean", 0), (_errors(fresh), fresh.introduced)


def test_ambiguous_duplicate_heading_cannot_mask_an_independent_change(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "valid initial module")
    _write(repo, f"{_SRC}/app.py", _NEW)
    _edit(repo, _PATH, "## Functions", "## Functions\n\n## Functions")
    _commit(repo, "ambiguous")
    result = _check(repo)
    assert not result.complete and _functions(result.introduced)
    assert any("ambiguous" in reason.lower() or "duplicate" in reason.lower()
               for _, reason in _errors(result))


def test_disabled_surfaces_are_not_inferred_from_candidate_claims(repo):
    api.bootstrap_wiki(_SRC, _WIKI, skip_dependencies=True, skip_flows=True, skip_workflows=True)
    _commit(repo, "reduced profile")
    _write(repo, f"{_SRC}/app.py", "\n\n" + _OLD)
    _commit(repo, "line shift")
    clean = _check(repo)
    assert clean.complete, _errors(clean)
    assert not clean.introduced and not clean.base_debt


def test_repairing_one_section_keeps_the_other_as_existing_debt(repo):
    _write(repo, f"{_SRC}/app.py", _OLD + "\nclass Entry: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    page = repo / _WIKI / _PATH
    original = page.read_text(encoding="utf-8")
    _edit(repo, _PATH, "../entities/Entry.md", "../entities/Unrelated.md")
    _edit(repo, _PATH, "run", "obsolete")
    _commit(repo, "two already damaged sections")
    _edit(repo, _PATH, "obsolete", "run")
    _commit(repo, "repair one of them")
    check = _check(repo)
    assert not check.introduced and not check.unclassified
    assert [r.difference.heading_path[-1] for r in check.base_debt] == ["Classes"]
    assert _functions(check.resolved)
    assert page.read_text(encoding="utf-8") != original


@pytest.mark.parametrize(("expected", "base_rows", "head_rows", "inherited"), [
    ("abc", "a", "ab", True),
    ("a", "abc", "ab", True),
    ("ab", "", "a", True),
    ("abc", "ab", "ac", False),
    ("abcd", "a", "ba", False),
    ("a", "abc", "ad", False),
])
def test_partial_repair_requires_only_old_missing_or_extra_rows_in_order(
    repo, expected, base_rows, head_rows, inherited,
):
    def source(names):
        return "class Entry: pass\n" + "".join(f"\ndef {name}(): pass\n" for name in names)

    _write(repo, f"{_SRC}/app.py", source(base_rows))
    api.bootstrap_wiki(_SRC, _WIKI)
    _write(repo, f"{_SRC}/app.py", source(expected))
    _commit(repo, "stale baseline")
    _write(repo, f"{_SRC}/app.py", source(head_rows))
    api.sync_wiki(_SRC, _WIKI)
    _write(repo, f"{_SRC}/app.py", source(expected))
    _commit(repo, "same source with intermediate wiki")
    result = _check(repo)
    assert result.complete, _errors(result)
    assert bool(_functions(result.base_debt)) is inherited
    assert bool(_functions(result.introduced)) is not inherited
    assert not _functions(result.resolved) and not result.unclassified


def test_restoring_a_missing_page_can_leave_existing_row_debt(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    page = repo / _WIKI / _PATH
    partial = page.read_text(encoding="utf-8")
    page.unlink()
    _write(repo, f"{_SRC}/app.py", _OLD + "\ndef another(): pass\n")
    _commit(repo, "both functions absent with the missing page")
    page.write_text(partial, encoding="utf-8")
    _commit(repo, "restore a structurally valid subset")
    result = _check(repo)
    assert _functions(result.base_debt) and not result.introduced and not result.resolved


def test_move_and_collision_check_old_new_and_unchanged_owners(repo):
    _write(repo, f"{_SRC}/fixed/name.py", "class Fixed: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "before")
    (repo / _SRC / "other").mkdir()
    (repo / _SRC / "app.py").rename(repo / _SRC / "other/name.py")
    _commit(repo, "qualify owner of unchanged module")
    stale = _check(repo)
    missing = {r.path for r in stale.introduced if r.difference.reason == "missing-page"}
    assert {"modules/fixed_name.md", "modules/other_name.md"} <= missing
    obsolete = {r.path for r in stale.introduced if r.difference.reason == "obsolete-page"}
    assert {"modules/app.md", "modules/name.md"} <= obsolete
    assert any(r.path == "entities/Fixed.md" for r in stale.introduced)
    assert any(r.path == "index.md" for r in stale.introduced)
    api.bootstrap_wiki(_SRC, "fresh")
    (repo / _WIKI).rename(repo / "original")
    (repo / "fresh").rename(repo / _WIKI)
    _commit(repo, "current structure with qualified destinations")
    clean = _check(repo, base=start)
    assert clean.complete, _errors(clean)
    assert not clean.introduced and not clean.base_debt and not clean.unclassified


def test_guide_only_edit_updates_the_expected_generated_index(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "before guide")
    _write(repo, f"{_WIKI}/guides/guide.md", "# Human guide\n")
    _commit(repo, "guide missing from index")
    result = _check(repo)
    assert any(r.path == "index.md" and r.difference.heading_path[-1:] == ("Guides",)
               for r in result.introduced)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "guide indexed")
    current = _check(repo, base=start)
    assert not current.introduced and not current.base_debt, current.introduced


def _index_sections(rows):
    return {r.difference.heading_path[-1] for r in rows if r.path == "index.md" and r.difference.heading_path}


@pytest.mark.parametrize("gap", ["base", "head"])
@pytest.mark.parametrize("title", ["Workflows", "Guides", "Infrastructure"])
def test_excluded_index_sections_neither_resolve_nor_prove_new_drift(repo, monkeypatch, gap, title):
    api.bootstrap_wiki(_SRC, _WIKI)
    index = repo / _WIKI / "index.md"
    original = index.read_text(encoding="utf-8")
    assert f"## {title}\n" not in original
    stale = original.replace("| Modules | 1 |", "| Modules | 7 |")
    assert stale != original
    stale += f"\n## {title}\n\n- [Missing](missing.md)\n"
    index.write_text(stale.replace("modules/app.md", "modules/other.md"), encoding="utf-8")
    _commit(repo, "stale index sections")
    index.write_text(stale, encoding="utf-8")
    _commit(repo, "repair only the Modules section")
    unchanged = {title, "Surface Overview"}
    control = _check(repo)
    assert _index_sections(control.base_debt) == unchanged
    assert _index_sections(control.resolved) == {"Modules"}

    project = drift_content.project_views

    def limited(*args, **kwargs):
        views = project(*args, **kwargs)
        if kwargs["scope"] != gap:
            return views
        return replace(views, excluded_headings=frozenset(s.casefold() for s in unchanged))

    monkeypatch.setattr(drift_content, "project_views", limited)
    partial = _check(repo)
    assert not partial.complete
    assert _index_sections(partial.resolved) == {"Modules"}
    assert not partial.introduced and not partial.base_debt
    assert _index_sections(partial.unclassified) == (unchanged if gap == "base" else set())


@pytest.mark.parametrize("gap", ["base", "head"])
def test_guide_budget_gap_stays_local_to_unverified_headings(repo, gap):
    api.bootstrap_wiki(_SRC, _WIKI)
    index = repo / _WIKI / "index.md"
    stale = index.read_text(encoding="utf-8") + "\n## Guides\n\n- [Gone](guides/gone.md)\n"
    for scope in ("base", "head"):
        for i in range(6):
            guide = repo / _WIKI / f"guides/guide{i}.md"
            if gap == scope:
                _write(repo, f"{_WIKI}/guides/guide{i}.md", f"# Guide {i}\n")
            else:
                guide.unlink(missing_ok=True)
        index.write_text(stale if scope == "head" else stale.replace("modules/app.md", "modules/other.md"),
                         encoding="utf-8")
        _commit(repo, scope)
    result = _check(repo, lookup_limits=LookupLimits(pages=5))
    assert any(rule == "view-projection-" + gap and "guide roster" in reason for rule, reason in _errors(result))
    assert _index_sections(result.resolved) == {"Modules"}
    assert not result.introduced and not result.base_debt
    assert _index_sections(result.unclassified) == ({"Guides"} if gap == "base" else set())


def test_missing_infrastructure_destination_rechecks_the_generated_index(repo):
    _write(repo, f"{_SRC}/Dockerfile", "FROM scratch\nEXPOSE 8080\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "index links to the Dockerfile")
    destination = "infrastructure/Dockerfile.md"
    assert destination in (repo / _WIKI / "index.md").read_text(encoding="utf-8")
    (repo / _WIKI / destination).unlink()
    _commit(repo, "remove only a generated destination")
    result = _check(repo)
    assert not result.complete
    assert any(rule == "view-projection-head" and "infrastructure" in reason
               for rule, reason in _errors(result))
    assert any(rule == "generated-head" and destination in reason for rule, reason in _errors(result))


def test_first_infrastructure_source_has_no_code_dependency(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    (repo / _SRC / "app.py").unlink()
    _write(repo, f"{_SRC}/README.md", "Project files\n")
    _commit(repo, "wiki with no remaining code files")
    _write(repo, f"{_SRC}/Dockerfile", "FROM scratch\n")
    _commit(repo, "first infrastructure input")
    result = _check(repo)
    assert "Infrastructure" in _index_sections(result.introduced)
    assert any(r.path == "infrastructure/Dockerfile.md" and r.difference.reason == "missing-page"
               for r in result.introduced)


def _languages(check):
    facts, = (rule for rule in check.analysis if rule.rule == "source-languages")
    row, = facts.coverage
    return row


def test_file_in_an_unsupported_language_does_not_qualify_the_verdict(repo):
    _write(repo, f"{_SRC}/run.sh", "echo before\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted wiki")
    _write(repo, f"{_SRC}/run.sh", "echo after\n")
    _write(repo, f"{_SRC}/tools/other.sh", "echo new\n")
    _commit(repo, "scripts only")
    check = _check(repo)
    assert check.complete and _decide(check) == ("clean", 0), _errors(check)
    row = _languages(check)
    assert (row["status"], row["observed"], row["emitted"]) == ("partial", 3, 1)
    assert "shell=2 (run.sh, tools/other.sh)" in row["reason"]
    assert _decide(check, required=("source-languages",)) == ("incomplete", 2)
    _write(repo, f"{_SRC}/app.py", _NEW)
    _commit(repo, "stale module page")
    stale = _check(repo)
    assert _functions(stale.introduced) and _decide(stale) == ("drift", 1), _errors(stale)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh")
    assert _decide(_check(repo, base="HEAD~2")) == ("clean", 0)


@pytest.mark.parametrize("change", ["add", "remove", "move"])
def test_docker_page_lists_copied_scripts_by_path(repo, change):
    script = repo / _SRC / "run.sh"
    _write(repo, f"{_SRC}/Dockerfile", "FROM scratch\nCOPY run.sh app.py /srv/\n")
    if change != "add":
        script.write_text("echo ready\n", encoding="utf-8")
    api.bootstrap_wiki(_SRC, _WIKI)
    page = repo / _WIKI / "infrastructure/Dockerfile.md"
    assert ("Unsupported Copied Sources" in page.read_text(encoding="utf-8")) is (change != "add")
    _commit(repo, "accepted wiki")
    if change == "add":
        script.write_text("echo ready\n", encoding="utf-8")
    elif change == "remove":
        script.unlink()
    else:
        script.rename(script.with_name("start.sh"))
    _commit(repo, "only the script")
    stale = _check(repo)
    assert {item.path for item in stale.introduced} == {"infrastructure/Dockerfile.md"}
    assert _decide(stale) == ("drift", 1), _errors(stale)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh")
    refreshed = _check(repo, base="HEAD~2")
    assert not refreshed.introduced and _decide(refreshed) == ("clean", 0), _errors(refreshed)


def test_removed_script_leaves_earlier_debt_with_the_base(repo):
    """Both sides inspect the same pages, even if only one of them has the script."""
    _write(repo, f"{_SRC}/Dockerfile", "FROM scratch\nCOPY run.sh /srv/\n")
    _write(repo, f"{_SRC}/run.sh", "echo ready\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted wiki")
    _write(repo, f"{_SRC}/start.py", "from app import run\n\nif __name__ == '__main__':\n    run(1)\n")
    _commit(repo, "new entry point without a refresh")
    (repo / _SRC / "run.sh").unlink()
    _commit(repo, "remove the script")
    check = _check(repo)
    assert check.complete and not check.unclassified, _errors(check)
    assert {item.path for item in check.introduced} == {"infrastructure/Dockerfile.md"}
    assert "flows/process-start.md" in {item.path for item in check.base_debt}


def test_module_replaced_by_a_script_leaves_an_obsolete_page(repo):
    _write(repo, f"{_SRC}/tool.py", "def tool():\n    return 1\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted wiki")
    (repo / _SRC / "tool.py").unlink()
    _write(repo, f"{_SRC}/tool.sh", "echo tool\n")
    _commit(repo, "port to shell")
    stale = _check(repo)
    assert any(item.path == "modules/tool.md" and item.difference.reason == "obsolete-page"
               for item in stale.introduced)
    assert _decide(stale) == ("drift", 1), _errors(stale)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh")
    assert _decide(_check(repo, base="HEAD~2")) == ("clean", 0)


def test_pages_from_a_language_plugin_cannot_be_certified(repo, monkeypatch):
    """The check loads no plugins, so it cannot tell whether such a page is current."""
    _write(repo, f"{_SRC}/run.sh", "start() {\n}\n")
    plugin = _write_plugin(
        repo / _SRC / "vendor/shell", plugin_id="shell-extractor",
        components=[{"type": "extractor", "id": "shell", "language": "shell", "entry_point": "shell:Shell"}],
        extra_files={"shell.py": """
            from pathlib import Path

            class Shell:
                def extract(self, src_dir, only_files=None, deep=False):
                    return {
                        path.name: {"language": "shell", "classes": [], "imports": [],
                                    "functions": [{"name": "start", "line": 1}]}
                        for path in Path(src_dir).glob("*.sh")
                    }
        """},
    )
    with monkeypatch.context() as patch:
        patch.chdir(repo / _SRC)
        plugins.install_plugin(str(plugin), yes=True)
    api.bootstrap_wiki(_SRC, _WIKI, trust_source_plugins=True)
    assert "start" in (repo / _WIKI / "modules/run.md").read_text(encoding="utf-8")
    _commit(repo, "accepted wiki")
    _write(repo, f"{_SRC}/run.sh", "stop() {\n}\n")
    _commit(repo, "outdated plugin page")
    check = _check(repo)
    assert not check.complete and _decide(check) == ("incomplete", 2)
    assert ("section-owners", "Committed pages describe unsupported sources: run.sh") in _errors(check)
    # Other pages list the plugin's sources as well. Report no debt for them.
    assert not check.introduced and not check.base_debt and not check.unclassified
    projections = {f"{kind}-projection-{side}" for kind in ("source", "view") for side in ("base", "head")}
    assert projections <= {rule for rule, _ in _errors(check)}

    # The page outlives its script. Restoring the script does not make it current.
    script = repo / _SRC / "run.sh"
    script.unlink()
    _commit(repo, "remove the script without a refresh")
    script.write_text("start() {\n}\n", encoding="utf-8")
    _commit(repo, "restore the script")
    restored = _check(repo)
    assert restored.mapping.base.unread == restored.mapping.head.unread == {"run.sh"}
    assert not restored.complete and _decide(restored) == ("incomplete", 2)


def test_log_presence_drives_index_links_but_log_prose_is_authored(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "wiki includes an architectural log")
    log = repo / _WIKI / "log.md"
    assert "(log.md)" in (log.parent / "index.md").read_text(encoding="utf-8")
    text = log.read_text(encoding="utf-8") + "\nA human log entry.\n"
    log.write_text(text, encoding="utf-8")
    _commit(repo, "append prose")
    edited = _check(repo)
    assert edited.complete and not edited.introduced, _errors(edited)
    log.unlink()
    _commit(repo, "leave dangling log links in index")
    missing = _check(repo, base=start)
    assert any(row.path == "index.md" and row.difference.heading_path[-1:] == ("Log",)
               for row in missing.introduced)
    log.write_text(text, encoding="utf-8")
    _commit(repo, "restore the destination")
    restored = _check(repo)
    assert not restored.introduced and set(missing.introduced) <= set(restored.resolved)


@pytest.mark.parametrize("keep_one", [True, False])
def test_retired_row_under_another_heading_stays_visible(repo, keep_one):
    current = "class Entry: pass\n"
    first = "\ndef keep(): pass\n"
    _write(repo, f"{_SRC}/app.py", current + first + _OLD)
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "two active functions")
    page = repo / _WIKI / _PATH
    table = page.read_text(encoding="utf-8").partition("## Functions")[2]
    _write(repo, f"{_SRC}/app.py", current + (first if keep_one else ""))
    already_stale = _commit(repo, "accept the old generated table as existing debt")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "retire one or both functions")
    clean = _check(repo, base=start)
    assert clean.complete and not clean.introduced, _errors(clean)
    if not keep_one:
        table = "\n".join(line for line in table.split("\n") if "`keep`" not in line)
    _write(repo, f"{_WIKI}/{_PATH}",
           page.read_text(encoding="utf-8").rstrip() + "\n\n## Available functions" + table)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "a withdrawn row survives under another heading")
    assert "`run`" in page.read_text(encoding="utf-8")
    stale = _check(repo, base=start)
    retired, = _functions(stale.introduced)
    assert retired.difference.reason == "obsolete-row" and not stale.resolved
    partial = _check(repo, base=already_stale)
    assert partial.base_debt == (retired,) and not partial.introduced
    assert not _functions(partial.resolved)
    if not keep_one:
        _edit(repo, _PATH, "## Available functions", "## Functions")
        _commit(repo, "keep only one original obsolete row under its canonical heading")
        subset = _check(repo, base=already_stale)
        carried, = _functions(subset.base_debt)
        assert carried.difference.reason == "obsolete-section" and not subset.introduced
        _edit(repo, _PATH, "`run`", "`new_name`")
        _commit(repo, "substitute a different obsolete row")
        replaced = _check(repo, base=already_stale)
        assert _functions(replaced.introduced) and not replaced.base_debt


def test_renamed_retired_table_with_refreshed_metadata_cannot_pass(repo):
    _write(repo, f"{_SRC}/app.py", _OLD + "\nclass Entry: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "active function and class")
    page = repo / _WIKI / _PATH
    table = page.read_text(encoding="utf-8").partition("## Functions")[2]
    _write(repo, f"{_SRC}/app.py", "class Entry: pass\n")
    stale = _commit(repo, "leave the original generated table")
    original, = _functions(_check(repo).introduced)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "retire the final function")
    clean = _check(repo, base=start)
    assert clean.complete and not clean.introduced, _errors(clean)
    _write(repo, f"{_WIKI}/{_PATH}",
           page.read_text(encoding="utf-8").rstrip() + "\n\n## Available functions" + table)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh metadata with a disguised obsolete table")
    assert "`run`" in page.read_text(encoding="utf-8")
    check = _check(repo, base=start)
    retired, = _functions(check.introduced)
    assert retired.difference.reason == "obsolete-section"
    assert not check.resolved
    before = _check(repo, base=stale)
    assert before.base_debt == (original,) and not before.resolved
    _write(repo, f"{_WIKI}/{_PATH}", page.read_text(encoding="utf-8") + "\nAn editorial note.\n")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "add commentary around the same obsolete table")
    assert _functions(_check(repo, base=start).introduced) == [original]
    after = _check(repo, base=stale)
    assert after.base_debt == (original,) and not after.resolved


def test_unchanged_example_is_not_a_renamed_retirement(repo):
    _write(repo, f"{_SRC}/app.py", _OLD + "\nclass Entry: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    page = repo / _WIKI / _PATH
    text = page.read_text(encoding="utf-8")
    example = "\n\n## Legacy format example" + text.partition("## Functions")[2]
    _write(repo, f"{_WIKI}/{_PATH}", text.rstrip() + example)
    api.sync_wiki(_SRC, _WIKI)
    assert example in page.read_text(encoding="utf-8")
    _commit(repo, "authored example coexists with the generated table")
    _write(repo, f"{_SRC}/app.py", "class Entry: pass\n")
    api.sync_wiki(_SRC, _WIKI)
    current = page.read_text(encoding="utf-8")
    assert "## Functions" not in current
    if example not in current:
        _write(repo, f"{_WIKI}/{_PATH}", current.rstrip() + example)
        api.sync_wiki(_SRC, _WIKI)
    assert example in page.read_text(encoding="utf-8")
    _commit(repo, "retire the function and keep the original example")
    result = _check(repo)
    assert result.complete, _errors(result)
    assert not result.introduced and not result.unclassified and not result.base_debt


def test_lost_workflow_keeps_the_previous_destination_until_retired(repo):
    for name in "abc":
        _write(repo, f"{_SRC}/{name}.py", "def read(): pass\n")
    _write(repo, f"{_SRC}/app.py", "import a, b, c\ndef launch(): a.read(); b.read(); c.read()\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "three modules trigger workflow")
    index = repo / _WIKI / "index.md"
    original = index.read_text(encoding="utf-8")
    link = next(line for line in original.splitlines() if "(workflows/launch.md)" in line)

    def with_example(text, copies):
        lead, rest = text.split("\n## ", 1)
        entries = "\n".join(f"  {n + 1}) {link[2:]}" for n in range(copies))
        return f"{lead}\n### Available workflows\n\n{entries}\n\n## {rest}"

    index.write_text(with_example(original, 1), encoding="utf-8")
    documented = _commit(repo, "a list example coexists with the active workflow")
    index.write_text(original, encoding="utf-8")
    _write(repo, f"{_SRC}/app.py", "import a, b\ndef launch(): a.read(); b.read()\n")
    _commit(repo, "now below the threshold")
    stale = _check(repo)
    assert any(r.path == "workflows/launch.md" and r.difference.reason == "obsolete-page"
               for r in stale.introduced)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "retire generated workflow")
    clean = _check(repo, base=start)
    assert not clean.introduced and not clean.base_debt, clean.introduced
    removed = _check(repo, base=documented)
    assert removed.complete and not removed.introduced and not removed.base_debt
    content = index.read_text(encoding="utf-8").rstrip()
    assert link not in content
    index.write_text(f"{content}\n\n## Available workflows\n\n{link}\n\nAn editorial note.\n", encoding="utf-8")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "a withdrawn list entry is still present under a different title")
    assert link in index.read_text(encoding="utf-8")
    annotated = _check(repo, base=start)
    assert any(r.path == "index.md" and r.difference.heading_path[-1:] == ("Workflows",)
               for r in annotated.introduced)
    index.write_text(with_example(content, 1), encoding="utf-8")
    _commit(repo, "move the withdrawn entry into the introduction")
    moved = _check(repo, base=start)
    assert moved.complete and _index_sections(moved.introduced) == {"Workflows"}
    assert not moved.resolved and not moved.unclassified
    unchanged = _check(repo, base=documented)
    assert unchanged.complete and not unchanged.introduced and not unchanged.base_debt

    index.write_text(with_example(content, 2), encoding="utf-8")
    _commit(repo, "a second copy survives alongside the example")
    extra = _check(repo, base=documented)
    assert extra.complete and extra.introduced == moved.introduced
    repeated = _check(repo, base=start)
    assert not repeated.complete and not repeated.resolved
    assert any("Ambiguous repeated retired row" in reason for _, reason in _errors(repeated))


def test_indented_retired_link_is_carried_debt_until_the_rendered_link_is_gone(repo):
    api.bootstrap_wiki(_SRC, _WIKI)
    page = repo / _WIKI / "index.md"
    body = page.read_text(encoding="utf-8").rstrip()
    entry = "- [start](workflows/start.md) - entry: `app.start`"
    page.write_text(f"{body}\n\n## Workflows\n\n{entry}\n", encoding="utf-8")
    debt = _commit(repo, "index contains a retired reference")
    for marker in ("   - ", "  1) "):
        page.write_text(f"{body}\n\n## Available workflows\n\n{marker}{entry[2:]}\n", encoding="utf-8")
        api.sync_wiki(_SRC, _WIKI)
        _commit(repo, "restyle without removing the target")
        check = _check(repo, base=debt)
        assert _index_sections(check.base_debt) == {"Workflows"}
        assert not check.resolved and not check.introduced and not check.unclassified
    lead, rest = body.split("\n## ", 1)
    page.write_text(f"{lead}\n### Available workflows\n\n  1) {entry[2:]}\n\n## {rest}\n", encoding="utf-8")
    _commit(repo, "keep the retired link before the first generated heading")
    moved = _check(repo, base=debt)
    assert moved.complete and _index_sections(moved.base_debt) == {"Workflows"}
    assert not moved.resolved and not moved.introduced and not moved.unclassified
    page.write_text(f"{body}\n\n## Available workflows\n\n    {entry}\n", encoding="utf-8")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "retain only a block of sample code")
    assert _index_sections(_check(repo, base=debt).resolved) == {"Workflows"}


@pytest.mark.parametrize("gap", ["head", "base", "both"])
def test_uncertain_workflow_has_local_effect_on_index_debt_and_retirement(repo, monkeypatch, gap):
    from llm_wiki_cli.services import drift_view_projection as views
    from tests.test_drift_views import _program

    for name in "abc":
        _write(repo, f"{_SRC}/{name}.py", "def work(): return 1\n")
    for name in ("dispatch", "launch", "persist"):
        _write(repo, f"{_SRC}/{name}.py", _program(name))
    _write(repo, f"{_SRC}/run.py", "def main(): pass\nif __name__ == '__main__': main()\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    index = repo / _WIKI / "index.md"
    original = index.read_text(encoding="utf-8")
    process, = (repo / _WIKI / "flows").glob("process-*.md")

    def remove_links(*names):
        return "".join(line for line in original.splitlines(keepends=True)
                       if not any(f"(workflows/{name}.md)" in line for name in names))

    index.write_text(remove_links("dispatch", "persist"), encoding="utf-8")
    _commit(repo, "two missing links")
    _write(repo, f"{_SRC}/run.py", "def main(): pass\n")
    _write(repo, f"{_SRC}/new.py", _program("introduced"))
    stale = remove_links("dispatch", "launch").replace("| Workflows | 3 |", "| Workflows | 9 |")
    index.write_text(stale, encoding="utf-8")
    _commit(repo, "unrelated loss and repair, retained process page, new workflow")
    workflows = views._workflows

    def ambiguous(inventory):
        side = "head" if "new.py" in inventory else "base"
        for row in workflows(inventory):
            yield row
            if row[0] == "dispatch" and gap in (side, "both"):
                yield row

    monkeypatch.setattr(views, "_workflows", ambiguous)
    result = _check(repo)
    assert not result.complete
    assert any(r.path == f"flows/{process.name}" and r.difference.reason == "obsolete-page"
               for r in result.introduced)
    assert any(r.path == "workflows/introduced.md" and r.difference.reason == "missing-page"
               for r in result.introduced)

    def keys(rows):
        return {r.difference.row_key for r in rows if r.path == "index.md"}

    assert {"workflows/launch.md", "workflows/introduced.md", "modules"} <= keys(result.introduced)
    assert keys(result.resolved) == {"workflows/persist.md"}
    assert "workflows/dispatch.md" not in keys(result.introduced + result.base_debt)
    assert "workflows" not in keys(result.introduced + result.resolved)
    if gap == "base":
        assert {"workflows/dispatch.md", "workflows"} <= keys(result.unclassified)
    else:
        assert not keys(result.unclassified)
