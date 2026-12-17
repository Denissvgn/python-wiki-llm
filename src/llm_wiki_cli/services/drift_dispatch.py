"""Line-bound Python declaration proofs for private drift graphs.

The public extractor intentionally retains all signatures, the source spelling
of decorated nested functions and both accessors of a property. Never change
those records, or resolve an invocation by its spelling alone.
"""

from __future__ import annotations

import ast
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from llm_wiki_engine.knowledge_storage import KnowledgeStorageError, digest
from llm_wiki_engine.knowledge_storage_io import read_guarded

from ..extractors.python_bindings import (
    _parameters, _scope_names, import_bindings, valid_python_constructor_facts,
)
from .drift_snapshots import DriftSource
from .python_imports import PythonModuleIndex

Owner = tuple[str, str]
Declaration = tuple[Owner, int]
_FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)


@dataclass
class Dispatch:
    implementations: dict[Owner, int] = field(default_factory=dict)
    properties: dict[Owner, tuple[int, int]] = field(default_factory=dict)
    accesses: dict[Declaration, tuple[Declaration, ...]] = field(default_factory=dict)
    qualified: dict[Declaration, Owner] = field(default_factory=dict)
    signatures: dict[Owner, tuple[int, ...]] = field(default_factory=dict)
    callers: dict[Declaration, Owner] = field(default_factory=dict)
    uncertain: set[str] = field(default_factory=set)

    def resolve(self, edge: dict) -> Declaration | None:
        """Accept only the resolver's full group for a single qualified target."""
        if edge.get("kind") != "ambiguous" and edge.get("resolution") != "ambiguous":
            return None
        candidates = edge.get("candidates")
        if not candidates or edge.get("reason") not in (None, "constructor-method-ambiguous"):
            return None
        first = candidates[0]
        owner = first.get("file"), first.get("symbol")
        lines = self.signatures.get(owner)
        if not lines or len(lines) != len(candidates):
            return None
        if any((row.get("file"), row.get("symbol")) != owner or type(row.get("line")) is not int
               for row in candidates):
            return None
        if sorted(row["line"] for row in candidates) != list(lines):
            return None
        return owner, self.implementations[owner]


def _scope(body):
    bindings = defaultdict(list)
    for statement in body:
        for name in _scope_names([statement]).bound:
            bindings[name].append(statement)
    return bindings


def _overloads(nodes, module, shadow, data, path, modules):
    if (len(nodes) < 3 or nodes[-1].decorator_list or modules.candidates("typing", path)
            or any(type(node) is not type(nodes[-1]) for node in nodes)):
        return False
    for node in nodes[:-1]:
        if (len(node.decorator_list) != 1 or len(node.body) != 1
                or not (isinstance(node.body[0], ast.Pass) or (
                    isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant)
                    and node.body[0].value.value is Ellipsis))):
            return False
        decorator = node.decorator_list[0]
        if isinstance(decorator, ast.Name):
            name, member = decorator.id, "overload"
        elif (isinstance(decorator, ast.Attribute) and decorator.attr == "overload"
              and isinstance(decorator.value, ast.Name)):
            name, member = decorator.value.id, ""
        else:
            return False
        imports = module.get(name, ())
        if (name in shadow or len(imports) != 1 or imports[0].lineno >= node.lineno
                or not isinstance(imports[0], (ast.Import, ast.ImportFrom))):
            return False
        binding = import_bindings(imports[0]).get(name)
        if (not binding or binding.get("module") != "typing" or binding.get("name") != member
                or binding != data["python_bindings"].get(name)):
            return False
    return True


def _property(nodes, module, shadow):
    if len(nodes) != 2 or "property" in module or "property" in shadow:
        return False
    getter, setter = nodes
    for n, node in enumerate(nodes, 1):
        args = node.args
        if (not isinstance(node, ast.FunctionDef) or len(node.decorator_list) != 1
                or len(args.posonlyargs + args.args) != n or args.kwonlyargs or args.kwarg or args.vararg):
            return False
    first, second = getter.decorator_list[0], setter.decorator_list[0]
    return (isinstance(first, ast.Name) and first.id == "property"
            and isinstance(second, ast.Attribute) and second.attr == "setter"
            and isinstance(second.value, ast.Name) and second.value.id == getter.name)


