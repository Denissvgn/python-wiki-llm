"""Structural verification against committed ranges, including existing debt."""

import json
import re
from dataclasses import replace
from types import SimpleNamespace
from typing import Any

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import bootstrap_runtime, drift_content, drift_view_projection, plugins
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_comparison import compare_page
from llm_wiki_cli.services.drift_content import verify_generated_content
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_python import PythonExport
from llm_wiki_cli.services.drift_reachability import GraphLimits
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.source_retirement import SOURCE_MEMBER_REMOVED_HEADER
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME, SyncManifest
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


def _check(repo, *, base="HEAD~", allow_links=False, **options):
    selected = select_diff_range(repo, f"{base}..HEAD", source_root=_SRC)
    with open_drift_snapshots(
        repo, selected, policy_sha=selected.base_sha, allow_partial=True, allow_links=allow_links,
    ) as snapshots:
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
        assert f"{path}: Current page without a recorded owner" in reason


@pytest.mark.parametrize("damage", [None, "marker", "copy"])
def test_former_page_with_another_name_needs_its_recorded_retirement(repo, damage):
    _write(repo, f"{_SRC}/old.py", "class Shop:\n    def sell(self): pass\n\ndef keep(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "one shop")
    _write(repo, f"{_SRC}/old.py", "def keep(): pass\n")
    _write(repo, f"{_SRC}/games.py", "class _Shop:\n    def play(self): pass\n")
    _commit(repo, "another class needs the page name")
    stale = _check(repo)
    assert _decide(stale) == ("drift", 1), _errors(stale)
    api.sync_wiki(_SRC, _WIKI, force=True)
    page = repo / _WIKI / "entities/old_Shop.md"
    text = page.read_text(encoding="utf-8")
    if damage == "marker":
        page.write_text(text.partition("\n\n")[2], encoding="utf-8")
    elif damage == "copy":
        # No record tells where this page comes from.
        page.with_name("Copied.md").write_text(text, encoding="utf-8")
    _commit(repo, "refresh")
    check = _check(repo, base=start)
    if damage is None:
        assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)
    else:
        assert _decide(check)[0] != "clean"


def test_former_page_can_get_another_number_without_another_name(repo):
    box = "class Box:\n    def {}(self): pass\n\n"
    _write(repo, f"{_SRC}/run.py", box.format("first") + box.format("second"))
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "one file defines a class twice")
    # The class in another file gives all current pages longer names.
    _write(repo, f"{_SRC}/run.py", box.format("second"))
    _write(repo, f"{_SRC}/tool.py", "class Box:\n    def other(self): pass\n")
    _commit(repo, "one definition goes")
    assert _decide(_check(repo)) == ("drift", 1)
    api.sync_wiki(_SRC, _WIKI, force=True)
    _commit(repo, "refresh")
    assert sorted(page.name for page in (repo / _WIKI / "entities").glob("*Box*")) == ["Box.md", "run_Box.md", "tool_Box.md"]
    check = _check(repo, base=start)
    assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)


@pytest.mark.parametrize("change", ["member", "file", "room"])
def test_class_can_go_in_the_first_sync_of_another_version(repo, monkeypatch, change):
    from llm_wiki_cli.services import knowledge_orchestration

    _write(repo, f"{_SRC}/old.py", "class Shop:\n    def sell(self): pass\n\ndef keep(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "one shop")
    if change == "file":
        (repo / _SRC / "old.py").unlink()
    else:
        _write(repo, f"{_SRC}/old.py", "def keep(): pass\n")
    if change == "room":
        _write(repo, f"{_SRC}/games.py", "class _Shop:\n    def play(self): pass\n")
    # Another version does not take over the evidence of a page without a source.
    monkeypatch.setattr(knowledge_orchestration, "__version__", "99.0.0")
    api.sync_wiki(_SRC, _WIKI, force=True)
    page = "entities/old_Shop.md" if change == "room" else "entities/Shop.md"
    assert SyncManifest.load(repo / _WIKI).tombstones[page].last_valid_basis is None
    _commit(repo, "refresh")
    check = _check(repo, base=start)
    assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)


def test_file_with_a_former_class_can_change_after_an_upgrade(repo, monkeypatch):
    from llm_wiki_cli.services import knowledge_orchestration

    _write(repo, f"{_SRC}/old.py", "class Shop: pass\n\ndef keep(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _write(repo, f"{_SRC}/old.py", "def keep(): pass\n")
    api.sync_wiki(_SRC, _WIKI)
    monkeypatch.setattr(knowledge_orchestration, "__version__", "99.0.0")
    api.sync_wiki(_SRC, _WIKI)
    start = _commit(repo, "a former class, and another version")
    _write(repo, f"{_SRC}/old.py", "def keep(value): pass\n")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "an ordinary change")
    check = _check(repo, base=start)
    assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)


def test_index_does_not_expect_a_former_page_that_somebody_has_deleted(repo):
    _write(repo, f"{_SRC}/old.py", "class Shop: pass\n\ndef keep(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _write(repo, f"{_SRC}/old.py", "def keep(): pass\n")
    api.sync_wiki(_SRC, _WIKI)
    start = _commit(repo, "a former class")
    (repo / _WIKI / "entities/Shop.md").unlink()
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "tidy up")
    check = _check(repo, base=start)
    assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)


def _shop(name, member):
    return f'class {name}:\n    """To {member}."""\n\n    def {member}(self): pass\n\n\n'


_TOOLS = "def keep(): pass\n"


