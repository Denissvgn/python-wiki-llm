"""Private static traversal must outlive the generated diagram and trace."""

from dataclasses import replace

import pytest

from llm_wiki_cli.services import drift_traversal as traversal
from llm_wiki_cli.services.drift_admission import Admission, PathOutcome
from llm_wiki_cli.services.drift_snapshots import DriftEndpoint, DriftSource
from llm_wiki_cli.services.entrypoints import build_flow
from llm_wiki_cli.services.extraction_service import InventoryRequest, get_inventory_result, resolve_call_edges
from llm_wiki_cli.services.source_snapshot import build_source_snapshot


def _capture(root, text):
    (root / "app.py").write_text(text, encoding="utf-8")
    snapshot = build_source_snapshot(root, coherent=True)
    capture = get_inventory_result(InventoryRequest(
        root, source_snapshot=snapshot, include_plugins=False, deep=True,
        include_empty=True, capture_data_effect_observations=True,
    ))
    source = DriftSource(snapshot, capture, Admission({
        path: PathOutcome("python", "extracted") for path in capture.inventory
    }))
    return DriftEndpoint("a" * 40, root, True, source, source, (), {}, "standard", {})


def _verifier(endpoint, *, root="run", reverse=False, **options):
    inventory = endpoint.accepted.inventory.inventory
    edges = resolve_call_edges(inventory)
    if reverse:
        edges.reverse()
    entry = {"file": "app.py", "symbol": root}
    return traversal.build_flow_verifier(endpoint, inventory, edges, **options), build_flow(entry, edges)


def _inspect(endpoint, **options):
    verifier, flow = _verifier(endpoint, **options)
    return verifier.inspect(flow)


def _chain(hops):
    return "".join(f"def f{i}(): f{i + 1}()\n" for i in range(hops)) + f"def f{hops}(): print('leaf')\n"


@pytest.mark.parametrize("hops", [5, 6, 7, 9])
def test_deeper_mutation_and_display_independence(tmp_path, hops):
    endpoint = _capture(tmp_path, _chain(hops))
    verifier, flow = _verifier(endpoint, root="f0")
    result = verifier.inspect(flow)
    assert result.depth_truncated == (hops >= 6)
    assert result.scoped.emitted == (1 if hops <= 6 else 0)
    assert result.traversal.observed == result.traversal.emitted == hops + 2
    assert result.traversal.external == 1
    assert result.reachable.observed == result.reachable.emitted == 1
    assert not result.reachable.reason and not result.traversal.reason
    for limit in (0, 12, 30):
        assert verifier.inspect(dict(flow, diagram_limit=limit)) == result
    changed = _capture(tmp_path, _chain(hops).replace("print('leaf')", "open('new')"))
    changed_verifier, changed_flow = _verifier(changed, root="f0")
    if hops >= 6:
        assert changed_flow == flow
    assert changed_verifier.inspect(changed_flow).digest != result.digest


def test_long_and_short_order_cycle_diamond_and_duplicate_calls(tmp_path):
    source = ("def run(): a(); shared(); shared()\ndef a(): b()\ndef b(): c()\n"
              "def c(): d()\ndef d(): e()\ndef e(): shared()\ndef shared(): leaf()\n"
              "def leaf(): print('x'); run()\n")
    endpoint = _capture(tmp_path, source)
    long_first = _inspect(endpoint)
    short_first = _inspect(endpoint, reverse=True)
    assert long_first.depth_truncated and not short_first.depth_truncated
    assert long_first.scoped.emitted == 0 and short_first.scoped.emitted == 1
    assert long_first.reachable == short_first.reachable
    assert long_first.traversal == short_first.traversal
    assert long_first.traversal.emitted == 12  # entry and eleven calls, including both shared() sites
    assert long_first.reachable.emitted == 1
    assert long_first.digest == short_first.digest
    fewer = _inspect(_capture(tmp_path, source.replace("shared(); shared()", "shared()")))
    assert fewer.traversal.emitted == 11 and fewer.digest != long_first.digest


