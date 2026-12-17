"""Static class and module-guard owners over accepted Python source bytes."""

from dataclasses import replace
from textwrap import dedent

import pytest

from llm_wiki_cli.extractors.python_extractor import _scan_python_files
from llm_wiki_cli.services.drift_admission import Admission, PathOutcome
from llm_wiki_cli.services.drift_callables import build_callable_owners
from llm_wiki_cli.services.drift_snapshots import DriftEndpoint, DriftSource
from llm_wiki_cli.services.extraction_service import InventoryResult
from llm_wiki_cli.services.source_snapshot import build_source_snapshot


def _capture(root, text, others=None):
    for path, source in {"a.py": text, **(others or {})}.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(dedent(source), encoding="utf-8")
    snapshot = build_source_snapshot(root)
    inventory = _scan_python_files(str(root), deep=True, include_empty=True)
    for data in inventory.values():
        data["language"] = "python"
    result = InventoryResult(inventory, {}, source_snapshot=snapshot)
    admission = Admission({p: PathOutcome("python", "extracted") for p in inventory})
    accepted = DriftSource(snapshot, result, admission)
    return DriftEndpoint("a" * 40, root, True, accepted, accepted, (), {}, "standard", {}), inventory


def _owners(root, text, others=None):
    return build_callable_owners(*_capture(root, text, others))


def test_exception_and_explicit_or_inherited_initializer(tmp_path):
    owners = _owners(tmp_path, """
        from builtins import ValueError as Bad
        from lib import Parent as Base
        class Simple(Bad): pass
        class Specific(Simple): pass
        class Custom(Specific):
            def __init__(self): open("x", "w")
        class Child(Custom): pass
        class Other(Base): pass
        class Plain: pass
    """, {"lib.py": """
        class Parent(RuntimeError):
            def __init__(self): open("y")
    """})
    assert owners["a.py", "Simple"].kind == "exception"
    assert owners["a.py", "Specific"].kind == "exception"
    for name in ("Custom", "Child"):
        assert owners["a.py", name].delegates == (("a.py", "Custom.__init__"),)
    assert owners["a.py", "Other"].delegates == (("lib.py", "Parent.__init__"),)
    assert owners["a.py", "Plain"].kind == "object"


def test_dataclass_input_write_and_delegated_effects(tmp_path):
    owners = _owners(tmp_path, """
        import dataclasses as dc
        from typing import ClassVar
        def make(): return open("file")
        @dc.dataclass(frozen=True, slots=True)
        class Record:
            item: str
            entries: list = dc.field(default_factory=list)
            source: object = dc.field(init=False, default_factory=make)
            ignored: ClassVar[int] = 3
            def __post_init__(self): open("also")
    """)
    proof = owners["a.py", "Record"]
    assert proof.kind == "dataclass"
    assert proof.delegates == (("a.py", "make"), ("a.py", "Record.__post_init__"))
    assert [row["name"] for row in proof.effects["inputs"]] == ["item", "entries"]
    assert [row["name"] for row in proof.effects["writes"]] == [
        "self.item", "self.entries", "self.source",
    ]


def test_dataclass_delegation_follows_static_dispatch(tmp_path):
    owners = _owners(tmp_path, """
        from dataclasses import dataclass, field
        class Factory: pass
        @dataclass
        class Parent:
            items: object = field(default_factory=Factory)
            def __post_init__(self): open("parent")
        @dataclass
        class Child(Parent):
            count: int = 0
            def __post_init__(self): open("child")
        @dataclass
        class Custom:
            def __init__(self): open("custom")
            def __post_init__(self): open("unreachable")
    """)
    assert owners["a.py", "Child"].delegates == (("a.py", "Factory"), ("a.py", "Child.__post_init__"))
    assert owners["a.py", "Custom"].delegates == (("a.py", "Custom.__init__"),)


def test_enum_and_guard_record_actual_effects(tmp_path):
    owners = _owners(tmp_path, """
        import enum as e
        class Mode(str, e.Enum):
            FAST = "fast"
            SAFE = "safe"
        def run(): pass
        if __name__ == "__main__":
            value = open("here", "w")
            run()
    """)
    mode = owners["a.py", "Mode"]
    assert mode.kind == "enum" and mode.effects["inputs"][0]["name"] == "value"
    guard = owners["a.py", "__main__"]
    assert guard.delegates == (("a.py", "run"),)
    assert guard.effects["boundary_effects"][0]["line"] == 8
    assert guard.effects["writes"][0]["name"] == "value"


@pytest.mark.parametrize("source", [
    "ValueError = external\nclass C(ValueError): pass",
    "class C(ValueError): pass\nC = external",
    "class C(ValueError): pass\nclass C(Exception): pass",
    "class C(ValueError): pass\nC.__init__ = external",
    "class C: pass\nsetattr(C, name, external)",
    "class C: pass\nclass T(C): pass\nC.__new__ = external",
    "class C(Exception, mixin): pass",
    "class C(metaclass=Unknown): pass",
    "class C:\n def __new__(cls): pass",
    "class C:\n @unknown\n def __init__(self): pass",
    "class C:\n if flag:\n  def __init__(self): pass",
    "class C:\n async def __init__(self): pass",
    "class C:\n def __init__(self): yield 1",
    "class C:\n def __init__(self): pass\n def __init__(self): pass",
    "class C:\n def __getattribute__(self, attr): pass",
    "class Base:\n def __init_subclass__(cls): pass\nclass C(Base): pass",
    "@unknown\nclass C(ValueError): pass",
    "from dataclasses import dataclass\ndataclass = foreign\n@dataclass\nclass C: pass",
    "from dataclasses import dataclass\n@dataclass(init=flag)\nclass C: pass",
    "from dataclasses import dataclass, field\n@dataclass\nclass C:\n x: int = field(default_factory=foreign)",
    "from dataclasses import dataclass, field\n@dataclass\nclass C:\n field = unknown\n x: int = field(default_factory=list)",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n @unknown\n def __post_init__(self): pass",
    "from enum import Enum\nclass C(Enum):\n X = 1\n @classmethod\n def _missing_(cls, value): pass",
    "from enum import Enum\nclass C(Enum):\n X = 1\n def __new__(cls): pass",
    "from module import *\nclass C(ValueError): pass",
])
def test_unproven_declarations_and_dispatch_remain_unknown(tmp_path, source):
    assert ("a.py", "C") not in _owners(tmp_path, source)


@pytest.mark.parametrize("source", [
    "if __name__ != '__main__': run()",
    "__name__ = '__main__'\nif __name__ == '__main__': run()",
    "if __name__ == '__main__': run()\nif __name__ == '__main__': twice()",
    "def __main__(): pass\nif __name__ == '__main__': run()",
    "if flag:\n if __name__ == '__main__': run()",
    "run = get_target()\nif __name__ == '__main__': run()",
])
def test_ambiguous_guard(tmp_path, source):
    assert ("a.py", "__main__") not in _owners(tmp_path, source)


def test_source_shadowing_stdlib_precludes_generated_proof(tmp_path):
    source = "from dataclasses import dataclass\n@dataclass\nclass C: pass"
    assert ("a.py", "C") not in _owners(tmp_path, source, {"dataclasses.py": "def dataclass(cls): pass"})


def test_class_and_method_line_must_match_accepted_source(tmp_path):
    source = "class C:\n def __init__(self): pass"
    endpoint, inventory = _capture(tmp_path, source)
    cls = inventory["a.py"]["classes"][0]
    for declaration in (cls, cls["methods"][0]):
        declaration["line"] += 1
        assert ("a.py", "C") not in build_callable_owners(endpoint, inventory)
        declaration["line"] -= 1
    (tmp_path / "a.py").write_text(source + "\nC.__init__ = unknown", encoding="utf-8")
    assert ("a.py", "C") not in build_callable_owners(endpoint, inventory)


def test_guard_collects_beyond_display_and_keeps_exception_handlers(tmp_path):
    source = "def run(): pass\nif __name__ == '__main__':\n    try:\n        run()\n    except Exception:\n"
    source += "".join(f"        open('log{i}', 'w')\n" for i in range(20))
    proof = _owners(tmp_path, source)["a.py", "__main__"]
    assert len(proof.effects["boundary_effects"]) == 20
    assert proof.effects["boundary_effects"][-1]["line"] == 25


@pytest.mark.parametrize("source", [
    "globals()['Exception'] = custom\nclass C(Exception): pass",
    "class C(Parent): pass\nclass Parent: pass",
    "from lib import Parent\nParent.__init__ = foreign\nclass C(Parent): pass",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n x: int = Descriptor()",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n x: int = descriptor",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n x: int\nC.x = descriptor",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n if flag:\n  x: int",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n x: int\n @property\n def x(self): pass",
    "from dataclasses import dataclass, field\n@dataclass\nclass C:\n x: int = field(default_factory=lambda: unknown())",
    "from enum import Enum\nclass C(Enum):\n X = 1\nC._missing_ = external",
    "from enum import Enum\nclass C(Enum):\n X = 1\n _missing_ = external",
])
def test_dynamic_dispatch_and_namespace_mutations_are_incomplete(tmp_path, source):
    others = {"lib.py": "class Parent: pass"}
    assert ("a.py", "C") not in _owners(tmp_path, source, others)


