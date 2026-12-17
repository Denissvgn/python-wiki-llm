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
from .python_stdlib import python_stdlib_module_names

Owner = tuple[str, str]
Declaration = tuple[Owner, int]
_FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)


@dataclass
class Dispatch:
    implementations: dict[Owner, int] = field(default_factory=dict)
    properties: dict[Owner, tuple[int, ...]] = field(default_factory=dict)
    accesses: dict[Declaration, tuple[Declaration, ...]] = field(default_factory=dict)
    qualified: dict[Declaration, Owner] = field(default_factory=dict)
    signatures: dict[Owner, tuple[int, ...]] = field(default_factory=dict)
    callers: dict[Declaration, Owner] = field(default_factory=dict)
    uncertain_owners: set[Owner] = field(default_factory=set)
    uncertain_paths: set[str] = field(default_factory=set)

    @property
    def uncertain(self) -> set[str]:
        """Summary for discovery only. Traversal uses the finer-grained sets."""
        return self.uncertain_paths | {path for path, _ in self.uncertain_owners}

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
    if len(nodes) not in (1, 2) or "property" in module or "property" in shadow:
        return False
    getter = nodes[0]
    for n, node in enumerate(nodes, 1):
        args = node.args
        if (not isinstance(node, ast.FunctionDef) or len(node.decorator_list) != 1
                or len(args.posonlyargs + args.args) != n or args.kwonlyargs or args.kwarg or args.vararg):
            return False
    first = getter.decorator_list[0]
    if not isinstance(first, ast.Name) or first.id != "property":
        return False
    if len(nodes) == 1:
        return True
    second = nodes[1].decorator_list[0]
    return (isinstance(second, ast.Attribute) and second.attr == "setter"
            and isinstance(second.value, ast.Name) and second.value.id == getter.name)


def _accesses(cls, path, properties, ordinary):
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
                    or attr.value.id != receiver or attr.attr not in properties and attr.attr not in ordinary):
                continue
            if (isinstance(attr.ctx, ast.Del) or rebound
                    or (method.decorator_list and method.name not in properties)):
                continue
            node = parent
            while node:
                if isinstance(node, _FUNCTION):
                    scope = _scope_names(node.body)
                    if receiver in _parameters(node.args) | scope.bound | scope.globals | scope.nonlocals:
                        break
                elif isinstance(node, (ast.ClassDef, ast.Lambda, ast.ListComp, ast.SetComp,
                                       ast.DictComp, ast.GeneratorExp)):
                    break
                node = parents.get(node)
            if node is not None:
                # Only this access lost its receiver proof. Other methods or
                # accessors in this class may still have precise dependencies.
                continue
            if attr.attr in ordinary:
                # A plain receiver cannot acquire a descriptor from a
                # different class simply because its field has the same name.
                seen.add(attr)
                continue
            owner, lines = properties[attr.attr]
            if isinstance(attr.ctx, ast.Load) or isinstance(parent, ast.AugAssign):
                accesses.append((owner, lines[0]))
            if isinstance(attr.ctx, ast.Store):
                if len(lines) == 1:
                    continue  # no setter proof, retain this site as unknown
                accesses.append((owner, lines[1]))
            seen.add(attr)
        if accesses:
            result[((path, f"{cls.name}.{method.name}"), method.lineno)] = tuple(accesses)
    return result, seen


def _collect(dispatch, tree, path, data, modules, seen, module, unrelated):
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
            if (isinstance(fn, _FUNCTION) and (fn.name, fn.lineno) in nested
                    and len(records[fn.name]) > 1):
                dispatch.qualified[((path, fn.name), fn.lineno)] = (
                    path, f"{parent.name}.<locals>.{fn.name}",
                )

    def classify(scope, prefix=""):
        properties = {}
        for name, nodes in scope.items():
            if not all(isinstance(n, _FUNCTION) for n in nodes):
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
        ordinary = unrelated.difference(scope)
        if not properties and not ordinary:
            continue
        accesses, verified = _accesses(node, path, properties, ordinary)
        dispatch.accesses.update(accesses)
        seen.update(verified)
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


_BUILTIN_ACCESS = {"getattr", "setattr", "delattr", "hasattr", "vars", "attrgetter"}


def _dotted(expr):
    parts = []
    while isinstance(expr, ast.Attribute):
        parts.append(expr.attr)
        expr = expr.value
    if isinstance(expr, ast.Name):
        parts.append(expr.id)
        return ".".join(reversed(parts))
    return ""