def test_wide_trace_boundary_outside_summary_and_hidden_collector_mutation(tmp_path):
    source = ("def run():\n" + "    first()\n" * 39 + "    last()\ndef first(): pass\n"
              + "def last():\n" + "    print('old')\n" * 9)
    original = _inspect(_capture(tmp_path, source))
    assert not original.depth_truncated and original.traversal.emitted == 50
    assert original.scoped == original.reachable
    assert original.scoped.observed == original.scoped.emitted == 9
    changed = _inspect(_capture(tmp_path, source.rsplit("print", 1)[0] + "open('file')\n"))
    assert changed.digest != original.digest


def test_synthetic_delegation_and_missing_callable_are_not_empty_effects(tmp_path):
    source = ("class Client:\n    def __init__(self): helper()\ndef helper(): print(42)\n"
              "def run(): Client(); Client()\n")
    original = _inspect(_capture(tmp_path, source))
    assert not original.reachable.reason and not original.scoped.reason
    assert original.reachable.emitted == original.scoped.emitted + 1
    assert original.traversal.emitted == 6
    unknown = _inspect(_capture(tmp_path, "@dynamic\n" + source))
    assert unknown.scoped.observed is None and unknown.scoped.missing == 1
    assert unknown.reachable.reason and unknown.reachable.missing == 1
    assert unknown.traversal.unverified == 1 and unknown.traversal.reason


def test_unresolved_call_does_not_invalidate_local_effects(tmp_path):
    result = _inspect(_capture(tmp_path, "def run(): unknown(); print(42)\n"))
    assert result.traversal.unresolved == 1 and result.traversal.external == 1
    assert result.traversal.observed == result.traversal.emitted == 3
    assert result.traversal.reason and "unresolved" in result.traversal.reason
    assert result.scoped.observed == result.scoped.emitted == 1
    assert not result.scoped.reason


def test_declaration_loss_beyond_depth_does_not_erase_scoped_proof(tmp_path):
    endpoint = _capture(tmp_path, _chain(9))
    sidecar = endpoint.accepted.inventory.data_effect_observations
    assert sidecar is not None
    records = sidecar["callables"]
    records[:] = [row for row in records if row["symbol"] != "f9"]
    result = _inspect(endpoint, root="f0")
    assert result.scoped.observed == 0 and result.scoped.reason is None
    assert result.reachable.observed is None and result.reachable.missing == 1
    assert result.reachable.reason and result.traversal.reason is None


def test_paged_traversal_rejects_reuse_or_changed_binding(tmp_path):
    endpoint = _capture(tmp_path, _chain(9))
    limits = traversal.TraversalLimits(page=3)
    verifier, flow = _verifier(endpoint, root="f0", limits=limits)
    result = verifier.page(flow)
    cursor = result.traversal.continuation
    assert cursor and result.traversal.emitted == 3
    assert result.traversal.observed is None and result.reachable.observed is None
    for other in (replace(endpoint, sha="c" * 40), replace(endpoint, profile="other"),
                  replace(endpoint, helpers={"typescript": "new"})):
        another, _ = _verifier(other, root="f0", limits=limits)
        another.page(flow)
        with pytest.raises(ValueError):
            another.page(flow, cursor)
    for bad in (cursor + "x", "", "bogus"):
        with pytest.raises(ValueError):
            verifier.page(flow, bad)
    with pytest.raises(ValueError):
        verifier.page({**flow, "entry": {"file": "app.py", "symbol": "f1"}}, cursor)
    result = verifier.page(flow, cursor)
    with pytest.raises(ValueError):
        verifier.page(flow, cursor)
    while result.traversal.continuation:
        previous = result.traversal.emitted
        result = verifier.page(flow, result.traversal.continuation)
        assert result.traversal.emitted > previous
    assert result == _inspect(endpoint, root="f0")


def test_hard_work_ceiling_is_cumulative_and_does_not_offer_futile_cursor(tmp_path):
    endpoint = _capture(tmp_path, _chain(9))
    verifier, flow = _verifier(endpoint, root="f0", limits=traversal.TraversalLimits(page=2, work=10))
    result = verifier.inspect(flow)
    assert result.traversal.observed is None and result.traversal.reason
    assert result.traversal.continuation is None
    assert result.reachable.observed is None and result.reachable.reason
    again = verifier.inspect(flow)
    assert again.traversal.observed is None and again.traversal.emitted == 0
    for value in (0, -1, True, 10**12):
        with pytest.raises(ValueError):
            traversal.TraversalLimits(work=value)