def _accesses(cls, path, properties):
    """Only direct, unshadowed instance accesses. Augmented assignment uses both."""
    result = {}
    seen = set()
    for method in cls.body:
        if not isinstance(method, _FUNCTION):
            continue
        args = method.args.posonlyargs + method.args.args
        if not args:
            continue
        receiver = args[0].arg
        rebound = receiver in _scope_names(method.body).bound
        parents = {child: node for stmt in method.body for node in ast.walk(stmt)
                   for child in ast.iter_child_nodes(node)}
        accesses = []
        for attr, parent in parents.items():
            if (not isinstance(attr, ast.Attribute) or not isinstance(attr.value, ast.Name)
                    or attr.value.id != receiver or attr.attr not in properties):
                continue
            if (isinstance(attr.ctx, ast.Del) or rebound
                    or (method.decorator_list and method.name not in properties)):
                return None
            node = parent
            while node:
                if isinstance(node, _FUNCTION):
                    scope = _scope_names(node.body)
                    if receiver in _parameters(node.args) | scope.bound | scope.globals | scope.nonlocals:
                        return None
                elif isinstance(node, (ast.ClassDef, ast.Lambda, ast.ListComp, ast.SetComp,
                                       ast.DictComp, ast.GeneratorExp)):
                    return None
                node = parents.get(node)
            owner, (getter, setter) = properties[attr.attr]
            seen.add(attr)
            if isinstance(attr.ctx, ast.Load) or isinstance(parent, ast.AugAssign):
                accesses.append((owner, getter))
            if isinstance(attr.ctx, ast.Store):
                accesses.append((owner, setter))
        if accesses:
            result[((path, f"{cls.name}.{method.name}"), method.lineno)] = tuple(accesses)
    return result, seen


def _collect(dispatch, tree, path, data, modules, seen):
    module = _scope(tree.body)
    bindings = data["python_bindings"]
    if "*" in module:
        return
    mutated = set()
    members = set()
    # A namespace or mutator can escape through an alias. Its arguments need
    # not spell the original class, import or property at the mutation site.
    unsafe = {"globals", "exec", "setattr", "delattr"}
    for expr in ast.walk(tree):
        if (isinstance(expr, ast.Name) and expr.id in unsafe
                or isinstance(expr, ast.Attribute) and expr.attr in {"setattr", "delattr"}
                or isinstance(expr, ast.Call) and isinstance(expr.func, ast.Attribute) and expr.func.attr in unsafe
                or isinstance(expr, ast.alias) and expr.name in unsafe):
            return
        if isinstance(expr, ast.Attribute) and isinstance(expr.ctx, (ast.Store, ast.Del)):
            if expr.attr in {"overload", "property"}:
                return
            if isinstance(expr.value, ast.Name):
                mutated.add(expr.value.id)
            members.add(expr.attr)
    records = defaultdict(list)
    for fn in data.get("functions", ()):
        records[fn["name"]].append(fn)
    for cls in data.get("classes", ()):
        for fn in cls.get("methods", ()):
            records[f"{cls['name']}.{fn['name']}"].append(fn)
    for fn in data.get("nested_functions", ()):
        records[fn["name"]].append(fn)

    # Legacy decorated nested functions are stored under the local spelling.
    # This proves their declaration scope only, never an incoming call to it.
    nested = {(fn["name"], fn["line"]) for fn in data.get("nested_functions", ())}
    for parent in tree.body:
        if not isinstance(parent, _FUNCTION) or len(module[parent.name]) != 1:
            continue
        for fn in parent.body:
            if isinstance(fn, _FUNCTION) and (fn.name, fn.lineno) in nested:
                dispatch.qualified[((path, fn.name), fn.lineno)] = (
                    path, f"{parent.name}.<locals>.{fn.name}",
                )

    def classify(scope, prefix=""):
        properties = {}
        for name, nodes in scope.items():
            if len(nodes) < 2 or not all(isinstance(n, _FUNCTION) for n in nodes):
                continue
            symbol = prefix + name
            owner = path, symbol
            lines = tuple(node.lineno for node in nodes)
            if lines != tuple(fn["line"] for fn in records[symbol]):
                continue
            shadow = scope if prefix else {}
            if not prefix and bindings.get(name) != {"kind": "local", "symbol": name}:
                continue
            if prefix and _property(nodes, module, shadow):
                properties[name] = owner, lines
            elif (not prefix or name not in members) and _overloads(nodes, module, shadow, data, path, modules):
                dispatch.implementations[owner] = lines[-1]
                dispatch.signatures[owner] = lines
        return properties

    classify(module)
    classes = {cls["line"]: cls for cls in data.get("classes", ())}
    for node in tree.body:
        if (not isinstance(node, ast.ClassDef) or node.name in mutated or len(module[node.name]) != 1
                or bindings.get(node.name) != {"kind": "local", "symbol": node.name}
                or node.decorator_list or node.bases or node.keywords
                or not classes.get(node.lineno, {}).get("python_constructor_dispatch", {}).get("eligible")):
            continue
        scope = _scope(node.body)
        properties = classify(scope, node.name + ".")
        if not properties:
            continue
        accesses = _accesses(node, path, properties)
        if accesses is None:
            continue
        dispatch.accesses.update(accesses[0])
        seen.update(accesses[1])
        for owner, lines in properties.values():
            dispatch.properties[owner] = lines
            for line, suffix in zip(lines, (".fget", ".fset")):
                dispatch.qualified[owner, line] = path, owner[1] + suffix

    for symbol, functions in records.items():
        owner = path, symbol
        for fn in functions:
            qualified = dispatch.qualified.get((owner, fn["line"]))
            if qualified:
                for call in fn.get("calls", ()):
                    dispatch.callers[owner, call["line"]] = qualified