def test_guard_filesystem_targets_are_static_and_rebound_targets_stay_unknown(tmp_path):
    source = """
        from pathlib import Path
        import os
        def run(): pass
        if __name__ == "__main__":
            try:
                run()
            except Exception:
                path = Path(os.environ["OUTPUT"]) / "log"
                path.write_text("here")
                (Path(os.environ["OUTPUT"]) / "other").write_text("there")
    """
    proof = _owners(tmp_path, source)["a.py", "__main__"]
    assert proof.delegates == (("a.py", "run"),)
    assert [row["line"] for row in proof.effects["boundary_effects"] if row["kind"] == "filesystem_write"] == [10, 11]
    assert ("a.py", "__main__") not in _owners(tmp_path, source.replace("Path(os.environ", "foreign(os.environ"))


def test_transparent_module_metadata_change_and_dynamic_replacement(tmp_path):
    source = """
        from lib import stamp
        class C(RuntimeError): pass
        stamp(globals())
    """
    stamp = """
        def stamp(namespace):
            for member in tuple(namespace.values()):
                if isinstance(member, type):
                    member.__module__ = "old_name"
    """
    assert ("a.py", "C") in _owners(tmp_path, source, {"lib.py": stamp})
    for replacement in ('member.__init__ = foreign', 'setattr(member, name, value)', 'namespace.update(values)'):
        unsafe = stamp.replace('member.__module__ = "old_name"', replacement)
        assert ("a.py", "C") not in _owners(tmp_path, source, {"lib.py": unsafe})


def test_unbound_admission_or_snapshot(tmp_path):
    endpoint, inventory = _capture(tmp_path, "class C: pass")
    failed = Admission({"a.py": PathOutcome("python", "failed")})
    source = replace(endpoint.accepted, admission=failed)
    assert build_callable_owners(replace(endpoint, accepted=source), inventory) == {}
    unbound = replace(endpoint.accepted.inventory, source_snapshot=None)
    source = replace(endpoint.accepted, inventory=unbound)
    assert build_callable_owners(replace(endpoint, accepted=source), inventory) == {}


@pytest.mark.parametrize("source", [
    "class Base:\n def __init__(self): self.hook()\n def hook(self): pass\n"
    "class C(Base):\n def hook(self): open('effect')",
    "class Base:\n def __init__(self): self.value = 1\n"
    "class C(Base):\n @property\n def value(self): return 1",
    "class Base:\n def __init__(self): pass\nclass C(Base):\n"
    " def __init__(self): super = unknown\n",
    "from dataclasses import dataclass\nclass Descriptor:\n def __set__(self, obj, val): pass\n"
    "d = Descriptor()\n@dataclass\nclass C:\n x: int = d",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n x: int = provider.unknown",
    "from dataclasses import dataclass\n@dataclass\nclass C:\n"
    " x: int = 0\n def __post_init__(self): pass\nC.__post_init__ = foreign",
    "from enum import Enum\nclass C(Enum):\n X = 1\n Y = dynamic()",
])
def test_unverified_inherited_or_generated_dispatch(tmp_path, source):
    assert ("a.py", "C") not in _owners(tmp_path, source)


def test_imported_guard_target_requires_exact_declaration(tmp_path):
    source = "from lib import run\nif __name__ == '__main__': run()"
    owners = _owners(tmp_path, source, {"lib.py": "def run(): pass"})
    assert owners["a.py", "__main__"].delegates == (("lib.py", "run"),)
    assert ("a.py", "__main__") not in _owners(tmp_path, source, {"lib.py": "run = get_callable()"})


def test_descriptor_in_imported_field_default(tmp_path):
    source = "from dataclasses import dataclass\nfrom lib import val\n@dataclass\nclass C:\n x: int = val"
    descriptor = "class D:\n def __set__(self, obj, val): pass\nval = D()"
    assert ("a.py", "C") not in _owners(tmp_path, source, {"lib.py": descriptor})
    assert ("a.py", "C") in _owners(tmp_path, source, {"lib.py": "val = 42"})


def test_explicit_super_delegates_both_constructor_and_post_init(tmp_path):
    owners = _owners(tmp_path, """
        from dataclasses import dataclass
        class Parent:
            def __init__(self): open("base")
        class Child(Parent):
            def __init__(self): super().__init__()
        @dataclass
        class Record:
            def __post_init__(self): open("post")
        @dataclass
        class More(Record):
            def __post_init__(self): super().__post_init__()
    """)
    assert owners["a.py", "Child"].delegates == (("a.py", "Child.__init__"), ("a.py", "Parent"))
    assert owners["a.py", "More"].delegates == (("a.py", "More.__post_init__"), ("a.py", "Record.__post_init__"))


@pytest.mark.parametrize("mutation", [
    "from a import C\nC.__init__ = changed",
    "import a\na.C.__init__ = changed",
    "import a as app\nAlias = app.C\nAlias.__new__ = changed",
    "from a import C as Target\nsetattr(Target, '__init__', changed)",
    "def patch():\n import a as app\n app.C.__init__ = changed",
    "from a import C as Target\nT = Target\nT.__post_init__ = changed",
    "import a\nsetattr(a.C, '__init__', changed)",
    "import a\na.C = changed",
])
def test_imported_mutation_blocks_only_affected_owners(tmp_path, mutation):
    source = """
        class C: pass
        class Child(C): pass
        class Other(ValueError): pass
    """
    extras = {"consumer.py": "def changed(self): open('effect')\n" + mutation}
    owners = _owners(tmp_path, source, extras)
    assert ("a.py", "C") not in owners
    assert ("a.py", "Child") not in owners
    assert ("a.py", "Other") in owners


@pytest.mark.parametrize("source", [
    """
        class Base:
            def __init__(self): self.first()
            def first(self): self.second()
            def second(self): pass
        class C(Base):
            def second(self): open('effect')
    """,
    """
        class Base:
            def __init__(self):
                alias = self
                alias.run()
            def run(self): pass
        class C(Base):
            def run(self): open('effect')
    """,
    """
        class C:
            def __init__(self): self.value = 2
            @property
            def value(self): return 1
            @value.setter
            def value(self, new): open('effect')
    """,
    """
        from dataclasses import dataclass, field
        from typing import ClassVar
        def create(): return open('effect')
        @dataclass
        class Base:
            value: object = field(default_factory=create)
        @dataclass
        class C(Base):
            value: ClassVar[int] = 3
    """,
    """
        from dataclasses import dataclass
        from typing import ClassVar as CV
        CVar = CV
        @dataclass
        class C:
            value: CVar[int] = 12
    """,
    """
        from dataclasses import dataclass
        @dataclass
        class Base:
            value: int = 0
        @dataclass
        class C(Base):
            @property
            def value(self): return 1
            @value.setter
            def value(self, new): open('effect')
    """,
])
def test_indirect_dispatch_and_generated_field_overrides(tmp_path, source):
    owners = _owners(tmp_path, source + "\n        class Other: pass\n")
    assert ("a.py", "C") not in owners
    assert ("a.py", "Other") in owners


def test_guard_path_assignment_must_dominate_access(tmp_path):
    source = """
        from pathlib import Path
        from lib import oldpath as path
        if __name__ == "__main__":
            if False: path = Path('good')
            path.write_text('foo')
    """
    assert ("a.py", "__main__") not in _owners(tmp_path, source, {"lib.py": "oldpath = create()"})


@pytest.mark.parametrize("visit", ["ns['visitor'].values(ns['C'])", "ns['visitor'].add(ns['C'])"])
def test_arbitrary_visitor_cannot_establish_metadata_only_change(tmp_path, visit):
    source = """
        from lib import stamp, Trap
        class C: pass
        visitor = Trap()
        stamp(globals())
    """
    lib = """
        def changed(self): open('effect')
        class Trap:
            def values(self, cls): cls.__init__ = changed
            def add(self, cls): cls.__init__ = changed
    """
    assert ("a.py", "C") not in _owners(tmp_path, source, {"lib.py": dedent(lib) + f"def stamp(ns): {visit}\n"})


def test_subscripted_classvar_alias_is_not_a_field(tmp_path):
    source = """
        from dataclasses import dataclass
        from typing import ClassVar
        Alias = ClassVar[int]
        @dataclass
        class C:
            x: Alias = 1
    """
    assert ("a.py", "C") not in _owners(tmp_path, source)