def test_continuation_rejects_restarted_walk_and_in_place_trace_changes(tmp_path):
    endpoint = _capture(tmp_path, _chain(9))
    verifier, flow = _verifier(endpoint, root="f0", limits=traversal.TraversalLimits(page=1))
    first = verifier.page(flow).traversal.continuation
    current = verifier.page(flow).traversal.continuation
    assert first and current and first != current
    with pytest.raises(ValueError):
        verifier.page(flow, first)
    flow["steps"][-1]["symbol"] = "other"
    with pytest.raises(ValueError):
        verifier.page(flow, current)


def test_same_name_class_cannot_borrow_function_or_missing_delegate(tmp_path):
    source = "def Client(): print(123)\n@dynamic\nclass Client: pass\n"
    result = _inspect(_capture(tmp_path, source), root="Client")
    assert result.scoped.observed is None and result.scoped.missing == 1
    assert result.reachable.observed is None and result.reachable.emitted == 0
    endpoint = _capture(tmp_path, "class Client:\n    def __init__(self): print(123)\ndef run(): Client()\n")
    sidecar = endpoint.accepted.inventory.data_effect_observations
    assert sidecar is not None
    records = sidecar["callables"]
    records[:] = [row for row in records if row["symbol"] != "Client.__init__"]
    unknown = _inspect(endpoint)
    assert unknown.scoped.observed is None and unknown.reachable.observed is None


def test_overload_and_property_edges_are_line_bound(tmp_path):
    source = ("from typing import overload\n@overload\ndef run(x: str) -> str: ...\n"
              "@overload\ndef run(x: int) -> int: ...\ndef run(x): print(x)\ndef start(): run(1)\n")
    result = _inspect(_capture(tmp_path, source), root="start")
    assert result.traversal.unresolved == 0
    assert result.reachable.emitted == 2 and not result.reachable.reason
    source = ("class Client:\n    @property\n    def state(self):\n        getter()\n        return 1\n"
              "    @state.setter\n    def state(self, value): setter()\n"
              "    def read(self): return self.state\n    def write(self): self.state = 1\n"
              "def getter(): print(123)\ndef setter(): missing()\n")
    endpoint = _capture(tmp_path, source)
    read = _inspect(endpoint, root="Client.read")
    write = _inspect(endpoint, root="Client.write")
    assert read.traversal.unresolved == 0 and read.traversal.external == 1
    assert write.traversal.unresolved == 1 and write.traversal.external == 0
    assert not read.reachable.reason and not write.reachable.reason


def test_bounded_index_refuses_missing_graph_and_excess_bytes(tmp_path):
    endpoint = _capture(tmp_path, _chain(9))
    for limits in ({"declarations": 9}, {"edges": 9}, {"bytes": 100}):
        with pytest.raises(traversal.TraversalBudgetError):
            _verifier(endpoint, root="f0", limits=traversal.TraversalLimits(**limits))
    inventory = endpoint.accepted.inventory.inventory
    with pytest.raises(ValueError):
        traversal.build_flow_verifier(endpoint, inventory, resolve_call_edges(inventory)[:-1])


