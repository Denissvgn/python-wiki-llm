"""Source-only view generation against independently materialized code-docs pages."""

from contextlib import contextmanager
from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import bootstrap_runtime, entrypoints
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_content import verify_generated_content
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_mapping import map_affected_sections
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_cli.services.drift_view_projection import project_views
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
    assert {"index.md", "dependencies.md", "load-order.md"} == result.pages.keys()
    assert {"surface overview", "workflows"} <= result.excluded_headings
    assert any("OpenAPI" in reason for reason in result.evidence.limitations)
    assert any("workflow" in reason for reason in result.evidence.limitations)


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
        assert not result.complete
        assert [(issue.path, issue.difference.heading_path[-1]) for issue in result.introduced
                if issue.kind is PageKind.WORKFLOWS] == [(stale, "Sequence")]
        assert not any(issue.path == clean for issue in result.unclassified)
        assert not any(clean in gap or stale in gap for rule in result.rules
                       if rule.rule == "generated-head" for gap in rule.limitations)

        def projected():
            return project_views(
                pair.head, result.mapping.head, retained_paths=frozenset(), scope="head",
                enabled=frozenset({PageKind.INDEX, PageKind.WORKFLOWS}),
            )

        views = projected()
        assert not views.evidence.complete and views.active is None
        assert views.pages.keys() == {"index.md", stale, clean}
        assert views.pages[stale] == expected[stale] and views.pages[clean] == expected[clean]
        assert {"surface overview", "workflows"} <= views.excluded_headings
        for name in ("dispatch", "launch", "save"):
            assert f"Colliding workflow owners at workflows/{name}.md" in views.evidence.limitations

        graph = bootstrap_runtime.get_call_graph(pair.head.accepted.inventory.inventory)
        graph["publish"]["entry_module_path"] = "elsewhere.py"
        monkeypatch.setattr(bootstrap_runtime, "get_call_graph", lambda inventory: graph)
        mismatched = projected()
        assert not mismatched.evidence.complete and mismatched.active is None
        assert mismatched.pages.keys() == {"index.md", clean}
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


def test_incomplete_collectors_and_unsupported_sections_preserve_independent_results(repo, monkeypatch):
    _write(repo, "src/app.py", "__all__ = ['run']\ndef run(): return 1\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "baseline")
    _write(repo, "src/app.py", "__all__ = ['run']\ndef run():\n" + "    print('data')\n" * 20)
    _commit(repo, "more effects than can be collected")
    with _views(repo) as (project, _):
        enabled = _ALL - {PageKind.API_CONTRACTS}
        result = project(enabled=enabled | {PageKind.GUIDES, PageKind.INFRASTRUCTURE})
        assert not result.evidence.complete
        assert any("collector-limit-reached" in reason for reason in result.evidence.limitations)
        assert result.excluded_headings == {"surface overview", "infrastructure"}
        assert result.active is not None and "flows/api-run.md" in result.active
        monkeypatch.setattr(bootstrap_runtime, "resolve_call_edges", lambda inventory: [])
        incomplete = project(enabled=enabled)
        assert not incomplete.evidence.complete
        assert incomplete.pages.keys() == {"index.md", "dependencies.md", "load-order.md"}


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


def test_infrastructure_index_is_verified_against_source_and_prior_roster(repo):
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
        assert not after.evidence.complete
        assert after.excluded_headings == {"surface overview", "infrastructure"}
        assert after.active is not None


def _check_infrastructure(repo, base):
    selection = select_diff_range(repo, f"{base}..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=selection.base_sha) as pair:
        return verify_generated_content(pair, wiki_dir="wiki")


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
    stale = _check_infrastructure(repo, base)
    assert stale.complete
    assert any(item.path == destination and item.difference.reason == "missing-page" for item in stale.introduced)
    assert any(item.path == "index.md" and item.difference.heading_path[-1:] == ("Infrastructure",)
               for item in stale.introduced)
    api.sync_wiki("src", "wiki")
    _commit(repo, "regenerate from the same source")
    for path in (destination, "index.md"):
        assert new.pages[path] == (repo / "wiki" / path).read_text(encoding="utf-8")
    repaired = _check_infrastructure(repo, base)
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
    broken = _check_infrastructure(repo, base)
    assert any(item.path == "index.md" and item.difference.heading_path[-1:] == ("Infrastructure",)
               for item in broken.introduced)
    _write(repo, "wiki/index.md", index)
    page = (repo / "wiki" / path).read_text(encoding="utf-8")
    _write(repo, "wiki/" + path, page.replace("8080", "9999"))
    _commit(repo, "generated index with stale page under refreshed ownership metadata")
    stale = _check_infrastructure(repo, base)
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


def test_unowned_yaml_headings_keep_first_dockerfile_and_index_obligations(repo):
    _write(repo, "src/app.py", "def service(): return 1\n")
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "no infrastructure")
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    _write(repo, "src/action.yml", "name: Build\nruns:\n  using: node20\n  main: index.js\n")
    _commit(repo, "supported Dockerfile and YAML with unknown Runtime heading")
    result = _check_infrastructure(repo, base)
    assert not result.complete
    assert any("infrastructure/action_yml.md" in reason for rule in result.rules
               if rule.rule == "view-projection-head" for reason in rule.limitations)
    assert any(item.path == "infrastructure/Dockerfile.md" for item in result.introduced)
    assert any(item.path == "index.md" and item.difference.heading_path[-1:] == ("Infrastructure",)
               for item in result.introduced)