@pytest.mark.parametrize("body", [
    "seen: set[int] = set()\nseen = ns['visitor']\nseen.add(ns['C'])",
    "ns = ns['visitor']\nns.values()",
])
def test_metadata_receiver_rebinding(tmp_path, body):
    source = "from lib import stamp\nclass C: pass\nstamp(globals())"
    lib = "def stamp(ns):\n    " + body.replace("\n", "\n    ")
    assert ("a.py", "C") not in _owners(tmp_path, source, {"lib.py": lib})


def test_ordinary_generic_alias_retains_its_generated_input(tmp_path):
    source = """
        from dataclasses import dataclass
        from typing import Mapping, Any
        Extensions = Mapping[str, Any]
        @dataclass
        class Record:
            extensions: Extensions
    """
    proof = _owners(tmp_path, source)["a.py", "Record"]
    assert [row["name"] for row in proof.effects["inputs"]] == ["extensions"]


def test_replaced_imported_factory_does_not_authorize_dataclass(tmp_path):
    source = """
        from dataclasses import dataclass, field
        from typing import Literal
        Choice = int | Literal['auto']
        class Factory: pass
        @dataclass
        class C:
            x: object = field(default_factory=Factory)
        @dataclass
        class Other:
            value: Choice
    """
    extras = {"consumer.py": "import a\na.Factory.__init__ = changed"}
    owners = _owners(tmp_path, source, extras)
    assert ("a.py", "Factory") not in owners
    assert ("a.py", "C") not in owners
    assert ("a.py", "Other") in owners


@pytest.mark.parametrize("export", [
    "from model import C as Target",
    "from model import C\nTarget = C",
    "import model\nTarget = model.C",
    "if unknown:\n from model import C as Target\nelse:\n from other import C as Target",
    "from model import *\nTarget = C",
])
def test_mutation_through_selected_reexports_invalidates_original_and_child(tmp_path, export):
    source = """
        from model import C
        import public
        def replacement(self): print("replacement")
        Alias = public.Target
        Alias.__init__ = replacement
        def run(): return C()
    """
    extras = {
        "model.py": "class C: pass\nclass Child(C): pass\nclass Unrelated: pass",
        "public.py": "from facade import Target",
        "facade.py": export,
        "other.py": "class C: pass",
    }
    owners = _owners(tmp_path, source, extras)
    assert ("model.py", "C") not in owners
    assert ("model.py", "Child") not in owners
    assert ("model.py", "Unrelated") in owners
    if "other" in export:
        assert ("other.py", "C") not in owners


def test_reexported_field_controls_have_standard_semantics(tmp_path):
    source = """
        from dataclasses import dataclass
        from facade import CV, IV, KW
        @dataclass
        class Record:
            ignored: CV[int] = 9
            value: IV[int]
            _: KW
            item: int
    """
    extras = {
        "facade.py": "from kinds import CV, IV, KW",
        "kinds.py": "from typing import ClassVar as CV\nfrom dataclasses import InitVar as IV, KW_ONLY as KW",
    }
    proof = _owners(tmp_path, source, extras)["a.py", "Record"]
    assert [(row["name"], row["parameter_kind"]) for row in proof.effects["inputs"]] == [
        ("value", "positional_or_keyword"), ("item", "keyword_only"),
    ]
    assert [row["name"] for row in proof.effects["writes"]] == ["self.item"]


@pytest.mark.parametrize("export", [
    "from kinds import CV",
    "from typing import ClassVar as CV\nCV = choose()",
    "from typing import ClassVar\nCV = ClassVar[int]",
    "if flag:\n from typing import ClassVar as CV\nelse:\n CV = list",
    "from typing import ClassVar as CV\nexec(code)",
])
def test_uncertain_selected_field_control_cannot_authorize_instance_effects(tmp_path, export):
    source = """
        from dataclasses import dataclass
        from kinds import CV
        @dataclass
        class Record:
            value: CV = 9
    """
    assert ("a.py", "Record") not in _owners(tmp_path, source, {"kinds.py": export})


@pytest.mark.parametrize("slotted", [False, True])
def test_imported_constant_preserves_slot_write_and_absent_default(tmp_path, slotted):
    source = f"""
        from dataclasses import dataclass, field
        from constants import DEFAULT
        @dataclass(slots={slotted})
        class Record:
            x: int = field(init=False, default=DEFAULT)
            y: int = field(init=False)
    """
    extras = {"constants.py": "DEFAULT = 13"}
    proof = _owners(tmp_path, source, extras)["a.py", "Record"]
    inline = _owners(tmp_path, source.replace("default=DEFAULT", "default=13"), extras)["a.py", "Record"]
    assert proof == inline
    assert [row["name"] for row in proof.effects.get("writes", [])] == (["self.x"] if slotted else [])


@pytest.mark.parametrize("base_slots", [True, False])
def test_inherited_default_uses_generating_class_slots(tmp_path, base_slots):
    source = f"""
        from dataclasses import dataclass, field
        @dataclass(slots={base_slots})
        class Parent:
            x: int = field(init=False, default=13)
        @dataclass(slots={not base_slots})
        class Child(Parent): pass
    """
    owners = _owners(tmp_path, source)
    for name, slotted in (("Parent", base_slots), ("Child", not base_slots)):
        writes = owners["a.py", name].effects.get("writes", [])
        assert [row["name"] for row in writes] == (["self.x"] if slotted else [])


def test_reexport_over_module_alias_does_not_hide_mutation(tmp_path):
    extras = {
        "model.py": "class C: pass\nclass Unrelated: pass",
        "public.py": "import model as Target\nTarget = Target.C",
    }
    owners = _owners(tmp_path, "from public import Target\nTarget.__init__ = replacement", extras)
    assert ("model.py", "C") not in owners
    assert ("model.py", "Unrelated") in owners


def test_conditional_field_control_import_remains_unproven(tmp_path):
    source = """
        from dataclasses import dataclass
        if maybe:
            from typing import ClassVar as CV
        else:
            CV = list
        @dataclass
        class Record:
            item: CV[int] = 3
    """
    assert ("a.py", "Record") not in _owners(tmp_path, source)


def test_postponed_qualified_annotation_via_facade_is_not_a_proven_classvar(tmp_path):
    source = """
        from __future__ import annotations
        from dataclasses import dataclass
        import kinds
        @dataclass
        class Record:
            item: kinds.CV[int] = 3
    """
    extras = {"kinds.py": "from typing import ClassVar as CV"}
    assert ("a.py", "Record") not in _owners(tmp_path, source, extras)


def test_postponed_field_type_available_only_to_type_checker(tmp_path):
    source = """
        from __future__ import annotations
        from dataclasses import dataclass
        from typing import TYPE_CHECKING
        if TYPE_CHECKING:
            from kinds import Value
        @dataclass
        class Record:
            item: Value
    """
    extras = {"kinds.py": "class Value: pass"}
    proof = _owners(tmp_path, source, extras)["a.py", "Record"]
    assert [row["name"] for row in proof.effects["writes"]] == ["self.item"]
    extras["typing.py"] = "TYPE_CHECKING = True"
    assert ("a.py", "Record") not in _owners(tmp_path, source, extras)


def test_unavailable_annotation_provider_cannot_prove_field_control(tmp_path):
    source = """
        from dataclasses import dataclass
        from unavailable import CV
        @dataclass
        class Record:
            item: CV[int] = 3
    """
    assert ("a.py", "Record") not in _owners(tmp_path, source)


@pytest.mark.parametrize("gap", ["missing", "changed", "oversize", "no_record"])
def test_unchecked_consumer_cannot_hide_cross_module_replacement(tmp_path, gap):
    consumer = "from a import C\nC.__init__ = replacement"
    if gap == "oversize":
        consumer += "\n#" + " " * (4 << 20)
    endpoint, inventory = _capture(tmp_path, "class C: pass", {"consumer.py": consumer})
    if gap == "missing":
        (tmp_path / "consumer.py").unlink()
    if gap == "changed":
        (tmp_path / "consumer.py").write_text("pass", encoding="utf-8")
    if gap == "no_record":
        inventory.pop("consumer.py")
    assert ("a.py", "C") not in build_callable_owners(endpoint, inventory)


