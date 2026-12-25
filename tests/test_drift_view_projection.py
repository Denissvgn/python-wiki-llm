"""Source-only view generation against independently materialized code-docs pages."""

from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import bootstrap_runtime, entrypoints, sync_runtime
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_content import verify_generated_content
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_mapping import map_affected_sections
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_cli.services.drift_view_projection import _view_workflows, project_views
from llm_wiki_cli.services.extraction_service import AmbiguousWorkflowOwner, get_inventory
from llm_wiki_cli.services.infrastructure_sync import infrastructure_tombstone_markdown
from llm_wiki_engine.sync_manifest import SyncManifest
from llm_wiki_engine.wiki_surface import PageKind, collect_wiki_pages
from tests.test_change_selection import git
from tests.test_drift_openapi import _operation, _query, _spec
from tests.test_drift_snapshots import _forbidden, _protect, _state
from tests.test_drift_views import _program
from tests.test_exact_change_ranges import _commit, _write

_ALL = frozenset({
    PageKind.INDEX, PageKind.DEPENDENCIES, PageKind.LOAD_ORDER, PageKind.API_CONTRACTS,
    PageKind.FLOWS, PageKind.WORKFLOWS,
})


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    return tmp_path


@contextmanager
def _views(repo, specs=()):
    selection = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(
        repo, selection, policy_sha=selection.base_sha, required_specs=specs, allow_partial=True,
    ) as pair:
        impact = map_affected_sections(pair, wiki_dir="wiki")
        manifest = SyncManifest.load(pair.base.root / "wiki")

        def project(side="head", *, enabled=_ALL, accepted_manifest=manifest, **kwargs):
            endpoint, mapping = (pair.base, impact.base) if side == "base" else (pair.head, impact.head)
            return project_views(
                endpoint, mapping, retained_paths=frozenset(manifest.sources), scope=side,
                prior=pair.base, accepted_manifest=accepted_manifest, enabled=enabled, **kwargs,
            )

        yield project, manifest


def _generated(repo, folder):
    return {p.relative_path: p.path.read_text(encoding="utf-8")
            for p in collect_wiki_pages(repo / folder) if p.kind in _ALL}


def _closure(views):
    """Count each stage of the static analysis that accompanies the pages."""
    facts, = views.analysis
    return {row["origin"]: (row["status"], row["observed"], row["emitted"]) for row in facts.coverage}


@pytest.mark.parametrize("data_flow", [True, False])
def test_full_render_matches_independent_bootstrap_ignoring_stale_wiki(repo, monkeypatch, data_flow):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/app.py", _program() + "class User: pass\n")
    _write(repo, "src/web.py", (
        "from fastapi import FastAPI\napp = FastAPI()\n"
        "@app.get('/items')\ndef items(): return []\n"
    ))
    _spec(repo, {"/items": {"get": _operation()}}, "src/api.json")
    api.bootstrap_wiki("src", "wiki", skip_data_flow=not data_flow, api_contracts=True, openapi_file="api.json")
    before = _generated(repo, "wiki")
    _commit(repo, "baseline")
    _spec(repo, {"/items": {"get": _operation(parameters=[_query("size", True)])}}, "src/api.json")
    _write(repo, "src/app.py", _program("start") + "class User: pass\n")
    _write(repo, "wiki/index.md", "# Wrong\n\n## Modules\n\n- wrong\n")
    _commit(repo, "source changed")
    api.bootstrap_wiki("src", "reference", skip_data_flow=not data_flow, api_contracts=True, openapi_file="api.json")
    after = _generated(repo, "reference")
    _protect(monkeypatch)
    monkeypatch.setattr(bootstrap_runtime, "_generated_diagram_style", _forbidden)
    monkeypatch.setattr(entrypoints, "_detect_plugin_entries", _forbidden)
    state = _state(repo)
    with _views(repo, ("src/api.json",)) as (project, _):
        for side, expected in (("base", before), ("head", after)):
            result = project(side, data_flow=data_flow)
            assert result.evidence.complete, result.evidence.limitations
            assert result.active == expected.keys()
            assert result.pages == expected
    assert _state(repo) == state


def test_entry_points_without_a_generated_module_match_the_bootstrap(repo):
    _write(repo, "src/cli.py", "def main(): pass\n")
    # This module documents nothing, so neither it nor its entry gets a page.
    # The second script names a target outside the sources. Its page has no
    # source, so a sync only lists it.
    _write(repo, "src/__main__.py", "if __name__ == '__main__':\n    from cli import main\n\n    main()\n")
    _write(repo, "src/pyproject.toml", "[project]\nname = 'tool'\n\n[project.scripts]\n"
           "tool = 'cli:main'\nother = 'elsewhere.cli:main'\n")
    api.bootstrap_wiki("src", "wiki", api_contracts=True)
    before = _generated(repo, "wiki")
    _commit(repo, "baseline")
    _write(repo, "src/cli.py", "def main(): return 1\n")
    _commit(repo, "source changed")
    api.bootstrap_wiki("src", "reference", api_contracts=True)
    after = _generated(repo, "reference")
    assert "**Source:**" in after["flows/process-tool.md"]
    assert "**Source:**" not in after["flows/process-other.md"] and "flows/process-main.md" not in after
    with _views(repo) as (project, _):
        for side, expected in (("base", before), ("head", after)):
            result = project(side)
            assert result.evidence.complete, result.evidence.limitations
            assert result.standing == {"flows/process-other.md"}
            assert result.pages == {path: text for path, text in expected.items() if path not in result.standing}


def test_new_and_retired_workflow_threshold_and_retired_entity_use_base_custody(repo):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/app.py", _program() + "class User: pass\nclass Keep: pass\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "baseline")
    _write(repo, "src/app.py", _program(modules="ab") + "class Keep: pass\n")
    api.sync_wiki("src", "wiki")
    _commit(repo, "retired")
    with _views(repo) as (project, _):
        enabled = _ALL - {PageKind.API_CONTRACTS}
        before = project("base", enabled=enabled)
        after = project(enabled=enabled)
    assert before.evidence.complete and after.evidence.complete
    assert before.active is not None and after.active is not None
    assert before.active - after.active == {"workflows/launch.md"}
    assert "### Retired source members" in after.pages["index.md"]
    assert after.pages["index.md"] == (repo / "wiki/index.md").read_text(encoding="utf-8")


