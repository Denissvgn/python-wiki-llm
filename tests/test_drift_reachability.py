"""Static impact must not be inferred from the bounded legacy trace."""

from contextlib import contextmanager

import pytest

from llm_wiki_cli.services import drift_reachability as reach
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_evidence import display_counts
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_cli.services.entrypoints import build_flow, get_entry_points
from llm_wiki_cli.services.extraction_service import resolve_call_edges
from tests.test_change_selection import git
from tests.test_drift_evidence import _inputs_with_plan
from tests.test_drift_traversal import _capture, _inspect
from tests.test_exact_change_ranges import _commit, _write


@contextmanager
def _pair(repo, base, changes, **kwargs):
    repo.mkdir()
    git(repo, "init", "-q")
    for path, text in base.items():
        _write(repo, path, text)
    accepted = _commit(repo, "before")
    for path, text in changes.items():
        if text is None:
            (repo / path).unlink()
        else:
            _write(repo, path, text)
    _commit(repo, "after")
    selection = select_diff_range(repo, "HEAD~..HEAD")
    with open_drift_snapshots(repo, selection, policy_sha=accepted, **kwargs) as snapshots:
        yield snapshots


def _legacy(endpoint):
    inventory = endpoint.accepted.inventory.inventory
    entry, = get_entry_points(inventory, include_plugins=False)
    return build_flow(entry, resolve_call_edges(inventory))


def _report(result, *, required=True, diagram=30, findings=False):
    values = _inputs_with_plan(result.evidence.collectors, required=required, findings=findings)
    values["coverage"].extend(result.evidence.coverage)
    values["limitations"].extend(result.evidence.limitations)
    values["display"]["diagram"] = display_counts(
        observed=40, emitted=diagram, requested=diagram, effective=diagram,
    )
    report = build_drift_report(**values)
    validate_drift_report(report, trusted_rules=values["rules"])
    return report


def _chain(hops):
    return ('from tail import leaf\n__all__ = ["f0"]\n'
            + "".join(f"def f{i}(): f{i+1}()\n" for i in range(hops - 1))
            + f"def f{hops - 1}(): leaf()\n")


@pytest.mark.parametrize("hops", [5, 6, 7, 9])
def test_body_edit_reaches_root_beyond_display(tmp_path, hops):
    # Literal-only edits need a source commitment even when callable
    # inventory summaries are equal.
    before = {"app.py": _chain(hops), "tail.py": "def leaf(): total = 10; return total\n"}
    after = {"tail.py": "def leaf(): total = 20; return total\n"}
    with _pair(tmp_path / "repo", before, after) as pair:
        assert pair.base.accepted.inventory.inventory == pair.head.accepted.inventory.inventory
        trace = _legacy(pair.base)
        assert trace == _legacy(pair.head)
        assert len(trace["steps"]) == min(hops, 6) + 1 and trace["truncated"] == (hops > 6)
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert side.seeds == {("tail.py", "leaf")}
        assert side.conservative == side.seeds
        assert len(side.affected) == hops + 1
        assert [root.owner for root in side.roots] == [("app.py", "f0")]
    assert len(result.evidence.limitations) == 2 and not result.evidence.changes
    report = _report(result)
    assert report["exit_code"] == 0
    assert _report(result, diagram=1)["decision_digest"] == report["decision_digest"]


def test_ninth_hop_move_and_removed_base_only_edge(tmp_path):
    app = _chain(8).replace("from tail import leaf", "from bridge import leaf")
    before = {
        "app.py": app,
        "bridge.py": "from old import emit\ndef leaf(): emit()\n",
        "old.py": "def emit(): pass\n",
        "other.py": "def emit(): pass\n",
    }
    after = {"bridge.py": "from new import emit\ndef leaf(): emit()\n",
             "old.py": None, "new.py": "def emit(): pass\n"}
    with _pair(tmp_path / "repo", before, after) as pair:
        assert _legacy(pair.base) == _legacy(pair.head)
        result = reach.discover_flow_impact(pair, rule="flow")
    for side, module in ((result.base, "old.py"), (result.head, "new.py")):
        assert side.seeds == {("bridge.py", "leaf"), (module, "emit")}
        assert [root.owner for root in side.roots] == [("app.py", "f0")]
        assert len(side.affected) == 10
        assert [c.target for c in side.calls if c.caller == ("bridge.py", "leaf")] == [(module, "emit")]
    assert _report(result)["exit_code"] == 0