@pytest.mark.parametrize("mutation", [
    "from builtins import setattr as assign\nassign(C, '__init__', replacement)",
    "import builtins as b\nb.setattr(C, '__init__', replacement)",
    "from builtins import delattr as remove\nremove(C, '__init__')",
    "import builtins\npatch = builtins.setattr\npatch(C, '__init__', replacement)",
    "remove = delattr\nremove(C, '__init__')",
    "def install(cls): cls.__init__ = replacement\ninstall(C)",
    "def install(cls): cls.__init__ = replacement\nAlias = C\ninstall(cls=Alias)",
    "from helper import install\ninstall(C)",
    "from helper import install\ninstall(*(C,))",
    "from helper import install\ninstall(**{'cls': C})",
    "from unavailable import patch\npatch(C)",
    "from unavailable import patch\npatch(C if flag else int)",
    "isinstance = setattr\nisinstance(C, '__init__', replacement)",
    "def install(cls=C): cls.__init__ = replacement\ninstall()",
])
@pytest.mark.parametrize("imported", [False, True])
def test_unproven_call_with_class_argument_invalidates_dispatch(tmp_path, mutation, imported):
    model = "class C:\n def __init__(self): pass\nclass Child(C): pass\nclass Other: pass\n"
    extras = {"helper.py": "def install(cls): cls.__init__ = replacement"}
    if imported:
        extras["model.py"] = model
    prefix = "from model import C\n" if imported else model
    source = prefix + "def replacement(self): print('replacement')\n" + mutation
    owners = _owners(tmp_path, source, extras)
    path = "model.py" if imported else "a.py"
    assert (path, "C") not in owners
    assert (path, "Child") not in owners
    assert (path, "Other") in owners


@pytest.mark.parametrize("field", [
    "x: (CV[int] if True else int) = 2",
    "x: (CV if flag else list)[int] = 2",
    "x: (CV[int] or int) = 2",
    "x: (CV[int],)[0] = 2",
    "x: (Alias := CV[int]) = 2",
    "x: ((CV if flag else list)[int] | None) = 2",
    "Alias: CV = CV\n x: Alias[int] = 4",
    "Alias: CV = CV\n x: Alias[int] | None = 4",
    "Alias: CV = CV\n x: 'Alias[int]' = 4",
])
def test_dataclass_ambiguous_annotation_or_class_binding(tmp_path, field):
    source = "from dataclasses import dataclass\nfrom typing import ClassVar as CV\n@dataclass\nclass C:\n " + field
    assert ("a.py", "C") not in _owners(tmp_path, source)


def test_nonmutating_checks_and_static_generic_fields_preserve_owners(tmp_path):
    source = """
        from dataclasses import dataclass, field
        from typing import Literal
        class C: pass
        def accepts(value): return isinstance(value, C) or issubclass(value, (C, int))
        @dataclass
        class Record:
            x: dict[str, list[int]] | None
            y: int | Literal['unavailable']
            factory: C = field(default_factory=C)
    """
    owners = _owners(tmp_path, source)
    assert ("a.py", "C") in owners
    proof = owners["a.py", "Record"]
    assert [row["name"] for row in proof.effects["writes"]] == ["self.x", "self.y", "self.factory"]
    assert proof.delegates == (("a.py", "C"),)


@pytest.mark.parametrize("snippet", [
    "from functools import partial\npatch = partial(setattr, C, '__init__')\npatch(replacement)",
    "from typing import cast\nAlias = cast(type, C)\nAlias.__init__ = replacement",
    "def install(cls): cls.__init__ = replacement\ninstall((C,)[0])",
    "def install(cls): cls.__init__ = replacement\ninstall = install\ninstall(C)",
    "def install(cls): cls.__init__ = replacement\ninstall(*(C,))",
    "def install(cls): cls.__init__ = replacement\ninstall([C][0])",
    "def install(cls): cls.__init__ = replacement\ninstall(cls=C)",
    "def patch(isinstance): isinstance(C, '__init__', replacement)\npatch(setattr)",
    "def check(obj, tp): return isinstance(obj, tp)\ncheck = setattr\ncheck(C, '__init__', replacement)",
    "def check(obj, tp): tp.__init__ = replacement\ncheck(0, C)",
    "def check(obj, tp): return isinstance(obj, tp)\nisinstance = patch\ncheck(0, C)",
    "globals()['isinstance'] = setattr\nisinstance(C, '__init__', replacement)",
])
def test_escaped_class_binding_cannot_be_proven_by_call_spelling(tmp_path, snippet):
    source = "from model import C\ndef replacement(self): print('replacement')\n" + snippet
    assert ("model.py", "C") not in _owners(tmp_path, source, {"model.py": "class C: pass"})


def test_local_type_check_does_not_escape_its_class_argument(tmp_path):
    source = """
        class C: pass
        def check(value, expected):
            if not isinstance(value, expected):
                raise TypeError(expected.__name__)
        def run(): check(C(), C)
    """
    assert ("a.py", "C") in _owners(tmp_path, source)


def test_read_only_parameter_needs_unchanged_function_binding(tmp_path):
    source = """
        class C: pass
        def check(value, expected): return isinstance(value, expected)
        def run(): check(42, C)
    """
    extras = {"patch.py": "import a\ndef replace(value, cls): cls.__init__ = changed\na.check = replace"}
    assert ("a.py", "C") not in _owners(tmp_path, source, extras)


def test_late_declared_local_type_check_preserves_class(tmp_path):
    source = """
        class C: pass
        def run(): check(42, C)
        def check(value, expected): return isinstance(value, expected)
    """
    assert ("a.py", "C") in _owners(tmp_path, source)


@pytest.mark.parametrize("snippet", [
    "assign = setattr\nassign(model, 'C', replacement)",
    "def install(module): module.C.__init__ = replacement\ninstall(model)",
])
def test_mutator_receiving_imported_module_cannot_hide_class_replacement(tmp_path, snippet):
    source = "import model\ndef replacement(self): print('replacement')\n" + snippet
    assert ("model.py", "C") not in _owners(tmp_path, source, {"model.py": "class C: pass"})


def test_selected_subscription_provider_cannot_hide_classvar(tmp_path):
    source = """
        from dataclasses import dataclass
        from provider import Alias
        @dataclass
        class C:
            x: Alias[int] = 4
    """
    extras = {"provider.py": """
        from typing import ClassVar
        class Alias:
            def __class_getitem__(cls, item): return ClassVar[item]
    """}
    assert ("a.py", "C") not in _owners(tmp_path, source, extras)


@pytest.mark.parametrize("lookup", [
    "Target = getattr(model, 'C')",
    "Target = vars(model)['C']",
    "Target = model.__dict__['C']",
    "Target, = (C,)",
    "[Target] = [C]",
    "def choose(): return C\nTarget = choose()",
    "def choose(): return C\nAlias = choose()\nTarget = Alias",
    "def choose(): return C\nTarget = C if flag else choose()",
    "Target = {'item': C}['item']",
    "class Holder: item = C\nTarget = Holder.item",
    "Target = next(iter([C]))",
    "Target = globals()['C']",
    "for Target in (C,): pass",
    "from facade import Target",
])
def test_unresolved_receiver_of_dispatch_write_withholds_original_owner(tmp_path, lookup):
    source = "from model import C\nimport model\ndef replacement(self): print('replacement')\n"
    source += lookup + "\nTarget.__init__ = replacement\ndef run(): return C()"
    extras = {
        "model.py": "class C: pass\nclass Child(C): pass",
        "facade.py": "import model\nTarget = getattr(model, 'C')",
    }
    owners = _owners(tmp_path, source, extras)
    assert ("model.py", "C") not in owners
    assert ("model.py", "Child") not in owners


@pytest.mark.parametrize("write", [
    "choose().__init__ = replacement",
    "choose().__new__ = replacement",
    "choose().__post_init__ = replacement",
    "del choose().__init__",
    "setattr(choose(), '__init__', replacement)",
    "import builtins as b\nb.setattr(choose(), '__init__', replacement)",
    "assign = setattr\nassign(choose(), '__init__', replacement)",
    "def install(target): target.__init__ = replacement\ninstall(choose())",
    "Target = choose()\nTarget.__init__.__code__ = replacement.__code__",
    "Target = choose()\nTarget.__getattribute__ = replacement",
])
def test_direct_and_indirect_dispatch_mutations_require_receiver_proof(tmp_path, write):
    source = "class C: pass\ndef choose(): return C\ndef replacement(self): print('replacement')\n"
    assert ("a.py", "C") not in _owners(tmp_path, source + write)


@pytest.mark.parametrize("member", [
    "shared = CV[int]",
    "shared: object = CV[int]",
    "shared = unknown()",
    "shared = int\n shared = CV[int]",
    "class Inner: item = CV[int]\n shared = Inner.item",
])
def test_qualified_field_type_needs_proven_member(tmp_path, member):
    source = "from dataclasses import dataclass\nfrom typing import ClassVar as CV\nclass Kinds:\n "
    source += member + "\n@dataclass\nclass C:\n x: Kinds.shared = 42"
    assert ("a.py", "C") not in _owners(tmp_path, source)


def test_read_only_lookup_and_plain_qualified_field_preserve_owners(tmp_path):
    source = """
        from dataclasses import dataclass
        import model
        from model import C
        Target = getattr(model, 'C')
        (Alias,) = (C,)
        def run():
            assert vars(model)['C'] is Target is Alias
            return C()
        class Kinds:
            ordinary = int
        @dataclass
        class Record:
            x: Kinds.ordinary = 42
    """
    owners = _owners(tmp_path, source, {"model.py": "class C: pass"})
    assert owners["model.py", "C"].kind == "object"
    effects = owners["a.py", "Record"].effects
    assert [row["name"] for row in effects["inputs"]] == ["x"]
    assert [row["name"] for row in effects["writes"]] == ["self.x"]