def test_workflow_owner_migration_preserves_behavior_and_references_across_collisions(repo):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/first.py", _program())
    api.bootstrap_wiki("src", "wiki", skip_flows=True)
    wiki = repo / "wiki"
    legacy = wiki / "workflows/launch.md"
    behavior = "\n\nOnly the first owner can receive this prose.\n"
    legacy.write_text(legacy.read_text() + behavior)
    example = "[example](../workflows/launch.md)"
    samples = (f"\nSample: `{example}`.\n\n    {example}\n\n\t{example}\n"
               f"\n```markdown\n{example}\n```\n")
    guide = ("# Start\n\n[run](../workflows/launch.md#behavior)\n"
             '\n```mermaid\nflowchart LR\nclick Run "../workflows/launch.md#behavior"\n```\n' + samples)
    _write(repo, "wiki/guides/start.md", guide)
    api.sync_wiki("src", "wiki")
    _write(repo, "src/second.py", _program())
    api.sync_wiki("src", "wiki", dry_run=True)
    assert legacy.read_text().endswith(behavior)
    api.sync_wiki("src", "wiki")
    pages = {p.name: p.read_text() for p in (wiki / "workflows").glob("*.md")}
    assert len(pages) == 2 and not legacy.exists()
    first, = (name for name, text in pages.items() if "`first.launch`" in text)
    assert pages[first].endswith(behavior)
    assert sum(behavior in text for text in pages.values()) == 1
    assert (wiki / "guides/start.md").read_text() == guide.replace("launch.md#behavior", first + "#behavior")
    assert all(f"(workflows/{name})" in (wiki / "index.md").read_text() for name in pages)
    api.sync_wiki("src", "wiki")
    assert pages == {p.name: p.read_text() for p in (wiki / "workflows").glob("*.md")}
    _write(repo, "src/second.py", _program(modules="ab"))
    api.sync_wiki("src", "wiki")
    assert list((wiki / "workflows").glob("*.md")) == [legacy]
    assert legacy.read_text().endswith(behavior)
    assert (wiki / "guides/start.md").read_text() == guide


def test_stored_legacy_workflow_moves_even_without_source_changes(repo, monkeypatch):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    for owner in ("alpha", "beta"):
        _write(repo, f"src/{owner}.py", _program())
    graph = bootstrap_runtime.get_call_graph(get_inventory("src", deep=True))
    owner, = (name for name, row in graph.items() if row["entry_module_path"] == "beta.py")
    with monkeypatch.context() as legacy:
        legacy.setattr(bootstrap_runtime, "get_call_graph", lambda _: {"launch": graph[owner]})
        legacy.setattr(sync_runtime, "get_call_graph", bootstrap_runtime.get_call_graph)
        api.bootstrap_wiki("src", "wiki", skip_flows=True)
        api.sync_wiki("src", "wiki")
    wiki = repo / "wiki"
    assert (wiki / "workflows/launch.md").exists()
    api.sync_wiki("src", "wiki")
    assert {p.stem for p in (wiki / "workflows").glob("*.md")} == graph.keys()
    assert all(f"(workflows/{name}.md)" in (wiki / "index.md").read_text() for name in graph)
    assert "(workflows/launch.md)" not in (wiki / "index.md").read_text()


@pytest.mark.parametrize("live", [
    "- Continue here\n\n    [run](../workflows/launch.md)\n",
    "[run][id]\n\n[id]: ../workflows/launch.md\n",
    '```mermaid\nflowchart LR\nclick Run "../workflows/launch.md"\n```\n',
    'Read <a href="../workflows/launch.md#behavior">release instructions</a>.\n',
    '<div>\n<A HREF=../workflows/l&#97;unch.md#behavior>release instructions</A>\n</div>\n',
])
def test_workflow_migration_still_rejects_live_targets_next_to_code(repo, monkeypatch, live):
    old = "workflows/launch.md"
    _write(repo, "wiki/" + old, "# Launch\n")
    _write(repo, "wiki/guides/start.md", "# Start\n\n`[example](../workflows/launch.md)`\n\n" + live)
    # Simulate a destination that the writer could not repair. In particular,
    # a four-space list continuation can be a rendered link, not a code block.
    monkeypatch.setattr(sync_runtime, "rewrite_workflow_links", lambda text, *args, **kwargs: text)
    with pytest.raises(sync_runtime.GeneratedSurfacePruneError, match="unresolved workflow reference"):
        sync_runtime._workflow_link_updates(repo / "wiki", {old: "workflows/launch__123.md"})


@pytest.mark.parametrize("adding", [True, False])
def test_workflow_peer_changes_classify_moved_destinations_in_both_directions(repo, adding):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/first.py", _program())
    _write(repo, "src/other.py", _program(modules="ab" if adding else "abc"))
    api.bootstrap_wiki("src", "wiki", skip_flows=True)
    _commit(repo, "baseline")
    old = {f"workflows/{p.name}" for p in (repo / "wiki/workflows").glob("*.md")}
    _write(repo, "src/other.py", _program(modules="abc" if adding else "ab"))
    _commit(repo, "only the peer changed")
    new = {f"workflows/{name}.md" for name in bootstrap_runtime.get_call_graph(get_inventory("src", deep=True))}
    assert old.isdisjoint(new) and len(old | new) == 3
    selection = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
    assert {issue.path: issue.difference.reason for issue in result.introduced
            if issue.kind is PageKind.WORKFLOWS} == {
        **dict.fromkeys(old, "obsolete-page"), **dict.fromkeys(new, "missing-page"),
    }


@pytest.mark.parametrize("reason", ["entry", "occupied", "reference"])
def test_uncertain_workflow_moves_stop_before_writing_even_with_force(repo, reason):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/first.py", _program())
    api.bootstrap_wiki("src", "wiki", skip_flows=True)
    _write(repo, "src/other.py", _program())
    wiki = repo / "wiki"
    if reason == "entry":
        old = wiki / "workflows/launch.md"
        old.write_text(old.read_text().replace("`first.launch`", "`other.launch`"))
    elif reason == "reference":
        _write(repo, "wiki/guides/start.md", "# Start\n\n[run][id]\n\n[id]: ../workflows/launch.md\n")
    else:
        graph = bootstrap_runtime.get_call_graph(get_inventory("src", deep=True))
        target, = (name for name, row in graph.items() if row["entry_module_path"] == "first.py")
        _write(repo, f"wiki/workflows/{target}.md", "# Authored\n")
    before = {p: p.read_bytes() for p in wiki.rglob("*.md")}
    with pytest.raises(api.WorkspaceStateError, match="workflow"):
        api.sync_wiki("src", "wiki", force=True)
    assert {p: p.read_bytes() for p in wiki.rglob("*.md")} == before