def _reference_aliases(tree, path, modules):
    """Possible aliases are only negative evidence, never authority for a call."""
    aliases = defaultdict(set)
    origins = defaultdict(set)
    assignments = defaultdict(set)
    for name in _BUILTIN_ACCESS:
        aliases[name].add(name)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    origins[alias.asname or alias.name].update(modules.candidates(alias.name, path))
            for name, binding in import_bindings(node).items():
                module, member = binding["module"], binding["name"]
                if member in _BUILTIN_ACCESS:
                    aliases[name].add(member)
                origins[name].update(modules.candidates(module, path))
                if member:
                    child = module + ("" if module.endswith(".") else ".") + member
                    origins[name].update(modules.candidates(child, path))
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name):
                    if reference := _dotted(node.value):
                        assignments[reference].add(target.id)
                    if isinstance(node.value, ast.Attribute) and node.value.attr in _BUILTIN_ACCESS:
                        aliases[target.id].add(node.value.attr)
    # Bound propagation even for cycles and adversarial alias fan-out.
    for index in (aliases, origins):
        pending = list(index)
        budget = 100_000
        while pending:
            name = pending.pop()
            for target in sorted(assignments.get(name, ())):
                budget -= len(index[name])
                if budget < 0:
                    raise ValueError("Alias budget exhausted")
                if not index[name] <= index[target]:
                    index[target].update(index[name])
                    pending.append(target)
    return aliases, origins


def _module_names(module, path, data, modules):
    """Direct module bindings only. A from-import may instead be an object."""
    names = set()
    if "*" in module:
        return names
    for name, binding in data["python_bindings"].items():
        if binding.get("kind") != "import" or binding.get("name"):
            continue
        statements = module.get(name, ())
        if (len(statements) != 1 or not isinstance(statements[0], ast.Import)
                or import_bindings(statements[0]).get(name) != binding):
            continue
        providers = modules.candidates(binding["module"], path)
        if len(providers) == 1 or not providers and binding["module"] in python_stdlib_module_names():
            names.add(name)
    return names