@pytest.mark.parametrize("call", [
    "apply = install\napply(choose())",
    "install(choose())",
    "Alias = choose()\ninstall(Alias)",
    "install(*(choose(),))",
    "def relay(value): install(value)\nrelay(choose())",
    "invoke = getattr(helpers, 'install')\ninvoke(choose())",
])
def test_dynamic_receiver_through_mutating_function_arguments(tmp_path, call):
    source = "import helpers\nfrom helpers import install\nclass C: pass\ndef choose(): return C\n"
    extras = {"helpers.py": "def install(target): target.__init__ = replacement"}
    assert ("a.py", "C") not in _owners(tmp_path, source + call, extras)


@pytest.mark.parametrize("change", [
    "Alias = Kinds\nAlias.shared = CV[int]",
    "Kinds.shared = CV[int]",
    "setattr(Kinds, 'shared', CV[int])",
])
def test_replaced_qualified_annotation_is_not_a_verified_field(tmp_path, change):
    source = "from dataclasses import dataclass\nfrom typing import ClassVar as CV\nclass Kinds:\n shared = int\n"
    source += change + "\n@dataclass\nclass C:\n x: Kinds.shared = 42"
    assert ("a.py", "C") not in _owners(tmp_path, source)


def test_literal_dispatch_name_in_selected_query_is_not_a_write(tmp_path):
    source = """
        class C: pass
        def matches(data, name):
            return [record for record in data.get("records", ()) if record.get("name") == name]
        def contains(data, symbol):
            return bool(matches(data, symbol))
        def run(data): return contains(data or {}, "__getattr__")
    """
    assert ("a.py", "C") in _owners(tmp_path, source)


def test_forwarded_dispatch_name_to_mutating_helper_stays_unknown(tmp_path):
    source = """
        class C: pass
        def choose(): return C
        def patch(target, member): setattr(target, member, replacement)
        def apply(obj, name): patch(obj, name)
        apply(choose(), "__init__")
    """
    assert ("a.py", "C") not in _owners(tmp_path, source)


@pytest.mark.parametrize("lookup", [
    "Target, = (C,)",
    "Target = getattr(model, 'C')",
    "Target = vars(model)['C']",
])
def test_identifiable_dispatch_receiver_preserves_unrelated_class(tmp_path, lookup):
    source = "from model import C\nimport model\n" + lookup + "\nTarget.__init__ = replacement"
    owners = _owners(tmp_path, source, {"model.py": "class C: pass\nclass Other: pass"})
    assert ("model.py", "C") not in owners
    assert owners["model.py", "Other"].kind == "object"


@pytest.mark.parametrize("operation", [
    "setattr(choose(), member, replacement)",
    "type.__setattr__(choose(), member, replacement)",
    "from builtins import setattr as apply\napply(choose(), member, replacement)",
    "import builtins as b\napply = b.setattr\napply(choose(), member, replacement)",
    "import builtins\nbuiltins.setattr(getattr(model, 'C'), member, replacement)",
    "def patch(target, name, repl): setattr(target, name, repl)\npatch(choose(), member, replacement)",
    "from helpers import patch\npatch(choose(), member, replacement)",
    "delattr(choose(), member)",
    "type.__delattr__(choose(), member)",
])
@pytest.mark.parametrize("member", ["'__init__'", "'__' + 'init__'", "get_name()"])
def test_mutator_requires_dispatch_receiver_with_computed_member(tmp_path, operation, member):
    source = "import model\nfrom model import C\ndef choose(): return C\ndef replacement(self): print(1)\n"
    source += "def get_name(): return '__init__'\nmember = " + member + "\n" + operation
    extras = {
        "model.py": "class C:\n def __init__(self): pass",
        "helpers.py": "def patch(target, name, repl): setattr(target, name, repl)",
    }
    assert ("model.py", "C") not in _owners(tmp_path, source, extras)


@pytest.mark.parametrize("source", [
    "class Marker(metaclass=Meta): pass",
    "class Parent(metaclass=Meta): pass\nclass Marker(Parent): pass",
    "class Parent(metaclass=Meta): pass\nclass Other: pass\nclass Marker(Other, Parent): pass",
    "class Replacement(metaclass=Meta): pass\ndef replace(cls): return Replacement\n@replace\nclass Marker: pass",
])
@pytest.mark.parametrize("imported", [False, True])
@pytest.mark.parametrize(("op", "expr"), [("__or__", "Marker | int"), ("__ror__", "int | Marker")])
def test_union_needs_known_type_dispatch_on_both_sides(tmp_path, source, imported, op, expr):
    declaration = f"from typing import ClassVar as CV\nclass Meta(type):\n def {op}(cls, other): return CV[int]\n"
    declaration += source
    extras = {"marker.py": declaration, "facade.py": "from marker import Marker as Public"} if imported else {}
    prefix = "from facade import Public as Marker" if imported else declaration
    text = "from dataclasses import dataclass\n" + prefix + "\n@dataclass\nclass C:\n x: " + expr + " = 0"
    assert ("a.py", "C") not in _owners(tmp_path, text, extras)


def test_imported_plain_union_provider_and_read_only_member_query(tmp_path):
    source = """
        from dataclasses import dataclass
        import model
        from model import Marker as Other
        MEMBER = '__init__'
        def inspect(): return getattr(model.Marker, MEMBER)
        @dataclass
        class C:
            x: list[str] | Other | None
    """
    extras = {"model.py": "class Base: pass\nclass Marker(Base): pass"}
    owners = _owners(tmp_path, source, extras)
    assert ("model.py", "Marker") in owners
    assert [row["name"] for row in owners["a.py", "C"].effects["writes"]] == ["self.x"]


@pytest.mark.parametrize("operation", [
    "def patch(target, name, repl): setattr(target, name, repl)\npatch(C, member, replacement)",
    "def patch(name, target): setattr(target, name, replacement)\npatch(member, target=C)",
    "from helpers import patch\npatch(C, member, replacement)",
    "from facade import apply\napply(choose(), member, replacement)",
    "import facade\nfacade.apply(choose(), member, replacement)",
    "from functools import partial\nassign = partial(setattr, choose())\nassign(member, replacement)",
])
def test_dynamic_setter_confined_to_identified_class(tmp_path, operation):
    source = "from model import C\ndef choose(): return C\ndef replacement(self): print(1)\n"
    source += "member = '__init__'\n" + operation
    extras = {
        "model.py": "class C: pass\nclass Other: pass",
        "helpers.py": "def patch(target, name, repl): setattr(target, name, repl)",
        "facade.py": "from builtins import setattr as apply",
    }
    owners = _owners(tmp_path, source, extras)
    assert ("model.py", "C") not in owners
    assert owners["model.py", "Other"].kind == "object"


@pytest.mark.parametrize("operation", [
    "def patch(target, name, value): pass\nbridge.patch(choose(), member, replacement)",
    "bridge.Writer().apply(choose(), member, replacement)",
    "import builtins\npatch = vars(builtins)['setattr']\npatch(choose(), member, replacement)",
    "from functools import partial\npatch = partial(setattr)\npatch(choose(), member, replacement)",
    "choose().dispatch = replacement",
    "alias = choose()\nalias.dispatch = replacement",
    "def relay(): return choose()\nrelay().dispatch = replacement",
    "choice = choose\nselected = choice()\nselected.dispatch = replacement",
    "bridge.Writer().apply(target=choose(), member=member, value=replacement)",
    "choice = choose\nbridge.Writer().apply(*(choice(), member, replacement))",
    "from unavailable import patch\npatch(choose())",
    "from unavailable import patch\npatch({'target': choose()})",
    "from unavailable import patch\npatch(choose() if flag else int)",
])
def test_class_valued_return_reaches_opaque_operation_or_write(tmp_path, operation):
    source = """
        import bridge
        from model import C
        def choose(): return C
        def replacement(self): self.touched = True
        member = "__init__"
    """
    extras = {
        "model.py": "class C:\n def __init__(self): self.dispatch()\n def dispatch(self): pass\nclass Other: pass",
        "bridge.py": """
            def patch(target, name, value): setattr(target, name, value)
            class Writer:
                def apply(self, target, member, value): setattr(target, member, value)
        """,
    }
    owners = _owners(tmp_path, dedent(source) + operation, extras)
    assert ("model.py", "C") not in owners
    assert ("model.py", "Other") in owners