def test_repeated_exact_workflow_declaration_only_blocks_its_own_destination(repo):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/app.py", _program() + "def launch(): a.work(); b.work(); c.work()\n")
    _write(repo, "src/safe.py", _program("publish"))
    inventory = get_inventory("src", deep=True)
    with pytest.raises(AmbiguousWorkflowOwner):
        bootstrap_runtime.get_call_graph(inventory)
    uncertain = set()
    pages, gaps = _view_workflows(inventory, uncertain=uncertain)
    assert pages.keys() == {"workflows/publish.md"}
    assert uncertain == {"workflows/launch.md"}
    assert len(gaps) == 1
    assert next(iter(uncertain)) in next(iter(gaps))


def test_last_of_101_flows_uses_full_index_and_accepted_categories(repo):
    names = [f"entry{i:03}" for i in range(101)]
    content = (f"__all__ = {names!r}\n" + "".join(f"def {name}(): pass\n" for name in names[:-1])
               + "def entry100(): return 1\n")
    _write(repo, "src/app.py", content)
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_dependencies=True)
    _commit(repo, "opt out")
    _write(repo, "src/app.py", content.replace("return 1", "return 2"))
    _commit(repo, "change only last flow")
    with _views(repo) as (project, manifest):
        disabled = project(enabled=frozenset({PageKind.INDEX}))
        assert disabled.evidence.complete
        assert disabled.pages.keys() == {"index.md"}
        assert "entry100" not in disabled.pages["index.md"]
        enabled = frozenset({PageKind.INDEX, PageKind.FLOWS})
        policy = {"flows": {"enabled": True, "categories": ["api"]}}
        result = project(enabled=enabled, accepted_manifest=replace(manifest, surfaces=policy))
        assert result.evidence.complete, result.evidence.limitations
        assert result.active is not None and len(result.active) == 102
        assert "flows/api-entry100.md" in result.pages
        assert "flows/api-entry000.md" in result.pages["index.md"]
        policy["flows"]["categories"] = ["http"]
        only_http = project(enabled=enabled, accepted_manifest=replace(manifest, surfaces=policy))
        assert only_http.evidence.complete, only_http.evidence.limitations
        assert only_http.pages == disabled.pages


def test_missing_export_and_overwritten_workflow_do_not_certify_an_empty_roster(repo):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/app.py", _program())
    _spec(repo, {"/items": {"get": _operation()}}, "src/api.json")
    api.bootstrap_wiki("src", "wiki", api_contracts=True, openapi_file="api.json")
    _commit(repo, "baseline")
    _write(repo, "src/other.py", _program())
    (repo / "src/api.json").unlink()
    _commit(repo, "ambiguous and missing")
    with _views(repo, ("src/api.json",)) as (project, _):
        result = project()
    assert not result.evidence.complete and result.active is None
    assert {"index.md", "dependencies.md", "load-order.md"} <= result.pages.keys()
    assert len([p for p in result.pages if p.startswith("workflows/launch__")]) == 2
    assert "workflows" not in result.excluded_headings
    assert any("OpenAPI" in reason for reason in result.evidence.limitations)
    assert not any("workflow" in reason for reason in result.evidence.limitations)


def test_colliding_workflows_keep_independent_stale_and_matching_pages(repo, monkeypatch):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    for name in ("dispatch", "launch", "publish", "verify"):
        _write(repo, f"src/{name}.py", _program(name))
    api.bootstrap_wiki("src", "wiki", skip_flows=True)
    expected = _generated(repo, "wiki")
    _commit(repo, "unique generated workflows")

    # Exact overwrite, portable case collision and normalization within a file.
    _write(repo, "src/other.py", _program("dispatch"))
    _write(repo, "src/alternate.py", _program("Launch"))
    _write(repo, "src/local.py", _program("save") + "def _save(): a.work(); b.work(); c.work()\n")
    stale = "workflows/publish.md"
    clean = "workflows/verify.md"
    _write(repo, "wiki/" + stale, expected[stale].replace("1. `a.work`", "1. `missing.work`"))
    _write(repo, "wiki/" + clean, expected[clean] + "\nAuthored behavior.\n")
    _commit(repo, "mixed workflow ownership")

    selection = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
        issues = [issue for issue in result.introduced if issue.kind is PageKind.WORKFLOWS]
        assert [(issue.path, issue.difference.heading_path[-1]) for issue in issues
                if issue.difference.heading_path] == [(stale, "Sequence")]
        assert len({issue.path for issue in issues if "__" in issue.path}) == 6
        assert not any(issue.path == clean for issue in result.unclassified)
        assert not any(clean in gap or stale in gap for rule in result.rules
                       if rule.rule == "generated-head" for gap in rule.limitations)

        def projected():
            return project_views(
                pair.head, result.mapping.head, retained_paths=frozenset(), scope="head",
                enabled=frozenset({PageKind.INDEX, PageKind.WORKFLOWS}),
            )

        views = projected()
        assert views.evidence.complete and views.active is not None
        graph = bootstrap_runtime.get_call_graph(pair.head.accepted.inventory.inventory)
        assert views.pages.keys() == {"index.md"} | {f"workflows/{name}.md" for name in graph}
        assert views.pages[stale] == expected[stale] and views.pages[clean] == expected[clean]
        assert "workflows" not in views.excluded_headings
        for name in graph:
            assert f"(workflows/{name}.md)" in views.pages["index.md"]
        graph["publish"]["entry_module_path"] = "elsewhere.py"
        monkeypatch.setattr(bootstrap_runtime, "get_call_graph", lambda inventory: graph)
        mismatched = projected()
        assert not mismatched.evidence.complete and mismatched.active is None
        assert mismatched.pages.keys() == views.pages.keys() - {stale}
        assert any(stale in gap for gap in mismatched.evidence.limitations)


def test_exclude_tests_applies_to_optional_graphs_without_dropping_index_modules(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_dependencies=True)
    _commit(repo, "baseline")
    _write(repo, "src/test_echo.py", "__all__ = ['echo']\ndef echo(): return 2\n")
    _commit(repo, "test addition")
    with _views(repo) as (project, manifest):
        enabled = _ALL - {PageKind.API_CONTRACTS}
        include = {kind: {"enabled": True} for kind in ("flows", "dependencies")}
        exclude = {kind: {"enabled": True, "exclude_tests": True} for kind in include}
        complete = project(enabled=enabled, accepted_manifest=replace(manifest, surfaces=include))
        result = project(enabled=enabled, accepted_manifest=replace(manifest, surfaces=exclude))
        assert complete.evidence.complete and result.evidence.complete
        assert "flows/api-echo.md" in complete.pages and "flows/api-echo.md" not in result.pages
        assert "test_echo" in result.pages["index.md"]
        for path in ("dependencies.md", "load-order.md"):
            assert "test_echo" in complete.pages[path] and "test_echo" not in result.pages[path]
        invalid = project(enabled=enabled, accepted_manifest=replace(
            manifest, surfaces={"flows": {"enabled": True, "exclude_tests": "False"}},
        ))
        assert not invalid.evidence.complete and invalid.active is None