@pytest.mark.parametrize("steps", [
    # The class leaves its file in one commit. The next one puts it, or another one, into another file.
    [{"b.py": _TOOLS}, {"a.py": _TOOLS}, {"b.py": _shop("Shop", "sell") + _TOOLS}],
    [{"b.py": _TOOLS}, {"a.py": _TOOLS}, {"b.py": _shop("Shop", "repair") + _TOOLS}],
    # It is copied, and later the original goes.
    [{"b.py": _TOOLS}, {"b.py": _shop("Shop", "sell")}, {"a.py": _TOOLS}],
    # The base knows nothing about a class or a file that comes and goes within the change.
    [{}, {"a.py": _shop("Shop", "sell") + _shop("Till", "open") + _TOOLS}, {"a.py": _shop("Shop", "sell") + _TOOLS}],
    [{}, {"b.py": _shop("Till", "open")}, {"b.py": None}],
    # The class changes before it goes.
    [{}, {"a.py": _shop("Shop", "lend") + _TOOLS}, {"a.py": _TOOLS}],
    # Another file takes the path of the first one, and gets a page of its own.
    [{}, {"a.py": None}, {"a.py": _shop("Till", "open") + _TOOLS}],
])
def test_change_with_several_syncs_is_clean(repo, steps):
    first, *later = steps
    for name, text in {"a.py": _shop("Shop", "sell") + _TOOLS, **first}.items():
        _write(repo, f"{_SRC}/{name}", text)
    api.bootstrap_wiki(_SRC, _WIKI)
    start = previous = _commit(repo, "accepted")
    for number, files in enumerate(later):
        for name, text in files.items():
            if text is None:
                (repo / _SRC / name).unlink()
            else:
                _write(repo, f"{_SRC}/{name}", text)
        api.sync_wiki(_SRC, _WIKI, force=True)
        commit = _commit(repo, f"change {number}")
        for base in {start, previous}:
            check = _check(repo, base=base)
            assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)
        previous = commit


def test_change_with_one_sync_and_a_later_commit_is_drift(repo):
    """The page got a name in this change that neither the base nor the next sync knows."""
    _write(repo, f"{_SRC}/one.py", _shop("Shop", "sell"))
    _write(repo, f"{_SRC}/two.py", _shop("Shop", "repair") + _TOOLS)
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "accepted")
    _write(repo, f"{_SRC}/two.py", _TOOLS)
    api.sync_wiki(_SRC, _WIKI, force=True)
    middle = _commit(repo, "one shop is left and has a shorter page name")
    _write(repo, f"{_SRC}/one.py", _shop("Store", "sell"))
    _commit(repo, "it is called a store now, without a refresh")
    for base in (start, middle):
        assert _decide(_check(repo, base=base)) == ("drift", 1), _errors(_check(repo, base=base))
    api.sync_wiki(_SRC, _WIKI, force=True)
    _commit(repo, "refresh")
    assert _decide(_check(repo, base=start)) == ("clean", 0)


@pytest.mark.parametrize("file_goes", [False, True])
def test_former_page_that_has_to_make_room_is_drift_and_not_a_gap(repo, file_goes):
    """Nobody has written these texts. They belong to the class that is gone."""
    _write(repo, f"{_SRC}/shop.py", '"""Shops."""\n\n\n' + _shop("Shop", "sell").replace("pass", '"""Sell it."""') + _TOOLS)
    api.bootstrap_wiki(_SRC, _WIKI)
    if file_goes:
        (repo / _SRC / "shop.py").unlink()
    else:
        _write(repo, f"{_SRC}/shop.py", '"""Shops."""\n\n\n' + _TOOLS)
    api.sync_wiki(_SRC, _WIKI, force=True)
    start = _commit(repo, "a former class")
    other = "web/shop.py" if file_goes else "store.py"
    _write(repo, f"{_SRC}/{other}", '"""Other shops."""\n\n\n' + _shop("Shop", "repair").replace("pass", '"""Repair it."""'))
    _commit(repo, "another one, without a refresh")
    stale = _check(repo)
    assert _decide(stale) == ("drift", 1), _errors(stale)
    api.sync_wiki(_SRC, _WIKI, force=True)
    _commit(repo, "refresh")
    assert _decide(_check(repo, base=start)) == ("clean", 0)


@pytest.mark.parametrize("before, after, tidy", [
    # The definitions of a class trade places, one comes or one goes. Their names stay where they are.
    ({"a.py": ("sell", "lend")}, {"a.py": ("lend", "sell")}, False),
    ({"a.py": ("sell",)}, {"a.py": ("lend", "sell")}, False),
    ({"a.py": ("sell", "lend")}, {"a.py": ("lend",)}, False),
    # A class moves, alone or together with another one of the same name.
    ({"a.py": ("sell",)}, {"b.py": ("sell",)}, False),
    ({"a.py": ("sell", "lend")}, {"b.py": ("lend", "sell")}, False),
    # The ledger keeps the name of a class that went earlier. A person has taken its page out of the wiki.
    ({"a.py": ("sell",)}, {"b.py": ("repair",)}, True),
])
def test_change_in_a_wiki_with_stable_identities_is_clean(repo, before, after, tidy):
    from llm_wiki_cli import cli
    from llm_wiki_cli.commands import knowledge_cmd

    def write(files):
        for name in ("a.py", "b.py"):
            _write(repo, f"{_SRC}/{name}", "".join(_shop("Shop", member) for member in files.get(name, ())) + _TOOLS)

    write(before)
    api.bootstrap_wiki(_SRC, _WIKI)
    knowledge_cmd.run(cli._build_parser().parse_args(["knowledge", "init", "--wiki-dir", _WIKI, "--bundle-id", "kb_names"]))
    api.sync_wiki(_SRC, _WIKI)
    if tidy:
        write({})
        api.sync_wiki(_SRC, _WIKI)
    start = _commit(repo, "accepted")
    write(after)
    if tidy:
        (repo / _WIKI / "entities/Shop.md").rename(repo / "Shop.md")
    api.sync_wiki(_SRC, _WIKI, force=True)
    _commit(repo, "change")
    check = _check(repo, base=start)
    assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)


@pytest.mark.parametrize("start, steps", [
    # The class moves and changes later, or another one gets its name after a person has moved its page away.
    (("a.py",), [{"b.py": ("sell",)}, {"b.py": ("repair",)}]),
    (("a.py",), [{}, {"b.py": ("repair",)}]),
    (("a.py",), [{"a.py": ("sell",), "b.py": ("repair",)}, {"b.py": ("repair",)}]),
    # Another file has a class with this name, so the page gets a new name. Later, another class comes to the old place.
    (("a.py", "b.py"), [{"b.py": ("sell",), "c.py": ("sell",)}, {"b.py": ("sell",), "c.py": ("repair",)},
                        {"a.py": ("open",), "b.py": ("sell",), "c.py": ("repair",)}]),
])
def test_several_syncs_in_a_wiki_with_stable_identities_are_clean(repo, start, steps):
    """Whoever has a name from the ledger has its identity. The base knows all names that matter here."""
    from llm_wiki_cli import cli
    from llm_wiki_cli.commands import knowledge_cmd

    def write(files):
        for name in ("a.py", "b.py", "c.py"):
            _write(repo, f"{_SRC}/{name}", f'"""{name}"""\n' * (name == "b.py") + "".join(
                _shop("Shop", member) for member in files.get(name, ())) + _TOOLS)

    write({name: ("sell",) for name in start})
    api.bootstrap_wiki(_SRC, _WIKI)
    knowledge_cmd.run(cli._build_parser().parse_args(["knowledge", "init", "--wiki-dir", _WIKI, "--bundle-id", "kb_steps"]))
    api.sync_wiki(_SRC, _WIKI)
    base = _commit(repo, "accepted")
    for step in steps:
        write(step)
        try:
            api.sync_wiki(_SRC, _WIKI, force=True)
        except api.WorkspaceStateError as error:
            advice = re.search(r"'(entities/\w+\.md)' (?:for|to a tracked)(?!.*'entities/\w+\.md' to a tracked)", str(error))
            assert advice is not None, str(error)
            (repo / _WIKI / advice[1]).unlink()
            api.sync_wiki(_SRC, _WIKI, force=True)
        _commit(repo, "a synced step")
        check = _check(repo, base=base)
        assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)