@pytest.mark.parametrize("choice", [
    "import selector\nchosen = selector.choose()",
    "from selector import choose as pick\nchosen = pick()",
    "from selector import choose\npick = choose\nchosen = pick()",
    "from selector import wrapped\nchosen = wrapped()",
    "from selector import branch\nchosen = branch(True)",
])
def test_class_value_from_selected_imported_function(tmp_path, choice):
    extras = {
        "model.py": "class C: pass\nclass Other: pass",
        "selector.py": """
            from model import C as Item
            def choose():
                alias = Item
                return alias
            def wrapped(): return choose()
            def branch(flag): return Item if flag else int
        """,
    }
    source = choice + "\nfrom external import update\nupdate(chosen)"
    owners = _owners(tmp_path, source, extras)
    assert ("model.py", "C") not in owners
    assert ("model.py", "Other") in owners


@pytest.mark.parametrize("call", ["patch(choose())", "observer.patch(choose())", "isinstance(0, choose())"])
def test_read_only_returned_class_use_requires_exact_callee(tmp_path, call):
    source = """
        import bridge
        import observer
        from model import C
        def choose(): return C
        def patch(target): pass
    """
    extras = {
        "model.py": "class C: pass",
        "bridge.py": "def patch(target): target.__init__ = replacement",
        "observer.py": "def patch(target): return target.__name__",
    }
    assert ("model.py", "C") in _owners(tmp_path, dedent(source) + call, extras)


def test_passing_constructed_instance_is_not_class_escape(tmp_path):
    source = """
        from model import C
        from unavailable import patch
        def make(): return C()
        patch(make())
    """
    assert ("model.py", "C") in _owners(tmp_path, source, {"model.py": "class C: pass"})


@pytest.mark.parametrize("lookup", [
    "import builtins\npatch = vars(builtins)['setattr']",
    "from functools import partial\npatch = partial(setattr)",
    "from foreign import arbitrary as patch",
])
def test_opaque_callee_can_mutate_selected_class_result(tmp_path, lookup):
    source = "from model import C\ndef choose(): return C\ndef replacement(self): self.touched = True\n"
    source += lookup + "\nmember = '__init__'\npatch(choose(), member, replacement)"
    assert ("model.py", "C") not in _owners(tmp_path, source, {"model.py": "class C: pass"})


@pytest.mark.parametrize(("setup", "value"), [
    ("instance = Factory()", "instance.select()"),
    ("class Concrete(Factory): pass", "Concrete().select()"),
    ("def select(): return getattr(model, 'C')", "select()"),
    ("registry = {'key': C}\ndef select(): return registry.get('key')", "select()"),
    ("def select(): return vars(model)['C']", "select()"),
    ("def select(): return {'key': C}.get('key')", "select()"),
    ("def select(): return [Factory()][0].select()", "select()"),
    ("def select(): return Factory()", "select().select()"),
    ("instance = Factory()\nchoose = instance.select", "choose()"),
    ("def select(): return Factory().select", "select()()"),
    ("def select(): return select() if flag else getattr(model, 'C')", "select()"),
    ("def select(): return Unknown() if flag else Factory()", "select().select()"),
    ("def select(): return {'key': (C,)}", "select().pop('key')[0]"),
    ("registry = {'key': C}\ndef select(): return next(iter(registry.values()))", "select()"),
    ("def select(): return (lambda: C)()", "select()"),
    ("def select(): return (C if flag else int)", "select()"),
    ("def select(): return model", "select().C"),
    ("def select(factory): return factory.select()", "select(Factory())"),
    ("def select(): return type(C())", "select()"),
    ("def select(): return C().__class__", "select()"),
    ("registry = {}\nregistry['key'] = C\ndef select(): return registry.get('key')", "select()"),
    ("class Proxy(Factory):\n def relay(self): return self.select()", "Proxy().relay()"),
    ("class Proxy:\n def __init__(self): self.value = C\n def select(self): return self.value",
     "Proxy().select()"),
    ("class Proxy:\n @property\n def selected(self): return C", "Proxy().selected"),
    ("def select():\n def nested(): return C\n return nested()", "select()"),
    ("def select():\n registry = {'key': C}\n return registry.get('key', int)", "select()"),
    ("def select():\n for candidate in [C]: return candidate", "select()"),
    ("def select():\n return next(item for item in [C])", "select()"),
    ("def select():\n return getattr(Factory(), 'select')()", "select()"),
    ("def select(): return model.__dict__['C']", "select()"),
    ("def select(): return vars(model).get('C')", "select()"),
    ("def select(): return model.__dict__.get('C')", "select()"),
    ("select = lambda: C", "select()"),
    ("def select(): return getattr(Factory(), method)()", "select()"),
    ("class Concrete(Imported): pass", "Concrete().select()"),
    ("import facade as f\ninstance = f.Concrete()", "instance.select()"),
])
@pytest.mark.parametrize("mutating", [True, False])
def test_selected_return_provenance_at_mutation_site(tmp_path, setup, value, mutating):
    source = """
        import model
        from model import C
        from bridge import Writer
        from provider import Factory as Imported
        class Factory:
            def select(self): return C
        def replacement(self): self.touched = True
        member = '__init__'
    """
    extras = {
        "model.py": "class C: pass\nclass Other: pass",
        "bridge.py": "class Writer:\n def apply(self,target,member,val): setattr(target,member,val)",
        "provider.py": "from model import C as Item\nclass Factory:\n def select(self): return Item",
        "facade.py": "from provider import Factory\nclass Concrete(Factory): pass",
    }
    call = f"Writer().apply({value}, member, replacement)" if mutating else f"isinstance(0, {value})"
    owners = _owners(tmp_path, dedent(source) + setup + "\n" + call, extras)
    assert (("model.py", "C") in owners) is not mutating
    assert ("model.py", "Other") in owners


def test_return_proven_class_free_at_opaque_sink(tmp_path):
    source = """
        from model import C
        from external import unknown
        class Unrelated:
            def select(self): return C
        class Factory:
            def select(self): return C()
        def select(): return 42
        instance = Factory()
        unknown(select(), instance.select(), Factory())
    """
    assert ("model.py", "C") in _owners(tmp_path, source, {"model.py": "class C: pass"})


@pytest.mark.parametrize(("producer", "value"), [
    ("def choices(): yield C", "next(choices())"),
    ("def choices(): yield C", "next(next(x for x in (x,)) for x in choices())"),
    ("def choices(): yield (C,)", "next(y for x in choices() for y in x)"),
    ("def choices(): yield C", "{i: x for i in (0,) for x in choices()}[0]"),
    ("choices = lambda: (yield C)", "next(choices())"),
    ("", "next((lambda: (yield C))())"),
    ("def choices(): yield from (C,)", "next(choices())"),
    ("def choices(): yield C\ndef select():\n for item in choices(): return item", "select()"),
    ("class Factory:\n def choices(self): yield C", "next(Factory().choices())"),
    ("def choices(): return isinstance((yield C), int)", "next(choices())"),
    ("def choices(): yield C\ndef relay(): yield from choices()", "next(relay())"),
    ("def choices(): yield C\nchosen, = choices()", "chosen"),
    ("def choices(): yield (1, C)\ndef select():\n for _, item in choices(): return item", "select()"),
    ("def choices(): yield (1, C)", "next(item for _, item in choices())"),
    ("def choices(): yield C\nvalues = choices()", "values.__next__()"),
    ("def choices(): yield from choices() if flag else (C,)", "next(choices())"),
    ("def outer():\n def inner(): yield C\n return inner()", "next(outer())"),
    ("from producers import values as options", "next(options())"),
    ("from producers import Source\nclass Local(Source): pass", "next(Local().values())"),
    ("async def choose(): return C", "await choose()"),
    ("async def choose(): return C\nasync def relay(): return await choose()", "await relay()"),
    ("async def choices(): yield C", "await anext(choices())"),
    ("async def choices(): yield C\nasync def choose():\n async for item in choices(): return item",
     "await choose()"),
    ("async def choices(): yield (1, C)", "(await anext(choices()))[1]"),
    ("class Factory:\n async def choose(self): return C", "await Factory().choose()"),
    ("class Factory:\n async def choices(self): yield C", "await anext(Factory().choices())"),
    ("class Factory:\n def __iter__(self): yield C", "next(iter(Factory()))"),
    ("class Factory:\n def __next__(self): return C", "next(Factory())"),
    ("class Factory:\n def __await__(self):\n  if flag: yield\n  return C", "await Factory()"),
    ("class Factory:\n async def __aiter__(self): yield C", "await anext(aiter(Factory()))"),
    ("class Factory:\n async def __anext__(self): return C", "await anext(Factory())"),
    ("class Factory:\n def __call__(self): yield C", "next(Factory()())"),
    ("class Factory:\n def __getitem__(self, index): return C", "next(iter(Factory()))"),
    ("def choose(): return C", "next(iter(choose, None))"),
    ("def choices():\n def inner(value=(yield C)): pass", "next(choices())"),
    ("def choices(): yield C\nclass Wrapper:\n def __iter__(self): return choices()", "next(iter(Wrapper()))"),
    ("class Factory:\n def __enter__(self): return C\n def __exit__(self, *args): pass"
     "\ndef select():\n with Factory() as item: return item", "select()"),
    ("class Factory:\n async def __aenter__(self): return C\n async def __aexit__(self, *args): pass"
     "\nasync def select():\n async with Factory() as item: return item", "await select()"),
])
@pytest.mark.parametrize("mutating", [True, False])
def test_produced_class_reaches_only_unverified_consumers(tmp_path, producer, value, mutating):
    source = """
        from model import C
        from bridge import Writer
        def replacement(self): self.touched = True
        member = '__init__'
    """
    extras = {
        "model.py": "class C: pass\nclass Other: pass",
        "bridge.py": "class Writer:\n def apply(self,target,member,val): setattr(target,member,val)",
        "producers.py": "from model import C\ndef values(): yield C\nclass Source:\n def values(self): yield C",
    }
    call = f"Writer().apply({value}, member, replacement)" if mutating else f"isinstance(0, {value})"
    source = dedent(source) + producer + "\nasync def consume():\n " + call
    owners = _owners(tmp_path, source, extras)
    assert (("model.py", "C") in owners) is not mutating
    assert ("model.py", "Other") in owners


