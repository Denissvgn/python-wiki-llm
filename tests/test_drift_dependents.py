"""Both accepted graphs contribute candidates even when the head has lost a provider."""

from dataclasses import replace

import pytest

from llm_wiki_cli.services import drift_reachability as reach
from llm_wiki_cli.services.drift_dependents import _inheritance, _links, discover_dependents
from llm_wiki_cli.services.drift_evidence import Collector
from llm_wiki_cli.services.entrypoints import build_flow, get_entry_points
from llm_wiki_cli.services.extraction_service import resolve_call_edges
from tests.test_drift_reachability import _pair, _report


def test_reverse_reexports_cycle_and_unchanged_consumers(tmp_path):
    before = {
        "provider.py": "class Token: pass\n",
        "api/__init__.py": "from .alias import Name\n",
        "api/alias.py": "from provider import Token as Name\n",
        "client.py": "from api import Name\nimport other\n",
        "other.py": "import client\n",
        "unrelated.py": "class Token: pass\n",
    }
    with _pair(tmp_path / "repo", before, {"provider.py": "class Token: value = 2\n"}) as pair:
        # Discovery must never fall back to a later worktree.
        (tmp_path / "repo/client.py").write_text("pass\n")
        result = discover_dependents(pair)
    assert result.evidence.complete and not result.evidence.changes
    assert result.base.paths == result.head.paths == before.keys() - {"unrelated.py"}


def _selected(result):
    return [row["emitted"] for row in result.scope.coverage if row["origin"] == "selection"]


@pytest.mark.parametrize("gap", [
    "runtime import", "unknown call", "constructor", "property", "overload", "replacement", "owner budget", "call budget",
])
def test_unexplained_graph_gap_selects_every_source_and_entry(tmp_path, gap):
    before = {
        "lib.py": "def value(): return 1\n",
        "app.py": "from lib import value\n__all__ = ['start']\ndef start(): value()\n",
        "other.py": "__all__ = ['idle']\ndef idle(): value = 1\n",
    }
    dynamic = {
        "runtime import": "from importlib import import_module as load\nservice = load(name)\n",
        "unknown call": "def call(fn): fn(); fn()\n",
        "constructor": "class Box: pass\ndef build(): Box()\n",
        "property": "class Box:\n    @property\n    def size(self): return 1\ndef measure(box): return box.size\n",
        "overload": ("from typing import overload\n@overload\ndef read(x: int): ...\n@overload\n"
                     "def read(x: str): ...\ndef read(x): return x\ndef load(): return read(1)\n"),
        "replacement": "import lib\nlib.value = print\n",
    }
    limits = {"owner budget": reach.GraphLimits(nodes=1), "call budget": reach.GraphLimits(edges=1)}
    if gap != "owner budget":
        before["loader.py"] = dynamic.get(gap, dynamic["unknown call"])
    with _pair(tmp_path / "repo", before, {"lib.py": "def value(): return 2\n"}) as pair:
        result = discover_dependents(pair, limits=limits.get(gap, reach.GraphLimits()))
    assert not result.evidence.complete
    # The gap cannot omit a page, so what must be inspected is still known.
    assert result.scope.complete and _selected(result) == [len(before)] * 2
    for side in (result.base, result.head):
        assert side.paths == before.keys()
        assert {flow.owner for flow in side.flows} == {("app.py", "start"), ("other.py", "idle")}


def test_complete_graphs_exclude_proven_bystanders_from_the_scope(tmp_path):
    before = {"lib.py": "def value(): return 1\n", "app.py": "from lib import value\ndef start(): value()\n",
              "other.py": "def idle(): pass\n"}
    with _pair(tmp_path / "repo", before, {"lib.py": "def value(): return 2\n"}) as pair:
        result = discover_dependents(pair)
    assert result.evidence.complete and result.scope.complete and _selected(result) == [2, 2]
    assert result.head.paths == {"lib.py", "app.py"}


def test_unknown_entries_leave_the_scope_itself_incomplete(tmp_path):
    before = {"app.py": "def run(): pass\n", "pyproject.toml": '[project]\nname = "app"\ndynamic = ["scripts"]\n'}
    with _pair(tmp_path / "repo", before, {"app.py": "def run(): return 1\n"}) as pair:
        result = discover_dependents(pair)
    gaps = {row["source"] for row in result.scope.coverage if row["status"] != "complete"}
    assert gaps == {"base/pyproject.toml", "head/pyproject.toml"}


