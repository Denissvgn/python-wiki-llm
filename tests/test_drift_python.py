"""Compare allowlisted source declarations from real committed Python ranges."""

import json
from textwrap import dedent

import pytest

from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_python import PythonExport, compare_python
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_engine.source_selection import SOURCE_SELECTION_PATH
from tests.test_change_selection import git
from tests.test_drift_snapshots import _selection
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "python-target"
    root.mkdir()
    git(root, "init", "-q")
    return root


def _compare(repo, *exports, source_root=".", allow_partial=False):
    selected = select_diff_range(repo, "HEAD~..HEAD", source_root=source_root)
    with open_drift_snapshots(repo, selected, policy_sha=selected.base_sha, allow_partial=allow_partial) as snapshots:
        facts = compare_python(snapshots, public_api=exports)
    return facts


def _api(facts):
    return {change.entity: change for change in facts.changes if change.category == "python-api"}


def _values(change):
    assert change.before is not None and change.after is not None
    return json.loads(change.before.value), json.loads(change.after.value)


def test_class_move_parameter_kinds_and_supported_members(repo):
    def service(*, required, field):
        return dedent(f'''\
            from pydantic import BaseModel

            class Service(BaseModel):
                """Endpoint-specific documentation."""
                {field}
                def run(this, x: int, /, y=1, *args, flag: bool{required}, **extra) -> str:
                    return "example"
                @staticmethod
                def helper(self, /):
                    pass
        ''')

    _write(repo, "src/old/service.py", service(required=" = False", field="code: str"))
    _write(repo, "src/_old_note.py", "# no extracted declarations\n")
    _write(repo, "outside.py", "class Service: pass\n")
    _commit(repo, "old declared surface")
    (repo / "src/old/service.py").unlink()
    (repo / "src/_old_note.py").unlink()
    _write(repo, "src/new/service.py", "\n# Later lines.\n" + service(required="", field="code: int = 0"))
    _write(repo, "src/_new_note.py", "# no extracted declarations\n")
    _commit(repo, "relocated declaration and changed contract")
    # The worktree intentionally contradicts the captured head.
    _write(repo, "src/new/service.py", "raise RuntimeError('never imported')\n")
    alternatives = ("old/service.py", "new/service.py")
    facts = _compare(repo,
                     PythonExport("public.Service", "Service", alternatives),
                     PythonExport("public.Service.code", "Service.code", alternatives),
                     PythonExport("public.Service.run", "Service.run", alternatives),
                     PythonExport("public.Service.helper", "Service.helper", alternatives),
                     source_root="src")
    assert facts.complete
    api = _api(facts)
    assert set(api) == {"public.Service", "public.Service.code", "public.Service.helper", "public.Service.run"}
    for change in api.values():
        assert change.before is not None and change.after is not None
        assert change.before.source == "old/service.py"
        assert change.after.source == "new/service.py"
    before, after = _values(api["public.Service"])
    assert before == after and after["kind"] == "class" and after["model_kind"] == "pydantic"
    before, after = _values(api["public.Service.code"])
    assert before == {"kind": "field", "symbol": "Service.code", "type": "str", "required": True, "nullable": False}
    assert after["type"] == "int" and not after["required"] and "default_digest" in after
    before, after = _values(api["public.Service.run"])
    assert after["binding"] == "method" and after["returns"] == "str"
    assert [(item["name"], item["kind"], item["required"]) for item in after["parameters"]] == [
        ("x", "positional_only", True), ("y", "positional_or_keyword", False),
        ("args", "var_positional", False), ("flag", "keyword_only", True), ("extra", "var_keyword", False),
    ]
    old_flag, new_flag = before["parameters"][3], after["parameters"][3]
    assert not old_flag["required"] and "default_digest" in old_flag
    assert new_flag == {"name": "flag", "kind": "keyword_only", "required": True, "type": "bool"}
    before, after = _values(api["public.Service.helper"])
    assert before == after and after["binding"] == "staticmethod"
    assert after["parameters"][0]["name"] == "self"
    module_move, = (c for c in facts.changes if c.category == "python-module" and c.before and c.after)
    assert module_move.before is not None and module_move.after is not None
    assert (module_move.before.source, module_move.after.source) == ("_old_note.py", "_new_note.py")


