"""Source ownership from two cold captures, checked against actual bootstrap pages."""

from contextlib import contextmanager
from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import bootstrap_runtime
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.domain_pack import CODE_DOCS_PACK, using_pack
from llm_wiki_cli.services.drift_admission import ExtractionPlan
from llm_wiki_cli.services.drift_owners import build_page_ownership
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_engine.section_ownership import SectionOwnership, observe_page_sections
from llm_wiki_engine.wiki_surface import PageKind, collect_wiki_pages
from tests.test_change_selection import git
from tests.test_drift_snapshots import _read_only, _state
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    return root


@contextmanager
def _capture(repo, *, allow_partial=False):
    selected = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(
        repo, selected, policy_sha=selected.base_sha, allow_partial=allow_partial,
    ) as snapshots:
        yield snapshots


def _check_bootstrap(endpoint, wiki):
    actual = {
        page.relative_path: page for page in collect_wiki_pages(wiki)
        if page.kind in {PageKind.MODULES, PageKind.ENTITIES}
    }
    projected = [page for pages in endpoint.pages.values() for page in pages]
    assert sorted(p.path for p in projected) == sorted(actual)
    for page in projected:
        generated = actual[page.path]
        assert (page.kind, page.locator) == (generated.kind, generated.mcp_uri)
        markdown = (wiki / page.path).read_text(encoding="utf-8")
        observations = observe_page_sections(markdown, generated.mcp_uri, generated.kind)
        assert [(s.locator, s.heading_path, s.ownership) for s in page.sections] == [
            (s.locator, s.heading_path, s.ownership)
            for s in observations.sections
            if s.level == 2 and s.ownership in {SectionOwnership.GENERATED, SectionOwnership.MIXED}
        ]


def _paths(endpoint, source):
    return [page.path for page in endpoint.pages[source]]


def test_moves_into_collision_shift_untouched_owners_and_keep_exact_generated_locators(repo):
    _write(repo, "src/alpha/item.py", "class Card:\n    def read(self): pass\nclass View: pass\n")
    _write(repo, "src/old.py", "class Left: pass\n")
    _write(repo, "src/another.py", "class Right: pass\n")
    _write(repo, "src/neutral.py", "def use(): pass\n")
    _write(repo, "src/empty/item.py", "# no page\n")
    _commit(repo, "original module and entities")
    api.bootstrap_wiki("target/src", "before")
    (repo / "src/old.py").unlink()
    (repo / "src/another.py").unlink()
    _write(repo, "src/beta/item.py", "class Left: pass\nclass Card: pass\n")
    _write(repo, "src/gamma/item.py", "class Right: pass\nclass View: pass\n")
    _write(repo, "wiki/.llm-wiki-manifest.json", '{"sources":{"empty/item.py":{}}}')
    _commit(repo, "two moved modules and two new entity collisions")
    api.bootstrap_wiki("target/src", "after")
    _write(repo, "src/alpha/item.py", "raise RuntimeError('uncaptured')\n")
    with _read_only(repo):
        state = _state(repo)
        with _capture(repo) as snapshots:
            owners = build_page_ownership(snapshots)
        assert _state(repo) == state
    assert owners.evidence.complete
    assert owners.changed_paths == {
        "alpha/item.py", "old.py", "another.py", "beta/item.py", "gamma/item.py",
    }
    assert _paths(owners.base, "alpha/item.py") == [
        "modules/item.md", "entities/Card.md", "entities/View.md",
    ]
    assert _paths(owners.head, "alpha/item.py") == [
        "modules/alpha_item.md", "entities/alpha_item_Card.md", "entities/alpha_item_View.md",
    ]
    assert owners.base.pages["old.py"][1].path == owners.head.pages["beta/item.py"][1].path
    assert owners.base.pages["another.py"][1].path == owners.head.pages["gamma/item.py"][1].path
    _, card, view = owners.head.pages["alpha/item.py"]
    assert (card.source, card.symbol, card.occurrence) == ("alpha/item.py", "Card", 1)
    assert view.symbol == "View"
    methods, = (s for s in card.sections if s.title == "Methods")
    assert methods.locator == "llm-wiki://entities/alpha_item_Card#section/Card~1/Methods~1"
    assert methods.ownership is SectionOwnership.MIXED
    _check_bootstrap(owners.base, repo.parent / "before")
    _check_bootstrap(owners.head, repo.parent / "after")


