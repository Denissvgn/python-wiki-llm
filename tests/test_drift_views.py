"""Global and graph view discovery on both committed trees."""

from dataclasses import replace
import random

from llm_wiki_cli import api
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_dependents import discover_dependents
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_sections import RecordedOwnership, read_recorded_ownership
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_cli.services.drift_views import discover_views
from llm_wiki_cli.services.extraction_service import get_call_graph, get_inventory
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, collect_wiki_pages
from tests.test_change_selection import git
from tests.test_drift_reachability import _pair
from tests.test_exact_change_ranges import _commit, _write


def _program(entry="launch", modules="abc"):
    return ("".join(f"import {name}\n" for name in modules)
            + f"__all__ = ['{entry}']\ndef {entry}():\n"
            + "".join(f"    {name}.work()\n" for name in modules))


def test_workflow_allocation_retains_every_owner_across_permutations(tmp_path):
    for name in "abc":
        _write(tmp_path, f"{name}.py", "def work(): pass\n")
    for name, count in (("_prepare", 2), ("run_request", 3), ("_write", 2)):
        for i in range(count):
            _write(tmp_path, f"pkg{i}/{name}.py", _program(name))
    for i in range(2):
        _write(tmp_path, f"pkg{i}/engine.py", "import a, b, c\nclass Engine:\n"
               "    def operation(self): a.work(); b.work(); c.work()\n")
    _write(tmp_path, "same.py", _program("save") + "def _save(): a.work(); b.work(); c.work()\n")
    _write(tmp_path, "other.py", _program("Save"))
    _write(tmp_path, "single.py", _program("only"))
    inventory = get_inventory(str(tmp_path), deep=True)
    graph = get_call_graph(inventory)
    assert len(graph) == len({portable_path_key(name) for name in graph}) == 13
    assert {row["entry_module_path"] for row in graph.values()} == set(inventory) - {"a.py", "b.py", "c.py"}
    assert {row["entry"] for row in graph.values() if row["entry_module_path"] == "same.py"} == {
        "same.save", "same._save",
    }
    assert graph["only"]["entry"] == "single.only"
    items = list(inventory.items())
    assert get_call_graph(dict(reversed(items))) == graph
    random.Random(239).shuffle(items)
    assert get_call_graph(dict(items)) == graph
    _write(tmp_path, "natural.py", _program(next(name for name in graph if name.startswith("save__"))))
    reserved = get_call_graph(get_inventory(str(tmp_path), deep=True))
    assert len(reserved) == len({portable_path_key(name) for name in reserved}) == 14
    assert any(row["entry"] == f"natural.{name}" for name, row in reserved.items())


def _discover(endpoint, affected, *, full=False, wiki="wiki", limits=LookupLimits()):
    return discover_views(endpoint, affected, wiki_dir=wiki, scope="head", global_change=full,
                          limits=limits, recorded=read_recorded_ownership(endpoint, wiki, limits=limits))