def test_removed_provider_reaches_surviving_importers_on_both_sides(tmp_path):
    before = {"old.py": "class Token: pass\n", "alias.py": "from old import Token\n",
              "user.py": "import alias\n", "app.py": "import user\n"}
    with _pair(tmp_path / "repo", before, {"old.py": None}) as pair:
        result = discover_dependents(pair, rule="flow")
    assert result.base.paths == before.keys()
    assert result.head.paths == before.keys() - {"old.py"}
    assert _report(result)["exit_code"] == 2
    assert any(row["source"] == "head/bindings" and row["reason"] == "Unresolved imports"
               for row in result.evidence.coverage)


def test_move_and_changed_importer_keep_their_own_consumers(tmp_path):
    before = {"old.py": "class Token: pass\n", "alias.py": "from old import Token\n",
              "client.py": "import alias\n", "user.py": "import client\n",
              "elsewhere.py": "class Token: pass\n"}
    changes = {"old.py": None, "new.py": before["old.py"], "alias.py": "from new import Token\n"}
    with _pair(tmp_path / "repo", before, changes) as pair:
        result = discover_dependents(pair)
    assert result.evidence.complete
    assert result.base.paths == {"old.py", "alias.py", "client.py", "user.py"}
    assert result.head.paths == {"new.py", "alias.py", "client.py", "user.py"}


def test_retargeted_import_updates_both_inbound_tables_without_other_clients(tmp_path):
    before = {"first.py": "class Token: pass\n", "second.py": "class Token: pass\n",
              "alias.py": "from first import Token\n", "user.py": "import alias\n",
              "other.py": "import first\nimport second\n"}
    with _pair(tmp_path / "repo", before, {"alias.py": "from second import Token\n"}) as pair:
        result = discover_dependents(pair)
    assert result.evidence.complete
    assert result.base.paths == result.head.paths == before.keys() - {"other.py"}


@pytest.mark.parametrize("retarget", [False, True])
def test_qualified_bases_without_direct_module_imports(tmp_path, retarget):
    before = {
        "models/__init__.py": "VERSION = 1\n",
        "models/first.py": "class First: pass\n",
        "models/second.py": "class Second: pass\n",
        "wrapper.py": "import models\nclass Wrapper(models.first.First): pass\n",
        "client.py": "from wrapper import Wrapper\n",
        "other.py": "from models.second import Second\n",
    }
    if retarget:
        changes = {"wrapper.py": "import models\nclass Wrapper(models.second.Second): pass\n"}
    else:
        changes = {"models/first.py": "class First: value = 2\n"}
    with _pair(tmp_path / "repo", before, changes) as pair:
        result = discover_dependents(pair)
    assert result.evidence.complete
    expected = {"models/first.py", "wrapper.py", "client.py"}
    if retarget:
        expected.update({"models/second.py", "models/__init__.py"})
    assert result.base.paths == result.head.paths == expected


@pytest.mark.parametrize(("language", "suffix", "base"), [
    ("go", ".go", "Base"), ("rust", ".rs", "Base"), ("haskell", ".hs", "Base"),
    ("typescript", ".ts", "Base<T>"), ("javascript", ".js", "Base"),
])
def test_generator_base_resolution_does_not_require_imports(language, suffix, base):
    owner, child = "declaration" + suffix, "wrapper" + suffix
    inventory = {
        owner: {"language": language, "classes": [{"name": "Base"}]},
        child: {"language": language, "classes": [{"name": "Wrapper", "bases": [base]}]},
    }
    request = Collector("dependency-resolution", "base/bases", 1, 1)
    links, row = _inheritance(inventory, request, "test", 1)
    assert links == {((owner, "Base"), (child, "Wrapper"))}
    assert row["status"] == "complete"
    # The generator loses a formerly unique binding on a name collision.
    inventory["duplicate" + suffix] = inventory[owner]
    assert not _inheritance(inventory, request, "test", 1)[0]