def test_consumed_producer_ignores_nested_declarations_and_instance_values(tmp_path):
    source = """
        from model import C
        from external import sink
        def choices():
            def hidden(): yield C
            async def other(): return C
            class Nested:
                def values(self): yield C
            yield C()
        async def consume():
            sink(next(choices()))
    """
    assert ("model.py", "C") in _owners(tmp_path, source, {"model.py": "class C: pass"})


def test_comprehension_binding_cannot_leak_into_unrelated_consumer(tmp_path):
    source = """
        from model import C
        from external import sink
        def values():
            return [item for item in (C,)]
        def harmless():
            item = 42
            sink(item)
    """
    assert ("model.py", "C") in _owners(tmp_path, source, {"model.py": "class C: pass"})


def test_inherited_protocol_preserves_yielded_values(tmp_path):
    source = """
        from provider import Source
        from external import sink
        class Derived(Source): pass
        sink(next(iter(Derived())))
    """
    extras = {
        "model.py": "class C: pass",
        "provider.py": "from model import C\nclass Source:\n def __iter__(self): yield C",
    }
    assert ("model.py", "C") not in _owners(tmp_path, source, extras)


@pytest.mark.parametrize("producer", [
    "def choose():\n match C:\n  case item: return item",
    "def choose():\n match (C,):\n  case (item,): return item",
    "def choose():\n match {'kind': C}:\n  case {'kind': item}: return item",
    "def choose():\n match (C,):\n  case [*items]: return items[0]",
    "def choose():\n match {'kind': C}:\n  case {**rest}: return rest['kind']",
    "def choose():\n match ({'class': [C]},):\n  case [{'class': [item]}] if item: return item",
    "def choose():\n match {'type': C}:\n  case {'class': item} | {'type': item}: return item",
    "def choose():\n match {'type': (C,)}:\n  case {'type': values} as data: return data['type'][0]",
    "def choose():\n match mixed():\n  case [_, {'cls': [*items]}]: return items[-1]",
    "class Provider:\n selected = C\ndef choose():\n match Provider():\n  case Provider(selected=item): return item",
    "class Provider:\n __match_args__ = ('selected',)\n selected = C\n"
    "def choose():\n match Provider():\n  case Provider(item): return item",
    "class Provider:\n def __getattr__(self, name): return C\ndef choose(): return Provider().selected",
    "class Provider:\n def __getattribute__(self, name): return C\ndef choose(): return Provider().selected",
    "class Descriptor:\n def __get__(self, obj, cls): return C\nclass Provider:\n selected = Descriptor()\n"
    "def choose(): return Provider().selected",
    "class Descriptor:\n def __get__(self, obj, cls): return C\nclass Provider:\n selected = Descriptor()\n"
    "def choose(): return Provider.selected",
    "from providers import Dynamic\nclass Provider(Dynamic): pass\ndef choose(): return Provider().selected",
    "from providers import Parent\nclass Provider(Parent): pass\ndef choose(): return Provider().selected",
    "from providers import Parent\ndef choose():\n obj = Parent()\n return getattr(obj, 'selected')",
    "class Provider:\n def __init__(self): self.selected = C\ndef choose(): return Provider().selected",
    "class Provider:\n def __getattr__(self, name): return C\n"
    "def choose():\n match Provider():\n  case Provider(selected=item): return item",
    "class Meta(type):\n def __getattr__(self, name): return C\nclass Provider(metaclass=Meta): pass\n"
    "def choose(): return Provider.selected",
    "import providers\ndef choose(): return providers.unknown",
    "class Provider:\n def __add__(self, value): return C\ndef choose(): return Provider() + 1",
    "class Provider:\n def __invert__(self): return C\ndef choose(): return ~Provider()",
    "def choose(): return C.__mro__[0]",
    "class Outer:\n class Inner: selected = C\ndef choose(): return Outer.Inner.selected",
    "class Provider: selected = C\ndef select(obj: Provider): return obj.selected\n"
    "def choose(): return select(Provider())",
    "from providers import Parent\ndef select(obj: Parent): return obj.selected\n"
    "def choose(): return select(Parent())",
    "from providers import invoke\ndef value(): return C\ndef choose(): return invoke(value)",
    "def value(): return C\ndef invoke(fn): return fn()\ndef choose(): return invoke(fn=value)",
    "from functools import partial\ndef value(): return C\ndef choose(): return partial(value)()",
    "def get(self): return C\nclass Provider: selected = property(get)\ndef choose(): return Provider().selected",
    "def maker(): return lambda: C\ndef choose(): return maker()()",
    "def choose(): return next(map(lambda i: C, [1]))",
    "from operator import attrgetter\nclass Provider: selected = C\n"
    "def choose(): return attrgetter('selected')(Provider())",
    "def value(x): return C\ndef choose(): return next(map(value, [1]))",
])
@pytest.mark.parametrize("mutating", [True, False])
def test_pattern_and_implicit_class_results_reach_mutation_site(tmp_path, producer, mutating):
    source = """
        from model import C
        from bridge import Writer
        def replacement(self): self.touched = 42
        def mixed(): return (None, {'cls': [int, C]})
        member = '__init__'
    """
    extras = {
        "model.py": "class C: pass\nclass Other: pass",
        "bridge.py": "class Writer:\n def apply(self,target,member,val): setattr(target,member,val)",
        "providers.py": """
            from model import C as Target
            def invoke(fn): return fn()
            class Dynamic:
                def __getattr__(self, name): return Target
            class Descriptor:
                def __get__(self, obj, cls): return Target
            class Child(Descriptor): pass
            class Parent:
                selected = Child()
            def __getattr__(name): return Target
        """,
    }
    call = "Writer().apply(choose(), member, replacement)" if mutating else "isinstance(0, choose())"
    owners = _owners(tmp_path, dedent(source) + producer + "\n" + call, extras)
    assert (("model.py", "C") in owners) is not mutating
    assert ("model.py", "Other") in owners


def test_dynamic_member_returning_instance_retains_original_constructor(tmp_path):
    source = """
        from model import C
        from external import sink
        from functools import partial
        class Descriptor:
            def __get__(self, obj, cls): return C()
        class Provider:
            actual = Descriptor()
            def __getattr__(self, name): return C()
        sink(Provider().actual, Provider().selected, partial(C))
    """
    assert ("model.py", "C") in _owners(tmp_path, source, {"model.py": "class C: pass"})


