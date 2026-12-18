"""End-to-end section candidates from independent committed generations."""

from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import drift_mapping
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_mapping import PageTarget, map_affected_sections
from llm_wiki_cli.services.drift_python import PythonExport
from llm_wiki_cli.services.drift_reachability import GraphLimits
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_engine.source_selection import SOURCE_SELECTION_PATH
from llm_wiki_engine.wiki_surface import PageKind
from tests.test_change_selection import git
from tests.test_drift_openapi import _operation, _spec
from tests.test_drift_snapshots import _protect, _selection, _state
from tests.test_exact_change_ranges import _commit, _write
from tests.test_knowledge_cmd import _run


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    return tmp_path


def _map(repo, *, specs=(), wiki_dir="wiki", **kwargs):
    selection = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with open_drift_snapshots(
        repo, selection, policy_sha=selection.base_sha, required_specs=specs, allow_partial=True,
    ) as pair:
        return map_affected_sections(pair, wiki_dir=wiki_dir, **kwargs)


def _issues(result):
    return [r for rule in result.rules for r in rule.coverage if r["status"] in {"partial", "unavailable"}]


def _paths(targets):
    return {t.path for t in targets}


def test_removed_export_reaches_former_governed_page_through_a_stale_wiki(repo, monkeypatch):
    _write(repo, "src/account.py", "class User:\n    def renew(self): pass\nclass Other: pass\n")
    _write(repo, "src/client.py", "from account import User\ndef main(): return User()\n")
    _write(repo, "src/chain.py", "from client import main\ndef entry(): return main()\n")
    api.bootstrap_wiki("src", "wiki")
    _run(["init", "--wiki-dir", "wiki", "--bundle-id", "kb_mapping_fixture"])
    old = _commit(repo, "governed source and wiki")
    (repo / "src/account.py").unlink()
    _write(repo, "src/client.py", "def main(): pass\n")
    new = _commit(repo, "remove a referenced module")
    _write(repo, "src/account.py", "class Bogus: pass\n")
    _write(repo, "wiki/entities/User.md", "dirty checkout\n")
    _protect(monkeypatch)
    state = _state(repo)
    exports = [PythonExport("identity.renew", "User.renew", ("account.py",))]
    impact = _map(repo, page_size=1, public_api=exports)
    assert _state(repo) == state
    assert (impact.base.sha, impact.head.sha) == (old, new)
    assert impact.base.lookup.work["result_pages"] > 1
    assert impact.base.paths == {"account.py", "client.py", "chain.py"}
    assert "chain.py" in impact.head.paths
    removed, = (c for c in impact.changes if c.change.entity == "identity.renew")
    assert not removed.after
    assert _paths(removed.before) == {"modules/account.md", "entities/User.md"}
    page, = (p for p in removed.before if isinstance(p, PageTarget) and p.path == "entities/User.md")
    assert page.uid and page.expected and page.expected.source == "account.py"
    assert any(s.title == "Methods" and actual and actual.uid == page.uid for s, actual in page.matches)
    prior, = (right for left, right in impact.identities if left == page)
    assert prior.expected is None and prior.uid == page.uid
    assert prior.source == "account.py" and prior.path == page.path
    assert "modules/chain.md" in _paths(impact.head.targets)
    assert _map(repo, public_api=exports).changes == impact.changes