def _scan_references(tree, path, data, modules, properties, seen, dispatch, candidates, replaced, module):
    """Locate a missing edge at its lexical owner, including indirect accessors."""
    aliases, origins = _reference_aliases(tree, path, modules)
    lines = {fn["line"]: (path, fn["name"]) for key in ("functions", "nested_functions")
             for fn in data.get(key, ())}
    lines.update({fn["line"]: (path, f"{cls['name']}.{fn['name']}")
                  for cls in data.get("classes", ()) for fn in cls.get("methods", ())})

    def unknown(owner):
        if owner is None:
            dispatch.uncertain_paths.add(path)
        else:
            dispatch.uncertain_owners.add(owner)

    def mutation(receiver, member, owner):
        reference = _dotted(receiver)
        while reference and reference not in origins:
            reference = reference.rpartition(".")[0]
        for provider in origins.get(reference, ()):
            for symbol in candidates.get(provider, ()):
                if member is None or symbol.rsplit(".", 1)[-1] == member:
                    replaced.add((provider, symbol))
                    if owner:
                        unknown(owner)

    def operations(expr):
        if isinstance(expr.func, ast.Name):
            return aliases.get(expr.func.id, ())
        if isinstance(expr.func, ast.Attribute):
            return (expr.func.attr,)
        return ()

    pending: list[tuple[ast.AST, Owner | None, set[str]]] = [
        (tree, None, _module_names(module, path, data, modules)),
    ]
    namespace_reads = set()
    while pending:
        expr, owner, names = pending.pop()
        if isinstance(expr, _FUNCTION):
            owner = lines.get(expr.lineno, owner)
            names = names - _parameters(expr.args) - _scope_names(expr.body).bound
        elif isinstance(expr, ast.ClassDef):
            names = names - _scope_names(expr.body).bound
        elif isinstance(expr, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            names = set()
        pending.extend((child, owner, names) for child in ast.iter_child_nodes(expr))
        if isinstance(expr, ast.Attribute):
            if (expr.attr in properties and expr not in seen
                    and not (isinstance(expr.value, ast.Name) and expr.value.id in names)):
                unknown(owner)
            if isinstance(expr.ctx, (ast.Store, ast.Del)):
                mutation(expr.value, expr.attr, owner)
        if isinstance(expr, ast.Subscript):
            member = expr.slice.value if isinstance(expr.slice, ast.Constant) else None
            namespace = expr.value
            receiver = None
            if isinstance(namespace, ast.Attribute) and namespace.attr == "__dict__":
                receiver = namespace.value
            if isinstance(namespace, ast.Call) and "vars" in operations(namespace) and namespace.args:
                receiver = namespace.args[0]
                namespace_reads.add(namespace)
            if receiver is not None:
                if properties and (member is None or member in properties):
                    unknown(owner)
                if isinstance(expr.ctx, (ast.Store, ast.Del)):
                    mutation(receiver, member, owner)
        if not isinstance(expr, ast.Call):
            continue
        for name in operations(expr):
            if name not in _BUILTIN_ACCESS or not expr.args:
                continue
            if name == "vars":
                if properties and expr not in namespace_reads:
                    unknown(owner)
                continue
            arguments = expr.args if name == "attrgetter" else expr.args[1:2]
            for arg in arguments:
                member = arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else None
                if properties and (member is None or not properties.isdisjoint(member.split("."))):
                    unknown(owner)
                if name in {"setattr", "delattr"}:
                    mutation(expr.args[0], member, owner)


def _invalidate(dispatch, inventory, replaced):
    if not replaced:
        return
    for target in replaced:
        dispatch.implementations.pop(target, None)
        dispatch.signatures.pop(target, None)
        dispatch.uncertain_owners.add(target)
    # Preserve the original resolver's candidate set. It follows qualified
    # imports and reexports even when the caller uses a different local name.
    from .extraction_service import resolve_call_edges
    for edge in resolve_call_edges(inventory):
        if any((row["file"], row["symbol"]) in replaced
               for row in (edge["to"], *edge.get("candidates", ()))):
            dispatch.uncertain_owners.add((edge["from"]["file"], edge["from"]["symbol"]))


def build_dispatch(source: DriftSource, inventory: dict) -> Dispatch:
    """Narrow duplicate groups only against verified selected Python bytes."""
    dispatch = Dispatch()
    snapshot = source.snapshot
    if source.inventory.source_snapshot is not snapshot or inventory != source.inventory.inventory:
        return dispatch
    paths = snapshot.language_paths("python")
    modules = PythonModuleIndex.build({path: inventory.get(path, {}) for path in paths})
    properties = set()
    inherited = set()
    candidates = defaultdict(set)
    replaced = set()
    for path in paths:
        data = inventory.get(path, {})
        names = Counter(fn["name"] for key in ("functions", "nested_functions") for fn in data.get(key, ()))
        candidates[path].update(name for name, count in names.items() if count > 1)
        bindings = data.get("python_bindings", {})
        for cls in data.get("classes", ()):
            methods = cls.get("methods", ())
            names = Counter(fn["name"] for fn in methods)
            for fn in methods:
                decorators = fn.get("decorators", ())
                descriptor = any(d.rsplit(".", 1)[-1] == "property"
                                 or bindings.get(d, {}).get("name") == "property" for d in decorators)
                if descriptor:
                    properties.add(fn["name"])
                    if cls.get("bases"):
                        inherited.add(fn["name"])
                if descriptor or names[fn["name"]] > 1:
                    candidates[path].add(f"{cls['name']}.{fn['name']}")
    if not any(candidates.values()):
        return dispatch
    remaining = 128 << 20
    for path in sorted(paths):
        data = inventory.get(path)
        if not data or data.get("language") != "python":
            continue
        if (path not in source.admission.paths or not source.admission.paths[path].complete
                or not valid_python_constructor_facts(data)):
            dispatch.uncertain_paths.add(path)
            continue
        try:
            content = read_guarded(snapshot.root / path, min(remaining, 4 << 20)).content
            remaining -= len(content)
            if digest(content) != snapshot.captured_content_hashes.get(path):
                dispatch.uncertain_paths.add(path)
                continue
            tree = ast.parse(content.decode("utf-8"))
            module = _scope(tree.body)
            seen = set()
            if candidates[path] or properties and data.get("classes"):
                _collect(dispatch, tree, path, data, modules, seen, module, properties - inherited)
            _scan_references(tree, path, data, modules, properties, seen, dispatch, candidates, replaced, module)
        except (KnowledgeStorageError, ValueError, RecursionError, SyntaxError):
            dispatch.uncertain_paths.add(path)
    _invalidate(dispatch, inventory, replaced)
    return dispatch
