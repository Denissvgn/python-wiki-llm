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


def _overloads(decorator="overload"):
    return (f"@{decorator}\ndef parse(x: int): ...\n"
            f"@{decorator}\ndef parse(x: str): ...\n"
            "def parse(x): return consume(x)\n")


@pytest.mark.parametrize(("imports", "decorator"), [
    ("from typing import overload\n", "overload"),
    ("import typing as t\n", "t.overload"),
    ("from typing import overload as signature\n", "signature"),
])
def test_overload_dispatch_requires_one_bound_qualified_implementation(tmp_path, imports, decorator):
    before = {
        "api.py": imports + "from provider import consume\n" + _overloads(decorator),
        "other.py": "def parse(x): return x\n",
        "app.py": ('from api import parse as load\nimport other\n__all__ = ["start", "unused"]\n'
                   'def start(): return load(1)\ndef unused(): return other.parse(1)\n'),
        "provider.py": "def consume(x): return x\n",
    }
    with _pair(tmp_path / "repo", before, {"provider.py": "def consume(x): return x+1\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert not side.ambiguous_owners
        assert [r.owner for r in side.roots] == [("app.py", "start")]
        assert len(side.calls) == 3
        assert not any(c.uncertain for c in side.calls)
    assert _report(result)["exit_code"] == 0


@pytest.mark.parametrize("bad", [
    "def overload(fn): return fn\n" + _overloads(),
    "from typing import overload\n" + _overloads().replace("...", "return 1"),
    "from typing import overload\n" + _overloads() + "def parse(x): return x\n",
    "from typing import overload\n" + _overloads().replace("def parse(x):", "@wrap\ndef parse(x):"),
    "from typing import overload\noverload = wrap\n" + _overloads(),
    "import typing as t\nsetattr(t, 'overload', wrap)\n" + _overloads("t.overload"),
    "from typing import overload\n" + _overloads() + "parse = foreign\n",
])
def test_repeated_declarations_cannot_prove_dispatch_from_spelling(tmp_path, bad):
    before = {"service.py": bad + "def consume(x): return x\n",
              "caller.py": 'from service import parse\n__all__ = ["start"]\ndef start(): parse(1)\n'}
    with _pair(tmp_path / "repo", before, {"service.py": before["service.py"] + "\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert result.head.ambiguous_owners == {("service.py", "parse")}
    assert [r.owner for r in result.head.uncertain_roots] == [("caller.py", "start")]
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


@pytest.mark.parametrize(("provider", "expected"), [("reader", "enter"), ("writer", "edit")])
def test_accessor_origins_and_access_modes_are_not_interchangeable(tmp_path, provider, expected):
    before = {
        "model.py": _PROPERTY, "reader.py": "def read(): pass\n", "writer.py": "def write(x): pass\n",
        "app.py": ('from model import Box\n__all__ = ["enter", "edit"]\n'
                   'def enter(): return Box().enter()\ndef edit(): Box().edit(1)\n'),
    }
    path = provider + ".py"
    with _pair(tmp_path / "repo", before, {path: before[path] + "\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    for side in (result.base, result.head):
        assert not side.ambiguous_owners
        assert [r.owner for r in side.roots] == [("app.py", expected)]
        assert not any(c.uncertain for c in side.calls)
    assert _report(result)["exit_code"] == 0


@pytest.mark.parametrize("source", [
    "property = foreign\n" + _PROPERTY,
    _PROPERTY.replace("@value.setter", "@other.setter"),
    _PROPERTY.replace("self.value = x", "self = x; self.value = x"),
    _PROPERTY + "    def __getattribute__(self, x): return 1\n",
    _PROPERTY + "Box.value = other\n",
    _PROPERTY + "alias = Box\nsetattr(alias, 'value', other)\n",
])
def test_unsafe_descriptors_keep_conservative_fallback(tmp_path, source):
    before = {
        "model.py": source, "reader.py": "def read(): pass\n", "writer.py": "def write(x): pass\n",
    }
    with _pair(tmp_path / "repo", before, {"reader.py": "def read(): return 1\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert _report(result)["exit_code"] == 2


def test_decorated_locals_with_equal_spelling_keep_distinct_callers(tmp_path):
    source = ("def first():\n    @log\n    def wrapped(): print(1)\n    return wrapped\n"
              "def second():\n    @log\n    def wrapped(): print(2)\n    return wrapped\n")
    with _pair(tmp_path / "repo", {"lib.py": source}, {"lib.py": source + "\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert not result.head.ambiguous_owners
    assert {site.caller for site in result.head.calls} == {
        ("lib.py", "first.<locals>.wrapped"), ("lib.py", "second.<locals>.wrapped"),
    }


def test_overload_proof_never_trusts_local_typing_or_incomplete_candidate_groups(tmp_path):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch

    before = {"service.py": ("from typing import overload\n" + _overloads()
                             + "def consume(x): return x\ndef start(): parse(1)\n")}
    with _pair(tmp_path / "repo", before, {"typing.py": "def overload(fn): return fn\n"}) as pair:
        source = pair.base.accepted
        inventory = source.inventory.inventory
        dispatch = build_dispatch(source, inventory)
        edge, = [e for e in resolve_call_edges(inventory) if e["from"]["symbol"] == "start"]
        assert dispatch.resolve(edge) == (("service.py", "parse"), 6)
        assert not dispatch.resolve(dict(edge, candidates=edge["candidates"][:-1]))
        assert not dispatch.resolve(dict(edge, candidates=edge["candidates"][:1] * 3))
        head = pair.head.accepted
        assert not build_dispatch(head, head.inventory.inventory).implementations


def test_disappearing_absolute_provider_cannot_become_a_proven_external_leaf(tmp_path):
    before = {"app.py": _chain(2), "tail.py": "def leaf(): pass\n"}
    with _pair(tmp_path / "repo", before, {"tail.py": None}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    assert result.base.roots == result.head.roots == result.head.uncertain_roots
    assert [r.owner for r in result.base.roots] == [("app.py", "f0")]
    assert not result.base.uncertain_roots


def test_read_only_property_retains_its_dependency_and_qualified_caller(tmp_path):
    before = {
        "model.py": ("from reader import read\nclass Box:\n    @property\n"
                     "    def value(self): return read()\n    def enter(self): return self.value\n"),
        "reader.py": "def read(): pass\n",
        "app.py": ('from model import Box\n__all__ = ["start", "unused"]\n'
                   'def start(): return Box().enter()\ndef unused(): pass\n'),
    }
    with _pair(tmp_path / "repo", before, {"reader.py": "def read(): return 42\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert result.evidence.complete
    for side in (result.base, result.head):
        assert [r.owner for r in side.roots] == [("app.py", "start")]
        assert ("model.py", "Box.value.fget") in side.affected
        assert not side.uncertain_roots


@pytest.mark.parametrize(("header", "expr"), [
    ("", "Box().value"),
    ("from builtins import getattr as get\n", "get(Box(), 'value')"),
    ("import builtins as b\nget = b.getattr\n", "get(Box(), 'value')"),
    ("from operator import attrgetter as get\n", "get('value')(Box())"),
    ("", "vars(Box)['value'].fget(Box())"),
])
def test_unbound_descriptor_access_is_local_to_the_affected_callable(tmp_path, header, expr):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch

    before = {
        "model.py": _PROPERTY, "reader.py": "def read(): pass\n", "writer.py": "def write(x): pass\n",
        "app.py": (header + 'from model import Box\n__all__ = ["start", "unused"]\n'
                   f'def start(): return {expr}\ndef unused(): pass\n'),
    }
    with _pair(tmp_path / "repo", before, {"reader.py": "def read(): return 42\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
        for source in (pair.base.accepted, pair.head.accepted):
            proof = build_dispatch(source, source.inventory.inventory)
            assert proof.uncertain_owners == {("app.py", "start")}
            assert not proof.uncertain_paths
    assert _report(result)["exit_code"] == 2
    for side in (result.base, result.head):
        assert [r.owner for r in side.uncertain_roots] == [("app.py", "start")]


@pytest.mark.parametrize("mutation", [
    "svc.parse = fresh", "alias = svc\nalias.parse = fresh",
    "from builtins import setattr as put\nput(svc, 'parse', fresh)",
    "vars(svc)['parse'] = fresh", "svc.__dict__['parse'] = fresh",
])
def test_cross_module_mutation_invalidates_overload_dispatch(tmp_path, mutation):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch

    before = {
        "service.py": "from typing import overload\nfrom original import consume\n" + _overloads(),
        "original.py": "def consume(x): return x\n", "replacement.py": "def fresh(x): return x\n",
        "app.py": ("import service as svc\nfrom replacement import fresh\n" + mutation +
                   "\n__all__ = ['start', 'unused']\ndef start(): return svc.parse(1)\ndef unused(): pass\n"),
    }
    with _pair(tmp_path / "repo", before, {"replacement.py": "def fresh(x): return 42\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
        for source in (pair.base.accepted, pair.head.accepted):
            proof = build_dispatch(source, source.inventory.inventory)
            assert not proof.implementations
            assert ("app.py", "start") in proof.uncertain_owners
            assert ("app.py", "unused") not in proof.uncertain_owners
            assert not proof.uncertain_paths
    assert _report(result)["exit_code"] == 2
    for side in (result.base, result.head):
        assert [r.owner for r in side.uncertain_roots] == [("app.py", "start")]


def test_dotted_module_mutation_does_not_invalidate_an_independent_overload(tmp_path):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch

    module = "from typing import overload\nfrom original import consume\n" + _overloads()
    before = {
        "pkg/service.py": module, "other.py": module,
        "original.py": "def consume(x): return x\n", "replacement.py": "def fresh(x): return x\n",
        "app.py": ("import pkg.service\nimport other\nfrom replacement import fresh\n"
                   "svc = pkg.service\nsvc.parse = fresh\n__all__ = ['start', 'unused']\n"
                   "def start(): return pkg.service.parse(1)\ndef unused(): return other.parse(1)\n"),
    }
    with _pair(tmp_path / "repo", before, {"replacement.py": "def fresh(x): return 42\n"}) as pair:
        source = pair.head.accepted
        proof = build_dispatch(source, source.inventory.inventory)
        assert set(proof.implementations) == {("other.py", "parse")}
        assert ("app.py", "start") in proof.uncertain_owners
        assert ("app.py", "unused") not in proof.uncertain_owners


def test_known_class_field_and_module_member_do_not_borrow_a_property(tmp_path):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch

    source = ("import helper\nfrom model import Box\n"
              "class Plain:\n    def __init__(self): self.value = 1\n"
              "    def show(self): return self.value\n"
              "__all__ = ['start', 'unused']\ndef start(): return Box().enter()\n"
              "def unused(): return Plain().show() + helper.value\n")
    before = {
        "model.py": _PROPERTY, "reader.py": "def read(): pass\n", "writer.py": "def write(x): pass\n",
        "helper.py": "value = 1\n", "app.py": source,
    }
    with _pair(tmp_path / "repo", before, {"reader.py": "def read(): return 42\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
    assert result.evidence.complete
    assert [r.owner for r in result.head.roots] == [("app.py", "start")]
    with _pair(tmp_path / "shadow", before, {"app.py": source + "def alias(helper): return helper.value\n"}) as pair:
        changed = pair.head.accepted
        dispatch = build_dispatch(changed, changed.inventory.inventory)
    assert dispatch.uncertain_owners == {("app.py", "alias")}


_DOOR = """class Door:
    @property
    def value(self): print("getter")
    def open(self):
        {body}
        return 0
"""


@pytest.mark.parametrize("body", [
    "def nested(value=self.value): pass",
    "async def nested(*, self=self.value): pass",
    "@self.value\n        def nested(self): pass",
    "nested = lambda self=self.value: None",
])
def test_nested_definitions_evaluate_defaults_and_decorators_on_outer_receiver(tmp_path, body):
    from tests.test_drift_traversal import _capture, _inspect

    def inspect(code):
        return _inspect(_capture(tmp_path, _DOOR.format(body=code)), root="Door.open")

    dormant = inspect("def nested(): return self.value")
    eager = inspect(body)
    assert dormant.traversal.external == 0
    assert eager.traversal.external == 1
    assert dormant.digest != eager.digest
    if body.startswith("@"):
        assert eager.traversal.reason  # Invoking the getter result has no captured target.
    else:
        assert not eager.traversal.reason


def test_nested_default_call_still_needs_a_target_after_getter_proof(tmp_path):
    from tests.test_drift_traversal import _capture, _inspect

    endpoint = _capture(tmp_path, _DOOR.format(body="def nested(x=self.value()): pass"))
    result = _inspect(endpoint, root="Door.open")
    assert result.traversal.external == 1
    assert result.traversal.reason and result.reachable.observed is None


def test_nested_default_invocation_is_not_a_captured_body_call(tmp_path):
    from tests.test_drift_traversal import _capture, _inspect

    source = "def side_effect(): print(1)\ndef run():\n    def nested(x=side_effect()): pass\n"
    result = _inspect(_capture(tmp_path, source))
    assert result.traversal.reason and result.reachable.observed is None


@pytest.mark.parametrize("body", [
    "def nested(): return self.value\n        nested()",
    "def nested(): self.value = 42\n        consume(nested)",
    "async def nested(): return self.value\n        schedule(nested())",
    "def nested(): return self.value\n        def deeper(x=nested()): pass",
])
def test_unrecorded_nested_receiver_access_keeps_invocation_unverified(tmp_path, body):
    from tests.test_drift_traversal import _capture, _inspect

    endpoint = _capture(tmp_path, _DOOR.format(body=body))
    for root in ("Door.open", "nested"):
        result = _inspect(endpoint, root=root)
        assert not result.traversal.external
        assert result.traversal.reason and result.reachable.observed is None


def test_nested_entry_and_factory_keep_separate_descriptor_gaps(tmp_path):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    model = _DOOR.format(body="pass")
    nested = ("def factory(box):\n    @route\n    def nested(x=box.value): return x\n    return nested\n")
    endpoint = _capture(tmp_path, model + nested)
    source = endpoint.accepted
    assert ("app.py", "factory") in build_dispatch(source, source.inventory.inventory).uncertain_owners
    assert _inspect(endpoint, root="factory").reachable.observed is None
    assert not _inspect(endpoint, root="nested").traversal.reason
    endpoint = _capture(tmp_path, model + nested.replace("x=box.value): return x", "): return box.value"))
    assert _inspect(endpoint, root="nested").reachable.observed is None


@pytest.mark.parametrize(("bridge", "name", "mutation", "invocation"), [
    ("from service import parse as load", "load", "import facade as svc\nsvc.load = fresh", "facade.load(1)"),
    ("import service as backend", "backend", "from facade import backend as svc\nsvc.parse = fresh",
     "facade.backend.parse(1)"),
    ("import service as backend", "backend", "import facade\nsvc = facade.backend\nsvc.parse = fresh",
     "facade.backend.parse(1)"),
    ("from service import Box as Door", "Door", "from facade import Door\nDoor.value = fresh", "facade.Door().enter()"),
    ("import service as Backend", "Backend", "from facade import Backend\nBackend = Backend.Box\nBackend.value = fresh",
     "facade.Backend.Box().enter()"),
])
def test_mutated_reexport_cannot_certify_the_original_dispatch(tmp_path, bridge, name, mutation, invocation):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _inspect

    module = ("from typing import overload\n" + _overloads() + "def consume(x): return x\n"
              "class Box:\n    @property\n    def value(self): return 1\n    def enter(self): return self.value\n")
    before = {
        "service.py": module, "other.py": module,
        "facade.py": f"from bridge import {name}\n",
        "bridge.py": bridge + "\n",
        "replacement.py": "def fresh(x): return x\n",
        "patch.py": "from replacement import fresh\n" + mutation + "\n",
        "app.py": ("import other\nimport patch\nimport facade\n"
                   "__all__ = ['start', 'unused']\ndef start(): return " + invocation +
                   "\ndef unused(): return other.parse(1)\n"),
    }
    with _pair(tmp_path / "repo", before, {"replacement.py": "def fresh(x): return 42\n"}) as pair:
        result = reach.discover_flow_impact(pair, rule="flow")
        for endpoint in (pair.base, pair.head):
            source = endpoint.accepted
            target = "Box.value" if "enter" in invocation else "parse"
            assert ("service.py", target) in build_dispatch(source, source.inventory.inventory).uncertain_owners
            start = _inspect(endpoint, root="start")
            assert start.traversal.reason and start.reachable.observed is None
            assert not _inspect(endpoint, root="unused").traversal.reason
    assert _report(result)["exit_code"] == 2


@pytest.mark.parametrize("state", ["changed", "missing", "no-record", "intact", "safe"])
def test_selected_consumer_is_required_for_negative_mutation_evidence(tmp_path, state):
    from dataclasses import replace

    from llm_wiki_cli.services.drift_admission import Admission, PathOutcome
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "service.py").write_text("from typing import overload\n" + _overloads()
                                         + "def consume(x): return x\n", encoding="utf-8")
    patch = tmp_path / "patch.py"
    patch.write_text("import service\n" + ("service.parse = print\n" if state != "safe" else ""), encoding="utf-8")
    endpoint = _capture(tmp_path, "import patch\nimport service\ndef run(): service.parse(1)\ndef unrelated(): pass\n")
    source = endpoint.accepted
    if state == "changed":
        patch.write_text("import service\n", encoding="utf-8")
    elif state == "missing":
        patch.unlink()
    elif state == "no-record":
        outcome = PathOutcome("python", "no-documentable-content")
        data = {k: v for k, v in source.inventory.inventory.items() if k != "patch.py"}
        source = replace(source, inventory=replace(source.inventory, inventory=data),
                         admission=Admission({**source.admission.paths, "patch.py": outcome}))
        endpoint = replace(endpoint, accepted=source)

    proof = build_dispatch(source, source.inventory.inventory)
    assert (("service.py", "parse") in proof.implementations) == (state == "safe")
    assert (("app.py", "run") in proof.uncertain_owners) == (state != "safe")
    assert bool(_inspect(endpoint).traversal.reason) == (state != "safe")
    assert not _inspect(endpoint, root="unrelated").traversal.reason


def _namespace_fixture(mutation):
    service = "from typing import overload\n" + _overloads() + "def consume(x): return x\n"
    return {
        "service.py": service, "other.py": service,
        "replacement.py": "def fresh(x): return x\n",
        "bridge.py": "from builtins import vars as namespace, setattr as write\n",
        "patch.py": "import service\nfrom replacement import fresh\n" + mutation + "\n",
        "app.py": ("import patch\nimport service\nimport other\n__all__ = ['start', 'unrelated']\n"
                   "def start(): return service.parse(1)\ndef unrelated(): return other.parse(1)\n"),
    }


@pytest.mark.parametrize("mutation", [
    "bindings = vars(service)\nbindings['parse'] = fresh",
    "service.__dict__.update(parse=fresh)",
    "target, replacement = service, fresh\ntarget.parse = replacement",
    "target, [fn] = [service, (fresh,)]\ntarget.parse = fn",
    "refs = service, fresh\nsvc, fn = refs\nsvc.parse = fn",
    "mapping = service.__dict__\nalias = mapping\nalias.update({'parse': fresh})",
    "apply = vars(service).update\napply(parse=fresh)",
    "from bridge import namespace as ns\nns(service)['parse'] = fresh",
    "import bridge\nbridge.write(service, 'parse', fresh)",
    "getattr(service, '__dict__').update(parse=fresh)",
    "dict.__setitem__(service.__dict__, 'parse', fresh)",
    "obj = service if ready else other_service\nobj.parse = fresh",
])
def test_namespace_writes_and_unpacked_aliases_do_not_prove_overloads(tmp_path, mutation):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    files = _namespace_fixture(mutation)
    app = files.pop("app.py")
    for path, content in files.items():
        (tmp_path / path).write_text(content, encoding="utf-8")
    endpoint = _capture(tmp_path, app)
    source = endpoint.accepted
    dispatch = build_dispatch(source, source.inventory.inventory)
    assert set(dispatch.implementations) == {("other.py", "parse")}
    affected = _inspect(endpoint, root="start")
    assert affected.traversal.reason and affected.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize(("bridge", "header", "call"), [
    ("from builtins import getattr as lookup", "from bridge import lookup", "lookup(Box(), 'value')"),
    ("from builtins import getattr as find\nlookup = find", "import bridge", "bridge.lookup(Box(), 'value')"),
    ("import builtins as b\nlookup = b.getattr", "from facade import resolve as read", "read(Box(), 'value')"),
    ("from operator import attrgetter as lookup", "from bridge import lookup", "lookup('value')(Box())"),
    ("from builtins import getattr as lookup", "import facade\nread, _ = facade.resolve, None", "read(Box(), key)"),
    ("from builtins import getattr as lookup", "from bridge import lookup\nif flag: lookup = custom",
     "lookup(Box(), 'value')"),
])
def test_selected_reflective_reexports_keep_descriptor_gap_on_caller(tmp_path, bridge, header, call):
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "model.py").write_text(_PROPERTY, encoding="utf-8")
    (tmp_path / "bridge.py").write_text(bridge + "\n", encoding="utf-8")
    (tmp_path / "facade.py").write_text("from bridge import lookup as resolve\n", encoding="utf-8")
    endpoint = _capture(tmp_path, f"from model import Box\n{header}\ndef start(): return {call}\ndef unrelated(): pass\n")
    affected = _inspect(endpoint, root="start")
    assert affected.traversal.reason and affected.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("reflection", [False, True])
def test_aliased_provider_change_widens_discovery_on_both_endpoints(tmp_path, reflection):
    from llm_wiki_cli.services.drift_dependents import discover_dependents

    if reflection:
        before = {
            "app.py": ("from model import Box\nfrom bridge import lookup\n__all__ = ['start']\n"
                       "def start(): return lookup(Box(), 'value')\n"),
            "bridge.py": "from builtins import getattr as lookup\n",
            "model.py": _PROPERTY, "reader.py": "def read(): pass\n", "writer.py": "def write(x): pass\n",
        }
        changed = {"reader.py": "def read(): return 42\n"}
    else:
        before = _namespace_fixture("bindings = vars(service)\nbindings['parse'] = fresh")
        changed = {"replacement.py": "def fresh(x): return 42\n"}
    with _pair(tmp_path / "repo", before, changed) as pair:
        result = discover_dependents(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    for side in (result.base, result.head):
        assert "api-start" in {flow.entry_id for flow in side.flows}


@pytest.mark.parametrize("access", [
    "service.__dict__.setdefault(name, fresh)",
    "vars(service)['unrelated'] = fresh",
    "service.__dict__['unrelated'] = fresh",
])
def test_namespace_nonreplacement_keeps_overload_and_independent_root(tmp_path, access):
    from tests.test_drift_traversal import _capture, _inspect

    files = _namespace_fixture(access)
    app = files.pop("app.py")
    for path, content in files.items():
        (tmp_path / path).write_text(content, encoding="utf-8")
    endpoint = _capture(tmp_path, app)
    for root in ("start", "unrelated"):
        assert not _inspect(endpoint, root=root).traversal.reason


@pytest.mark.parametrize("access", ["ns = vars(service)", "ns = service.__dict__"])
def test_escaped_module_mapping_does_not_invalidate_every_caller(tmp_path, access):
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "model.py").write_text(_PROPERTY, encoding="utf-8")
    (tmp_path / "service.py").write_text(_namespace_fixture("")["service.py"], encoding="utf-8")
    endpoint = _capture(tmp_path, "import service\n" + access + "\nns['parse'] = print\n"
                        "def start(): service.parse(1)\ndef unrelated(): return 42\n")
    assert _inspect(endpoint, root="start").reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("removed", [True, False])
@pytest.mark.parametrize(("renamed", "affected"), [
    ("from provider import leaf as produce\ndef middle(): return produce()\n", True),
    ("import provider as source\ndef middle(): return source.leaf()\n", True),
    ("def middle():\n    from provider import leaf as local\n    return local()\n", True),
    ("from separate import leaf\ndef middle(): return leaf()\n", False),
])
def test_paired_provider_uses_import_identity_across_renames(tmp_path, renamed, affected, removed):
    from llm_wiki_cli.services.drift_dependents import discover_dependents
    from tests.test_drift_traversal import _inspect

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


@pytest.mark.parametrize("write", [
    "holder = [service]\nholder[0].parse = fresh",
    "holder = {'module': service}\nholder['module'].parse = fresh",
    "def apply(target): target.parse = fresh\napply(service)",
    "def apply(target): setattr(target, 'parse', fresh)\napply(service)",
    "def choose(): return service\nchoose().parse = fresh",
    "def choose(): return service\nsetattr(choose(), 'parse', fresh)",
    "def choose(): return service\nobj = choose()\nobj.parse = fresh",
])
def test_opaque_receiver_never_certifies_an_unmodified_overload(tmp_path, write):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    files = _namespace_fixture(write)
    files.pop("app.py")
    for path, content in files.items():
        (tmp_path / path).write_text(content, encoding="utf-8")
    endpoint = _capture(tmp_path, "import service\nimport patch\ndef start(): return service.parse(1)\n"
                        "def unrelated(): return 42\n")
    source = endpoint.accepted
    assert ("service.py", "parse") not in build_dispatch(source, source.inventory.inventory).implementations
    result = _inspect(endpoint, root="start")
    assert result.traversal.reason and result.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("receiver", ["choose()", "C", "holder[0]"])
def test_constructor_cannot_verify_a_replaced_ordinary_method(tmp_path, receiver):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "model.py").write_text("class C:\n    def __init__(self): self.dispatch()\n"
                                      "    def dispatch(self): pass\n", encoding="utf-8")
    endpoint = _capture(tmp_path, "from model import C\ndef choose(): return C\nholder = [C]\n"
                        "def replacement(self): print('replacement')\n" + receiver + ".dispatch = replacement\n"
                        "def run(): return C()\ndef unrelated(): return 42\n")
    source = endpoint.accepted
    proof = build_dispatch(source, source.inventory.inventory)
    assert ("model.py", "C.dispatch") in proof.uncertain_owners
    assert ("model.py", "C.__init__") in proof.uncertain_owners
    result = _inspect(endpoint)
    assert result.traversal.reason and result.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("write", [
    "name = 'parse'\ndef apply(target): setattr(target, name, fresh)\napply(service)",
    "def choose(): return service\nvars(choose()).update(parse=fresh)",
    "def apply(target): target.__dict__.update(parse=fresh)\napply(service)",
    "def apply(target): target.__dict__.update({'parse': fresh})\napply(service)",
])
def test_unknown_receiver_and_namespace_member_cover_selected_imports(tmp_path, write):
    from tests.test_drift_traversal import _capture, _inspect

    files = _namespace_fixture(write)
    app = files.pop("app.py")
    for path, content in files.items():
        (tmp_path / path).write_text(content, encoding="utf-8")
    endpoint = _capture(tmp_path, app)
    affected = _inspect(endpoint, root="start")
    assert affected.traversal.reason and affected.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("binding", [
    "target = decoy\ntarget = selected()",
    "target = decoy if flag else selected()",
    "target = selected() if flag else decoy",
    "temporary = selected()\ntarget = decoy if flag else temporary",
    "target = decoy\nif flag: target = selected()",
    "target = decoy or selected()",
    "target, _ = (decoy if flag else selected(), fresh)",
    "target = decoy\nif flag: import unavailable as target",
    "target = decoy",
])
def test_known_receiver_cannot_hide_an_unknown_alternative(tmp_path, binding):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    files = _namespace_fixture("import decoy\ndef selected(): return service\n" + binding + "\ntarget.parse = fresh")
    files["decoy.py"] = "def parse(x): return x\n"
    app = "import patch\nimport service\ndef start(): return service.parse(1)\ndef unrelated(): return 42\n"
    files.pop("app.py")
    for path, content in files.items():
        (tmp_path / path).write_text(content, encoding="utf-8")
    endpoint = _capture(tmp_path, app)
    source = endpoint.accepted
    safe = binding == "target = decoy"
    assert (("service.py", "parse") in build_dispatch(source, source.inventory.inventory).implementations) == safe
    result = _inspect(endpoint, root="start")
    assert (result.reachable.observed is not None) == safe
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("extra", ["", "class Settings:\n    def nothing(self): pass\n"])
@pytest.mark.parametrize("argument", ["service", "target=service"])
def test_writer_candidates_do_not_mask_consumer_imports(tmp_path, extra, argument):
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "service.py").write_text(_namespace_fixture("")["service.py"], encoding="utf-8")
    (tmp_path / "patch.py").write_text("def apply(target): target.__dict__.update(parse=print)\n"
                                      + extra, encoding="utf-8")
    endpoint = _capture(tmp_path, f"import service\nimport patch\npatch.apply({argument})\n"
                        "def start(): return service.parse(1)\ndef unrelated(): return 42\n")
    result = _inspect(endpoint, root="start")
    assert result.traversal.reason and result.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("key", ["parse", "extra"])
def test_selected_ordinary_function_replacement_tracks_its_own_callers(tmp_path, key):
    from llm_wiki_cli.services.drift_dependents import discover_dependents
    from tests.test_drift_traversal import _inspect

    files = _namespace_fixture(f"service.{key} = fresh")
    files["service.py"] = "def parse(x): return x\n"
    with _pair(tmp_path / "repo", files, {"replacement.py": "def fresh(x): return 42\n"}) as pair:
        result = discover_dependents(pair, rule="flow")
        for endpoint, side in ((pair.base, result.base), (pair.head, result.head)):
            flow = _inspect(endpoint, root="start")
            gap = key == "parse"
            assert bool(flow.traversal.reason) == gap
            assert (flow.reachable.observed is None) == gap
            assert ("api-start" in {r.entry_id for r in side.flows}) == gap
            assert not _inspect(endpoint, root="unrelated").traversal.reason
    assert _report(result)["exit_code"] == (2 if key == "parse" else 0)


@pytest.mark.parametrize(("hops", "cycle"), [(1, False), (2, False), (14, False), (9, True)])
def test_forwarded_namespace_writer_covers_all_importers(tmp_path, hops, cycle):
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "service.py").write_text(_namespace_fixture("")["service.py"], encoding="utf-8")
    (tmp_path / "writer.py").write_text("def apply(x): x.__dict__.update(parse=print)\n", encoding="utf-8")
    target = "writer"
    for index in range(hops):
        body = f"import {target}\ndef apply(x): {target}.apply(x)\n"
        if cycle and index == 0:
            body = f"import f{hops-1}\n" + body + f"    if retry: f{hops-1}.apply(x)\n"
            body = body.replace("def apply(x): ", "def apply(x):\n    ")
        target = f"f{index}"
        (tmp_path / f"{target}.py").write_text(body, encoding="utf-8")
    app = (f"import {target}\nimport service\n{target}.apply(x=service)\n"
           "def start(): return service.parse(1)\ndef unrelated(): return 42\n")
    endpoint = _capture(tmp_path, app)
    affected = _inspect(endpoint, root="start")
    assert affected.traversal.reason and affected.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize(("body", "gap"), [
    ("def patch(target):\n    alias = target\n    alias.parse = print\npatch(service)", True),
    ("def patch(target):\n    alias = target\n    second = alias\n    second.parse = print\npatch(service)", True),
    ("def patch(target):\n    def inner():\n        alias = target\n        alias.parse = print\n"
     "    inner()\npatch(service)", True),
    ("def patch():\n    alias = target\n    alias.parse = print\npatch()", False),
])
def test_receiver_assignment_does_not_borrow_shadowed_import(tmp_path, body, gap):
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "service.py").write_text(_namespace_fixture("")["service.py"], encoding="utf-8")
    (tmp_path / "decoy.py").write_text("def parse(x): return x\n", encoding="utf-8")
    (tmp_path / "patch.py").write_text("import service\nimport decoy as target\n" + body + "\n", encoding="utf-8")
    endpoint = _capture(tmp_path, "import service\nimport patch\ndef start(): return service.parse(1)\n"
                        "def unrelated(): return 42\n")
    affected = _inspect(endpoint, root="start")
    assert bool(affected.traversal.reason) == gap
    assert (affected.reachable.observed is None) == gap
    assert not _inspect(endpoint, root="unrelated").traversal.reason


def test_oversize_mutation_source_cannot_certify_console_root(tmp_path):
    from llm_wiki_cli.services.drift_dependents import discover_dependents
    from tests.test_drift_traversal import _inspect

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
        assert _report(result)["exit_code"] == 2
        assert any("4 MiB" in (row["reason"] or "") for row in result.evidence.coverage)


@pytest.mark.parametrize("call", ["getattr(writer, name)(value)", "ops[0](value)", "send(value)"])
def test_dynamic_forwarder_cannot_hide_namespace_writer(tmp_path, call):
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "service.py").write_text(_namespace_fixture("")["service.py"], encoding="utf-8")
    (tmp_path / "writer.py").write_text("def apply(x): x.__dict__.update(parse=print)\n", encoding="utf-8")
    (tmp_path / "bridge.py").write_text("import writer\nname = 'apply'\nops = [writer.apply]\n"
                                       f"def patch(value, send=writer.apply): {call}\n", encoding="utf-8")
    endpoint = _capture(tmp_path, "import bridge\nimport service\nbridge.patch(service)\n"
                        "def run(): return service.parse(1)\ndef unrelated(): return 42\n")
    report = _inspect(endpoint)
    assert report.traversal.reason and report.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


def test_supplied_nonexported_root_remains_unverified_after_losing_writer(tmp_path):
    from tests.test_drift_traversal import _capture, _inspect

    patch = tmp_path / "patch.py"
    patch.write_text("import app\napp.task = print\n", encoding="utf-8")
    endpoint = _capture(tmp_path, "def task(): return 42\nimport patch\n")
    assert _inspect(endpoint, root="task").reachable.observed is None
    patch.unlink()
    assert _inspect(endpoint, root="task").reachable.observed is None


@pytest.mark.parametrize(("setup", "argument", "affected"), [
    ("import bridge", "bridge.published", True),
    ("from bridge import published", "published", True),
    ("from registry import configured", "configured", True),
    ("import bridge", "bridge.chosen()", True),
    ("import bridge\ndef local(): return bridge.published", "local()", True),
    ("import bridge\ndef local(): return bridge.chosen()", "local()", True),
    ("import bridge\nselected = bridge.chosen()", "selected", True),
    ("import bridge", "bridge.other if flag else bridge.published", True),
    ("import bridge", "bridge.ambiguous()", True),
    ("import bridge", "bridge.recursive()", True),
    ("import bridge", "bridge.unknown()", True),
    ("import bridge", "bridge.identity(service)", True),
    ("import bridge", "bridge.select(service)", True),
    ("import bridge", "bridge.default()", True),
    ("import bridge", "bridge.cycle()", True),
    ("import bridge", "bridge.loop", True),
    ("from bridge import other", "other", False),
    ("import bridge", "bridge.other", False),
    ("import bridge", "bridge.decoy_only()", False),
])
def test_forwarded_module_value_follows_selected_exports_and_returns(tmp_path, setup, argument, affected):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    files = {
        "service.py": _namespace_fixture("")["service.py"],
        "writer.py": "def apply(target): target.__dict__.update(parse=print)\n",
        "bridge.py": ("import service as published\nimport decoy as other\n"
                      "def chosen(): return published\ndef decoy_only(): return other\n"
                      "def ambiguous(): return other if flag else chosen()\n"
                      "def recursive(): return recursive() if flag else published\n"
                      "def unknown(): return lookup()\n"
                      "def identity(value): return value\ndef select(other): return other\n"
                      "def default(other=published): return other\ndef cycle(): return cycle()\n"
                      "loop = alternate\nalternate = loop\n"),
        "registry.py": "from bridge import published as configured\n",
        "decoy.py": "def parse(x): return x\n",
    }
    for path, content in files.items():
        (tmp_path / path).write_text(content, encoding="utf-8")
    app = (f"import service\nimport writer\n{setup}\nwriter.apply({argument})\n"
           "def start(): return service.parse(1)\ndef unrelated(): return 42\n")
    endpoint = _capture(tmp_path, app)
    source = endpoint.accepted
    dispatch = build_dispatch(source, source.inventory.inventory)
    assert (("service.py", "parse") in dispatch.implementations) != affected
    result = _inspect(endpoint, root="start")
    assert bool(result.traversal.reason) == affected
    assert (result.reachable.observed is None) == affected
    assert result.scoped.observed == 1
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize("writer", [
    "def apply(target=bridge.published): target.__dict__.update(parse=print)\napply()",
    "target = bridge.chosen()\ntarget.__dict__.update(parse=print)",
    "bridge.chosen().__dict__.update(parse=print)",
])
def test_writer_own_computed_namespace_follows_selected_exports(tmp_path, writer):
    from tests.test_drift_traversal import _capture, _inspect

    (tmp_path / "service.py").write_text(_namespace_fixture("")["service.py"], encoding="utf-8")
    (tmp_path / "bridge.py").write_text("import service as published\ndef chosen(): return published\n",
                                       encoding="utf-8")
    (tmp_path / "writer.py").write_text(f"import bridge\n{writer}\n", encoding="utf-8")
    endpoint = _capture(tmp_path, "import writer\nimport service\ndef run(): return service.parse(1)\n"
                        "def unrelated(): return 42\n")
    result = _inspect(endpoint)
    assert result.traversal.reason and result.reachable.observed is None
    assert not _inspect(endpoint, root="unrelated").traversal.reason


@pytest.mark.parametrize(("expression", "affected"), [
    ("bridge.identity(service)", True),
    ("bridge.alias(service)", True),
    ("bridge.alias(parameter=service)", True),
    ("bridge.nested(service)", True),
    ("bridge.unpack(service)", True),
    ("bridge.opaque(service)", True),
    ("bridge.mixed(service)", True),
    ("bridge.recursive(service)", True),
    ("bridge.unwrap(registry)", True),
    ("bridge.nested(registry).published", True),
    ("bridge.opaque(registry)", True),
    ("bridge.alias(registry.select())", True),
    ("bridge.alias(bridge.nested(registry.published))", True),
    ("bridge.alias(decoy if flag else service)", True),
    ("bridge.identity(decoy)", False),
    ("bridge.alias(decoy)", False),
    ("bridge.nested(decoy)", False),
    ("bridge.unpack(decoy)", False),
])
@pytest.mark.parametrize("extra_import", ["", "import service as extra\n"])
def test_computed_return_retains_actual_arguments_by_occurrence(tmp_path, expression, affected, extra_import):
    from llm_wiki_cli.services.drift_dispatch import build_dispatch
    from tests.test_drift_traversal import _capture, _inspect

    files = {
        "service.py": _namespace_fixture("")["service.py"],
        "writer.py": "def apply(target): target.__dict__.update(parse=print)\n",
        "registry.py": "import service as published\ndef select(): return published\n",
        "decoy.py": "def parse(x): return x\n",
        "bridge.py": (
            f"import decoy\n{extra_import}"
            "def identity(parameter): return parameter\n"
            "def alias(parameter):\n    supplied = parameter\n    return supplied\n"
            "def nested(parameter): return identity(parameter)\n"
            "def unpack(parameter):\n    supplied, = (parameter,)\n    return supplied\n"
            "def opaque(parameter): return lookup(parameter)\n"
            "def unwrap(parameter): return parameter.published\n"
            "def mixed(parameter):\n    supplied = decoy\n    if flag: supplied = parameter\n    return supplied\n"
            "def recursive(parameter): return recursive(parameter) if flag else alias(parameter)\n"
        ),
    }
    for path, content in files.items():
        (tmp_path / path).write_text(content, encoding="utf-8")
    app = ("import service\nimport writer\nimport bridge\nimport registry\nimport decoy\n"
           "unused = bridge.identity(service)\nignored = bridge.alias(service)\n"
           f"writer.apply({expression})\n"
           "def start(): return service.parse(1)\ndef unrelated(): return 42\n")
    endpoint = _capture(tmp_path, app)
    source = endpoint.accepted
    dispatch = build_dispatch(source, source.inventory.inventory)
    assert (("service.py", "parse") in dispatch.implementations) != affected
    assert (("app.py", "start") in dispatch.uncertain_owners) == affected
    result = _inspect(endpoint, root="start")
    assert bool(result.traversal.reason) == affected
    assert (result.reachable.observed is None) == affected
    assert result.scoped.observed == 1
    assert not _inspect(endpoint, root="unrelated").traversal.reason