def test_two_moves_collide_with_an_untouched_owner_without_reassigning_its_slug(repo):
    _write(repo, "src/start.py", "class Card: pass\n")
    _write(repo, "src/end.py", "class Invoice: pass\n")
    _write(repo, "src/keep/item.py", "class Other: pass\n")
    _write(repo, "src/unrelated.py", "class Unrelated: pass\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "independent owners")
    for path, directory in (("start", "a"), ("end", "b")):
        dest = repo / "src" / directory / "item.py"
        dest.parent.mkdir()
        (repo / f"src/{path}.py").rename(dest)
    _commit(repo, "same module stem at three destinations")
    result = _map(repo, public_api=[PythonExport("card", "Card"), PythonExport("invoice", "Invoice")])
    assert "keep/item.py" in result.base.paths & result.head.paths
    assert "unrelated.py" not in result.head.paths
    assert _paths(t for t in result.head.targets if t.expected and t.expected.kind is PageKind.MODULES) == {
        "modules/a_item.md", "modules/b_item.md", "modules/keep_item.md",
    }
    assert any(t.path == "modules/item.md" and t.expected is None for t in result.head.targets)
    assert not result.complete and result.head.lookup.evidence.complete
    for name, old, new in (("card", "start", "a_item"), ("invoice", "end", "b_item")):
        change, = (f for f in result.changes if f.change.entity == name)
        assert f"modules/{old}.md" in _paths(change.before)
        assert f"modules/{new}.md" in _paths(change.after)
        assert not any(isinstance(p, PageTarget) and p.observed for p in change.after)


def test_matching_coordinates_do_not_prove_content_and_failures_preserve_candidates(repo, monkeypatch):
    _write(repo, "src/lib.py", "def run(): pass\n")
    _write(repo, "src/app.py", 'from lib import run\n__all__ = ["go"]\ndef go(): run()\n')
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "complete basis")
    _write(repo, "src/lib.py", "def run(value): pass\n")
    _commit(repo, "changed signature without wiki edits")
    ambiguous = _map(repo, public_api=[PythonExport("run", "run")])
    assert any("imported" in r["reason"] for r in _issues(ambiguous))
    assert "modules/lib.md" in _paths(ambiguous.head.targets)
    exports = [PythonExport("run", "run", ("lib.py",))]
    result = _map(repo, public_api=exports)
    assert result.complete, _issues(result)
    assert len({r.rule for r in result.rules}) == len(result.rules)
    change, = result.changes
    assert change.before == change.after and change.change.before != change.change.after
    assert {p.kind for p in result.head.views.pages} >= {
        PageKind.INDEX, PageKind.LOAD_ORDER, PageKind.DEPENDENCIES, PageKind.FLOWS,
    }
    assert any(s.title == "Modules" for p in result.head.views.pages for s in p.sections)
    expected = _paths(result.head.targets)
    unread = _map(repo, page_size=1, lookup_limits=LookupLimits(pages=1), public_api=exports)
    unbounded = _map(repo, page_size=1, graph_limits=GraphLimits(nodes=1), public_api=exports)
    for limited in (unread, unbounded):
        assert expected <= _paths(limited.head.targets)
        assert limited.changes[0].change == change.change
    assert not unread.complete
    # Without a call graph every source and flow is a candidate. That leaves
    # nothing out, so only the analysis is incomplete.
    assert unbounded.complete and not unbounded.analysis[0].complete
    assert any(page.kind is PageKind.FLOWS for page in unbounded.head.views.pages)
    original = drift_mapping.read_recorded_ownership

    def stale(*args, **kwargs):
        recorded = original(*args, **kwargs)
        assert recorded
        return replace(recorded, manifest_hash="bad")

    monkeypatch.setattr(drift_mapping, "read_recorded_ownership", stale)
    unbound = _map(repo, public_api=exports)
    assert not unbound.complete
    assert any("retention" in row["reason"] for row in _issues(unbound))


def test_global_inputs_outside_source_root_have_direct_and_indirect_destinations(repo):
    _write(repo, "src/app.py", '__all__ = ["go"]\ndef go(): pass\n')
    _write(repo, "requirements.txt", "package==1.0\n")
    _spec(repo, {"/items": {"get": _operation()}})
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "policy inputs")
    _write(repo, "requirements.txt", "package==2.0\n")
    _spec(repo, {"/items": {"post": _operation()}})
    _commit(repo, "external facts only")
    result = _map(repo, specs=["spec/api.json"], manifests=["requirements.txt"])
    assert result.complete, _issues(result)
    assert not result.base.paths and not result.head.paths
    assert {c.rule for c in result.changes} == {"openapi", "dependencies"}
    for change in result.changes:
        kinds = {page.kind for page in (*change.before, *change.after)}
        assert PageKind.INDEX in kinds
        assert (PageKind.API_CONTRACTS if change.rule == "openapi" else PageKind.DEPENDENCIES) in kinds
    for endpoint in result.base, result.head:
        assert any(p.kind == PageKind.FLOWS and p.source == "app.py" for p in endpoint.views.pages)


def test_different_accepted_and_proposed_selection_is_explicit(repo):
    _write(repo, "src/included/a.py", "class A: pass\n")
    _write(repo, "src/hidden/b.py", "class B: pass\n")
    _write(repo, "src/" + SOURCE_SELECTION_PATH, _selection("included"))
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "base policy")
    _write(repo, "src/" + SOURCE_SELECTION_PATH, _selection("hidden"))
    _commit(repo, "proposed source policy")
    result = _map(repo)
    assert "included/a.py" in result.head.paths and "hidden/b.py" not in result.head.paths
    assert any("Selection controls changed" in row["reason"] for row in _issues(result))