def test_deletion_unqualifies_survivor_and_preserves_old_coordinates(repo):
    for directory in ("left", "right"):
        _write(repo, f"src/{directory}/base.py", "class Item: pass\n")
    _write(repo, "src/consumer.py", "from left.base import Item\n")
    _commit(repo, "referenced duplicate")
    (repo / "src/left/base.py").unlink()
    _commit(repo, "remove referenced module")
    with _capture(repo) as snapshots:
        owners = build_page_ownership(snapshots)
    assert owners.evidence.complete
    assert owners.changed_paths == {"left/base.py", "right/base.py"}
    assert "left/base.py" not in owners.head.pages
    for side in ("left", "right"):
        assert _paths(owners.base, f"{side}/base.py") == [
            f"modules/{side}_base.md", f"entities/{side}_base_Item.md",
        ]
    assert _paths(owners.head, "right/base.py") == ["modules/base.md", "entities/Item.md"]


def test_repeated_names_keep_all_occurrences_with_their_own_pages(repo):
    _write(repo, "src/module.py", "class Repeated: pass\nclass Repeated: pass\n")
    _commit(repo, "ambiguous symbol")
    _write(repo, "src/module.py", "class Repeated: pass\n")
    _commit(repo, "single survivor")
    with _capture(repo) as snapshots:
        owners = build_page_ownership(snapshots)
    _, first, second = owners.base.pages["module.py"]
    assert first.symbol == second.symbol == "Repeated"
    assert (first.occurrence, second.occurrence) == (1, 2)
    assert (first.path, second.path) == ("entities/Repeated.md", "entities/Repeated_2.md")
    assert owners.changed_paths == {"module.py"}
    assert owners.evidence.complete
    row, = (row for row in owners.evidence.coverage if row["source"] == '["base","module.py"]')
    assert row["emitted"] == row["observed"] == 3


def test_qualified_empty_survivors_and_unchanged_destinations(repo):
    _write(repo, "src/retained.py", "# previously owned\n")
    _write(repo, "src/model.py", "class Lost: pass\n")
    _write(repo, "src/other.py", "class A: pass\nclass B: pass\n")
    _write(repo, "src/pkg/empty.py", "# referenced\n")
    _write(repo, "src/use.py", "from pkg import empty\n")
    _commit(repo, "before")
    _write(repo, "src/model.py", "# now empty\n")
    _write(repo, "src/other.py", "\nclass B: pass\nclass A: pass\n")
    _write(repo, "src/new/model.py", "# not retained\n")
    _commit(repo, "empty survivor and reordered declarations")
    with _capture(repo) as snapshots:
        owners = build_page_ownership(snapshots, retained_paths=frozenset({"retained.py"}))
    assert owners.evidence.complete
    assert owners.changed_paths == {"model.py"}
    for endpoint in (owners.base, owners.head):
        assert _paths(endpoint, "retained.py") == ["modules/retained.md"]
        assert _paths(endpoint, "pkg/empty.py") == ["modules/empty.md"]
        assert "new/model.py" not in endpoint.pages
    assert _paths(owners.head, "model.py") == ["modules/model.md"]
    assert _paths(owners.base, "model.py") == ["modules/model.md", "entities/Lost.md"]


def test_missing_source_and_generator_responses_cannot_certify_absence(repo, monkeypatch):
    _write(repo, "src/lost.py", "class Original: pass\n")
    _write(repo, "src/present.py", "class Present: pass\n")
    _commit(repo, "complete")
    _write(repo, "src/lost.py", "def (\n")
    _write(repo, "src/new.py", "class Extra: pass\n")
    _commit(repo, "broken module and independent addition")
    real = bootstrap_runtime.build_entity_occurrence_page_map

    def incomplete(*args):
        result = real(*args)
        result.pop(("Extra", "new.py", 1), None)
        return result

    with _capture(repo, allow_partial=True) as snapshots:
        monkeypatch.setattr(bootstrap_runtime, "build_entity_occurrence_page_map", incomplete)
        owners = build_page_ownership(snapshots)
    assert not owners.evidence.complete
    assert _paths(owners.base, "lost.py") == ["modules/lost.md", "entities/Original.md"]
    assert _paths(owners.head, "present.py") == ["modules/present.md", "entities/Present.md"]
    gaps = {row["source"]: row for row in owners.evidence.coverage if row["status"] == "partial"}
    assert gaps["head"]["reason"] == "The change adds or edits files that cannot be parsed: lost.py"
    assert gaps['["head","new.py"]']["omitted"] > 0