def test_full_collector_and_unsupported_sections_preserve_independent_results(repo, monkeypatch):
    _write(repo, "src/app.py", "__all__ = ['run']\ndef run(): return 1\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "baseline")
    _write(repo, "src/app.py", "__all__ = ['run']\ndef run():\n" + "    print('data')\n" * 20)
    _commit(repo, "more effects than fit in the rendered collector prefix")
    with _views(repo) as (project, _):
        enabled = _ALL - {PageKind.API_CONTRACTS}
        result = project(enabled=enabled | {PageKind.GUIDES, PageKind.INFRASTRUCTURE})
        assert result.evidence.complete and not result.excluded_headings
        assert result.active is not None and "flows/api-run.md" in result.active
        path = "flows/api-run.md"
        assert path in result.pages
        effects_only = project(enabled=enabled)
        assert effects_only.evidence.complete
        proof = effects_only.flow_verification[path]
        assert proof.scoped.observed == proof.scoped.emitted == 20
        assert not (proof.scoped.reason or proof.traversal.reason or proof.reachable.reason)
        assert _closure(effects_only) == dict.fromkeys(
            ("flow-traversal", "flow-effects", "flow-reachable-effects"), ("complete", 1, 1),
        )
        # The Markdown describes the bounded collector. Verification uses
        # the additional source observations and must not rewrite this text.
        assert "observed: 20, emitted: 8, omitted: 12" in result.pages[path]
        assert result.pages[path] == effects_only.pages[path]
        from llm_wiki_cli.services import drift_traversal, drift_view_projection

        def bounded(*args, **kwargs):
            return drift_traversal.build_flow_verifier(*args, **kwargs, limits=drift_traversal.TraversalLimits(bytes=1))

        with monkeypatch.context() as broken:
            broken.setattr(drift_view_projection, "build_flow_verifier", bounded)
            failed = project(enabled=enabled)
        # Losing the analysis leaves the rendered page and its verdict intact.
        assert failed.pages == effects_only.pages and failed.evidence.complete
        assert set(_closure(failed).values()) == {("unavailable", None, 0)}
        assert {row["reason"] for row in failed.analysis[0].coverage} == {"Call graph bytes exhausted"}
        # Losing the calls that the page renders does not.
        monkeypatch.setattr(bootstrap_runtime, "resolve_call_edges", lambda inventory: [])
        incomplete = project(enabled=enabled)
        assert not incomplete.evidence.complete
        assert incomplete.pages.keys() == {"index.md", "dependencies.md", "load-order.md"}
        assert set(_closure(incomplete).values()) == {("unavailable", None, 0)}


@pytest.mark.parametrize("removed", [True, False])
def test_missing_selected_provider_is_not_a_proven_external_leaf(repo, removed):
    _write(repo, "src/app.py", "from service import parse\n__all__=['start']\ndef start(): return parse('a')\n")
    _write(repo, "src/service.py", "from original import consume\ndef parse(x): return consume(x)\n")
    provider = "def consume(x): return x\n"
    if removed:
        _write(repo, "src/original.py", provider)
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "base")
    if removed:
        (repo / "src/original.py").unlink()
    else:
        _write(repo, "src/original.py", provider)
    _commit(repo, "change selected providers")
    selection = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
    path = "flows/api-start.md"
    present, missing = result.base_flows[path], result.head_flows[path]
    if not removed:
        present, missing = missing, present
    assert not present.traversal.reason and not present.reachable.reason
    assert missing.traversal.reason and missing.reachable.reason
    assert missing.reachable.observed is None


def test_unbound_initializer_does_not_hide_known_effects_or_structural_drift(repo):
    source = ("__all__ = ['run']\n@dynamic\nclass Client: pass\ndef run():\n    Client()\n"
              + "    print('data')\n" * 20)
    _write(repo, "src/app.py", source)
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "unsupported class body with a separately limited callable")
    path = "flows/api-run.md"
    markdown = (repo / "wiki" / path).read_text(encoding="utf-8")
    _write(repo, "wiki/" + path, markdown.replace("## Call sequence", "## Call sequence\n\nStale sequence"))
    _commit(repo, "independent structural change")
    selection = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
    assert {item.path for item in result.introduced} == {path}
    # The hand edit no longer matches the committed store. That alone blocks
    # the verdict, independently of the constructor nobody can resolve.
    assert {facts.rule for facts in result.rules if not facts.complete} == {"section-head", "section-mapping"}
    effects = result.head_flows[path].scoped
    assert effects.observed is None and effects.emitted >= 20
    assert effects.reason and "12 known omissions" not in effects.reason
    facts = next(facts for facts in result.analysis if facts.rule == "flow-closure-head")
    row = next(row for row in facts.coverage if row["origin"] == "flow-effects")
    assert row["status"] == "partial" and (row["observed"], row["emitted"]) == (1, 0)