def test_structure_pair_after_display_cutoff_and_budget_gap(tmp_path):
    names = [f"Base{i:02}" for i in range(13)]
    before = {
        "models/__init__.py": "VERSION = 1\n",
        **{f"models/{name}.py": f"class {name}: pass\n" for name in names},
        "wrapper.py": ("import models\nclass Wrapper("
                       + ", ".join(f"models.{name}.{name}" for name in names) + "): pass\n"),
    }
    with _pair(tmp_path / "repo", before, {"wrapper.py": "import models\nclass Wrapper: pass\n"}) as pair:
        result = discover_dependents(pair, limits=reach.GraphLimits(edges=13))
        limited = discover_dependents(pair, limits=reach.GraphLimits(edges=12))
    assert result.evidence.complete
    assert result.base.paths == result.head.paths == before.keys()
    gap, = [r for r in limited.evidence.coverage if r["status"] != "complete"]
    assert gap["source"] == "base/bases" and gap["omitted"] == 13 and gap["recovery"]


def test_only_last_root_reaches_a_leaf_beyond_both_displays(tmp_path):
    names = [f"entry{i:03}" for i in range(101)]
    app = (f"from leaf import run\n__all__ = {names!r}\n"
           + "".join(f"def {name}(): pass\n" for name in names[:-1])
           + f"def {names[-1]}(): f0()\n"
           + "".join(f"def f{i}(): f{i+1}()\n" for i in range(12))
           + "def f12(): run()\n")
    with _pair(tmp_path / "repo", {"app.py": app, "leaf.py": "def run(): return 1\n"},
               {"leaf.py": "def run(): return 2\n"}) as pair:
        inventory = pair.head.accepted.inventory.inventory
        entry = get_entry_points(inventory, include_plugins=False)[-1]
        trace = build_flow(entry, resolve_call_edges(inventory))
        assert trace["truncated"] and not any(step["file"] == "leaf.py" for step in trace["steps"])
        result = discover_dependents(pair, rule="flow", seeds=["leaf.py"])
    for side in (result.base, result.head):
        assert len(side.entries) == 101
        assert [e.owner for e in side.flows] == [("app.py", names[-1])]
    assert _report(result)["decision_digest"] == _report(result, diagram=1)["decision_digest"]


def test_unchanged_owner_seed_and_global_fallback(tmp_path):
    before = {"lib.py": "def run(): pass\n",
              "app.py": 'from lib import run\n__all__ = ["start"]\ndef start(): run()\n',
              "other.py": '__all__ = ["run"]\ndef run(): pass\n'}
    with _pair(tmp_path / "repo", before, {"notes.md": "unrelated\n"}) as pair:
        assert not discover_dependents(pair).base.paths
        owners = discover_dependents(pair, seeds=iter(["lib.py"]))
        global_change = discover_dependents(pair, seeds=["contracts/api.json"])
        for bad in ("lib.py", ["../outside.py"]):
            with pytest.raises(ValueError):
                discover_dependents(pair, seeds=bad)
    assert owners.evidence.complete
    for side in (owners.base, owners.head):
        assert side.paths == {"lib.py", "app.py"}
        assert [root.owner for root in side.flows] == [("app.py", "start")]
    for side in (global_change.base, global_change.head):
        assert side.paths == before.keys()
        assert len(side.flows) == 2


@pytest.mark.parametrize("path", ["poetry.lock", ".gitignore", "setup.py"])
def test_changed_global_input_expands_to_all_accepted_sources(tmp_path, path):
    with _pair(tmp_path / "repo", {"a.py": "class A: pass\n", "b.py": "class B: pass\n"},
               {path: "# updated\n"}) as pair:
        result = discover_dependents(pair)
    assert result.evidence.complete
    assert {"a.py", "b.py"} <= result.base.paths & result.head.paths
    assert any("expanded" in reason for reason in result.evidence.limitations)


def test_ambiguous_providers_preserve_all_candidates(tmp_path):
    before = {
        "one/pyproject.toml": '[project]\nname="one"\n',
        "two/pyproject.toml": '[project]\nname="two"\n',
        "one/shared/client.py": "class Token: pass\n",
        "two/shared/client.py": "class Token: pass\n",
        "api.py": "import shared.client\n", "consumer.py": "import api\n",
    }
    with _pair(tmp_path / "repo", before, {"one/shared/client.py": "class Token: value = 2\n"}) as pair:
        result = discover_dependents(pair)
    assert not result.evidence.complete
    assert {"api.py", "consumer.py", "one/shared/client.py", "two/shared/client.py"} <= result.head.paths
    assert any(row["reason"] == "Ambiguous import providers" for row in result.evidence.coverage)