def test_committed_workflows_flows_and_global_sections_match_bootstrap(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    for name in "abcdef":
        _write(root, f"src/{name}.py", "def work(): return 1\n")
    _write(root, "src/app.py", _program())
    _write(root, "src/other.py", _program("backup", "def"))
    api.bootstrap_wiki("target/src", "target/wiki", api_contracts=True)
    base = _commit(root, "generated views")
    _write(root, "src/a.py", "def work(): return 2\n")
    _commit(root, "changed leaf")
    selection = select_diff_range(root, "HEAD~..HEAD", source_root="src")
    bootstrap = {p.relative_path for p in collect_wiki_pages(root / "wiki")
                 if p.kind not in (PageKind.LOG, PageKind.MODULES, PageKind.ENTITIES)}
    _write(root, "wiki/workflows/launch.md", "# Uncommitted title\n")
    with open_drift_snapshots(root, selection, policy_sha=base) as pair:
        affected = discover_dependents(pair).head
        result = _discover(pair.head, affected)
        global_result = _discover(pair.head, affected, full=True)
    assert result.evidence.complete and global_result.evidence.complete
    assert {page.path for page in global_result.pages} == bootstrap
    pages = {page.path: page for page in result.pages}
    assert set(pages) == {
        "index.md", "dependencies.md", "api-contracts.md", "load-order.md",
        "flows/api-launch.md", "workflows/launch.md",
    }
    workflow = pages["workflows/launch.md"]
    assert workflow.source == pages["flows/api-launch.md"].source == "app.py"
    assert workflow.locator == "llm-wiki://workflows/launch"
    assert [s.title for s in workflow.sections] == ["Sequence", "Touches"]
    assert all(s.locator.startswith(workflow.locator + "#section/") for s in workflow.sections)
    assert "Call sequence" in {s.title for s in pages["flows/api-launch.md"].sections}
    assert "Module graph" in {s.title for s in pages["dependencies.md"].sections}
    assert "Operations" in {s.title for s in pages["api-contracts.md"].sections}
    assert "Modules" in {s.title for s in pages["index.md"].sections}


def test_overwritten_workflows_keep_both_owners_and_flow_ids_resolve_against_all_entries(tmp_path):
    base = {f"{name}.py": "def work(): pass\n" for name in "abc"}
    base.update({"first.py": _program(), "second.py": _program()})
    with _pair(tmp_path / "repo", base, {"first.py": _program() + "# changed\n"}) as pair:
        side = discover_dependents(pair).head
        graph = get_call_graph(pair.head.accepted.inventory.inventory)
        assert len(graph) == 2
        result = _discover(pair.head, side)
    assert not result.evidence.complete
    assert {p.path: p.source for p in result.pages if p.kind is PageKind.WORKFLOWS} == {
        f"workflows/{name}.md": row["entry_module_path"] for name, row in graph.items()
    }
    assert {p.path for p in result.pages if p.kind is PageKind.FLOWS} == {"flows/api-launch-first.md"}
    assert not any("Colliding" in reason for reason in result.evidence.limitations)
    assert all(not page.sections for page in result.pages)


def test_same_file_workflow_collision_before_dictionary_merge(tmp_path):
    base = {f"{name}.py": "def work(): pass\n" for name in "abc"}
    base["wiki/index.md"] = "# Index\n\n## Workflows\n"
    base["app.py"] = _program() + "def _launch(): a.work(); a.work(); a.work()\n"
    with _pair(tmp_path / "repo", base, {"app.py": _program() + "def _launch(): a.work(); b.work(); c.work()\n"}) as pair:
        affected = discover_dependents(pair)
        before = _discover(pair.base, affected.base)
        after = _discover(pair.head, affected.head)
    assert before.evidence.complete and after.evidence.complete
    assert {p.path for p in before.pages if p.kind is PageKind.WORKFLOWS} == {"workflows/launch.md"}
    pages = [p for p in after.pages if p.kind is PageKind.WORKFLOWS]
    assert {p.symbol for p in pages} == {"_launch", "launch"}
    assert len({portable_path_key(p.path) for p in pages}) == 2


def test_last_of_101_flows_and_missing_whole_page_targets(tmp_path):
    entries = [f"entry{i:03}" for i in range(101)]
    program = ("from leaf import run\n" + f"__all__ = {entries!r}\n"
               + "".join(f"def {name}(): pass\n" for name in entries[:-1])
               + "def entry100(): run()\n")
    content = {"app.py": program, "leaf.py": "def run(): pass\n", "wiki/index.md": "# Index\n\n## Modules\n",
               "wiki/flows/api-entry100.md": ("# Last\n\n**Entry point:** `entry100` (`api`)\n"
                                               "## Behavior\n\n## Data flow\n\n### Step data\n")}
    with _pair(tmp_path / "repo", content, {"leaf.py": "def run(): return 2\n"}) as pair:
        side = discover_dependents(pair).head
        # A lookalike header cannot claim sections without recorded ownership.
        unknown = _discover(pair.head, side)
        assert not any(p.sections for p in unknown.pages if p.kind is PageKind.FLOWS)
        recorded = RecordedOwnership(
            frozenset(), {"flows/api-entry100.md": "app.py"}, "fixture",
            {"flows/api-entry100.md": ("app.py", "entry100", "api")},
        )
        result = discover_views(pair.head, side, wiki_dir="wiki", scope="head",
                                global_change=False, recorded=recorded)
        full = discover_views(pair.head, side, wiki_dir="wiki", scope="head",
                              global_change=True, recorded=recorded)
        idle = _discover(pair.head, replace(side, paths=frozenset(), flows=()))
    assert not idle.pages and idle.evidence.complete
    assert result.evidence.complete and len(result.pages) == 5
    assert full.evidence.complete and len(full.pages) == 105
    flow, = (page for page in result.pages if page.kind is PageKind.FLOWS)
    assert flow.path == "flows/api-entry100.md"
    assert [s.locator for s in flow.sections] == [
        "llm-wiki://flows/api-entry100#section/Last~1/Data%20flow~1",
        "llm-wiki://flows/api-entry100#section/Last~1/Data%20flow~1/Step%20data~1",
    ]
    assert all(not p.sections for p in result.pages if p.source is None and p.kind != PageKind.INDEX)


def test_record_byte_selector_and_page_limits_leave_explicit_gaps_and_keep_paths(tmp_path):
    markdown = "# Index\n\n## Modules\n"
    size = len(markdown.encode())
    with _pair(tmp_path / "repo", {"app.py": "def f(): pass\n", "wiki/index.md": markdown},
               {"app.py": "def f(): return 2\n"}) as pair:
        side = discover_dependents(pair).head
        at_limit = _discover(pair.head, side, limits=LookupLimits(
            pages=4, selectors=4, bytes=size * 2, expanded_bytes=size,
        ))
        assert at_limit.evidence.complete
        for limits in ({"pages": 3}, {"selectors": 3}, {"records": 1},
                       {"bytes": size * 2 - 1}, {"expanded_bytes": size - 1}):
            partial = _discover(pair.head, side, limits=LookupLimits(**limits))
            assert not partial.evidence.complete
            assert {p.path for p in partial.pages} == {p.path for p in at_limit.pages}
            assert partial.evidence.coverage[0]["omitted"] > 0
            assert any("budget" in item for item in partial.evidence.limitations)


def test_unsafe_wiki_and_duplicate_generated_heading_do_not_certify_unique_ownership(tmp_path):
    before = {"a.py": "def f(): return 1\n", "wiki/index.md": "# Index\n\n## Modules\n\n## MODULES\n"}
    with _pair(tmp_path / "repo", before, {"a.py": "def f(): return 2\n"}) as pair:
        side = discover_dependents(pair).head
        for wiki in ("../outside", "Wiki", "a.py"):
            refused = _discover(pair.head, side, wiki=wiki)
            assert not refused.evidence.complete
            assert all(not page.sections for page in refused.pages)
        duplicate = _discover(pair.head, side)
    assert not duplicate.evidence.complete
    assert "Ambiguous generated heading at index.md" in duplicate.evidence.limitations