def test_effect_capture_budget_is_distinct_from_the_presentation_limit(repo, monkeypatch):
    from llm_wiki_cli.services import drift_effects, drift_traversal

    _write(repo, "src/app.py", "__all__ = ['run']\ndef run(): pass\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "baseline")
    _write(repo, "src/app.py", "__all__ = ['run']\ndef run():\n" + "    print('data')\n" * 20)
    _commit(repo, "add effects")
    capture = drift_effects.build_effect_evidence

    def bounded(endpoint, inventory, **kwargs):
        return capture(endpoint, inventory, **{**kwargs, "limits": drift_effects.EffectLimits(records=9)})

    with _views(repo) as (project, _):
        original = project(enabled=_ALL - {PageKind.API_CONTRACTS})
        monkeypatch.setattr(drift_traversal, "build_effect_evidence", bounded)
        result = project(enabled=_ALL - {PageKind.API_CONTRACTS})
    assert original.evidence.complete and result.evidence.complete
    assert result.pages == original.pages
    assert _closure(result) == {
        "flow-traversal": ("complete", 1, 1), "flow-effects": ("partial", 1, 0),
        "flow-reachable-effects": ("partial", 1, 0),
    }
    proof = result.flow_verification["flows/api-run.md"]
    assert not proof.traversal.reason
    for effects in (proof.scoped, proof.reachable):
        assert effects.reason and (effects.emitted, effects.clipped, effects.observed) == (9, 11, 20)


@pytest.mark.parametrize("broken", ["first", "middle", "zlast"])
@pytest.mark.parametrize("failure", ["owner", "renderer"])
def test_invalid_flow_isolated_from_other_committed_mismatches(repo, monkeypatch, broken, failure):
    from llm_wiki_cli.services import drift_mapping

    names = ("first", "middle", "zlast")
    _write(repo, "src/app.py", f"__all__ = {names!r}\n" + "".join(f"def {name}(): pass\n" for name in names))
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "three flow pages")
    paths = {name: f"flows/api-{name}.md" for name in names}
    for path in paths.values():
        markdown = (repo / "wiki" / path).read_text(encoding="utf-8")
        _write(repo, "wiki/" + path, markdown.replace("## Call sequence", "## Call sequence\n\nStale sequence"))
    _commit(repo, "three independently stale sections")
    discover = drift_mapping.discover_views
    render = bootstrap_runtime._generate_flow_md

    def changed_owner(*args, **kwargs):
        views = discover(*args, **kwargs)
        return replace(views, pages=tuple(replace(p, source="other.py") if p.path == paths[broken] else p
                                          for p in views.pages))

    def failed_render(flow, *args, **kwargs):
        if flow["entry"]["symbol"] == broken:
            raise ValueError("unavailable")
        return render(flow, *args, **kwargs)

    if failure == "owner":
        monkeypatch.setattr(drift_mapping, "discover_views", changed_owner)
    else:
        monkeypatch.setattr(bootstrap_runtime, "_generate_flow_md", failed_render)
    selection = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
    assert not result.complete
    assert {item.path for item in result.introduced} == set(paths.values()) - {paths[broken]}
    assert any(paths[broken] in gap for rule in result.rules if rule.rule == "view-projection-head"
               for gap in rule.limitations)