def _unknown_access(tree, properties, seen):
    for expr in ast.walk(tree):
        if isinstance(expr, ast.Attribute) and expr.attr in properties and expr not in seen:
            return True
        if isinstance(expr, ast.Call):
            name = getattr(expr.func, "id", None) or getattr(expr.func, "attr", None)
            if name in {"getattr", "setattr", "delattr", "hasattr"} and len(expr.args) > 1:
                member = expr.args[1]
                if not isinstance(member, ast.Constant) or member.value in properties:
                    return True
    return False


def build_dispatch(source: DriftSource, inventory: dict) -> Dispatch:
    """Narrow duplicate groups only against verified selected Python bytes."""
    dispatch = Dispatch()
    snapshot = source.snapshot
    if source.inventory.source_snapshot is not snapshot or inventory != source.inventory.inventory:
        return dispatch
    paths = snapshot.language_paths("python")
    modules = PythonModuleIndex.build({path: inventory.get(path, {}) for path in paths})
    properties = set()
    for data in inventory.values():
        if data.get("language") == "python":
            for cls in data.get("classes", ()):
                methods = cls.get("methods", ())
                names = Counter(fn["name"] for fn in methods)
                properties.update(fn["name"] for fn in methods
                                  if names[fn["name"]] > 1 and "property" in fn.get("decorators", ()))
    remaining = 128 << 20
    for path in sorted(paths):
        data = inventory.get(path)
        if (not data or data.get("language") != "python" or path not in source.admission.paths
                or not source.admission.paths[path].complete or not valid_python_constructor_facts(data)):
            continue
        counts = Counter(fn["name"] for key in ("functions", "nested_functions") for fn in data.get(key, ()))
        counts.update(f"{cls['name']}.{fn['name']}" for cls in data.get("classes", ())
                      for fn in cls.get("methods", ()))
        duplicate = any(n > 1 for n in counts.values())
        if not duplicate and not properties:
            continue
        try:
            content = read_guarded(snapshot.root / path, min(remaining, 4 << 20)).content
            remaining -= len(content)
            if digest(content) != snapshot.captured_content_hashes.get(path):
                dispatch.uncertain.add(path)
                continue
            tree = ast.parse(content.decode("utf-8"))
            seen = set()
            if duplicate:
                _collect(dispatch, tree, path, data, modules, seen)
            # A matching attribute on a different receiver can be a missing
            # edge. Never attribute it to a class on the name alone.
            if properties and _unknown_access(tree, properties, seen):
                dispatch.uncertain.add(path)
        except (KnowledgeStorageError, ValueError, RecursionError, SyntaxError):
            dispatch.uncertain.add(path)
    return dispatch