def test_former_page_can_get_the_name_that_a_current_one_had_at_the_base(repo):
    """Two files have one name. The first one has gone, and now another file has its path."""
    for name in ("shop.py", "lib/shop.py"):
        _write(repo, f"{_SRC}/{name}", f'"""File {name}."""\n\n\n' + _TOOLS)
    api.bootstrap_wiki(_SRC, _WIKI)
    (repo / _SRC / "shop.py").unlink()
    api.sync_wiki(_SRC, _WIKI)
    start = _commit(repo, "accepted")
    assert SyncManifest.load(repo / _WIKI).page_source_mappings["modules/shop.md"].source_path == "lib/shop.py"
    _write(repo, f"{_SRC}/shop.py", '"""Another file."""\n\n\ndef other(): pass\n')
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "another file")
    manifest = SyncManifest.load(repo / _WIKI)
    assert manifest.page_source_mappings["modules/shop.md"].source_path == "shop.py" and "modules/shop.md" in manifest.tombstones
    check = _check(repo, base=start)
    assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)


@pytest.mark.parametrize("emptied", ["", '"""The shop."""\n'])
@pytest.mark.parametrize("start", ["new", "former"])
def test_page_of_a_file_without_symbols_depends_on_the_last_sync(repo, start, emptied):
    """It stays if the file had symbols before. A file that comes back without any gets none."""
    package = f"{_SRC}/shop/__init__.py"
    if start == "former":
        _write(repo, package, _shop("Shop", "sell"))
    api.bootstrap_wiki(_SRC, _WIKI)
    if start == "former":
        (repo / package).unlink()
        api.sync_wiki(_SRC, _WIKI)
    base = _commit(repo, "accepted")
    steps = [{package: emptied}] if start == "former" else [
        {package: _shop("Shop", "sell")}, {package: emptied, f"{_SRC}/shop/core.py": _shop("Shop", "sell")}]
    for step in steps:
        for name, text in step.items():
            _write(repo, name, text)
        api.sync_wiki(_SRC, _WIKI)
        _commit(repo, "a synced step")
        check = _check(repo, base=base)
        assert _decide(check) == ("clean", 0), (_errors(check), check.introduced)
    described = "modules/__init__.md" in SyncManifest.load(repo / _WIKI).evidence_baselines
    assert described == (start == "new")


_UPGRADE = "producer-basis-incompatible"


@pytest.mark.parametrize("scope, reason, header, living, expected", [
    ("entity", "source-missing", SOURCE_MEMBER_REMOVED_HEADER, False, True),
    ("entity", "source-missing", STALE_HEADER, False, True),
    ("entity", _UPGRADE, STALE_HEADER, False, True),
    ("module", _UPGRADE, STALE_HEADER, False, True),
    # Another file can have the path of one that is gone, but no class has the number of another one.
    ("module", "source-missing", STALE_HEADER, True, True),
    ("module", "source-mapping-changed", STALE_HEADER, True, False),
    ("entity", "source-missing", STALE_HEADER, True, False),
    ("entity", "source-missing", "", False, False),
    ("entity", "manifest-state-unavailable", STALE_HEADER, False, False),
    ("entity", None, STALE_HEADER, False, False),
])
def test_former_page_needs_a_notice_and_a_record(scope, reason, header, living, expected):
    from llm_wiki_engine.knowledge_evidence import ConceptObservationBasis, hash_json
    from llm_wiki_engine.sync_manifest import ManifestPageSource, ManifestTombstone

    owner = ManifestPageSource(scope, "app.py", "Box", 1) if scope == "entity" else ManifestPageSource(scope, "app.py")
    basis = ConceptObservationBasis(scope, "app.py", "python", hash_json("a"), hash_json("b"))
    tombstones = {}
    if reason is not None:
        tombstones["page.md"] = (
            ManifestTombstone(reason=reason, last_valid_basis=basis) if reason == "source-missing" else
            ManifestTombstone(reason="unknown-provenance", unknown_reason=reason))
    wiki: Any = SimpleNamespace(manifest=SimpleNamespace(
        page_source_mappings={"page.md": owner}, tombstones=tombstones))
    assert drift_content._retired_content("page.md", header + "# Box\n", wiki, {owner} if living else set()) == expected
    assert not drift_content._retired_content("other.md", header + "# Box\n", wiki, set())


def test_moved_script_is_drift_although_its_flow_page_is_current(repo):
    script = "def main():\n    return 1\n\nif __name__ == '__main__':\n    main()\n"
    _write(repo, f"{_SRC}/jobs/run.py", script)
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "a script")
    (repo / _SRC / "jobs/run.py").unlink()
    _write(repo, f"{_SRC}/tasks/run.py", script)
    _commit(repo, "move it")
    stale = _check(repo)
    assert _decide(stale) == ("drift", 1), _errors(stale)
    api.sync_wiki(_SRC, _WIKI, force=True)
    _commit(repo, "refresh")
    assert _decide(_check(repo, base=start)) == ("clean", 0)