def test_exhausted_binding_budget_retains_candidates_and_exposes_gap(tmp_path):
    before = {"lib.py": "def value(): pass\n", "app.py": "import lib\n",
              "consumer.py": "import app\n"}
    with _pair(tmp_path / "repo", before, {"lib.py": "def value(): return 1\n"}) as pair:
        complete = discover_dependents(pair, limits=reach.GraphLimits(edges=2))
        partial = discover_dependents(pair, limits=reach.GraphLimits(edges=1))
    assert complete.evidence.complete and not partial.evidence.complete
    assert partial.head.paths == complete.head.paths == before.keys()
    gaps = [row for row in partial.evidence.coverage if row["status"] != "complete"]
    assert {row["source"] for row in gaps} == {"base/bindings", "head/bindings"}
    assert all(row["emitted"] == 1 and row["unknown"] and row["recovery"] for row in gaps)


def test_incomplete_capture_preserves_known_candidates(tmp_path):
    before = {"broken.py": "pass\n", "lib.py": "def run(): pass\n",
              "app.py": 'from lib import run\n__all__ = ["start"]\ndef start(): run()\n'}
    with _pair(tmp_path / "repo", before, {"broken.py": "def (", "lib.py": "def run(): return 1\n"},
               allow_partial=True) as pair:
        result = discover_dependents(pair, rule="flow")
    assert result.head.paths == before.keys()
    assert [root.owner for root in result.head.flows] == [("app.py", "start")]
    assert _report(result, findings=True)["exit_code"] == 2


def test_runtime_module_resolution_keeps_candidate_and_unknown_count(tmp_path):
    before = {"lib.py": "def run(): pass\n",
              "user.py": "from importlib import import_module as load\nservice = load(name)\n"}
    with _pair(tmp_path / "repo", before, {"lib.py": "def run(): return 1\n"}) as pair:
        result = discover_dependents(pair)
    assert result.head.paths == result.base.paths == before.keys()
    gaps = [row for row in result.evidence.coverage if row["source"].endswith("/bindings")]
    assert len(gaps) == 2
    assert all(row["unknown"] and row["reason"] == "Runtime imports" for row in gaps)


