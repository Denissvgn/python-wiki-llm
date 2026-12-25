"""Verify the cold and preview projections against separately bootstrapped pages."""

from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import bootstrap_runtime, drift_snapshots, sync_runtime
from llm_wiki_cli.services.domain_pack import CODE_DOCS_PACK, using_pack
from llm_wiki_cli.services.drift_admission import Admission
from llm_wiki_cli.services.drift_content import verify_generated_content
from llm_wiki_cli.services.drift_mapping import map_affected_sections
from llm_wiki_cli.services.drift_projection import SyncProjection, accepted_source_depth, project_sources
from llm_wiki_engine.sync_manifest import SyncManifest
from tests.test_change_selection import git
from tests.test_drift_owners import _capture
from tests.test_drift_snapshots import _forbidden, _protect, _read_only, _state
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    return root


def _pages(root):
    return {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8")
            for folder in ("entities", "modules") for path in (root / folder).glob("*.md")}


def _capture_preview(monkeypatch):
    simulate = sync_runtime._simulate_sync_dry_run
    captured: list[SyncProjection] = []

    def preview(options, prepared):
        return simulate(options, prepared, capture_projection=captured.append)

    monkeypatch.setattr(sync_runtime, "_simulate_sync_dry_run", preview)
    return captured


def test_cold_sources_match_independent_bootstraps_with_collisions_and_cross_references(repo, monkeypatch):
    _write(repo, "src/main/item.py", "class Item:\n    def move(self): pass\n")
    _write(repo, "src/other/item.py", "class Item: pass\n")
    _write(repo, "src/user.py", "from main.item import Item\ndef use(item: Item): return item\n")
    _write(repo, "src/sub.py", "from main.item import Item\nclass Child(Item): pass\n")
    api.bootstrap_wiki("target/src", "before")
    _commit(repo, "initial source")
    _write(repo, "src/main/item.py", "class Item:\n    def move(self, distance: int): pass\n")
    _write(repo, "wiki/.llm-wiki-manifest.json", '{"sources":{}}')
    _write(repo, "wiki/modules/main_item.md", "Never use me as the expected contents.")
    api.bootstrap_wiki("target/src", "after")
    _commit(repo, "changed method and forged wiki")
    _write(repo, "src/main/item.py", "class Dirty: pass\n")
    _protect(monkeypatch)
    with _read_only(repo), _capture(repo) as pair:
        state = _state(repo)
        impact = map_affected_sections(pair)
        monkeypatch.setattr(drift_snapshots, "get_inventory_result", _forbidden)
        monkeypatch.setattr(bootstrap_runtime, "_generated_diagram_style", _forbidden)

        class OtherNamer:
            module_pages = entity_pages = _forbidden

        with using_pack(CODE_DOCS_PACK.with_page_namer(OtherNamer())):
            base = project_sources(pair.base, impact.base, retained_paths=frozenset(), scope="base")
            head = project_sources(pair.head, impact.head, retained_paths=frozenset(), scope="head")
        assert _state(repo) == state
    for side, projected, directory in ((impact.base, base, "before"), (impact.head, head, "after")):
        actual = _pages(repo.parent / directory)
        assert projected.evidence.complete, projected.evidence.limitations
        assert projected.pages == {t.path: actual[t.path] for t in side.targets if t.expected}
        assert "modules/other_item.md" not in projected.pages
        assert "../modules/user.md" in projected.pages["entities/main_item_Item.md"]
        assert "../modules/sub.md" in projected.pages["entities/main_item_Item.md"]
        assert "../entities/main_item_Item.md" in projected.pages["modules/main_item.md"]
        assert "../modules/main_item.md" in projected.pages["modules/user.md"]
    assert head.evidence.rule != base.evidence.rule
    assert "distance" in head.pages["entities/main_item_Item.md"]
    assert "distance" not in base.pages["entities/main_item_Item.md"]