def test_two_functions_with_one_generated_behavior_are_clean_after_a_sync(repo):
    for name in "abc":
        _write(repo, f"{_SRC}/{name}.py", f"def {name}(): return 1\n")
    program = "from a import a\nfrom b import b\nfrom c import c\n\ndef launch():\n    a()\n    b()\n    c()\n"
    _write(repo, f"{_SRC}/one/run.py", program)
    api.bootstrap_wiki(_SRC, _WIKI)
    start = _commit(repo, "one workflow")
    _write(repo, f"{_SRC}/two/run.py", program)
    api.sync_wiki(_SRC, _WIKI, force=True)
    _commit(repo, "a second one with the same name")
    assert len(list((repo / _WIKI / "workflows").glob("launch__*.md"))) == 2
    assert _decide(_check(repo, base=start)) == ("clean", 0), _errors(_check(repo, base=start))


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


@pytest.mark.parametrize("copy", [True, False], ids=["copy", "heading"])
def test_duplicate_heading_cannot_mask_an_independent_change(repo, copy):
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "valid initial module")
    _write(repo, f"{_SRC}/app.py", _NEW)
    page = repo / _WIKI / _PATH
    text = page.read_text(encoding="utf-8")
    table = text[text.index("## Functions"):]
    page.write_text(text + "\n" + table if copy else text.replace(table, "## Functions\n\n" + table), encoding="utf-8")
    _commit(repo, "a second heading")
    result = _check(repo)
    # Only a copy of the table makes it doubtful which one a sync replaces.
    assert not result.complete and _functions(result.introduced)
    assert copy is any("ambiguous" in reason.lower() or "duplicate" in reason.lower() for _, reason in _errors(result))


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
    stale += f"\n## {title}\n\n- [Missing]({title.lower()}/missing.md)\n"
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