@pytest.mark.parametrize("kind", ["unknown", "mixed", "ambiguous", "overloads", "empty"])
def test_index_admits_every_source_and_declaration_before_dispatch(tmp_path, kind, monkeypatch):
    name = "Long" + "界" * 100
    source = "def run(): pass\n"
    if kind == "empty":
        for i in range(10):
            (tmp_path / f"{'x' * 100}{i}.py").touch()
        limit = 1000
    elif kind == "overloads":
        source += ("from typing import overload\n"
                   + (f"@overload\ndef {name}(x: str) -> str: ...\n" * 8)
                   + f"def {name}(x): return x\n")
        limit = 8 * len(name.encode())
    elif kind == "ambiguous":
        source += f"def {name}(): pass\n" * 4
        limit = 4 * len(name.encode())
    elif kind == "mixed":
        source += "".join(f"@dynamic\nclass {name}{i}: pass\n" for i in range(50))
        limit = 128
    else:
        source = f"@dynamic\nclass {name}: pass\n"
        limit = 1
    endpoint = _capture(tmp_path, source)
    _verifier(endpoint)
    monkeypatch.setattr(traversal, "build_dispatch", lambda *_: pytest.fail("unadmitted graph"))
    with pytest.raises(traversal.TraversalBudgetError, match="Call graph bytes exhausted"):
        _verifier(endpoint, limits=traversal.TraversalLimits(bytes=limit))


def test_empty_graph_still_charges_its_binding(tmp_path):
    endpoint = _capture(tmp_path, "")
    with pytest.raises(traversal.TraversalBudgetError, match="Call graph bytes exhausted"):
        _verifier(endpoint, limits=traversal.TraversalLimits(bytes=32))


def test_reordered_edge_census_respects_remaining_bytes(tmp_path):
    endpoint = _capture(tmp_path, "def run(): print(1); print(2)\n")
    inventory = endpoint.accepted.inventory.inventory
    edges = resolve_call_edges(inventory)[::-1]
    edges[0]["name"] = "x" * 100_000
    with pytest.raises(traversal.TraversalBudgetError, match="Call graph bytes exhausted"):
        traversal.build_flow_verifier(endpoint, inventory, edges, limits=traversal.TraversalLimits(bytes=4096))


def test_edge_binding_cannot_substitute_boolean_for_integer(tmp_path):
    endpoint = _capture(tmp_path, "def run(): print(1)\n")
    inventory = endpoint.accepted.inventory.inventory
    edges = resolve_call_edges(inventory)
    assert edges[0]["line"] == 1
    edges[0]["line"] = True
    with pytest.raises(ValueError, match="Captured call targets differ"):
        traversal.build_flow_verifier(endpoint, inventory, edges)


def test_cumulative_graph_boundary_and_cursor_are_independent_of_edge_order(tmp_path):
    endpoint = _capture(tmp_path, "def run(): a(); a(); b()\ndef a(): pass\n@dynamic\nclass b: pass\n")

    def bounded(size, **options):
        return _verifier(endpoint, limits=traversal.TraversalLimits(bytes=size, page=1), **options)

    # Find the exact admission boundary without freezing the encoded schema.
    low, high = 1, 8192
    while high - low > 1:
        middle = (low + high) // 2
        try:
            bounded(middle)
        except traversal.TraversalBudgetError:
            low = middle
        else:
            high = middle
    forward, flow = bounded(high)
    backward, _ = bounded(high, reverse=True)
    for reverse in (False, True):
        with pytest.raises(traversal.TraversalBudgetError, match="Call graph bytes exhausted"):
            bounded(low, reverse=reverse)
        with pytest.raises(traversal.TraversalBudgetError, match="Call graph bytes exhausted"):
            bounded(high, reverse=reverse, uncertain_providers=frozenset({("app.py", "a")}))
    cursor = forward.page(flow).traversal.continuation
    assert cursor and backward.page(flow).traversal.continuation == cursor
    assert forward.page(flow, cursor) == backward.page(flow, cursor)


def test_genuine_effect_limit_does_not_change_traversal_coverage(tmp_path, monkeypatch):
    from llm_wiki_cli.services.drift_effects import EffectLimits, build_effect_evidence

    endpoint = _capture(tmp_path, "def run():\n" + "    print(1)\n" * 20)
    full = _inspect(endpoint)
    monkeypatch.setattr(traversal, "build_effect_evidence", lambda e, inv: build_effect_evidence(
        e, inv, limits=EffectLimits(records=9),
    ))
    limited = _inspect(endpoint)
    assert limited.traversal == full.traversal and limited.digest != full.digest
    for stage in (limited.scoped, limited.reachable):
        assert (stage.observed, stage.emitted, stage.clipped, stage.missing) == (20, 9, 11, 0)
        assert stage.reason and "records" in stage.reason