def test_only_reexport_changes_retarget_identical_callers(tmp_path):
    before = {
        "app.py": _chain(9),
        "tail.py": "from first import leaf\n",
        "first.py": "def leaf(): pass\n",
        "second.py": "def leaf(): pass\n",
    }
    with _pair(tmp_path / "repo", before, {"tail.py": "from second import leaf\n"}) as pair:
        assert _legacy(pair.base) == _legacy(pair.head)
        result = reach.discover_flow_impact(pair, rule="flow")
    for side, module in ((result.base, "first.py"), (result.head, "second.py")):
        assert side.seeds == {("app.py", "f8")} and not side.conservative
        assert [root.owner for root in side.roots] == [("app.py", "f0")]
        assert [site.target for site in side.calls if site.caller in side.seeds] == [(module, "leaf")]
    assert result.evidence.complete


def test_shared_node_both_orders_and_cycle_preserve_distinct_call_sites(tmp_path):
    for index, first in enumerate(("f1(); f6()", "f6(); f1()")):
        app = _chain(7).replace("def f0(): f1()", f"def f0(): {first}").replace(
            "def f6(): leaf()", "def f6(): leaf(); leaf(); f1()",
        )
        with _pair(tmp_path / str(index), {"app.py": app, "tail.py": "def leaf(): pass\n"},
                   {"tail.py": "def leaf(): return True\n"}) as pair:
            assert ("leaf" in [s["symbol"] for s in _legacy(pair.base)["steps"]]) == bool(index)
            result = reach.discover_flow_impact(pair, rule="flow")
        for side in (result.base, result.head):
            assert [r.owner for r in side.roots] == [("app.py", "f0")]
            assert len(side.affected) == 8
            sites = [s for s in side.calls if s.target == ("tail.py", "leaf")]
            assert len(set(sites)) == 2 and sites[0].line == sites[1].line
        assert _report(result)["exit_code"] == 0


def test_reverse_walk_iterative_even_for_a_deep_cycle():
    nodes = [("a.py", str(i)) for i in range(5000)]
    reverse = {node: {nodes[i-1]} for i, node in enumerate(nodes)}
    assert reach._walk(reverse, {nodes[-1]}) == set(nodes)


def test_missing_call_or_collector_response_never_certifies_an_empty_graph(tmp_path, monkeypatch):
    original = reach.resolve_call_observations

    def clipped(inventory):
        response = original(inventory)
        response["observations"].pop()
        response["coverage"].update(omitted=1, emitted=1, truncated=True)
        return response

    with _pair(tmp_path / "repo", {"app.py": _chain(2), "tail.py": "def leaf(): pass\n"},
               {"tail.py": "def leaf(): return False\n"}) as pair:
        complete = reach.discover_flow_impact(pair, rule="flow")
        monkeypatch.setattr(reach, "resolve_call_observations", clipped)
        result = reach.discover_flow_impact(pair, rule="flow")
    assert complete.evidence.complete and not result.evidence.complete
    gaps = [r for r in result.evidence.coverage if r["status"] == "partial"]
    assert {r["source"] for r in gaps} == {"base/edges", "head/edges"}
    assert all(r["omitted"] == 1 for r in gaps) and _report(result)["exit_code"] == 2
    values = _inputs_with_plan(complete.evidence.collectors, findings=False)
    values["coverage"].extend(r for r in complete.evidence.coverage if r["source"] != "base/edges")
    assert build_drift_report(**values)["exit_code"] == 2


def test_dropped_edge_to_unchanged_leaf_uses_base_callers(tmp_path):
    before = {"app.py": _chain(8).replace("from tail", "from bridge"),
              "bridge.py": "from tail import send\ndef leaf(): send()\n",
              "tail.py": "def send(): pass\n"}
    with _pair(tmp_path / "repo", before, {"bridge.py": "def leaf(): pass\n"}) as pair:
        assert _legacy(pair.base) == _legacy(pair.head)
        result = reach.discover_flow_impact(pair, rule="flow")
    assert result.base.roots == result.head.roots and len(result.head.roots) == 1
    assert any(site.target == ("tail.py", "send") for site in result.base.calls)
    assert all(site.target != ("tail.py", "send") for site in result.head.calls)
    assert result.base.seeds == result.head.seeds == {("bridge.py", "leaf")}