def test_missing_infrastructure_destination_is_an_obligation_of_its_own(repo):
    _write(repo, f"{_SRC}/Dockerfile", "FROM scratch\nEXPOSE 8080\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "index links to the Dockerfile")
    destination = "infrastructure/Dockerfile.md"
    assert destination in (repo / _WIKI / "index.md").read_text(encoding="utf-8")
    (repo / _WIKI / destination).unlink()
    _commit(repo, "remove only a generated destination")
    result = _check(repo)
    assert result.complete, _errors(result)
    missing, = result.introduced
    assert missing.path == destination and missing.difference.reason == "missing-page"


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
    assert ("section-owners", "Committed pages describe sources that this check cannot read: run.sh") in _errors(check)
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
    assert not restored.mapping.base.unread and restored.mapping.head.unread == {"run.sh"}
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


def test_owner_gap_is_older_only_while_its_source_stays_the_same(repo, monkeypatch):
    _write(repo, f"{_SRC}/odd.py", "class Odd: pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    base = _commit(repo, "accepted")
    names = bootstrap_runtime.build_entity_occurrence_page_map

    def without_a_name(*args):
        return {key: value for key, value in names(*args).items() if key[0] != "Odd"}

    def check(path, text):
        git(repo, "reset", "-q", "--hard", base)
        _write(repo, path, text)
        _commit(repo, "change")
        with monkeypatch.context() as broken:
            broken.setattr(bootstrap_runtime, "build_entity_occurrence_page_map", without_a_name)
            return _check(repo)

    notes = check("NOTES.md", "Unrelated\n")
    assert not notes.complete and notes.attributed().complete
    assert "older-gaps" in {rule.rule for rule in notes.attributed().analysis if not rule.complete}
    edited = check(f"{_SRC}/odd.py", "class Odd:\n    def grow(self): pass\n")
    gaps = {rule.rule for rule in edited.attributed().rules if not rule.complete}
    assert "section-owners" in gaps


def test_page_whose_source_the_target_already_lost_can_be_refreshed(repo):
    _write(repo, f"{_SRC}/gone.py", "class Gone:\n    def stay(self): pass\n\ndef main(): pass\nif __name__ == '__main__': main()\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    (repo / _SRC / "gone.py").unlink()
    _commit(repo, "the target drops a source without a refresh")
    _write(repo, f"{_SRC}/app.py", _NEW)
    _commit(repo, "a change on top")
    stale = _check(repo)
    assert stale.complete and "modules/app.md" in {item.path for item in stale.introduced}
    assert not {item.path for item in stale.introduced} & {"modules/gone.md", "entities/Gone.md"}
    git(repo, "reset", "-q", "--soft", "HEAD~")
    api.sync_wiki(_SRC, _WIKI, force=True)
    _commit(repo, "the same change with a refresh")
    fresh = _check(repo)
    assert fresh.complete, _errors(fresh)
    assert not (fresh.introduced or fresh.base_debt or fresh.unclassified)
    page = repo / _WIKI / "modules/gone.md"
    marked = page.read_text(encoding="utf-8")
    assert marked.startswith(STALE_HEADER)
    page.write_text(marked.replace(STALE_HEADER, "> Still in use.\n\n"), encoding="utf-8")
    _commit(repo, "another mark")
    unmarked = _check(repo, base="HEAD~2")
    assert "modules/gone.md" in {item.path for item in (*unmarked.introduced, *unmarked.unclassified)}


@pytest.mark.parametrize("both", [False, True], ids=["lost-by-the-change", "never-recorded"])
def test_missing_page_record_is_older_only_if_the_base_lacks_it_too(repo, monkeypatch, both):
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    _write(repo, f"{_SRC}/app.py", _OLD + "# A comment changes no page.\n")
    _commit(repo, "comment")
    original = drift_content.map_affected_sections

    def forget(side):
        return replace(side, targets=tuple(replace(target, observed=()) for target in side.targets))

    def without_records(*args, **kwargs):
        mapping = original(*args, **kwargs)
        return replace(mapping, head=forget(mapping.head), base=forget(mapping.base) if both else mapping.base)

    monkeypatch.setattr(drift_content, "map_affected_sections", without_records)
    result = _check(repo)
    assert not result.complete and not result.introduced
    assert result.attributed().complete is both


_TWIN = (
    'class Cart:\n    @property\n    def size(self):\n        """Get."""\n    @size.setter\n'
    '    def size(self, value):\n        """Set."""\n    def other(self):\n        """Other."""\n'
)
def _write_by_hand(repo, page, before):
    target = repo / _WIKI / page
    text = target.read_text(encoding="utf-8")
    assert text.count(before) == 1
    target.write_text(text.replace(before, "| By hand. |"), encoding="utf-8")


def _named_rows(check):
    return [reason for _, reason in _errors(check) if "A sync would drop the edited Description cell" in reason]


@pytest.mark.parametrize("source, page, before, change, lost", [
    # The first Functions heading comes from the docstring.
    ('"""Shop.\n\n## Functions\n\nUse run first.\n"""\n\ndef run():\n    """Run."""\n\ndef other():\n    """Other."""\n',
     "modules/app.md", "| Run. |", ("def other", "def another"), False),
    # A sync keeps one description for each name, the last one.
    (_TWIN, "entities/Cart.md", "| Get. |", ("def other", "def another"), True),
    (_TWIN, "entities/Cart.md", "| Set. |", ("def other", "def another"), False),
    ("def run():\n    \"\"\"Run.\"\"\"\n\ndef other():\n    \"\"\"Other.\"\"\"\n",
     "modules/app.md", "| Run. |", ("def other", "def another"), False),
    # A sync writes the page again even if only a comment changed.
    ('"""Shop.\n\n## Functions\n\nUse run first.\n"""\n\ndef run():\n    """Run."""\n',
     "modules/app.md", "| Run. |", ("def run", "# A comment.\ndef run"), False),
], ids=["docstring-heading", "getter", "setter", "single", "comment"])
def test_edited_description_is_named_exactly_if_a_sync_loses_it(repo, source, page, before, change, lost):
    _write(repo, f"{_SRC}/app.py", source)
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    _write_by_hand(repo, page, before)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "recorded edit")
    assert _check(repo).complete
    _write(repo, f"{_SRC}/app.py", source.replace(*change))
    _commit(repo, "change")
    named = _named_rows(_check(repo))
    api.sync_wiki(_SRC, _WIKI)
    assert ("By hand." not in (repo / _WIKI / page).read_text(encoding="utf-8")) is lost
    assert bool(named) is lost
    _commit(repo, "refresh")
    fresh = _check(repo, base="HEAD~2")
    assert fresh.complete and not fresh.introduced


def test_page_of_a_repeated_class_is_compared_with_its_own_record(repo, monkeypatch):
    source = 'if FLAG:\n    class Cart:\n        """First."""\nelse:\n    class Cart:\n        """Second."""\n'
    _write(repo, f"{_SRC}/app.py", source)
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    _write(repo, f"{_SRC}/app.py", source.replace("First", "New first"))
    _commit(repo, "change")
    seen = {}

    def compare(**options):
        seen[options["locator"]] = options["docstrings"]  # The change comes after its base.
        return compare_page(**options)

    monkeypatch.setattr(drift_content, "compare_page", compare)
    assert _check(repo).complete
    first = seen["llm-wiki://entities/Cart"]
    assert (first.expected, first.previous, first.recorded[0]) == ("New first.", "First.", "First.")
    assert first.semantics["description"] == ("First.", "First.")


def test_page_that_is_two_changes_behind_is_read_with_its_own_docstring(repo):
    source = '"""{}"""\n\ndef run():\n    """Run."""\n'
    _write(repo, f"{_SRC}/app.py", source.format("Shop.\n\n## Functions\n\nUse run first.\n"))
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    _write(repo, f"{_SRC}/app.py", source.format("Shop."))
    _commit(repo, "the heading goes, and nobody runs a sync")
    _write(repo, f"{_SRC}/app.py", source.format("Shop.") + "\ndef other():\n    pass\n")
    _commit(repo, "another function")
    # Neither docstring that the two commits contain explains the first Functions heading of the page.
    check = _check(repo)
    assert check.complete and [item.difference.reason for item in check.introduced] == ["stale-section"], _errors(check)


def test_edited_page_of_a_repeated_class_is_read_with_its_own_docstring(repo):
    # Only the first docstring has the heading of a generated section.
    source = (
        'if FLAG:\n    class Cart:\n        """A cart.\n\n        ## Methods\n\n        Call run first.\n        """\n'
        '        def run(self):\n            """Run."""\n'
        'else:\n    class Cart:\n        """Another cart."""\n        def run(self):\n            """Start."""\n'
    )
    _write(repo, f"{_SRC}/app.py", source)
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    page = repo / _WIKI / "entities/Cart.md"
    page.write_text(page.read_text(encoding="utf-8").replace("A cart.", "My cart."), encoding="utf-8")
    _write_by_hand(repo, "entities/Cart.md", "| Run. |")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "recorded edit")
    _write(repo, f"{_SRC}/app.py", source.replace("Another", "The other"))
    _commit(repo, "change")
    assert _check(repo).complete
    api.sync_wiki(_SRC, _WIKI)
    assert "My cart.\n\n## Methods\n\nCall run first.\n" in page.read_text(encoding="utf-8")
    assert "| By hand. |" in page.read_text(encoding="utf-8")


@pytest.mark.parametrize("whole_file", [False, True], ids=["class", "file"])
def test_code_that_comes_back_does_not_turn_docstrings_into_edits(repo, whole_file):
    keep = "def keep(): pass\n"
    item = 'class Item:\n    def run(self):\n        """Run."""\n    def stop(self):\n        """Stop."""\n'
    _write(repo, f"{_SRC}/app.py", _OLD)
    _write(repo, f"{_SRC}/item.py", item + keep)
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    if whole_file:
        (repo / _SRC / "item.py").unlink()
    else:
        _write(repo, f"{_SRC}/item.py", keep)
    api.sync_wiki(_SRC, _WIKI, force=True)
    gone = _commit(repo, "the class goes away")
    page = repo / _WIKI / "entities/Item.md"
    assert "| Stop. |" in page.read_text(encoding="utf-8")
    _write(repo, f"{_SRC}/item.py", item.partition("    def stop")[0] + keep)
    _commit(repo, "it comes back without a method")
    stale = _check(repo)
    assert stale.complete and stale.introduced, _errors(stale)
    api.sync_wiki(_SRC, _WIKI)
    # A sync forgets the generated texts of a file that is gone. So the page
    # stays as it is, and the changed file gets another one.
    assert (repo / _WIKI / "entities/Item_2.md").is_file() == whole_file
    assert "| Stop. |" not in page.read_text(encoding="utf-8")
    _commit(repo, "refresh")
    fresh = _check(repo, base=gone)
    assert fresh.complete and not fresh.introduced


_RUN = 'def run():\n    """Run."""\n\ndef other():\n    """Other."""\n'


@pytest.mark.parametrize("source, page, before, change, lost", [
    (_RUN, "modules/app.md", "| Run. |", ("", ""), False),
    (_RUN, "modules/app.md", "| Run. |", ("def run", "def start"), True),
    (_TWIN, "entities/Cart.md", "| Other. |", ("", ""), False),
    (_TWIN, "entities/Cart.md", "| Other. |", ("def other", "def another"), True),
    # The page gets its new name although nobody has changed this source.
    (_TWIN, "entities/Cart.md", "| Get. |", ("", ""), True),
    # The record has one text for both rows, the other one comes from the page's former rendering.
    (_TWIN, "entities/Cart.md", None, ("size", "width"), False),
], ids=["module", "module-renamed-row", "entity", "entity-renamed-row", "entity-getter", "nobody-wrote"])
def test_edited_description_follows_a_page_to_its_new_name(repo, source, page, before, change, lost):
    _write(repo, f"{_SRC}/app.py", source)
    api.bootstrap_wiki(_SRC, _WIKI)
    if before:
        _write_by_hand(repo, page, before)
        api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "accepted with an edited description")
    _write(repo, f"{_SRC}/app.py", source.replace(*change))
    _write(repo, f"{_SRC}/more/app.py", "class Cart: pass\n")
    _commit(repo, "a second module and class with these names")
    stale = _check(repo)
    assert {"missing-page", "obsolete-page"} <= {item.difference.reason for item in stale.introduced}
    api.sync_wiki(_SRC, _WIKI, force=True)
    assert not (repo / _WIKI / page).exists()
    kept = [path for path in (repo / _WIKI).rglob("*.md") if "By hand." in path.read_text(encoding="utf-8")]
    assert (not kept) is lost or not before
    assert bool(_named_rows(stale)) is lost and stale.attributed().complete is not lost
    _commit(repo, "refresh")
    fresh = _check(repo, base="HEAD~2")
    assert fresh.complete and not fresh.introduced