def test_format_location_docstrings_and_unconfigured_changes_are_neutral(repo):
    _write(repo, "surface.py", dedent('''\
        def visible(x: list[int] = [1, 2], /, *, limit: int = 1):
            """Document it briefly."""
            return _helper(x, limit)
        def _helper(x, limit):
            return x[:limit]
        def Unconfigured():
            pass
    '''))
    _commit(repo, "surface declarations")
    _write(repo, "surface.py", dedent('''\
        # Insert a comment before the declaration.

        def visible(
            x : list [ int ] = [1,2], /,
            *, limit : int = (1),  # Same limit.
        ):
            """Expanded explanation of different behavior."""
            return _helper(x, limit)

        def _helper(x, limit, extra=None):
            return x

        def Unconfigured(required):
            return required
    '''))
    _commit(repo, "formatting, documentation and unconfigured edits")
    facts = _compare(repo, PythonExport("visible", "visible", ("surface.py",)))
    assert facts.complete and not facts.changes
    no_api = _compare(repo)
    assert no_api.complete and not no_api.changes


def test_removal_addition_and_default_content_redaction(repo):
    _write(repo, "surface.py", dedent('''\
        def f(value: "secret-example-type" = "secret-example-default"):
            pass
        class State:
            active: bool
        def retired():
            pass
    '''))
    _commit(repo, "before")
    _write(repo, "surface.py", dedent('''\
        def f(value: "new-type" = "new-default", /):
            pass
        class State:
            pass
        async def added(*, required):
            pass
    '''))
    _commit(repo, "after")
    facts = _compare(repo, *(PythonExport(name, name) for name in ("f", "State.active", "retired", "added")))
    assert facts.complete
    api = _api(facts)
    assert api["State.active"].after is None and api["retired"].after is None
    added = api["added"]
    assert added.before is None and added.after is not None and json.loads(added.after.value)["async"]
    before, after = _values(api["f"])
    assert before["parameters"][0]["kind"] == "positional_or_keyword"
    assert after["parameters"][0]["kind"] == "positional_only"
    assert before["parameters"][0]["default_digest"] != after["parameters"][0]["default_digest"]
    assert "secret-example" not in json.dumps((before, after))


def test_partial_extraction_cannot_fabricate_removal_and_keeps_independent_changes(repo):
    _write(repo, "broken.py", "def lost(value): pass\n")
    _write(repo, "good.py", "def stable(): pass\n")
    _commit(repo, "both observed")
    _write(repo, "broken.py", "def (\n")
    _write(repo, "good.py", "def stable(*, required): pass\n")
    _commit(repo, "one syntax failure")
    facts = _compare(repo, PythonExport("lost", "lost", ("broken.py",)),
                     PythonExport("stable", "stable", ("good.py",)),
                     PythonExport("global-search", "stable"), allow_partial=True)
    assert not facts.complete and set(_api(facts)) == {"stable"}
    gaps = [item for item in facts.coverage if item["status"] == "partial"]
    assert any("syntax-error" in item["reason"] and "broken.py" in item["source"] for item in gaps)
    assert any("global-search" in item["source"] and "broken.py" in item["reason"] for item in gaps)
    assert all(item["recovery"] for item in gaps)


def test_files_with_equal_content_are_paired_by_their_paths(repo):
    names = ("__init__.py", "one/__init__.py", "two/__init__.py", "two/deep/__init__.py")
    for name in names:
        _write(repo, f"pkg/{name}", "")
    _write(repo, "gone/__init__.py", "")
    _commit(repo, "empty initializers")
    (repo / "gone/__init__.py").unlink()
    for name in names:
        _write(repo, f"lib/{name}", "")
        (repo / "pkg" / name).unlink()
    _commit(repo, "rename a package and remove another one")
    facts = _compare(repo)
    assert facts.complete, facts.coverage
    moves = {c.before.source: c.after.source for c in facts.changes if c.before and c.after}
    assert moves == {f"pkg/{name}": f"lib/{name}" for name in names[1:]}
    # The initializers of two packages went, and only one came.
    assert {c.entity for c in facts.changes if not (c.before and c.after)} == {
        "pkg/__init__.py", "gone/__init__.py", "lib/__init__.py"}