def test_discovery_includes_last_entry_and_external_leaves(tmp_path):
    names = [f"entry{i:03}" for i in range(101)]
    app = (f"from tail import leaf\n__all__ = {names!r}\n"
           + "".join(f"def {name}(): pass\n" for name in names[:-1])
           + f"def {names[-1]}(): leaf()\n")
    with _pair(tmp_path / "repo", {"app.py": app, "tail.py": "def leaf(): print(1)\n"},
               {"tail.py": "def leaf(): print(2)\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert [r.owner for r in result.head.roots] == [("app.py", names[-1])]
    assert [c.kind for c in result.head.calls if c.target is None] == ["external"]
    assert _report(result)["exit_code"] == 0


def test_unresolved_and_ambiguous_paths_never_promote_candidates(tmp_path):
    before = {
        "app.py": _chain(2),
        "other.py": ('__all__ = ["unknown", "caller"]\ndef unknown(fn): fn()\n'
                     'def caller(): repeated()\ndef repeated(): pass\ndef repeated(): pass\n'),
        "tail.py": "def leaf(): pass\n",
    }
    with _pair(tmp_path / "repo", before, {"tail.py": "def leaf(): return 1\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert [e.owner for e in side.roots] == [("app.py", "f0")]
        assert {e.owner for e in side.uncertain_roots} == {
            ("other.py", "unknown"), ("other.py", "caller"),
        }
        assert side.ambiguous_owners == {("other.py", "repeated")}
        assert len([c for c in side.calls if c.uncertain]) == 2
    assert _report(result)["exit_code"] == 2
    assert _report(result, required=False)["exit_code"] == 0


@pytest.mark.parametrize("value", [True, -1, 0, 1.0, 10**20])
def test_invalid_graph_limits(value):
    with pytest.raises(ValueError, match="graph limit"):
        reach.GraphLimits(nodes=value)
    with pytest.raises(ValueError, match="graph limit"):
        reach.GraphLimits(edges=value)


@pytest.mark.parametrize("nodes,edges,gap", [(10, 9, None), (9, 9, "owners"), (10, 8, "edges")])
def test_budget_before_resolution_and_required_exit(tmp_path, monkeypatch, nodes, edges, gap):
    before = {"app.py": _chain(9), "tail.py": "def leaf(): pass\n"}
    with _pair(tmp_path / "repo", before, {"tail.py": "def leaf(): return 1\n"}) as pair:
        if gap:
            monkeypatch.setattr(reach, "resolve_call_observations",
                                lambda _: pytest.fail("over-budget graph reached resolver"))
        result = reach.discover_flow_impact(pair, rule="flow", limits=reach.GraphLimits(nodes, edges))
    report = _report(result, findings=True)
    assert report["findings"] and report["exit_code"] == (2 if gap else 1)
    if gap:
        for scope in ("base", "head"):
            row, = [r for r in result.evidence.coverage if r["source"] == f"{scope}/{gap}"]
            assert row["status"] == "partial" and row["reason"] == "Work budget exhausted"
            assert row["limit"]["effective"] == (edges if gap == "edges" else nodes)
            if gap == "edges":
                assert row["observed"] == row["omitted"] == 9
            else:
                assert row["unknown"] and row["omitted"] is None
        # The entries need no graph. Keep each one as an open candidate.
        for side in (result.base, result.head):
            assert not side.roots and [root.owner for root in side.uncertain_roots] == [("app.py", "f0")]
    else:
        assert len(result.head.roots) == 1


def test_partial_capture_keeps_known_routes_without_proving_absence(tmp_path):
    before = {"app.py": _chain(9), "tail.py": "def leaf(): pass\n", "bad.py": "def old(): pass\n",
              "caller.py": "from bad import old\ndef caller(): old()\n"}
    with _pair(tmp_path / "repo", before, {"tail.py": "def leaf(): return 1\n", "bad.py": "def ("},
               allow_partial=True) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert result.head.roots == result.base.roots and len(result.head.roots) == 1
    for side in (result.base, result.head):
        assert ("tail.py", "leaf") in side.seeds - side.conservative
        assert ("caller.py", "caller") in side.conservative
    assert ("bad.py", "old") in result.base.conservative
    gap, = [r for r in result.evidence.coverage if r["origin"] == "extraction" and r["status"] == "partial"]
    assert "bad.py" in gap["source"] and gap["recovery"]
    assert _report(result)["exit_code"] == 2


def test_process_projection_tracks_guard_and_displayed_owner_separately(tmp_path):
    before = {
        "run.py": ('from tail import leaf\ndef main(): pass\ndef tool(): pass\n'
                   'if __name__ == "__main__":\n    leaf()\n    main()\n'),
        "pyproject.toml": '[project.scripts]\nother = "run:tool"\n',
        "tail.py": "def leaf(): return 1\n",
    }
    with _pair(tmp_path / "repo", before, {"tail.py": "def leaf(): return 2\n"}) as pair:
        trace = _legacy(pair.base)
        assert trace == _legacy(pair.head)
        assert [step["symbol"] for step in trace["steps"]] == ["main"]
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert side.affected == {("run.py", "__main__"), ("tail.py", "leaf")}
        root, = side.roots
        assert root.entry_id == trace["entry"]["id"] == "process-run"
        assert root.owner == ("run.py", "main")
    assert result.evidence.complete


def test_process_guard_uncertainty_preserves_independent_displayed_owner_route(tmp_path):
    before = {
        "run.py": ('from tail import leaf\ndef main(): leaf()\n'
                   'if __name__ == "__main__":\n    unknown()\n'),
        "tail.py": "def leaf(): return 1\n",
    }
    with _pair(tmp_path / "repo", before, {"tail.py": "def leaf(): return 2\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert side.roots == side.uncertain_roots
        assert [r.owner for r in side.roots] == [("run.py", "main")]
    assert _report(result)["exit_code"] == 2


@pytest.mark.parametrize("scripts", [
    '[project.scripts] # commands\ntool = "tool:run" # command\n',
    'project.scripts = { "tool" = "tool:run" }\n',
    '[project.scripts]\ntool = "tool:run"\n',
])
def test_console_scripts_use_captured_toml(tmp_path, scripts):
    before = {"tool.py": "from tail import leaf\ndef run(): leaf()\n",
              "tail.py": "def leaf(): pass\n", "pyproject.toml": scripts}
    with _pair(tmp_path / "repo", before, {"tail.py": "def leaf(): return 1\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert side.roots == (reach.FlowRoot(("tool.py", "run"), "process", "process-tool"),)
    assert result.evidence.complete


@pytest.mark.parametrize("scripts", [
    '[project.scripts\n', 'project.scripts = false\n',
    '[project]\ndynamic = ["scripts"]\n',
])
def test_unavailable_script_discovery_retains_independent_roots(tmp_path, scripts):
    before = {"app.py": _chain(2), "tail.py": "def leaf(): pass\n"}
    with _pair(tmp_path / "repo", before,
               {"tail.py": "def leaf(): return 1\n", "pyproject.toml": scripts}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert [entry.owner for entry in side.roots] == [("app.py", "f0")]
    gap, = [r for r in result.evidence.coverage if r["status"] != "complete"]
    assert gap["source"] == "head/pyproject.toml" and gap["unknown"] and gap["recovery"]
    assert _report(result)["exit_code"] == 2


def test_bad_script_does_not_hide_valid_target(tmp_path):
    before = {"tool.py": "from tail import leaf\ndef run(): leaf()\n",
              "tail.py": "def leaf(): pass\n",
              "pyproject.toml": '[project.scripts]\nbroken = 42\ntool = "tool:run"\n'}
    with _pair(tmp_path / "repo", before, {"tail.py": "def leaf(): return 1\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert [r.entry_id for r in result.head.roots] == ["process-tool"]
    gaps = [r for r in result.evidence.coverage if r["status"] != "complete"]
    assert len(gaps) == 2 and all(r["omitted"] == r["emitted"] == 1 for r in gaps)
    assert _report(result)["exit_code"] == 2


_PROPERTY = """from reader import read
from writer import write
class Box:
    @property
    def value(self): return read()
    @value.setter
    def value(self, x): write(x)
    def enter(self): return self.value
    def edit(self, x): self.value = x
"""


@pytest.mark.parametrize("provider", [
    "class Door: pass\ndef load(): return Door()\n",
    "from dataclasses import dataclass\n@dataclass\nclass Door: width: int = 1\ndef load(): return Door()\n",
    "from enum import Enum\nclass Door(Enum): OPEN = 1\ndef load(): return Door(1)\n",
    "class Door:\n    @property\n    def width(self): return 1\ndef load(door=None): return door.width\n",
    "from typing import overload\n@overload\ndef load(x: int): ...\n@overload\ndef load(x: str): ...\ndef load(x=1): return x\n",
    "def load(): pass\ndef load(): pass\n",
], ids=["class", "dataclass", "enum", "property", "overload", "repeated"])
def test_unproven_dispatch_is_a_gap_in_its_own_flow(tmp_path, provider):
    before = {"provider.py": provider,
              "app.py": ("from provider import load\n__all__ = ['start', 'unrelated']\n"
                         "def start(): return load()\ndef unrelated(): return 42\n")}
    with _pair(tmp_path / "repo", before, {"provider.py": provider + "\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    for side in (result.base, result.head):
        assert [r.owner for r in side.uncertain_roots] == [("app.py", "start")]


def test_disappearing_absolute_provider_cannot_become_a_proven_external_leaf(tmp_path):
    before = {"app.py": _chain(2), "tail.py": "def leaf(): pass\n"}
    with _pair(tmp_path / "repo", before, {"tail.py": None}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    assert result.base.roots == result.head.roots == result.head.uncertain_roots
    assert [r.owner for r in result.base.roots] == [("app.py", "f0")]
    assert not result.base.uncertain_roots


@pytest.mark.parametrize("removed", [True, False])
@pytest.mark.parametrize(("renamed", "affected"), [
    ("from provider import leaf as produce\ndef middle(): return produce()\n", True),
    ("import provider as source\ndef middle(): return source.leaf()\n", True),
    ("def middle():\n    from provider import leaf as local\n    return local()\n", True),
    ("from separate import leaf\ndef middle(): return leaf()\n", False),
])
def test_paired_provider_uses_import_identity_across_renames(tmp_path, renamed, affected, removed):
    from llm_wiki_cli.services.drift_dependents import discover_dependents

    app = ("from middle import middle\n__all__=['start','unrelated']\n"
           "def start(): return middle()\ndef unrelated(): return 42\n")
    available = {"provider.py": "def leaf(): print(1)\n",
                 "middle.py": "from provider import leaf\ndef middle(): return leaf()\n"}
    omitted = {"middle.py": renamed}
    before = available if removed else omitted
    changes = {**omitted, "provider.py": None} if removed else available
    with _pair(tmp_path / "repo", {"app.py": app, **before}, changes) as pair:
        result = discover_dependents(pair, rule="flow")
        for endpoint, side, missing in ((pair.base, result.base, not removed), (pair.head, result.head, removed)):
            providers = side.uncertain_providers
            gap = affected and missing
            assert providers == ({("middle.py", "middle")} if gap else set())
            flow = _inspect(endpoint, root="start", uncertain_providers=providers)
            assert bool(flow.traversal.reason) == gap
            assert (flow.reachable.observed is None) == gap
            assert not _inspect(endpoint, root="unrelated", uncertain_providers=providers).traversal.reason


def _program(root, app, **modules):
    for name, text in modules.items():
        (root / f"{name}.py").write_text(text, encoding="utf-8")
    return _capture(root, app)


def _unverified(endpoint):
    """Symbols that stay unverified. A path stands for all the code in its file."""
    return {symbol or path for path, symbol in reach.unverified_owners(endpoint.accepted)}


@pytest.mark.parametrize("declaration", [
    "@property\n    def value(self): return 1", "@functools.cached_property\n    def value(self): return 1",
    "@lazy\n    def value(self): return 1", "value = property(measure)",
])
def test_every_form_of_property_marks_its_possible_readers(tmp_path, declaration):
    model = ("import functools\nfrom functools import cached_property as lazy\ndef measure(self): return 1\n"
             f"class Box:\n    {declaration}\n")
    endpoint = _program(tmp_path, "def start(box): return box.value\ndef unrelated(box): return box.color\n", model=model)
    assert _unverified(endpoint) == {"start"}


@pytest.mark.parametrize("read", [
    "box.value", "box.value()", "[item.value for item in box]", "lambda: box.value", "box.value.size",
    "getattr(box, 'value')", "getattr(box, name, 'color')", "hasattr(box, 'value')", "setattr(box, 'value', 1)",
    "lookup(box, 'value')", "bridge.find(box, name)", "sorted(box, key=attrgetter('value'))", "map(getattr, box, name)",
])
def test_possible_property_access_marks_only_its_reader(tmp_path, read):
    app = ("import bridge\nfrom bridge import find as lookup\nfrom operator import attrgetter\n"
           f"def start(box, name): return {read}\n"
           "def unrelated(box): return getattr(box, 'color', None) or box.size\n")
    endpoint = _program(tmp_path, app, model=_PROPERTY, bridge="from builtins import getattr as find\n")
    marked = _unverified(endpoint)
    assert "start" in marked and "unrelated" not in marked
    affected, independent = _inspect(endpoint, root="start"), _inspect(endpoint, root="unrelated")
    assert affected.traversal.reason and affected.reachable.observed is None
    assert not independent.traversal.reason and not independent.reachable.reason


@pytest.mark.parametrize(("body", "owner"), [
    ("def inner(): return box.value\n    return inner", "start"),
    ("def inner(x=box.value): return x", "start"),
    ("@box.route\n    def inner(): pass", "start"),
    ("@box.route\n    def inner(): return box.value", "inner"),
    ("def inner(x=unrelated()): pass", "start"),
    ("class Inner: size = unrelated()", "start"),
])
def test_nested_definition_marks_the_callable_that_runs_it(tmp_path, body, owner):
    endpoint = _program(tmp_path, f"def unrelated(): return 42\ndef start(box):\n    {body}\n", model=_PROPERTY)
    marked = _unverified(endpoint)
    assert owner in marked and "unrelated" not in marked
    assert _inspect(endpoint, root=owner).reachable.observed is None


_SERVICE = {"service": "def parse(x): return x\nclass Box:\n    def go(self): return 1\n",
            "bridge": "from builtins import setattr as write\n"}
_CALLER = "import service\ndef start(): return service.parse(1)\ndef unrelated(): return 42\n"


@pytest.mark.parametrize("write", [
    "service.parse = fresh", "del service.parse", "alias = service\nalias.parse = fresh",
    "target, replacement = service, fresh\ntarget.parse = replacement", "holder = [service]\nholder[0].parse = fresh",
    "def apply(target): target.parse = fresh\napply(service)", "def choose(): return service\nchoose().parse = fresh",
    "class Patch:\n    @staticmethod\n    def apply(target): target.parse = fresh\nPatch.apply(service)",
    "class Patch:\n    def apply(self):\n        self = service\n        self.parse = fresh\nPatch().apply()",
    "setattr(service, 'parse', fresh)", "from builtins import setattr as put\nput(service, 'parse', fresh)",
    "import bridge\nbridge.write(service, 'parse', fresh)", "for service.parse in (fresh,): pass",
])
def test_named_write_marks_every_declaration_of_that_name(tmp_path, write):
    patch = "import service\ndef fresh(x): return x\n" + write + "\n"
    endpoint = _program(tmp_path, _CALLER, **_SERVICE, patch=patch)
    marked = _unverified(endpoint)
    assert "parse" in marked and not marked & {"start", "unrelated", "Box.go"}
    affected = _inspect(endpoint, root="start")
    assert affected.traversal.reason and affected.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize(("bridge", "write", "call"), [
    ("from service import parse as load", "bridge.load = fresh", "bridge.load(1)"),
    ("from service import parse as first\nload = first", "bridge.load = fresh", "bridge.load(1)"),
    ("from service import Box as Door", "bridge.Door = fake", "bridge.Door().go()"),
])
def test_write_to_a_renamed_export_marks_the_original(tmp_path, bridge, write, call):
    app = f"import bridge\ndef start(): return {call}\ndef unrelated(): return 42\n"
    endpoint = _program(tmp_path, app, **{**_SERVICE, "bridge": bridge + "\n"}, patch=f"import bridge\n{write}\n")
    marked = _unverified(endpoint)
    assert ("Box.go" if "go" in call else "parse") in marked and "unrelated" not in marked
    assert _inspect(endpoint, root="start").reachable.observed is None


@pytest.mark.parametrize("write", [
    "setattr(service, name, fresh)", "delattr(service, name)", "vars(service).update(parse=fresh)",
    "bindings = vars(service)\nbindings['parse'] = fresh", "service.__dict__['parse'] = fresh",
    "getattr(service, '__dict__').update(parse=fresh)", "def apply(target): target.__dict__.update(parse=fresh)",
    "apply(setattr, service, 'parse', fresh)", "import bridge\nbridge.write(service, name, fresh)",
    "globals()[name] = fresh", "exec(code)",
])
def test_computed_write_could_replace_any_declaration(tmp_path, write):
    endpoint = _program(tmp_path, _CALLER, **_SERVICE, patch="import service\ndef fresh(x): return x\n" + write + "\n")
    assert {"parse", "Box.go", "start", "unrelated"} <= _unverified(endpoint)
    assert _inspect(endpoint, root="unrelated").reachable.observed is None


def test_replaced_module_could_change_everything_imported_through_it(tmp_path):
    app = "import bridge\ndef start(): return bridge.backend.task()\ndef unrelated(): return 42\n"
    endpoint = _program(tmp_path, app, bridge="import service as backend\n", service="from worker import task\n",
                        worker="def task(): return 1\n", patch="import bridge\ndel bridge.backend\n")
    assert {"task", "start", "unrelated"} <= _unverified(endpoint)
    assert _inspect(endpoint, root="start").reachable.observed is None


def test_names_that_no_declaration_uses_leave_every_callable_verified(tmp_path):
    app = ("import service\nclass Holder:\n"
           "    def __init__(self, parse):\n        self.parse = parse\n        self.service = service\n"
           "def start(box):\n    box.color = 1\n    setattr(box, 'size', 2)\n    return service.parse(box.width)\n")
    endpoint = _program(tmp_path, app, **_SERVICE)
    assert not _unverified(endpoint)
    result = _inspect(endpoint, root="start")
    assert not result.traversal.reason and not result.reachable.reason


@pytest.mark.parametrize("state", ["changed", "missing"])
def test_unverified_source_could_replace_any_declaration(tmp_path, state):
    endpoint = _program(tmp_path, _CALLER, **_SERVICE, patch="import service\nservice.unused = 1\n")
    assert not _unverified(endpoint)
    patch = tmp_path / "patch.py"
    if state == "missing":
        patch.unlink()
    else:
        patch.write_text("import service\n", encoding="utf-8")
    assert {"patch.py", "parse", "start", "unrelated"} <= _unverified(endpoint)


@pytest.mark.parametrize(("name", "gap"), [("parse", True), ("extra", False)])
def test_possible_replacement_widens_discovery(tmp_path, name, gap):
    from llm_wiki_cli.services.drift_dependents import discover_dependents

    before = {"service.py": "def parse(x): return x\n", "replacement.py": "def fresh(x): return x\n",
              "patch.py": f"import service\nfrom replacement import fresh\nservice.{name} = fresh\n",
              "app.py": ("import patch\nimport service\n__all__ = ['start', 'unrelated']\n"
                         "def start(): return service.parse(1)\ndef unrelated(): return 42\n")}
    with _pair(tmp_path / "repo", before, {"replacement.py": "def fresh(x): return 42\n"}) as pair:
        result = discover_dependents(pair, rule="flow")
    assert result.scope.complete and result.evidence.complete != gap
    for side in (result.base, result.head):
        assert [flow.entry_id for flow in side.flows] == (["api-start", "api-unrelated"] if gap else [])


def test_oversize_source_cannot_certify_a_console_root(tmp_path):
    from llm_wiki_cli.services.drift_dependents import discover_dependents

    writer = "import app\nfrom provider import fresh\napp.main = fresh\n"
    files = {"app.py": "def main(): return 1\nimport patch\n", "patch.py": writer,
             "pyproject.toml": '[project.scripts]\nentry = "app:main"\n',
             "provider.py": "def fresh(): pass\n"}
    with _pair(tmp_path / "repo", files, {"patch.py": writer + "#" + "." * (4 << 20)}) as pair:
        result = discover_dependents(pair, rule="flow")
        for endpoint, side in ((pair.base, result.base), (pair.head, result.head)):
            assert [flow.owner for flow in side.entries] == [("app.py", "main")]
            report = _inspect(endpoint, root="main", uncertain_providers=side.uncertain_providers)
            assert report.traversal.reason and report.reachable.observed is None
            assert report.scoped.observed == 1
        assert ("patch.py", "") in reach.unverified_owners(pair.head.accepted)
    assert _report(result)["exit_code"] == 2