def test_missing_call_observation_keeps_candidate_and_reports_omission(tmp_path, monkeypatch):
    before = {"lib.py": "def run(): pass\n",
              "app.py": 'from lib import run\n__all__ = ["start"]\ndef start(): run()\n'}
    original = reach.resolve_call_observations

    def omit(inventory):
        response = original(inventory)
        response["observations"].pop()
        response["coverage"].update(omitted=1, emitted=0, truncated=True)
        return response

    with _pair(tmp_path / "repo", before, {"lib.py": "def run(): return 1\n"}) as pair:
        monkeypatch.setattr(reach, "resolve_call_observations", omit)
        result = discover_dependents(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    assert [root.owner for root in result.head.flows] == [("app.py", "start")]
    gaps = [row for row in result.evidence.coverage if row["status"] != "complete"]
    assert {row["source"] for row in gaps} == {"base/edges", "head/edges"}
    assert all(row["omitted"] == 1 for row in gaps)


def test_receiver_links_are_bidirectional_and_orphans_are_incomplete(tmp_path):
    with _pair(tmp_path / "repo", {"a.py": "pass\n"}, {"a.py": "# changed\n"}) as pair:
        source = pair.base.accepted
        inventory = {
            "type.go": {"language": "go", "classes": [
                {"name": "Token", "methods": [{"name": "Run", "source_file": "run.go"}]},
            ]},
            "run.go": {"language": "go", "functions": [{"name": "Greet", "receiver": "Missing"}]},
        }
        synthetic = replace(source, inventory=replace(source.inventory, inventory=inventory))
        links, row = _links(synthetic, Collector("dependency-resolution", "base"), "test", 10)
    assert links == {("run.go", "type.go"), ("type.go", "run.go")}
    assert row["status"] == "partial" and row["reason"] == "Unattached Go receiver"


@pytest.mark.parametrize("action", ["changed", "removed", "added"])
@pytest.mark.parametrize("module", [".provider", "pkg.provider"])
def test_qualified_module_dependency_keeps_proven_importers_on_both_sides(tmp_path, action, module):
    before = {
        "app.py": ('from pkg.client import execute\n__all__ = ["start"]\ndef start(): execute()\n'),
        "pkg/client.py": f"from {module} import load\ndef execute(): load()\n",
        "pkg/provider.py": "def load(): pass\n",
        "unrelated.py": '__all__ = ["load"]\ndef load(): pass\n',
    }
    change = {"pkg/provider.py": None if action == "removed" else "def load(): return 1\n"}
    if action == "added":
        del before["pkg/provider.py"]
    with _pair(tmp_path / "repo", before, change) as pair:
        result = discover_dependents(pair, rule="flow")
    for side in (result.base, result.head):
        assert {"app.py", "pkg/client.py"} <= side.paths
        assert [e.owner for e in side.flows] == [("app.py", "start")]
        assert "unrelated.py" not in side.paths
    assert _report(result)["exit_code"] == (0 if action == "changed" else 2)
    caller = frozenset({("pkg/client.py", "execute")})
    assert result.base.uncertain_providers == (caller if action == "added" else frozenset())
    assert result.head.uncertain_providers == (caller if action == "removed" else frozenset())


def test_constructor_delegate_shares_changed_provider_with_both_graphs(tmp_path):
    before = {
        "provider.py": "def prepare(): pass\n",
        "model.py": "from provider import prepare\nclass Box:\n    def __init__(self): prepare()\n",
        "app.py": 'from model import Box\n__all__ = ["start", "unused"]\ndef start(): Box()\ndef unused(): pass\n',
    }
    with _pair(tmp_path / "repo", before, {"provider.py": "def prepare(): return 1\n"}) as pair:
        result = discover_dependents(pair, rule="flow")
    # Nothing shows that construction calls the provider, so nothing is left out.
    assert result.scope.complete and _selected(result) == [len(before)] * 2
    for side in (result.base, result.head):
        assert side.paths == before.keys()
        assert {e.owner for e in side.flows} == {("app.py", "start"), ("app.py", "unused")}
    assert _report(result)["exit_code"] == 2


def test_unproven_constructor_keeps_provider_and_callers_in_scope(tmp_path):
    before = {
        "provider.py": "def prepare(): pass\n",
        "model.py": "from provider import prepare\n@wrap\nclass Box:\n    def __init__(self): prepare()\n",
        "app.py": 'from model import Box\n__all__ = ["start"]\ndef start(): Box()\n',
    }
    with _pair(tmp_path / "repo", before, {"provider.py": "def prepare(): return 1\n"}) as pair:
        result = discover_dependents(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    for side in (result.base, result.head):
        assert side.paths == before.keys()
        assert [e.owner for e in side.flows] == [("app.py", "start")]


@pytest.mark.parametrize("expression", ["Box().value", "getattr(Box(), 'value')", "setattr(Box, 'value', 1)"])
def test_unqualified_property_receiver_is_a_gap_not_an_absent_edge(tmp_path, expression):
    from tests.test_drift_reachability import _PROPERTY

    before = {
        "model.py": _PROPERTY, "reader.py": "def read(): pass\n", "writer.py": "def write(x): pass\n",
        "app.py": f'from model import Box\n__all__ = ["start"]\ndef start(): return {expression}\n',
    }
    with _pair(tmp_path / "repo", before, {"reader.py": "def read(): return 1\n"}) as pair:
        result = discover_dependents(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    assert all([root.owner for root in side.flows] == [("app.py", "start")]
               for side in (result.base, result.head))
    assert any("descriptor" in (row["reason"] or "") for row in result.evidence.coverage)


def test_lost_import_and_unrelated_dynamic_target_retain_full_fallback(tmp_path):
    before = {
        "client.py": "from provider import load\ndef execute(callback): load(); callback()\n",
        "provider.py": "def load(): pass\n",
        "other.py": '__all__ = ["start"]\ndef start(): pass\n',
    }
    with _pair(tmp_path / "repo", before, {"provider.py": None}) as pair:
        result = discover_dependents(pair, rule="flow")
    assert _report(result)["exit_code"] == 2
    assert result.head.paths == {"client.py", "other.py"}
    assert [root.owner for root in result.head.flows] == [("other.py", "start")]


def test_dotted_import_does_not_skip_package_initializer(tmp_path):
    before = {
        "pkg/__init__.py": "TOKEN = 1\n", "pkg/child.py": "def run(): pass\n",
        "user.py": "import pkg.child\n", "unrelated.py": "class Token: pass\n",
    }
    with _pair(tmp_path / "repo", before, {"pkg/__init__.py": "TOKEN = 2\n"}) as pair:
        result = discover_dependents(pair, rule="flow")
    assert result.evidence.complete
    assert result.base.paths == result.head.paths == {"pkg/__init__.py", "user.py"}