def test_unanswered_source_leaves_collision_names_provisional(repo, monkeypatch):
    _write(repo, "src/lost.py", "class Original: pass\n")
    _commit(repo, "complete")
    _write(repo, "src/new.py", "class Extra: pass\n")
    _commit(repo, "addition")
    outcome = ExtractionPlan._outcome

    def unanswered(plan, result, language, path, batch, count):
        if path == "new.py":
            result = replace(result, path_outcomes={k: v for k, v in result.path_outcomes.items() if k != path})
        return outcome(plan, result, language, path, batch, count)

    monkeypatch.setattr(ExtractionPlan, "_outcome", unanswered)
    with _capture(repo, allow_partial=True) as snapshots:
        owners = build_page_ownership(snapshots)
    gaps = {row["source"]: row for row in owners.evidence.coverage if row["status"] == "partial"}
    assert gaps["head"]["unknown"] and "provisional" in gaps["head"]["reason"]
    assert '["head","python","new.py"]' in gaps


def test_source_prose_cannot_supply_a_generated_heading_or_activate_an_untrusted_pack(repo):
    _write(repo, "src/pkg.py", "def f(): pass\n")
    _commit(repo, "module")
    _write(repo, "src/pkg.py", '"""## Classes\n\nExample only."""\ndef f(): pass\n')
    _commit(repo, "misleading docstring")

    class OtherNamer:
        def module_pages(self, inventory):
            pytest.fail("untrusted domain pack")

        def entity_pages(self, inventory, module_pages):
            pytest.fail("untrusted domain pack")

    with _capture(repo) as snapshots, using_pack(CODE_DOCS_PACK.with_page_namer(OtherNamer())):
        owners = build_page_ownership(snapshots)
    assert not owners.changed_paths and owners.evidence.complete
    module, = owners.head.pages["pkg.py"]
    assert {s.title for s in module.sections} == {"Functions", "Local dependency map"}


def test_last_owner_after_global_qualification_and_portable_collision(repo):
    # This unrelated raw stem collides only after folder qualification.
    _write(repo, "src/zzz/a_item.py", "class lower: pass\n")
    _write(repo, "src/a/item.py", "class A: pass\n")
    for i in range(101):
        _write(repo, f"src/mod_{i:03d}.py", f"class Entry{i}: pass\n")
    _commit(repo, "all independent")
    _write(repo, "src/b/item.py", "class Lower: pass\n")
    _commit(repo, "second item")
    with _capture(repo) as snapshots:
        owners = build_page_ownership(snapshots)
    assert owners.evidence.complete and len(owners.head.pages) == 104
    assert owners.changed_paths == {"a/item.py", "b/item.py", "zzz/a_item.py"}
    assert _paths(owners.base, "zzz/a_item.py") == ["modules/a_item.md", "entities/lower.md"]
    assert _paths(owners.head, "zzz/a_item.py") == [
        "modules/zzz_a_item.md", "entities/zzz_a_item_lower.md",
    ]


def test_invalid_module_coordinate_retains_independent_entity_and_source_evidence(repo):
    _write(repo, "src/valid.py", "def f(): pass\n")
    _commit(repo, "valid module")
    _write(repo, "src/not canonical.py", "class Safe: pass\n")
    _commit(repo, "module stem has no canonical locator")
    with _capture(repo) as snapshots:
        owners = build_page_ownership(snapshots)
    assert not owners.evidence.complete
    assert _paths(owners.head, "not canonical.py") == ["entities/Safe.md"]
    assert _paths(owners.head, "valid.py") == ["modules/valid.md"]
    gap, = (row for row in owners.evidence.coverage if row["status"] == "partial")
    assert gap["source"] == '["head","not canonical.py"]' and gap["omitted"] == 1