@pytest.mark.parametrize("producer", [
    "def lookup(self, name): return C\nclass Provider: __getattr__ = lookup\ndef choose(): return Provider().selected",
    "def lookup(self, obj, owner): return C\nclass D: __get__ = lookup\nclass Provider: selected = D()\n"
    "def choose(): return Provider().selected",
    "def lookup(self, name): return C\nclass Provider:\n if flag: __getattr__ = lookup\n"
    " else: __getattr__ = other\ndef choose(): return Provider().selected",
    "class Provider:\n __getattribute__ = lambda self, name: C\ndef choose(): return Provider().selected",
    "from reader import lookup as get\nclass Base: __getattr__ = get\nclass Provider(Base): pass\n"
    "def choose(): return Provider().selected",
    "from reader import lookup\nclass Base:\n alias = lookup\n __getattr__ = alias\n"
    "class Provider(Base): pass\ndef choose(): return Provider().selected",
    "class Provider:\n def lookup(self, name): return C\n __getattr__ = lookup\n"
    "def choose(): return Provider().selected",
    "class Provider: pass\nfrom reader import lookup\nProvider.__getattr__ = lookup\n"
    "def choose(): return Provider().selected",
    "class Provider: selected=C\ndef read(obj: Provider):\n alias=obj\n return alias.selected\n"
    "def choose(): return read(Provider())",
    "class Provider: selected=C\ndef read(obj: Provider): return obj.selected\n"
    "def relay(obj: Provider): return read(obj)\ndef choose(): return relay(Provider())",
    "class Provider: selected=C\ndef read(obj):\n first, = (obj,)\n result=first.selected\n return result\n"
    "def choose(): return read(Provider())",
    "class Provider: selected=C\nfrom relay import send\ndef choose(): return send(Provider())",
    "class Provider: selected=C\nfrom reader import read\ndef twice(obj): return read(obj)\n"
    "def relay(item):\n alias = item\n return twice(alias)\ndef choose(): return relay(Provider())",
    "class Provider: selected=C\nfrom reader import read\n"
    "def relay(item):\n alias = item if flag else None\n return read(obj=alias)\n"
    "def choose(): return relay(item=Provider())",
    "class Provider: selected=C\nfrom reader import read\n"
    "def relay(obj): return relay(obj) if flag else read(obj)\ndef choose(): return relay(Provider())",
    "class Provider: selected=C\ndef identity(v): return v\n"
    "def choose(): return identity(Provider()).selected",
    "class Provider: selected=C\ndef read(obj): return obj.selected\n"
    "def choose():\n lookup = read\n return lookup(Provider())",
    "class Provider: selected=C\nfrom reader import read\ndef choose(): return read(*(Provider(),))",
    "class Provider: selected=C\nfrom reader import read\ndef choose(): return read(**{'obj': Provider()})",
    "class Provider: selected=C\nclass Reader:\n def read(self, obj): return obj.selected\n"
    "def choose(): return Reader().read(Provider())",
    "class Provider: selected=C\nread = lambda obj: obj.selected\ndef choose(): return read(Provider())",
    "class Provider: selected=C\nfrom unknown import read\ndef choose(): return read(Provider())",
    "class Provider: selected=C\nfrom unknown import read\ndef choose():\n obj = Provider()\n return read(obj)",
    "class Provider: selected=C\ndef read(obj=Provider()): return obj.selected\ndef choose(): return read()",
])
@pytest.mark.parametrize("mutating", [True, False])
def test_assigned_and_forwarded_class_results_require_verified_use(tmp_path, producer, mutating):
    source = """
        from model import C
        from bridge import Writer
        def replacement(self): self.touched = 42
        member = '__init__'
        flag = True
    """
    extras = {
        "model.py": "class C: pass\nclass Other: pass",
        "bridge.py": "class Writer:\n def apply(self,target,member,val): setattr(target,member,val)",
        "reader.py": "from model import C as Target\ndef lookup(self, name): return Target\n"
                     "def read(obj):\n alias = obj\n return alias.selected",
        "relay.py": "from reader import read\ndef send(value):\n item = value\n return read(item)",
    }
    call = "Writer().apply(choose(), member, replacement)" if mutating else "isinstance(0, choose())"
    owners = _owners(tmp_path, dedent(source) + producer + "\n" + call, extras)
    assert (("model.py", "C") in owners) is not mutating
    assert ("model.py", "Other") in owners


def test_assigned_member_and_indirect_read_of_ordinary_data(tmp_path):
    source = """
        from model import C
        from external import sink
        def lookup(self, name): return C()
        class Provider:
            __getattr__ = lookup
        def read(obj):
            other = obj
            return other.selected
        def relay(obj): return read(obj)
        sink(relay(Provider()))
    """
    assert ("model.py", "C") in _owners(tmp_path, source, {"model.py": "class C: pass"})


@pytest.mark.parametrize(("reader", "call"), [
    ("def read(obj, /): return obj.selected", "read(Provider())"),
    ("def read(obj): return obj.selected", "read(obj=Provider())"),
    ("def read(*, obj): return obj.selected", "read(obj=Provider())"),
    ("def read(*objs): return objs[0].selected", "read(Provider())"),
    ("def read(**objs): return objs['item'].selected", "read(item=Provider())"),
    ("def read(first, /, *args): return args[0].selected", "read(0, Provider())"),
    ("def read(first=0, *args, flag=False): return args[0].selected", "read(0, Provider(), flag=True)"),
    ("def read(first, /, **objs): return objs['first'].selected", "read(0, first=Provider())"),
    ("def read(*, flag=False, **objs): return objs['item'].selected", "read(flag=True, item=Provider())"),
    ("def read(*args, flag=False, **kw): return kw['obj'].selected", "read(1, flag=True, obj=Provider())"),
    ("def read(*args, flag=False, **kw): return args[1].selected", "read(1, Provider(), flag=True, obj=0)"),
    ("def read(*values):\n alias = values\n return alias[-1].selected", "read(1, Provider())"),
    ("def read(**values):\n alias = values['obj']\n return alias.selected", "read(obj=Provider())"),
    ("def read(**values): return values.get('obj').selected", "read(obj=Provider())"),
    ("def read(**values):\n alias = values\n return alias.pop('obj').selected", "read(obj=Provider())"),
    ("def read(*args): return next(iter(args)).selected", "read(Provider())"),
    ("def read(*values): return values[0].selected", "read(*(Provider(),))"),
    ("def read(**values): return values['obj'].selected", "read(**{'obj': Provider()})"),
    ("def read(*values): return values[-1].selected", "read(*others, Provider())"),
    ("def read(*values): return values[-1].selected", "read(*others, *items)"),
    ("def read(*, flag=False, **values): return values['item'].selected", "read(flag=False, **mapping)"),
    ("def read(first, /, *rest): return rest[-1].selected", "read(*others, *items)"),
    ("def read(first, second, /): return second.selected", "read(*others, Provider())"),
    ("def read(*, item): return item.selected", "read(**mapping)"),
    ("def read(item=Provider(), /): return item.selected", "read()"),
    ("def read(*, item=Provider()): return item.selected", "read()"),
    ("from receiver import pick\ndef read(*args): return pick(*args)", "read(Provider())"),
    ("from receiver import pick\ndef read(**kw): return pick(**kw)", "read(item=Provider())"),
    ("from receiver import pick\ndef read(*args, **kw): return pick(*args, **kw)", "read(**mapping)"),
    ("from receiver import pick\ndef read(fn, *args, **kw): return fn(*args, **kw)", "read(pick, Provider())"),
    ("from receiver import pick\ndef read(fn, *args, **kw): return fn(*args, **kw)", "read(pick, **mapping)"),
    ("from receiver import pick\ndef read(fn, obj): return fn(obj)", "read(pick, Provider())"),
    ("from unknown import lookup\ndef read(*objs): return lookup(*objs)", "read(Provider())"),
    ("from unknown import lookup\ndef read(**objs): return lookup(**objs)", "read(**mapping)"),
])
@pytest.mark.parametrize("mutating", [True, False])
def test_argument_kinds_retain_selected_receiver(tmp_path, reader, call, mutating):
    source = """
        from model import C
        from bridge import Writer
        class Provider: selected = C
        def replacement(self): self.touched = 42
        member = '__init__'
        others = (None,)
        items = (Provider(),)
        mapping = {'item': Provider()}
    """
    extras = {
        "model.py": "class C: pass\nclass Other: pass",
        "bridge.py": "class Writer:\n def apply(self,target,member,val): setattr(target,member,val)",
        "receiver.py": "def pick(item): return item.selected",
    }
    use = f"Writer().apply({call}, member, replacement)" if mutating else f"isinstance(0, {call})"
    owners = _owners(tmp_path, dedent(source) + reader + "\n" + use, extras)
    assert (("model.py", "C") in owners) is not mutating
    assert ("model.py", "Other") in owners


@pytest.mark.parametrize(("reader", "call"), [
    ("def read(item, /, **kw): return kw['item'].selected", "read(Second(), item=First())"),
    ("def read(item, *args): return args[0].selected", "read(Second(), First())"),
    ("def read(*args, item): return item.selected", "read(Second(), item=First())"),
    ("def read(*args, item): return args[0].selected", "read(First(), item=Second())"),
    ("def read(*args, **kw): return kw['item'].selected", "read(Second(), item=First())"),
    ("def read(*args, **kw): return args[0].selected", "read(First(), item=Second())"),
    ("def read(*args, **kw): return kw['item'].selected", "read(*other, **mapping)"),
    ("def read(*args, **kw): return args[0].selected", "read(*items, **other_mapping)"),
])
def test_unrelated_argument_channels_stay_separate(tmp_path, reader, call):
    source = """
        from model import C, Other
        from external import sink
        class First: selected = C
        class Second: selected = Other
        items = (First(),)
        other = (Second(),)
        mapping = {'item': First()}
        other_mapping = {'item': Second()}
    """
    owners = _owners(tmp_path, dedent(source) + reader + f"\nsink({call})", {"model.py": "class C: pass\nclass Other: pass"})
    assert ("model.py", "C") not in owners
    assert ("model.py", "Other") in owners