def test_guard_delegates_keep_real_call_multiplicity(tmp_path):
    endpoint = _capture(tmp_path, "def run(): print(123)\nif __name__ == '__main__': run(); run()\n")
    result = _inspect(endpoint, root="__main__")
    assert result.traversal.observed == 4 and not result.traversal.reason
    assert result.scoped.emitted == result.reachable.emitted == 1
    assert not result.reachable.reason and not result.scoped.reason


def test_single_adjacency_stays_bounded_at_a_page_boundary(tmp_path):
    endpoint = _capture(tmp_path, "def run():\n" + "    print(1)\n" * 50)
    limits = traversal.TraversalLimits(work=105, page=2)
    verifier, flow = _verifier(endpoint, limits=limits)
    result = verifier.page(flow)
    assert result.scoped.observed == 50 and result.traversal.emitted == 2
    assert result.traversal.reason and result.traversal.continuation is None
    assert result.reachable.observed is None


def _model(tmp_path, caller, *, paired=True):
    model = ("from reader import read\nclass Box:\n    @property\n"
             "    def value(self): return read()\n    def enter(self): return self.value\n")
    if paired:
        model += "    @value.setter\n    def value(self, x): unknown_writer(x)\n"
    (tmp_path / "model.py").write_text(model, encoding="utf-8")
    (tmp_path / "reader.py").write_text("def read(): print('reader')\n", encoding="utf-8")
    (tmp_path / "empty.py").write_text("", encoding="utf-8")
    return _capture(tmp_path, "from model import Box\n" + caller + "\ndef unrelated(): return 42\n")


@pytest.mark.parametrize("paired", [True, False])
def test_verified_getter_reaches_reader_with_sparse_generator_inventory(tmp_path, paired, monkeypatch):
    from llm_wiki_cli.services.drift_owners import _generator_inventory

    endpoint = _model(tmp_path, "def start(): return Box().enter()\n", paired=paired)
    inventory = _generator_inventory(endpoint.accepted, frozenset())
    assert "empty.py" not in inventory and "empty.py" in endpoint.accepted.inventory.inventory
    owners = traversal.build_callable_owners

    def checked(endpoint, supplied):
        assert supplied == endpoint.accepted.inventory.inventory
        return owners(endpoint, supplied)

    monkeypatch.setattr(traversal, "build_callable_owners", checked)
    edges = resolve_call_edges(inventory)
    verifier = traversal.build_flow_verifier(endpoint, inventory, edges)
    proof = verifier.inspect(build_flow({"file": "app.py", "symbol": "start"}, edges))
    assert proof == _inspect(endpoint, root="start")
    assert not proof.traversal.reason and proof.traversal.external == 1
    assert proof.traversal.emitted == 6 and not proof.reachable.reason
    assert proof.reachable.emitted > proof.scoped.emitted


@pytest.mark.parametrize("caller", [
    "def start(): return Box().value",
    "from builtins import getattr as get\ndef start(): return get(Box(), 'value')",
    "from operator import attrgetter\ndef start(): return attrgetter('value')(Box())",
    "def start(): return vars(Box)['value'].fget(Box())",
    "def helper(): return Box().value\ndef start(): return helper()",
])
def test_unproven_descriptor_keeps_observations_and_unrelated_owners(tmp_path, caller):
    endpoint = _model(tmp_path, caller)
    verifier, flow = _verifier(endpoint, root="start")
    result = verifier.inspect(flow)
    assert result.scoped.observed and not result.scoped.reason
    assert result.traversal.unverified and result.traversal.reason
    assert result.traversal.observed == result.traversal.emitted
    assert result.reachable.observed is None and result.reachable.reason
    assert result.reachable.emitted >= result.scoped.emitted
    assert not result.reachable.clipped and not result.reachable.missing
    other = verifier.inspect(build_flow({"file": "app.py", "symbol": "unrelated"}, []))
    assert not other.traversal.reason and not other.reachable.reason