def test_ambiguous_declarations_and_module_candidates_keep_locations(repo):
    _write(repo, "start.py", "class Event: pass\n")
    _write(repo, "duplicates.py", "def duplicate(): pass\n")
    _write(repo, "conditional.py", "def toggle(): pass\n")
    _write(repo, "alias.py", "def select(): pass\n")
    _write(repo, "old1.py", "# no API declaration\n")
    _write(repo, "old2.py", "# no API declaration\n")
    _commit(repo, "unique declarations")
    (repo / "start.py").unlink()
    (repo / "old1.py").unlink()
    (repo / "old2.py").unlink()
    _write(repo, "end.py", "class Event:\n    pass\n")
    _write(repo, "other.py", "class Event:\n    state: str\n")
    _write(repo, "new.py", "# no API declaration\n")
    _write(repo, "duplicates.py", "def duplicate(): pass\ndef duplicate(value): pass\n")
    _write(repo, "conditional.py", "if flag:\n    def toggle(): pass\n")
    _write(repo, "alias.py", "from another_module import select\n")
    _commit(repo, "multiple owners and unresolved bindings")
    exports = [PythonExport("event", "Event", ("start.py", "end.py", "other.py"))]
    exports.extend(PythonExport(name, name, (path,)) for name, path in [
        ("duplicate", "duplicates.py"), ("toggle", "conditional.py"), ("select", "alias.py"),
    ])
    facts = _compare(repo, *exports)
    assert not facts.complete and not _api(facts)
    # Two files with equal content became one. No path tells which of them it was.
    modules = {c.entity: (c.before is not None, c.after is not None) for c in facts.changes if c.category == "python-module"}
    assert {name: modules[name] for name in ("old1.py", "old2.py", "new.py")} == {
        "old1.py": (True, False), "old2.py": (True, False), "new.py": (False, True)}
    reasons = {item["source"]: item["reason"] for item in facts.coverage if item["reason"]}
    assert "end.py, other.py" in reasons['["head","event"]']
    assert "multiple declarations" in reasons['["head","duplicate"]']
    assert "conditional" in reasons['["head","toggle"]']
    assert "imported" in reasons['["head","select"]']


def test_accepted_selection_and_empty_policy_still_cover_module_paths(repo):
    _write(repo, "inside/before.py", "class Before: pass\n")
    _write(repo, "outside/ignored.py", "class Ignored: pass\n")
    _write(repo, SOURCE_SELECTION_PATH, _selection("inside"))
    _commit(repo, "protected selection")
    (repo / "inside/before.py").unlink()
    _write(repo, "inside/after.py", "class After: pass\n")
    _write(repo, "outside/ignored.py", "class Ignored:\n    value: int\n")
    _write(repo, SOURCE_SELECTION_PATH, _selection("outside"))
    _commit(repo, "proposed selector cannot hide module changes")
    facts = _compare(repo)
    assert facts.complete
    assert {(c.entity, c.before is not None, c.after is not None) for c in facts.changes} == {
        ("inside/before.py", True, False), ("inside/after.py", False, True),
    }
    configured = _compare(repo, PythonExport("ignored", "Ignored", ("outside/ignored.py",)))
    assert not configured.complete and not _api(configured)
    assert all("outside the accepted Python selection" in row["reason"]
               for row in configured.coverage if row["origin"] == "python-declaration")


def test_equal_empty_selection_keeps_per_endpoint_collector_plan(repo):
    _write(repo, "README.md", "Before\n")
    _commit(repo, "before")
    _write(repo, "README.md", "After\n")
    _commit(repo, "after")
    facts = _compare(repo)
    assert facts.complete and not facts.changes
    module_rows = [row for row in facts.coverage if row["origin"] == "python-modules"]
    assert [(row["source"], row["observed"]) for row in module_rows] == [("base", 0), ("head", 0)]