@pytest.mark.parametrize("dependencies", [True, False])
def test_private_simulation_exposes_staged_pages_separately_from_source(repo, monkeypatch, dependencies):
    _write(repo, "src/model.py", "class Customer: pass\n")
    _write(repo, "src/use.py", "from model import Customer\ndef get(): return Customer()\n")
    api.bootstrap_wiki("target/src", "target/wiki", skip_dependencies=not dependencies)
    entity = "entities/Customer.md"
    module = "modules/use.md"
    before = _pages(repo / "wiki")
    authored = before[entity].replace("_Auto-generated from `Customer` in `model.py`._", "Reviewed prose.")
    _write(repo, "wiki/" + entity, authored)
    _write(repo, "wiki/" + module, before[module].replace("## Functions", "## Old functions"))
    _commit(repo, "managed wiki")
    _write(repo, "src/model.py", "class Customer:\n    def update(self, name): pass\n")
    _commit(repo, "new method")
    api.bootstrap_wiki("target/src", "fresh", skip_dependencies=not dependencies)
    expected = _pages(repo.parent / "fresh")
    state = _state(repo / "wiki")
    plain = api.sync_wiki("target/src", "target/wiki", dry_run=True)
    captured = _capture_preview(monkeypatch)
    assert api.sync_wiki("target/src", "target/wiki", dry_run=True) == plain
    assert _state(repo / "wiki") == state
    preview_result, = captured
    projected = preview_result.expected
    assert projected.evidence.complete and projected.pages == expected
    assert ("## Local dependency map" in expected[module]) is dependencies
    assert entity in preview_result.regenerated and not preview_result.retired_modules
    assert "Reviewed prose." in preview_result.staged[entity] and "update" in preview_result.staged[entity]
    assert "Reviewed prose." not in projected.pages[entity]
    assert "## Old functions" in preview_result.staged[module] and "## Functions" in projected.pages[module]
    with _capture(repo) as pair:
        side = map_affected_sections(pair).head
        cold = project_sources(pair.head, side, retained_paths=frozenset(), scope="head",
                               dependencies_enabled=dependencies)
    assert cold.evidence.complete and cold.pages == projected.pages


def test_preview_distinguishes_retired_and_preserved_pages_without_authorizing_removal(repo, monkeypatch):
    for stem in ("former", "edited", "current"):
        _write(repo, f"src/{stem}.py", f"def {stem}(): return 1\n")
    api.bootstrap_wiki("target/src", "target/wiki", skip_workflows=True, skip_flows=True)
    page = "modules/edited.md"
    _write(repo, "wiki/" + page, _pages(repo / "wiki")[page] + "\nAuthored explanation.\n")
    for stem in ("former", "edited"):
        (repo / f"src/{stem}.py").unlink()
    before = _state(repo / "wiki")
    captured = _capture_preview(monkeypatch)
    outcome = api.sync_wiki("target/src", "target/wiki", dry_run=True)
    assert outcome.guard_plan and outcome.guard_plan.requires_force
    preview, = captured
    assert preview.retired_modules == {"modules/former.md"}
    assert set(preview.staged) == {"modules/current.md", page}
    assert "Authored explanation." in preview.staged[page]
    assert set(preview.expected.pages) == {"modules/current.md"}
    assert _state(repo / "wiki") == before


@pytest.mark.parametrize("count", [50, 51])
def test_read_only_projection_crosses_the_sync_write_limit_and_keeps_all_owners(repo, count):
    for value in (1, 2):
        for index in range(count):
            _write(repo, f"src/mod_{index:02}.py", f"def value_{index}(x={value}): return x\n")
        _commit(repo, f"value {value}")
    with _capture(repo) as pair:
        result = map_affected_sections(pair)
        head = project_sources(pair.head, result.head, retained_paths=frozenset(), scope="head")
    assert head.evidence.complete
    assert head.evidence.coverage[0]["observed"] == len(head.pages) == count
    assert f"value_{count - 1}" in head.pages[f"modules/mod_{count - 1}.md"]


def test_only_previous_owners_survive_empty_source_and_missing_graph_is_partial(repo, monkeypatch):
    _write(repo, "src/model.py", "class Previous: pass\n")
    api.bootstrap_wiki("target/src", "target/wiki")
    _commit(repo, "managed owner")
    _write(repo, "src/model.py", "# now empty\n")
    _write(repo, "src/new/model.py", "# never owned\n")
    _commit(repo, "surviving module and unrelated empty file")
    with _capture(repo) as pair:
        mapping = map_affected_sections(pair).head
        retained = frozenset({"model.py"})
        head = project_sources(pair.head, mapping, retained_paths=retained, scope="head")
        assert head.evidence.complete and set(head.pages) == {"modules/model.md"}
        assert "Previous" not in head.pages["modules/model.md"]
        monkeypatch.setattr(bootstrap_runtime, "build_module_dependency_maps", lambda analysis: {})
        missing = project_sources(pair.head, mapping, retained_paths=retained, scope="head")
        assert not missing.evidence.complete and missing.evidence.coverage[0]["omitted"] == 1