def test_different_owners_cannot_inherit_a_governance_identity(repo, monkeypatch):
    _write(repo, "src/a.py", "class A: pass\n")
    _write(repo, "src/b.py", "class B: pass\n")
    api.bootstrap_wiki("src", "wiki")
    _run(["init", "--wiki-dir", "wiki", "--bundle-id", "kb_owner_swap"])
    _commit(repo, "two owners")
    for stem in ("a", "b"):
        _write(repo, f"src/{stem}.py", f"class {stem.upper()}:\n    value: int\n")
    _commit(repo, "both impacted")
    original = drift_mapping.discover_sections

    def swap(*args, **kwargs):
        result = original(*args, **kwargs)
        if kwargs["scope"] != "head":
            return result
        ids = {s.source: s.uid for s in result.sections if s.page_kind == "modules"}
        return replace(result, sections=tuple(
            replace(s, uid=ids["b.py" if s.source == "a.py" else "a.py"])
            if s.page_kind == "modules" else s for s in result.sections
        ))

    monkeypatch.setattr(drift_mapping, "discover_sections", swap)
    result = _map(repo)
    assert any("Governance identity" in r["reason"] for r in _issues(result))
    assert all(left.source == right.source for left, right in result.identities)


def test_changed_boundary_reaches_transitive_consumers_and_only_relevant_inbound_tables(repo):
    for path, code in {
        "data/first": "class A: pass",
        "data/second": "class B: pass",
        "app/use": "import data.first\ndef load(): pass",
        "app/client": "import app.use\ndef save(): pass",
        "app/consumer": "import app.client\ndef work(): pass",
        "app/unrelated": "import data.first\nimport data.second",
    }.items():
        _write(repo, f"src/{path}.py", code + "\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "before retargeting")
    _write(repo, "src/app/use.py", "import data.second\ndef load(): pass\n")
    _commit(repo, "retarget one importer")
    result = _map(repo, boundaries={"app": "App", "data": "Data"})
    assert result.complete, _issues(result)
    assert len(result.changes) == 2
    for side in result.base, result.head:
        assert side.paths == {
            "app/use.py", "app/client.py", "app/consumer.py", "data/first.py", "data/second.py",
        }
        assert {"modules/client.md", "modules/consumer.md"} <= _paths(side.targets)
    for change in result.changes:
        assert change.change.category == "boundary-edge"
        targets = change.before or change.after
        expected = "modules/first.md" if change.before else "modules/second.md"
        assert {expected, "modules/use.md"} <= _paths(targets)
        assert any(p.kind == PageKind.DEPENDENCIES for p in targets)


def test_absent_wiki_preserves_source_destinations_without_claiming_completeness(repo):
    _write(repo, "src/before.py", "class User: pass\n")
    _commit(repo, "no wiki")
    (repo / "src/before.py").rename(repo / "src/after.py")
    _commit(repo, "move without a wiki")
    result = _map(repo, public_api=[PythonExport("identity", "User")])
    assert not result.complete and not result.base.lookup.evidence.complete
    assert not result.head.lookup.missing
    identity, = (c for c in result.changes if c.change.entity == "identity")
    assert _paths(identity.before) == {"entities/User.md", "modules/before.md"}
    assert _paths(identity.after) == {"entities/User.md", "modules/after.md"}


def test_old_tombstone_occupies_a_new_destination_outside_both_source_inventories(repo):
    for index in range(8):
        _write(repo, f"src/live{index}.py", f"class Live{index}: pass\n")
    _write(repo, "src/historical.py", "class Ledger: pass\n")
    api.bootstrap_wiki("src", "wiki")
    (repo / "src/historical.py").unlink()
    api.sync_wiki("src", "wiki")
    _commit(repo, "prior removal before the start of this range")
    _write(repo, "src/new.py", "class Ledger: pass\n")
    _commit(repo, "same entity name, different owner")
    result = _map(repo, page_size=1)
    assert not result.complete
    assert "historical.py" not in result.base.paths | result.head.paths
    pages = [p for p in result.head.targets if p.path == "entities/Ledger.md"]
    assert {p.source for p in pages} == {"historical.py", "new.py"}
    former, = (p for p in pages if not p.expected)
    assert former.observed and all(s.retained for s in former.observed)
    current, = (p for p in pages if p.expected)
    assert current.source == "new.py" and not current.observed


@pytest.mark.parametrize("wiki", ["absent", "index-only", "missing-index"])
def test_global_only_changes_still_need_wiki_evidence_on_each_endpoint(repo, wiki):
    _write(repo, "src/app.py", "def run(): pass\n")
    _write(repo, "requirements.txt", "widget==1\n")
    if wiki == "index-only":
        _write(repo, "wiki/index.md", "# Index\n\n## Modules\n")
    if wiki == "missing-index":
        api.bootstrap_wiki("src", "wiki")
    _commit(repo, "before dependency change")
    if wiki == "missing-index":
        (repo / "wiki/index.md").unlink()
    _write(repo, "requirements.txt", "widget==2\n")
    _commit(repo, "only an external dependency changed")
    result = _map(repo, manifests=["requirements.txt"])
    assert not result.complete and not result.base.paths and not result.head.paths
    change, = result.changes
    assert {p.kind for p in change.after} >= {PageKind.DEPENDENCIES, PageKind.INDEX}
    if wiki == "absent":
        for side in result.base, result.head:
            assert not side.views.evidence.complete and side.views.evidence.coverage[0]["emitted"] == 0
    elif wiki == "index-only":
        assert any("ownership unavailable" in row["reason"] for row in _issues(result))
    else:
        assert result.base.views.evidence.complete and not result.head.views.evidence.complete
        assert "Missing wiki index" in result.head.views.evidence.limitations


def test_reused_flow_and_workflow_urls_do_not_reassign_committed_sections(repo):
    for name in "abc":
        _write(repo, f"src/{name}.py", "def work(): pass\n")

    def populate(owner):
        for name in ("former", "current"):
            body = ('import a, b, c\n__all__ = ["launch"]\n'
                    'def launch(): a.work(); b.work(); c.work()\n'
                    if name == owner else 'def launch(): pass\n')
            _write(repo, f"src/{name}.py", body)

    populate("former")
    api.bootstrap_wiki("src", "wiki")
    _run(["init", "--wiki-dir", "wiki", "--bundle-id", "kb_view_reassignment"])
    _commit(repo, "governed views for the former owner")
    populate("current")
    _commit(repo, "transfer the entry point without updating the wiki")
    impact = _map(repo, page_size=2)
    base, head = impact.binding.coverage
    assert not impact.complete and base["status"] == "complete" and head["omitted"] == 2
    for path in ("flows/api-launch.md", "workflows/launch.md"):
        before, = (p for p in impact.base.views.pages if p.path == path)
        after, = (p for p in impact.head.views.pages if p.path == path)
        assert before.source == "former.py" and before.sections
        assert after.source == "current.py" and not after.sections
        former = [s for s in impact.head.lookup.sections if s.path == path]
        assert former and all(s.source == "former.py" and s.uid for s in former)


@pytest.mark.parametrize("kind", [PageKind.FLOWS, PageKind.WORKFLOWS])
def test_one_file_and_stable_page_id_can_cover_different_callables(repo, kind):
    if kind is PageKind.FLOWS:
        _write(repo, "src/app.py", "def old(): pass\ndef new(): pass\n")
        path, old, new = "flows/process-launch.md", "old", "new"

        def bind(name):
            _write(repo, "src/pyproject.toml", f'[project.scripts]\nlaunch = "app:{name}"\n')
    else:
        for module in "abc":
            _write(repo, f"src/{module}.py", "def work(): pass\n")
        path, old, new = "workflows/launch.md", "_launch", "launch"

        def bind(name):
            body = "import a, b, c\n"
            for symbol in (old, new):
                calls = "a.work(); b.work(); c.work()" if symbol == name else "pass"
                body += f"def {symbol}(): {calls}\n"
            _write(repo, "src/app.py", body)

    bind(old)
    api.bootstrap_wiki("src", "wiki")
    _commit(repo, "initial entry")
    bind(new)
    _commit(repo, "switch callable in the same file")
    result = _map(repo)
    before, = (p for p in result.base.views.pages if p.path == path)
    after, = (p for p in result.head.views.pages if p.path == path)
    assert before.kind == after.kind == kind and before.source == after.source == "app.py"
    assert before.symbol == old and before.sections
    assert after.symbol == new and not after.sections
    base, head = result.binding.coverage
    assert not result.complete and base["status"] == "complete" and head["omitted"] == 1
    api.bootstrap_wiki("src", "current")
    _commit(repo, "independent current view")
    _write(repo, "src/app.py", (repo / "src/app.py").read_text(encoding="utf-8") + "\n# edit\n")
    _commit(repo, "unchanged binding in an affected file")
    rebound = _map(repo, wiki_dir="current")
    current, = (p for p in rebound.head.views.pages if p.path == path)
    assert current.symbol == new and current.sections and rebound.binding.complete