def test_guide_titles_use_each_committed_roster_and_charged_rechecks(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki")
    before = (repo / "wiki/index.md").read_text(encoding="utf-8")
    _commit(repo, "baseline")
    _write(repo, "src/app.py", "def service(): return 2\n")
    content = "# Guide title\n\nPrivate narrative.\n"
    _write(repo, "wiki/guides/example.md", content)
    _commit(repo, "unsynced guide")
    api.sync_wiki("src", "wiki")
    reference = (repo / "wiki/index.md").read_text(encoding="utf-8")
    _write(repo, "wiki/guides/example.md", "# Uncommitted title\n")
    enabled = _ALL - {PageKind.API_CONTRACTS}
    with _views(repo) as (project, _):
        size = len(content.encode())
        old = project("base", enabled=enabled)
        new = project(enabled=enabled, limits=LookupLimits(bytes=2 * size, expanded_bytes=size))
        assert old.evidence.complete and new.evidence.complete
        assert old.pages["index.md"] == before
        assert new.pages["index.md"] == reference
        assert "[Guide title](guides/example.md)" in reference and "Private narrative." not in reference
        partial = project(enabled=enabled, limits=LookupLimits(bytes=2 * size - 1))
        assert not partial.evidence.complete
        assert partial.active == new.active and partial.excluded_headings == {"guides", "surface overview"}


def test_infrastructure_page_and_index_follow_the_changed_source(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    api.bootstrap_wiki("src", "wiki")
    expected = (repo / "wiki/index.md").read_text(encoding="utf-8")
    assert "## Infrastructure" in expected
    _commit(repo, "recorded infrastructure")
    _write(repo, "src/app.py", "def service(): return 2\n")
    _write(repo, "src/Dockerfile", "FROM scratch\nWORKDIR /app\n")
    _commit(repo, "changed inputs")
    with _views(repo) as (project, _):
        enabled = (_ALL - {PageKind.API_CONTRACTS}) | {PageKind.INFRASTRUCTURE}
        baseline = project("base", enabled=enabled)
        assert baseline.evidence.complete, baseline.evidence.limitations
        assert baseline.pages["index.md"] == expected
        after = project(enabled=enabled)
        assert after.evidence.complete and not after.excluded_headings
        page = "infrastructure/Dockerfile.md"
        assert "`/app`" in after.pages[page] and "`/app`" not in baseline.pages[page]


def _action_source(*, revised=False) -> str:
    second_input = "  added:\n    required: false\n" if revised else ""
    second_output = "  digest:\n    description: Verification digest\n" if revised else ""
    step = "Verify the binding" if revised else "Bind revisions"
    use = "owner/verify@v2" if revised else "owner/verify@v1"
    return (
        "name: Verify\ninputs:\n  provider-sha:\n    required: true\n" + second_input
        + "outputs:\n  decision:\n    description: Decision\n" + second_output
        + f"runs:\n  using: composite\n  steps:\n    - name: {step}\n      uses: {use}\n"
    )


def test_changed_existing_github_action_projects_stale_and_repaired_sections(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    source = "integrations/wiki-integrity/drift/action.yml"
    destination = "infrastructure/integrations_wiki-integrity_drift_action_yml.md"
    _write(repo, "src/" + source, _action_source())
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    page = repo / "wiki" / destination
    notes = "Operators should review the bound event before retrying."
    _write(repo, "wiki/" + destination, page.read_text().split("## Notes\n\n")[0] + "## Notes\n\n" + notes + "\n")
    base = _commit(repo, "accepted Action and authored notes")
    _write(repo, "src/" + source, _action_source(revised=True))
    _commit(repo, "updated Action without matching wiki edit")
    with _views(repo) as (project, _):
        after = project(enabled=frozenset({PageKind.INDEX, PageKind.INFRASTRUCTURE}))
    assert after.evidence.complete, after.evidence.limitations
    owner, = after.infrastructure
    assert (owner.path, owner.source, owner.kind) == (destination, source, PageKind.INFRASTRUCTURE)
    expected = after.pages[destination]
    assert "## Inputs\n\n- `provider-sha`\n- `added`" in expected
    assert "## Outputs\n\n- `decision`\n- `digest`" in expected
    assert "## Runtime\n\n- `composite`" in expected
    assert "## Steps\n\n- `Verify the binding`" in expected
    assert "## Action references\n\n- `owner/verify@v2`" in expected
    assert f"]({destination})" in after.pages["index.md"]
    stale = _check_range(repo, base)
    assert stale.complete, [(rule.rule, rule.limitations) for rule in stale.rules if not rule.complete]
    headings = {item.difference.heading_path[-1] for item in stale.introduced if item.path == destination}
    assert headings == {"Inputs", "Outputs", "Steps", "Action references"}

    _write(repo, "wiki/" + destination, page.read_text().replace("## Runtime\n\n- `composite`", "## Runtime\n\n- `node22`"))
    _commit(repo, "stale runtime section")
    runtime = _check_range(repo, base)
    assert runtime.complete and any(item.path == destination and item.difference.heading_path[-1:] == ("Runtime",)
                                    for item in runtime.introduced)

    api.sync_wiki("src", "wiki")
    _commit(repo, "regenerated Action documentation")
    assert notes in page.read_text() and page.read_text().count(notes) == 1
    repaired = _check_range(repo, base)
    assert repaired.complete and not repaired.introduced and not repaired.base_debt and not repaired.unclassified


def test_changed_github_action_with_new_colliding_destination_moves_its_page(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    _write(repo, "src/caller_tools/action.yml", _action_source())
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    base = _commit(repo, "unique accepted Action")
    _write(repo, "src/caller_tools/action.yml", _action_source(revised=True))
    _write(repo, "src/caller/tools/action.yml", _action_source())
    _commit(repo, "changed Action and destination collision")
    with _views(repo) as (project, _):
        after = project(enabled=frozenset({PageKind.INDEX, PageKind.INFRASTRUCTURE}))
    old, = after.departed
    assert after.evidence.complete and old.path == "infrastructure/caller_tools_action_yml.md"
    assert len(after.infrastructure) == 2 and old.path not in after.pages
    _assert_follows_sync(repo, base)


@pytest.mark.parametrize("header", [
    "**Path:** `other/action.yml`\n**Format:** `github_action`",
    "**Path:** `action.yml`\n**Format:** `github_action`\n**Path:** `other/action.yml`",
    "**Path:** `action.yml`\n**Format:** `github_action`\n\n  **Path:** `other/action.yml`",
    "**Path:** `action.yml`\n**Format:** `github_action`\n\n__Path:__ `other/action.yml`",
    "**Path:** `action.yml`\n**Format:** `github_action`\n\n   __Format:__ `compose`",
], ids=["wrong-path", "duplicate-path", "indented-path", "underscored-path", "conflicting-format"])
def test_changed_github_action_replaces_any_accepted_page_header(repo, header):
    _write(repo, "src/app.py", "def service(): return 1\n")
    _write(repo, "src/action.yml", _action_source())
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    destination = "infrastructure/action_yml.md"
    page = repo / "wiki" / destination
    original = "**Path:** `action.yml`\n**Format:** `github_action`"
    assert original in page.read_text()
    _write(repo, "wiki/" + destination, page.read_text().replace(original, header))
    base = _commit(repo, "mismatched accepted Action page header")
    _write(repo, "src/action.yml", _action_source(revised=True))
    _commit(repo, "changed Action below a header that the source contradicts")
    stale = _check_range(repo, base)
    assert stale.complete
    assert "stale-header" in {item.difference.reason for item in stale.base_debt if item.path == destination}
    assert {item.path for item in stale.introduced} == {destination}
    api.sync_wiki("src", "wiki", force=True)
    _commit(repo, "a sync writes the header from the source")
    repaired = _check_range(repo, base)
    assert repaired.complete and not (repaired.introduced or repaired.base_debt or repaired.unclassified)
    assert original in page.read_text()


def _check_range(repo, base):
    selection = select_diff_range(repo, f"{base}..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as pair:
        return verify_generated_content(pair, wiki_dir="wiki")


def _wiki_pages(repo):
    return {path.relative_to(repo / "wiki").as_posix(): path.read_text(encoding="utf-8")
            for path in (repo / "wiki").rglob("*.md") if path.name != "log.md"}


def _assert_follows_sync(repo, base):
    """The findings name exactly the pages that a sync changes, and it resolves all of them."""
    before = _wiki_pages(repo)
    stale = _check_range(repo, base)
    api.sync_wiki("src", "wiki", force=True)
    _commit(repo, "refresh")
    after = _wiki_pages(repo)
    changed = {path for path in before.keys() | after.keys() if before.get(path) != after.get(path)}
    assert stale.complete, [(rule.rule, rule.limitations) for rule in stale.rules if not rule.complete]
    assert {item.path for item in stale.introduced} == changed
    fresh = _check_range(repo, base)
    assert fresh.complete, [(rule.rule, rule.limitations) for rule in fresh.rules if not rule.complete]
    assert not (fresh.introduced or fresh.base_debt or fresh.unclassified)
    return changed


_FORMATS = {
    "Dockerfile": ("FROM python:3.12\n", "FROM python:3.13\nEXPOSE 80\n"),
    "compose.yaml": ("services:\n  web:\n    image: nginx:1\n", "services:\n  db:\n    image: redis:7\n"),
    ".github/workflows/ci.yml": (
        "name: CI\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: make\n",
        "name: CI\non: [push, pull_request]\njobs:\n  lint:\n    runs-on: ubuntu-latest\n    steps:\n      - run: make\n"),
    ".circleci/config.yml": (
        "version: 2.1\njobs:\n  a:\n    docker:\n      - image: x:1\n    steps:\n      - checkout\n",
        "version: 2.1\njobs:\n  b:\n    docker:\n      - image: x:2\n    steps:\n      - checkout\n"),
    "k8s/pod.yml": ("apiVersion: v1\nkind: Pod\nmetadata:\n  name: a\n", "apiVersion: v1\nkind: Service\nmetadata:\n  name: b\n"),
}


@pytest.mark.parametrize("source", _FORMATS)
def test_edit_move_and_removal_of_infrastructure_follow_a_sync(repo, source):
    first, second = _FORMATS[source]
    _write(repo, "src/app.py", "def service(): return 1\n")
    _write(repo, "src/" + source, first)
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    base = _commit(repo, "accepted page")
    _write(repo, "src/" + source, second)
    _commit(repo, "edit")
    edited = _assert_follows_sync(repo, base)
    page, = edited - {"index.md"}
    base = git(repo, "rev-parse", "HEAD")
    moved = "moved/" + source
    (repo / "src" / moved).parent.mkdir(parents=True)
    (repo / "src" / source).rename(repo / "src" / moved)
    _commit(repo, "move")
    # A CI file counts only in its own directory, so its move is a removal.
    assert {page, "index.md"} <= _assert_follows_sync(repo, base)
    base = git(repo, "rev-parse", "HEAD")
    (repo / "src" / moved).unlink()
    _commit(repo, "removal")
    _assert_follows_sync(repo, base)
    base = git(repo, "rev-parse", "HEAD")
    _write(repo, "src/app.py", "def service(value): return value\n")
    _commit(repo, "a later change to the code")
    assert "modules/app.md" in _assert_follows_sync(repo, base)


def test_file_that_comes_and_goes_on_one_branch_leaves_a_valid_notice(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    base = _commit(repo, "accepted")
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    api.sync_wiki("src", "wiki", force=True)
    _commit(repo, "new file with its page")
    (repo / "src/Dockerfile").unlink()
    _commit(repo, "changed my mind")
    destination = "infrastructure/Dockerfile.md"
    assert destination in _assert_follows_sync(repo, base)
    notice = (repo / "wiki" / destination).read_text()
    assert notice.startswith("# Removed infrastructure: Dockerfile")
    # A notice for a file that is still there, or for another page, is no notice.
    for forged in (notice.replace("`Dockerfile`", "`app.py`"), notice.replace("source-removed", "current")):
        _write(repo, "wiki/" + destination, forged)
        _commit(repo, "forged notice")
        result = _check_range(repo, base)
        assert not result.complete or result.introduced


def test_unmanaged_page_in_the_infrastructure_directory_is_listed_and_kept(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    _write(repo, "wiki/infrastructure/overview.md", "# Our servers\n\nWritten by hand.\n")
    api.sync_wiki("src", "wiki", force=True)
    base = _commit(repo, "accepted with a page of our own")
    assert "[Our servers](infrastructure/overview.md)" in (repo / "wiki/index.md").read_text()
    _write(repo, "src/Dockerfile", "FROM scratch\nEXPOSE 80\n")
    _commit(repo, "edit")
    assert _assert_follows_sync(repo, base) == {"infrastructure/Dockerfile.md"}


@pytest.mark.parametrize("folder", ["infrastructure", "flows", "workflows"])
def test_page_that_somebody_writes_beside_generated_ones_only_needs_its_index_entry(repo, folder):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): return 1\n")
    _write(repo, "src/app.py", _program() + "\nif __name__ == '__main__':\n    start()\n")
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "accepted")
    page = f"wiki/{folder}/overview.md"
    _write(repo, page, "# Our servers\n\nWritten by hand.\n")
    _commit(repo, "a page of our own")
    assert _assert_follows_sync(repo, base) == {"index.md"}
    base = git(repo, "rev-parse", "HEAD")
    _write(repo, page, "# Our servers\n\nWritten again.\n")
    _commit(repo, "the same title")
    assert _assert_follows_sync(repo, base) == set()
    base = git(repo, "rev-parse", "HEAD")
    (repo / page).unlink()
    _commit(repo, "no such page any more")
    assert _assert_follows_sync(repo, base) == {"index.md"}


def test_script_with_a_target_outside_the_sources_keeps_the_page_of_its_first_sync(repo):
    project = "[project]\nname = 'tool'\n\n[project.scripts]\ntool = 'app:main'\nghost = 'missing.mod:run'\n"
    _write(repo, "src/app.py", "def main(): return 1\n")
    _write(repo, "src/pyproject.toml", project)
    api.bootstrap_wiki("src", "wiki")
    base = accepted = _commit(repo, "accepted")
    ghost = (repo / "wiki/flows/process-ghost.md").read_text()
    for change, expected in (
        (project.replace("missing.mod:run", "missing.other:go"), {"index.md"}),
        (project.replace("ghost =", "spirit ="), {"index.md", "flows/process-spirit.md"}),
        (project.replace("ghost = 'missing.mod:run'\n", ""), set()),
    ):
        git(repo, "reset", "-q", "--hard", accepted)
        _write(repo, "src/pyproject.toml", change)
        _commit(repo, "change")
        assert _assert_follows_sync(repo, base) == expected
        assert (repo / "wiki/flows/process-ghost.md").read_text() == ghost
    git(repo, "reset", "-q", "--hard", accepted)
    _write(repo, "src/missing/mod.py", "def run(): return 0\n")
    _commit(repo, "the target appears")
    assert "flows/process-ghost.md" not in _assert_follows_sync(repo, base)


def test_manifest_remembers_a_file_whose_page_is_gone(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    base = _commit(repo, "accepted")
    before = _wiki_pages(repo)
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    api.sync_wiki("src", "wiki", force=True)
    _commit(repo, "new file with its page")
    (repo / "src/Dockerfile").unlink()
    (repo / "wiki/infrastructure/Dockerfile.md").unlink()
    _write(repo, "wiki/index.md", before["index.md"])
    _commit(repo, "removed by hand, except for the manifest")
    assert _wiki_pages(repo) == before
    assert _assert_follows_sync(repo, base) == {"index.md", "infrastructure/Dockerfile.md"}


def test_notice_for_a_file_that_only_moved_is_out_of_date(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    base = _commit(repo, "accepted")
    (repo / "src/deploy").mkdir()
    (repo / "src/Dockerfile").rename(repo / "src/deploy/Dockerfile")
    api.sync_wiki("src", "wiki", force=True)
    _write(repo, "wiki/infrastructure/Dockerfile.md", infrastructure_tombstone_markdown("Dockerfile", {"adapter": "dockerfile"}))
    _commit(repo, "a notice by hand")
    assert "infrastructure/Dockerfile.md" in _assert_follows_sync(repo, base)


@pytest.mark.parametrize("source,content,slug,heading", [
    ("tests/fixtures/oci_calibration/Dockerfile", "FROM scratch\nCOPY oci_fixture.py /opt/fixture\n",
     "tests_fixtures_oci_calibration_Dockerfile", "Build Stages"),
    ("compose.yaml", "services:\n  web:\n    image: nginx:1\n", "compose_yaml", "Services"),
    ("deploy.yml", "services:\n  api:\n    image: redis:7\n", "deploy_yml", "Services"),
    ("k8s/pod.yml", "apiVersion: v1\nkind: Pod\nmetadata:\n  name: worker\n", "k8s_pod_yml", "Resources"),
])
def test_first_infrastructure_source_projects_page_and_index_before_sync(repo, source, content, slug, heading):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki", skip_flows=True, skip_workflows=True, skip_dependencies=True)
    base = _commit(repo, "accepted wiki without infrastructure or optional views")
    _write(repo, "src/" + source, content)
    _commit(repo, "first infrastructure input without a wiki edit")
    destination = f"infrastructure/{slug}.md"
    with _views(repo) as (project, _):
        enabled = frozenset({PageKind.INDEX})
        old = project("base", enabled=enabled)
        new = project(enabled=enabled)
    assert old.evidence.complete and old.active == {"index.md"}
    assert new.evidence.complete and new.active == {"index.md", destination}
    owner, = new.infrastructure
    assert (owner.path, owner.source, owner.kind) == (destination, source, PageKind.INFRASTRUCTURE)
    assert f"## {heading}" in new.pages[destination]
    assert f"]({destination})" in new.pages["index.md"]
    stale = _check_range(repo, base)
    assert stale.complete
    assert any(item.path == destination and item.difference.reason == "missing-page" for item in stale.introduced)
    assert any(item.path == "index.md" and item.difference.heading_path[-1:] == ("Infrastructure",)
               for item in stale.introduced)
    api.sync_wiki("src", "wiki")
    _commit(repo, "regenerate from the same source")
    for path in (destination, "index.md"):
        assert new.pages[path] == (repo / "wiki" / path).read_text(encoding="utf-8")
    repaired = _check_range(repo, base)
    assert repaired.complete and not repaired.introduced and not repaired.base_debt and not repaired.unclassified


def test_first_infrastructure_destination_and_index_are_independent_obligations(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "no infrastructure")
    _write(repo, "src/Dockerfile", "FROM scratch\nEXPOSE 8080\n")
    api.sync_wiki("src", "wiki")
    index = (repo / "wiki/index.md").read_text(encoding="utf-8")
    path = "infrastructure/Dockerfile.md"
    _write(repo, "wiki/index.md", index.replace(path, "infrastructure/wrong.md"))
    _commit(repo, "generated page with a stale index target")
    broken = _check_range(repo, base)
    assert any(item.path == "index.md" and item.difference.heading_path[-1:] == ("Infrastructure",)
               for item in broken.introduced)
    _write(repo, "wiki/index.md", index)
    page = (repo / "wiki" / path).read_text(encoding="utf-8")
    _write(repo, "wiki/" + path, page.replace("8080", "9999"))
    _commit(repo, "generated index with stale page under refreshed ownership metadata")
    stale = _check_range(repo, base)
    assert any(item.path == path and item.difference.reason == "stale-section" for item in stale.introduced)


def test_new_infrastructure_roster_over_budget_cannot_certify_an_empty_index(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "no infrastructure")
    for name in ("api", "worker"):
        _write(repo, f"src/{name}/Dockerfile", "FROM scratch\n")
    _commit(repo, "two first infrastructure inputs")
    with _views(repo) as (project, _):
        partial = project(enabled=frozenset({PageKind.INDEX}), limits=LookupLimits(pages=1))
    assert not partial.evidence.complete
    assert {"infrastructure", "surface overview"} <= partial.excluded_headings


def test_new_yaml_headings_belong_to_the_generated_page(repo, monkeypatch):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "no infrastructure")
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    _write(repo, "src/action.yml", "name: Build\nruns:\n  using: node20\n  main: index.js\n")
    _commit(repo, "supported Dockerfile and GitHub Action")
    supported = _check_range(repo, base)
    assert supported.complete, [(r.rule, r.limitations) for r in supported.rules if not r.complete]
    assert any(item.path == "infrastructure/action_yml.md" for item in supported.introduced)
    original = bootstrap_runtime._generate_infrastructure_md

    def extended(path, *args, **kwargs):
        markdown = original(path, *args, **kwargs)
        return markdown + ("\n## New adapter section\n\n- value\n" if path == "action.yml" else "")

    for module in (bootstrap_runtime, sync_runtime):
        monkeypatch.setattr(module, "_generate_infrastructure_md", extended)
    _assert_follows_sync(repo, base)
    page = repo / "wiki/infrastructure/action_yml.md"
    page.write_text(page.read_text().replace("- value", "- other"))
    _commit(repo, "edit below the new heading")
    stale, = _check_range(repo, base).introduced
    assert stale.path == "infrastructure/action_yml.md" and stale.difference.heading_path[-1] == "New adapter section"


@pytest.mark.parametrize("definition", [
    "[legacy]:\n  ../workflows/ship.md#behavior",
    "> [legacy]: ../workflows/ship.md#behavior",
    "[legacy]: <../workflows/ship.md#behavior>",
])
def test_workflow_migration_cannot_orphan_a_rendered_reference_definition(repo, definition):
    _write(repo, "wiki/workflows/ship.md", "# Ship\n")
    guide = "# Shipping\n\n[Operator guide][legacy]\n\n" + definition + "\n"
    _write(repo, "wiki/guides/shipping.md", guide)
    with pytest.raises(sync_runtime.GeneratedSurfacePruneError, match="unresolved workflow reference"):
        sync_runtime._workflow_link_updates(repo / "wiki", {"workflows/ship.md": "workflows/ship__123.md"})
    assert (repo / "wiki/guides/shipping.md").read_text() == guide
    assert (repo / "wiki/workflows/ship.md").exists()


@pytest.mark.parametrize(("path", "target"), [
    ("README.md", "workflows/ship.md"),
    ("guides/ops/shipping.md", "../../workflows/ship.md"),
    ("guides/shipping.md", "../workflows/SHIP.md"),
])
def test_workflow_move_checks_other_retained_documents_and_confirmed_aliases(repo, path, target, monkeypatch):
    wiki = repo / "wiki"
    old = "workflows/ship.md"
    _write(repo, f"wiki/{old}", "# Ship\n")
    _write(repo, f"wiki/{path}", f"# Shipping\n\n[Run][id]\n\n[id]: {target}#behavior\n")
    if target.endswith("SHIP.md") and not (wiki / "workflows/SHIP.md").exists():
        # A distinct spelling on a case-sensitive filesystem is insufficient.
        assert not sync_runtime._workflow_link_updates(wiki, {old: "workflows/ship__123.md"})
        original = type(wiki).samefile

        def confirmed(left, right):
            if left.name == "SHIP.md" and right == wiki / old:
                return True
            return original(left, right)

        monkeypatch.setattr(type(wiki), "samefile", confirmed)
    assert ((wiki / path).parent / target).samefile(wiki / old)
    with pytest.raises(sync_runtime.GeneratedSurfacePruneError, match="unresolved workflow reference"):
        sync_runtime._workflow_link_updates(wiki, {old: "workflows/ship__123.md"})


def test_workflow_link_updates_keep_the_callers_wiki_path(repo):
    """The write guard cannot match a resolved alias such as a Windows short name."""
    _write(repo, "wiki/index.md", "# Index\n\n[launch](workflows/launch.md)\n")
    _write(repo, "wiki/workflows/launch.md", "# Launch\n")
    updates = sync_runtime._workflow_link_updates(
        Path("wiki"), {"workflows/launch.md": "workflows/launch__123.md"},
    )
    assert updates == [
        (Path("wiki/index.md"), "# Index\n\n[launch](workflows/launch__123.md)\n"),
    ]