def test_incomplete_or_mismatched_evidence_cannot_certify_source_pages(repo):
    _write(repo, "src/model.py", "class X: pass\nclass X: pass\n")
    _commit(repo, "one page for each definition")
    _write(repo, "src/model.py", "def (\n")
    _commit(repo, "no module any more")
    with _capture(repo, allow_partial=True) as pair:
        result = map_affected_sections(pair)

        def project(endpoint, mapping):
            return project_sources(endpoint, mapping, retained_paths=frozenset(), scope="source")

        repeated = project(pair.base, result.base)
        assert repeated.evidence.complete
        assert set(repeated.pages) == {"modules/model.md", "entities/X.md", "entities/X_2.md"}
        assert not project(pair.head, result.head).pages
        source = pair.head.accepted
        lost = replace(pair.head, accepted=replace(source, admission=Admission({
            path: replace(item, state="unavailable") for path, item in source.admission.paths.items()
        })))
        for endpoint, mapping in (
            (pair.base, result.head), (lost, result.head),
            (pair.base, replace(result.base, targets=result.base.targets[:-1])),
        ):
            projected = project(endpoint, mapping)
            assert not projected.evidence.complete and projected.evidence.limitations


def test_accepted_shallow_bootstrap_line_shift_has_no_generated_debt(repo):
    source = "class Shelf:\n    def weight(self, x: int): return x\n"
    _write(repo, "src/measure.py", source)
    api.bootstrap_wiki("target/src", "target/wiki", depth="shallow")
    _commit(repo, "shallow bootstrap")
    _write(repo, "src/measure.py", "\n\n" + source)
    _commit(repo, "line shift")
    with _capture(repo) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
    assert result.complete and not result.base_debt and not result.introduced
    assert not result.unclassified and not result.resolved
    _write(repo, "src/measure.py", source.replace("Shelf", "Bookcase"))
    _commit(repo, "change a class name visible in the shallow profile")
    with _capture(repo) as pair:
        stale = verify_generated_content(pair, wiki_dir="wiki")
    assert not stale.base_debt
    assert any(item.path == "modules/measure.md" and item.difference.heading_path[-1:] == ("Classes",)
               for item in stale.introduced)


def test_shallow_records_match_bootstrap_and_are_distinct_from_disabled_deep_views(repo):
    source = ('"""Description."""\nimport math\nclass Stock:\n    count: int\n'
              '    def take(self, n: int): pass\ndef _hidden(): pass\nasync def weight(item: Stock): pass\n')
    _write(repo, "src/stock.py", source)
    api.bootstrap_wiki("target/src", "target/wiki", depth="shallow")
    api.bootstrap_wiki("target/src", "full", skip_dependencies=True, skip_flows=True, skip_workflows=True)
    shallow = SyncManifest.load(repo / "wiki")
    full = SyncManifest.load(repo.parent / "full")
    assert shallow and full
    assert accepted_source_depth(SyncManifest()) == accepted_source_depth(full) == "full"
    assert accepted_source_depth(shallow) == "shallow"
    _commit(repo, "shallow inventory with a public and a private declaration")
    _write(repo, "src/stock.py", source + "\n")
    _commit(repo, "whitespace")
    with _capture(repo) as pair:
        side = map_affected_sections(pair).head
        slim = project_sources(pair.head, side, scope="head", retained_paths=frozenset(), depth="shallow")
        deep = project_sources(pair.head, side, scope="head", retained_paths=frozenset(), dependencies_enabled=False)
        assert slim.evidence.complete and slim.pages == _pages(repo / "wiki")
        assert deep.evidence.complete and deep.pages == _pages(repo.parent / "full")
        shallow.evidence_baselines["entities/Stock.md"] = full.evidence_baselines["entities/Stock.md"]
        mixed = project_sources(pair.head, side, scope="head", retained_paths=frozenset(),
                                depth=accepted_source_depth(shallow))
        assert not mixed.evidence.complete and not mixed.pages


def test_shallow_roster_disagreement_is_partial_without_spurious_pages(repo):
    _write(repo, "src/app.py", "class App: pass\n")
    _write(repo, "src/private.py", "def _private(): pass\n")
    api.bootstrap_wiki("target/src", "target/wiki", depth="shallow")
    assert not (repo / "wiki/modules/private.md").exists()
    _commit(repo, "private-only source omitted from shallow inventory")
    _write(repo, "src/private.py", "\ndef _private(): pass\n")
    _commit(repo, "line shift")
    with _capture(repo) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
    assert not result.complete and not result.base_debt and not result.introduced and not result.unclassified
    gaps = {r.rule for r in result.rules if not r.complete}
    assert {"source-projection-base", "source-projection-head"} <= gaps