def test_sync_that_the_target_owes_decides_which_text_is_lost(repo):
    _write(repo, f"{_SRC}/app.py", _TWIN)
    _write(repo, f"{_SRC}/other.py", "def other(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _write_by_hand(repo, "entities/Cart.md", "| Get. |")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "accepted with an edited description")
    _write(repo, f"{_SRC}/app.py", _TWIN.replace("def other", "def another"))
    owed = _commit(repo, "the target changes the class without a refresh")
    _write(repo, f"{_SRC}/other.py", "def other(more): pass\n")
    _commit(repo, "another file")
    # This change does not touch the page. A sync drops the text all the same.
    stale = _check(repo)
    assert _named_rows(stale) and stale.attributed().complete
    older, = (rule for rule in stale.attributed().analysis if rule.rule == "older-gaps")
    assert any("Description cell of a row: size" in str(row["reason"]) for row in older.coverage)
    api.sync_wiki(_SRC, _WIKI)
    assert "By hand." not in (repo / _WIKI / "entities/Cart.md").read_text(encoding="utf-8")
    _commit(repo, "refresh")
    fresh = _check(repo, base=owed)
    assert fresh.attributed().complete and not (fresh.introduced or fresh.unclassified or fresh.base_debt)

    # The next edit has a page whose source the manifest knows. It is safe.
    _write(repo, f"{_SRC}/app.py", _TWIN)
    api.sync_wiki(_SRC, _WIKI)
    _write_by_hand(repo, "entities/Cart.md", "| Get. |")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "change, refresh and edit")
    edited = _check(repo)
    assert edited.complete and not edited.introduced, _errors(edited)
    api.sync_wiki(_SRC, _WIKI)
    assert not git(repo, "status", "--porcelain")


def test_moved_source_leaves_the_generated_text_of_its_former_path(repo):
    _write(repo, f"{_SRC}/app.py", _RUN)
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    documented = _RUN.replace("Run.", "Run once.")
    _write(repo, f"{_SRC}/app.py", documented)
    _commit(repo, "the target changes a docstring without a refresh")
    (repo / _SRC / "app.py").unlink()
    _write(repo, f"{_SRC}/more/app.py", documented.replace("def run", "def start"))
    _commit(repo, "move the module and rename the function")
    stale = _check(repo)
    # Nobody has written the text that goes away.
    assert stale.introduced and not _named_rows(stale)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh")
    assert _check(repo, base="HEAD~2").complete


@pytest.mark.parametrize("kind, page, start, end", [
    ("flows", "process-app.md", "## Call sequence", "## Data flow"), ("workflows", "flow.md", "## Sequence", "## Touches"),
])
def test_page_that_somebody_took_over_is_only_listed(repo, kind, page, start, end):
    parts = [f"{_SRC}/part{n}.py" for n in range(3)]
    for part in parts:
        _write(repo, part, "def work(): pass\n")
    body = "import part0, part1, part2\n\ndef flow():\n    part0.work()\n    part1.work()\n    part2.work()\n"
    _write(repo, f"{_SRC}/app.py", body + "\nif __name__ == '__main__':\n    flow()\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    generated = _commit(repo, "accepted")
    path = repo / _WIKI / kind / page
    text = path.read_text(encoding="utf-8")
    path.write_text(text[:text.index(start)] + text[text.index(end):], encoding="utf-8")
    api.sync_wiki(_SRC, _WIKI)
    taken = _commit(repo, "remove the generated section")
    # A sync never repairs this page. Only the change that breaks it is told.
    broken = _check(repo, base=generated)
    assert broken.complete and {item.path for item in broken.introduced} == {f"{kind}/{page}"}
    _write(repo, f"{_SRC}/app.py", body.replace("    part2.work()", "    part2.work()\n    part0.work()")
           + "\nif __name__ == '__main__':\n    flow()\n")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "a later change of its code")
    later = _check(repo, base=taken)
    assert later.complete and not (later.introduced or later.base_debt), _errors(later)
    path.unlink()
    _commit(repo, "remove the page")
    # Its text was somebody's own, so nobody has to prove where it went.
    removed = _check(repo, base=taken)
    assert not [reason for rule, reason in _errors(removed) if "historical owner" in reason], _errors(removed)
    assert f"{kind}/{page}" in {item.path for item in (*removed.introduced, *removed.unclassified)}
    api.sync_wiki(_SRC, _WIKI)
    assert start in path.read_text(encoding="utf-8")
    again = _commit(repo, "generate the page again")
    restored = _check(repo, base=taken)
    assert restored.complete and not (restored.introduced or restored.unclassified), _errors(restored)
    # It is a generated page again, so it has to follow the code.
    _write(repo, f"{_SRC}/app.py", body + "\nif __name__ == '__main__':\n    flow()\n")
    _commit(repo, "code only")
    for base in (taken, again):
        stale = _check(repo, base=base)
        assert stale.complete and f"{kind}/{page}" in {item.path for item in (*stale.introduced, *stale.unclassified)}