@pytest.mark.parametrize("missing", ["base", "head"])
def test_missing_provider_qualifies_only_the_affected_endpoint_and_caller(tmp_path, missing):
    from llm_wiki_cli.services.drift_dependents import discover_dependents
    from tests.test_drift_reachability import _pair

    files = {"app.py": "from service import parse\ndef start(): return parse()\ndef other(): return 42\n",
             "service.py": "from original import consume\ndef parse(): return consume()\n"}
    provider = "def consume(): return 1\n"
    if missing == "head":
        files["original.py"] = provider
    with _pair(tmp_path / "repo", files, {"original.py": None if missing == "head" else provider}) as pair:
        discovered = discover_dependents(pair, rule="flow")
        for side in ("base", "head"):
            endpoint = getattr(pair, side)
            providers = getattr(discovered, side).uncertain_providers
            assert bool(providers) == (side == missing)
            result = _inspect(endpoint, root="start", uncertain_providers=providers)
            assert result.scoped.observed and not result.scoped.reason
            if side == missing:
                assert result.traversal.reason and "provider" in result.traversal.reason
                assert result.reachable.reason and result.reachable.observed is None
                assert result.reachable.emitted == result.scoped.emitted
                assert result.digest != _inspect(endpoint, root="start").digest
            else:
                assert not result.traversal.reason and not result.reachable.reason
            other = _inspect(endpoint, root="other", uncertain_providers=providers)
            assert not other.traversal.reason and not other.reachable.reason


@pytest.mark.parametrize("alter", ["file", "record", "edge"])
def test_projection_cannot_change_accepted_provider_or_dispatch(tmp_path, alter):
    endpoint = _model(tmp_path, "def start(): return Box().enter()\n")
    inventory = dict(endpoint.accepted.inventory.inventory)
    if alter == "file":
        del inventory["reader.py"]
    elif alter == "record":
        inventory["reader.py"] = dict(inventory["reader.py"], functions=[])
    edges = resolve_call_edges(inventory)
    if alter == "edge":
        edge = next(edge for edge in edges if edge["to"]["file"] == "reader.py")
        edge.update(kind="external", to={"file": None, "symbol": "read"})
    with pytest.raises(ValueError):
        traversal.build_flow_verifier(endpoint, inventory, edges)


def test_unknown_module_descriptor_fallback_stays_local_to_the_source(tmp_path):
    endpoint = _model(tmp_path, "v = Box().value\ndef start(): return v")
    verifier, flow = _verifier(endpoint, root="start")
    result = verifier.inspect(flow)
    assert result.traversal.unverified and result.reachable.observed is None
    independent = verifier.inspect(build_flow({"file": "reader.py", "symbol": "read"},
                                              resolve_call_edges(endpoint.accepted.inventory.inventory)))
    assert not independent.traversal.reason and not independent.reachable.reason


def test_mutating_an_imported_overload_does_not_prove_its_original_target(tmp_path):
    (tmp_path / "service.py").write_text(
        "from typing import overload\n@overload\ndef parse(x: int) -> int: ...\n"
        "@overload\ndef parse(x: str) -> str: ...\ndef parse(x): return x\n", encoding="utf-8",
    )
    endpoint = _capture(tmp_path, "import service as svc\ndef fresh(x): print(x)\nsvc.parse = fresh\n"
                        "def run(): return svc.parse(1)\ndef unrelated(): return 42\n")
    result = _inspect(endpoint)
    assert result.traversal.reason and result.reachable.observed is None
    assert not result.scoped.reason and not _inspect(endpoint, root="unrelated").reachable.reason


def test_pair_specific_provider_gap_invalidates_active_continuation(tmp_path):
    endpoint = _capture(tmp_path, "from original import consume\ndef run(): parse()\ndef parse(): consume()\n")
    limits = traversal.TraversalLimits(page=1)
    standalone, flow = _verifier(endpoint, limits=limits)
    cursor = standalone.page(flow).traversal.continuation
    paired, _ = _verifier(endpoint, limits=limits, uncertain_providers=frozenset({("app.py", "parse")}))
    assert cursor and paired.page(flow).traversal.continuation != cursor
    with pytest.raises(ValueError):
        paired.page(flow, cursor)