def test_case_only_move_follows_exact_git_paths(repo):
    _write(repo, "Before.py", "def load(): pass\n")
    _commit(repo, "initial spelling")
    # A case-insensitive Git worktree may need an intermediate spelling.
    git(repo, "mv", "Before.py", "intermediate.py")
    git(repo, "mv", "intermediate.py", "before.py")
    _commit(repo, "new spelling")
    facts = _compare(repo, PythonExport("load", "load", ("Before.py", "before.py")))
    assert facts.complete
    assert {change.category for change in facts.changes} == {"python-module", "python-api"}
    for change in facts.changes:
        assert change.before is not None and change.before.source == "Before.py"
        assert change.after is not None and change.after.source == "before.py"


def test_unresolved_field_properties_leave_independent_changes_and_prose_neutral(repo):
    before = dedent('''\
        from typing import Annotated
        from pydantic import BaseModel, Field

        OLD_KEY, NEW_KEY = 'old', 'new'
        OLD_BOUND, NEW_BOUND = 1, 2
        OLD_TEXT, NEW_TEXT = 'first explanation', 'revised explanation'

        class Order(BaseModel):
            id: int = Field(alias=OLD_KEY)
            items: int = Field(gt=OLD_BOUND)
            title: str = Field(description=OLD_TEXT, examples=[OLD_TEXT])
            rank: Annotated[int, Field(description=OLD_TEXT), 'other metadata']
            known: int = Field(alias='first', gt=0)
    ''')
    _write(repo, "orders.py", before)
    _commit(repo, "configure model fields")
    after = (before.replace("alias=OLD_KEY", "alias=NEW_KEY")
             .replace("gt=OLD_BOUND", "gt=NEW_BOUND")
             .replace("description=OLD_TEXT", "description=NEW_TEXT")
             .replace("examples=[OLD_TEXT]", "examples=[NEW_TEXT]")
             .replace("alias='first', gt=0", "alias='second', gt=1"))
    _write(repo, "orders.py", after)
    _commit(repo, "change model field metadata")
    exports = [PythonExport(f"Order.{name}", f"Order.{name}", ("orders.py",))
               for name in ("id", "items", "title", "rank", "known")]
    facts = _compare(repo, *exports)
    assert not facts.complete and set(_api(facts)) == {"Order.known"}
    old, new = _values(_api(facts)["Order.known"])
    assert old["alias_digest"] != new["alias_digest"] and old["constraints_digest"] != new["constraints_digest"]
    gaps = {tuple(json.loads(row["source"])): row for row in facts.coverage if row["status"] == "partial"}
    assert set(gaps) == {(scope, name) for scope in ("base", "head") for name in ("Order.id", "Order.items")}
    for (_, name), row in gaps.items():
        assert row["reason"].endswith("alias" if name == "Order.id" else "constraint:gt")
        assert row["recovery"] and "OLD_" not in row["reason"] and "NEW_" not in row["reason"]


def test_definition_expressions_detect_outer_rebinding_but_keep_deferred_locals(repo):
    before = dedent('''\
        def publish(): pass
        def decorated(): pass
        def base(): pass
        def local(): pass

        class Order:
            def save(self): pass
            def submit(self): pass
            def checkout(self): pass
            def details(self): pass
    ''')
    _write(repo, "orders.py", before)
    _commit(repo, "unique static declarations")
    after = before + dedent('''\
            alias = (save := None)
            annotated: int = (submit := None)
            def _method(self, option=(checkout := None)):
                details = (details := None)

        def _private(key=(publish := None)):
            local = (local := None)

        @_wrap((decorated := None))
        def _other(): pass

        class _Class((base := object)):
            pass
    ''')
    _write(repo, "orders.py", after)
    _commit(repo, "rebind public names during declaration")
    names = ("publish", "decorated", "base", "local", "Order.save", "Order.submit", "Order.checkout", "Order.details")
    facts = _compare(repo, *(PythonExport(name, name, ("orders.py",)) for name in names))
    assert not facts.complete and not facts.changes
    gaps = [row for row in facts.coverage if row["status"] == "partial"]
    assert {tuple(json.loads(row["source"])) for row in gaps} == {
        ("head", name) for name in names if name not in {"local", "Order.details"}
    }
    assert all("rebound declaration" in row["reason"] and row["recovery"] for row in gaps)