def test_removed_member_can_stay_in_a_docstring_table(repo):
    kept = "def keep(): pass\n"
    _write(repo, f"{_SRC}/app.py", "def run():\n    pass\n\n" + kept)
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    page = (repo / _WIKI / _PATH).read_text(encoding="utf-8")
    header, rule, row = (line for line in page.splitlines() if line.startswith(("| Function ", "|---", "| `run`")))
    _write(repo, f"{_SRC}/app.py", f'"""Changes.\n\n## Removed\n\n{header}\n{rule}\n{row}\n"""\n\n' + kept)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "remove and document")
    fresh = _check(repo)
    assert fresh.complete, _errors(fresh)
    assert not fresh.introduced


def test_page_of_a_script_changes_its_name_with_its_namesakes(repo):
    script = "def work(): pass\n\nif __name__ == '__main__':\n    work()\n"
    flows = repo / _WIKI / "flows"

    def pages():
        return {path.name for path in flows.glob("process-*.md")}

    _write(repo, f"{_SRC}/one/main.py", script)
    api.bootstrap_wiki(_SRC, _WIKI)
    assert pages() == {"process-main.md"}
    base = _commit(repo, "accepted")
    _write(repo, f"{_SRC}/two/main.py", script)
    stale = _commit(repo, "a second script with this name")
    assert _check(repo).complete and _check(repo).introduced
    api.sync_wiki(_SRC, _WIKI)
    assert pages() == {"process-main-main.md", "process-main-main-2.md"}
    both = _commit(repo, "refresh")
    fresh = _check(repo, base=base)
    assert fresh.complete, _errors(fresh)
    assert not fresh.introduced

    (repo / _SRC / "one/main.py").unlink()
    api.sync_wiki(_SRC, _WIKI)
    assert pages() == {"process-main.md"}
    _commit(repo, "one script goes away")
    alone = _check(repo, base=both)
    assert alone.complete, _errors(alone)
    assert not alone.introduced

    # A link elsewhere would lead nowhere now.
    git(repo, "reset", "-q", "--hard", base)
    _write(repo, f"{_WIKI}/guides/tour.md", "# Tour\n\nSee [the script](../flows/process-main.md).\n")
    api.sync_wiki(_SRC, _WIKI)
    guide = _commit(repo, "guide")
    git(repo, "checkout", "-q", stale, "--", _SRC)
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh")
    linked = _check(repo, base=guide)
    assert any("still refer to the removed flows/process-main.md: guides/tour.md" in str(gap) for gap in _errors(linked))


@pytest.mark.parametrize("change", ["namesake", "removal"])
def test_text_on_the_page_of_an_entry_that_changes_stops_the_sync(repo, change):
    script = "def work(): pass\n\nif __name__ == '__main__':\n    work()\n"
    _write(repo, f"{_SRC}/one/main.py", script)
    api.bootstrap_wiki(_SRC, _WIKI)
    page = repo / _WIKI / "flows/process-main.md"
    text = page.read_text(encoding="utf-8")
    page.write_text(text[:text.index("## Behavior")] + "## Behavior\n\nWhy somebody runs it.\n", encoding="utf-8")
    api.sync_wiki(_SRC, _WIKI)
    base = _commit(repo, "accepted with a text")
    if change == "namesake":
        _write(repo, f"{_SRC}/two/main.py", script)
    else:
        _write(repo, f"{_SRC}/one/main.py", "def work(): pass\n")
    _commit(repo, change)
    stale = _check(repo)
    assert stale.complete and "flows/process-main.md" in {item.path for item in stale.introduced}
    with pytest.raises(Exception, match="human-authored Behavior"):
        api.sync_wiki(_SRC, _WIKI)
    assert page.exists()
    api.sync_wiki(_SRC, _WIKI, force=True)
    assert not page.exists()
    _commit(repo, "refresh")
    fresh = _check(repo, base=base)
    assert not (fresh.introduced or fresh.unclassified)
    # The script still exists in one case. Nothing proves that its text has moved with it.
    assert fresh.complete is (change == "removal"), _errors(fresh)


@pytest.mark.parametrize("repair", ["correct", "remove"])
def test_change_that_repairs_an_unreadable_file_only_answers_for_its_own_side(repo, repair):
    _write(repo, f"{_SRC}/other.py", "def other(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    _write(repo, f"{_SRC}/other.py", "def other(:\n")
    _commit(repo, "the target has a file that cannot be parsed")
    if repair == "correct":
        _write(repo, f"{_SRC}/other.py", "def other(more): pass\n")
    else:
        (repo / _SRC / "other.py").unlink()
    _commit(repo, "repair")
    stale = _check(repo)
    assert not stale.complete and stale.attributed().complete
    assert "modules/other.md" in {item.path for item in (*stale.introduced, *stale.unclassified)}
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "refresh")
    fresh = _check(repo, base="HEAD~2")
    assert fresh.attributed().complete, _errors(fresh.attributed())
    assert not (fresh.introduced or fresh.unclassified or fresh.base_debt)


@pytest.mark.parametrize("repaired", [None, "def other(): pass\n"], ids=["removed", "corrected"])
def test_only_the_accepted_record_knows_the_pages_of_an_unreadable_file(repo, repaired):
    _write(repo, f"{_SRC}/app.py", _OLD + "\nclass Item: pass\n")
    _write(repo, f"{_SRC}/other.py", (
        "class Tool:\n    def use(self): pass\n\ndef other(): pass\n\nif __name__ == '__main__':\n    other()\n"
    ))
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    _write(repo, f"{_SRC}/other.py", "class Tool(:\n")
    _commit(repo, "the target has a file that cannot be parsed")
    if repaired:
        _write(repo, f"{_SRC}/other.py", repaired)
    else:
        (repo / _SRC / "other.py").unlink()
    _write(repo, f"{_SRC}/more.py", "class Item: pass\n")  # gives the page of the other one a new name
    stale = _commit(repo, "repair")
    api.sync_wiki(_SRC, _WIKI, force=True)
    fresh = _commit(repo, "refresh")
    result = _check(repo, base="HEAD~2")
    assert result.attributed().complete, _errors(result.attributed())
    assert not (result.introduced or result.unclassified or result.base_debt)
    # Somebody copies only the pages that list the others.
    git(repo, "reset", "-q", "--hard", stale)
    git(repo, "checkout", "-q", fresh, "--", *(f"{_WIKI}/{name}.md" for name in ("index", "dependencies", "load-order")))
    _commit(repo, "refresh a part of the wiki")
    partial = _check(repo, base="HEAD~2")
    left = {"entities/Item.md", "entities/Tool.md", "flows/process-other.md", *(() if repaired else ("modules/other.md",))}
    assert left <= {item.path for item in (*partial.introduced, *partial.unclassified)}


@pytest.mark.parametrize("submodule", [False, True], ids=["file", "submodule"])
def test_removal_of_an_unreadable_source_leaves_the_other_pages_alone(repo, submodule):
    source = f"{_SRC}/part/other.py"
    _write(repo, source, "class Tool: pass\n\ndef other(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    if submodule:
        # Somebody has generated the wiki from a checkout with this submodule.
        git(repo, "add", ".")
        git(repo, "rm", "-q", "-r", "--cached", f"{_SRC}/part")
        git(repo, "update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},{_SRC}/part")
        git(repo, "commit", "-q", "-m", "accepted")
        git(repo, "rm", "-q", "--cached", f"{_SRC}/part")
    else:
        _commit(repo, "accepted")
        _write(repo, source, "class Tool(:\n")
        _commit(repo, "the target has a file that cannot be parsed")
    (repo / source).unlink()
    stale = _commit(repo, "remove it")
    api.sync_wiki(_SRC, _WIKI, force=True)
    fresh = _commit(repo, "refresh")
    git(repo, "reset", "-q", "--hard", stale)
    git(repo, "checkout", "-q", fresh, "--", *(f"{_WIKI}/{name}.md" for name in ("index", "dependencies", "load-order")))
    _commit(repo, "refresh a part of the wiki")
    partial = _check(repo, base="HEAD~2", allow_links=submodule)
    assert {item.path for item in (*partial.introduced, *partial.unclassified)} == {"entities/Tool.md", "modules/other.md"}


def test_page_is_retired_under_the_owner_that_the_record_names(repo):
    _write(repo, f"{_SRC}/item.py", "class Item: pass\n\ndef item(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _commit(repo, "accepted")
    (repo / _SRC / "item.py").unlink()
    _write(repo, f"{_SRC}/moved.py", "class Item: pass\n\ndef item(): pass\n")
    base = _commit(repo, "the target moves the file without a refresh")
    _write(repo, f"{_SRC}/moved.py", "def item(): pass\n")
    _commit(repo, "remove the class")
    assert "entities/Item.md" in {item.path for item in _check(repo).introduced}
    api.sync_wiki(_SRC, _WIKI, force=True)
    assert (repo / _WIKI / "entities/Item.md").read_text(encoding="utf-8").startswith(STALE_HEADER)
    _commit(repo, "refresh")
    fresh = _check(repo, base=base)
    assert fresh.complete and not (fresh.introduced or fresh.unclassified), _errors(fresh)


def test_rule_of_a_finding_stays_in_the_report_if_all_its_gaps_are_older(repo):
    _write(repo, f"{_SRC}/other.py", "def other(): pass\n")
    _write(repo, f"{_SRC}/third.py", "def third(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    _write(repo, f"{_SRC}/other.py", "def other(more): pass\n")
    _write(repo, f"{_SRC}/third.py", "def third(more): pass\n")
    base = _commit(repo, "accepted, but out of date")
    _write(repo, f"{_SRC}/.gitignore", "*.log\n")
    tip = _commit(repo, "the target moves on")
    git(repo, "reset", "-q", "--hard", base)
    _write(repo, "README.md", "Notes\n")
    _commit(repo, "unrelated")
    selected = select_diff_range(repo, f"{base}..HEAD", source_root=_SRC)
    with open_drift_snapshots(repo, selected, policy_sha=tip, allow_partial=True) as pair:
        result = verify_generated_content(pair, wiki_dir=_WIKI, lookup_limits=LookupLimits(pages=3)).attributed()
    assert result.complete and result.base_debt
    assert "generated-head" in result.definitions()


_CALLER = 'from other import other\n\ndef run():\n    """Run once."""\n    return other()\n'


def _with_a_recorded_edit(repo):
    _write(repo, f"{_SRC}/app.py", _CALLER)
    _write(repo, f"{_SRC}/other.py", "def other(): pass\n")
    api.bootstrap_wiki(_SRC, _WIKI)
    page = repo / _WIKI / _PATH
    page.write_text(page.read_text(encoding="utf-8").replace("| Run once. |", "| By hand. |"), encoding="utf-8")
    api.sync_wiki(_SRC, _WIKI)
    _commit(repo, "accepted with an edited description")
    return page


def test_gap_of_a_page_is_older_only_if_the_change_leaves_the_page_as_it_is(repo):
    _with_a_recorded_edit(repo)
    _write(repo, f"{_SRC}/app.py", _CALLER.replace("def run()", "def start()"))
    base = _commit(repo, "the target renames the function without a refresh")
    for path, text, older in (
        ("other.py", "def other(more=1): pass\n", True),
        ("app.py", _CALLER.replace("def run()", "def start(more)"), False),
    ):
        git(repo, "reset", "-q", "--hard", base)
        _write(repo, f"{_SRC}/{path}", text)
        _commit(repo, "change")
        result = _check(repo)
        assert not result.complete, path
        assert result.attributed().complete is older, path


def test_storage_gap_is_older_only_if_the_change_leaves_the_wiki_alone(repo):
    _with_a_recorded_edit(repo)
    page = repo / _WIKI / _PATH
    page.write_text(page.read_text(encoding="utf-8").replace("By hand.", "By hand, again."), encoding="utf-8")
    base = _commit(repo, "the target has an edit that no sync recorded")
    _write(repo, f"{_SRC}/app.py", _CALLER.replace("run()", "run(more)"))
    _commit(repo, "code only")
    result = _check(repo)
    assert not result.complete and result.attributed().complete
    git(repo, "reset", "-q", "--hard", base)
    _write(repo, f"{_SRC}/app.py", _CALLER.replace("run()", "run(more)"))
    page.write_text(page.read_text(encoding="utf-8").replace("`()`", "`(more)`"), encoding="utf-8")
    _commit(repo, "code and page, both by hand")
    assert not _check(repo).attributed().complete
