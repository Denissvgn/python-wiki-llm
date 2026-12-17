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
    _definition_expressions, _parameters, _scope_names, import_bindings, valid_python_constructor_facts,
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
    replaced_functions: set[Owner] = field(default_factory=set)
    limits: set[str] = field(default_factory=set)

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


def _direct_attributes(method):
    """Stay in the receiver's scope, including definition-time expressions."""
    pending = [(method, stmt) for stmt in reversed(method.body)]
    while pending:
        parent, node = pending.pop()
        if isinstance(node, ast.Attribute):
            yield node, parent
        if isinstance(node, (*_FUNCTION, ast.Lambda)):
            children = _definition_expressions(node, annotations_eager=False)
        elif isinstance(node, (ast.ClassDef, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            continue
        else:
            children = list(ast.iter_child_nodes(node))
        pending.extend((node, child) for child in reversed(children))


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
        accesses = []
        for attr, parent in _direct_attributes(method):
            if (not isinstance(attr.value, ast.Name)
                    or attr.value.id != receiver or attr.attr not in properties and attr.attr not in ordinary):
                continue
            if (isinstance(attr.ctx, ast.Del) or rebound
                    or (method.decorator_list and method.name not in properties)):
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
_OPAQUE = "?"  # Cannot be confused with a Python identifier.


def _dotted(expr):
    parts = []
    while isinstance(expr, ast.Attribute):
        parts.append(expr.attr)
        expr = expr.value
    if isinstance(expr, ast.Name):
        parts.append(expr.id)
        return ".".join(reversed(parts))
    return ""


def _call_site(call):
    return f"<call:{call.lineno}:{call.col_offset}:{call.end_lineno}:{call.end_col_offset}>"


def _value_references(value):
    """Possible values, retaining the difference between a function and its result."""
    if isinstance(value, (ast.NamedExpr, ast.Starred, ast.Subscript, ast.Await)):
        yield from _value_references(value.value)
    elif isinstance(value, ast.IfExp):
        yield from _value_references(value.body)
        yield from _value_references(value.orelse)
    elif isinstance(value, (ast.Tuple, ast.List, ast.BoolOp, ast.Dict, ast.Set)):
        for item in ast.iter_child_nodes(value):
            yield from _value_references(item)
    elif isinstance(value, ast.Call):
        callee = _call_site(value) if value.args or value.keywords else _dotted(value.func)
        yield callee + "()" if callee else _OPAQUE
    elif isinstance(value, ast.expr):
        yield _dotted(value) or _OPAQUE


def _assignment_references(target, value):
    """Keep matching unpacked positions when known, all possibilities otherwise."""
    sequence = (ast.Tuple, ast.List)
    if isinstance(target, sequence):
        if (isinstance(value, sequence) and len(target.elts) == len(value.elts)
                and not any(isinstance(v, ast.Starred) for v in (*target.elts, *value.elts))):
            for left, right in zip(target.elts, value.elts):
                yield from _assignment_references(left, right)
        else:
            for left in target.elts:
                yield from _assignment_references(left, value)
    elif isinstance(target, ast.Starred):
        yield from _assignment_references(target.value, value)
    elif isinstance(target, ast.Name):
        for reference in _value_references(value):
            # Keep computed results opaque to ordinary call resolution.
            yield target.id, _OPAQUE + "." + reference if reference.endswith("()") else reference


def _forwarded_names(fn):
    """Unchanged parameters and transparent copies in a straight-line helper."""
    if fn.decorator_list or not isinstance(fn.body[-1], ast.Return):
        return set()
    names = _parameters(fn.args)
    for stmt in fn.body[:-1]:
        if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1:
            return set()
        target = stmt.targets[0]
        value = stmt.value
        while isinstance(target, (ast.List, ast.Tuple)) and isinstance(value, (ast.List, ast.Tuple)):
            if len(target.elts) != 1 or len(value.elts) != 1:
                return set()
            target, value = target.elts[0], value.elts[0]
        if not isinstance(target, ast.Name) or not isinstance(value, ast.Name) or value.id not in names:
            return set()
        names.add(target.id)
    return names - _scope_names([fn.body[-1]]).bound


def _reference_aliases(tree, path, modules, origins):
    """Possible aliases are only negative evidence, never authority for a call."""
    budget = 100_000
    defined = _scope_names(tree.body).bound
    for node in ast.walk(tree):
        if isinstance(node, ast.arg):
            defined.add(node.arg)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            defined.add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            defined.update(import_bindings(node))
        elif isinstance(node, ast.Name) and node.id in {"exec", "globals", "locals"}:
            defined.add("*")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    origins[alias.asname or alias.name].update((p, "") for p in modules.candidates(alias.name, path))
            for name, binding in import_bindings(node).items():
                module, member = binding["module"], binding["name"]
                if member in _BUILTIN_ACCESS:
                    origins[name].add((path, member))
                providers = modules.candidates(module, path)
                origins[name].update((p, member) for p in providers)
                if member:
                    child = module + ("" if module.endswith(".") else ".") + member
                    children = modules.candidates(child, path)
                    origins[name].update((p, "") for p in children)
                    providers.update(children)
                if not providers and not any(modules.candidates(m, path) for m in binding.get("modules", ())):
                    origins[name].add((path, _OPAQUE))
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                for name, reference in _assignment_references(target, node.value):
                    budget -= 1
                    if budget < 0:
                        raise ValueError("Alias budget exhausted")
                    # A bare unbound name raises before assignment. Keep all
                    # other alternatives, including unavailable imports and
                    # expressions without a statically identifiable value.
                    if (reference.isidentifier() and reference not in defined and "*" not in defined
                            and reference not in _BUILTIN_ACCESS):
                        continue
                    origins[name].add((path, reference))
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension, ast.withitem)):
            binding = node.optional_vars if isinstance(node, ast.withitem) else node.target
            if binding:
                for item in ast.walk(binding):
                    if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Store):
                        origins[item.id].add((path, _OPAQUE))


def _aliases_for_reference(aliases, symbol):
    """Keep the unwritten suffix when following a receiver or module alias."""
    for target, _ in aliases.get("*", ()):
        yield "*", target, symbol
    if symbol == "*":
        for key, bindings in aliases.items():
            for target, member in bindings:
                yield key, target, member or "*"
        return
    name = symbol.removesuffix(".*")
    while name:
        suffix = symbol[len(name):].lstrip(".")
        for target, member in aliases.get(name, ()):
            yield name, target, ".".join(filter(None, (member, suffix))) or "*"
        name = name.rpartition(".")[0]


@dataclass
class _AliasWalk:
    """One bounded search across selected imports, re-exports and local aliases."""

    origins: dict
    remaining: int = 100_000
    consumers: dict[Owner, set[Owner]] = field(default_factory=lambda: defaultdict(set))
    indirect: dict[str, set[Owner]] = field(default_factory=lambda: defaultdict(set))
    arguments: dict[Owner, set[Owner]] = field(default_factory=lambda: defaultdict(set))
    returns: dict[Owner, set[str]] = field(default_factory=lambda: defaultdict(set))
    direct: dict = field(init=False)

    def __post_init__(self):
        # Computed values are not callable aliases. Index traversable edges
        # once, but retain every opaque alternative for the receiver check.
        self.direct = {}
        for path, aliases in self.origins.items():
            resolved = {}
            for name, edges in aliases.items():
                possible = {(p, s) for p, s in edges if s.partition(".")[0] != _OPAQUE}
                if possible:
                    resolved[name] = possible
                    # A namespace package may have no selected __init__.
                    resolved.setdefault(name.partition(".")[0], set())
            self.direct[path] = resolved

    def charge(self, cost):
        self.remaining -= cost
        if self.remaining < 0:
            raise ValueError("Alias budget exhausted")

    def references(self, path, reference):
        pending = [(path, reference, frozenset())]
        seen = set()
        while pending:
            provider, symbol, via = pending.pop()
            if (provider, symbol, via) in seen:
                continue
            seen.add((provider, symbol, via))
            depth = symbol.count(".")
            self.charge(1)
            if len(via) > 64 or depth > 64:
                raise ValueError("Alias depth exhausted")
            yield provider, symbol
            aliases = self.direct.get(provider, {})
            # Every dotted module import also has a binding for its head.
            # Avoid generating and searching every prefix of an ordinary
            # field chain when no head or wildcard could match.
            if symbol != "*" and "*" not in aliases and symbol.partition(".")[0] not in aliases:
                continue
            self.charge(depth)
            for name, target, member in _aliases_for_reference(aliases, symbol):
                self.charge(1)
                # Expand local assignment aliases once per route, but keep
                # their imports, e.g. import svc as X followed by X = X.Box.
                if target != provider:
                    pending.append((target, member, via))
                elif (provider, name) not in via:
                    pending.append((target, member, via | {(provider, name)}))

    def receiver_complete(self, path, receiver, qualified):
        """Every alternative must end at a selected module or class."""
        pending = [(path, receiver, frozenset())]
        while pending:
            provider, symbol, via = pending.pop()
            self.charge(1 + symbol.count("."))
            if not symbol or symbol.partition(".")[0] == _OPAQUE or len(via) > 64:
                return False
            found = (provider, symbol) in qualified
            for name, target, member in _aliases_for_reference(self.origins.get(provider, {}), symbol):
                self.charge(1)
                if (provider, name) in via:
                    return False
                found = True
                # With no remaining suffix a module alias denotes its own
                # namespace. Do not descend into all of its exports.
                if member != "*":
                    pending.append((target, member, via | {(provider, name)}))
            if not found:
                return False
        return True

    def forwarded_values(self, writers, imports):
        """Join only values on the reverse call occurrences of a possible writer."""
        visited = set(writers)
        pending = list(visited)
        values = set()
        # A computed invocation can supply a writer from this module or
        # one of its imports without spelling the selected callable.
        indirect = defaultdict(set)
        for path in self.indirect:
            for key in imports[path]:
                indirect[key].add(path)
        expanded = set()
        while pending:
            owner = pending.pop()
            values.update(self.arguments.get(owner, ()))
            callers = set(self.consumers.get(owner, ()))
            for path in {owner[0], *indirect[owner], *indirect[owner[0], "*"]} - expanded:
                expanded.add(path)
                callers.update(self.indirect.get(path, ()))
                values.update(self.arguments.get((path, _OPAQUE), ()))
            self.charge(1 + len(callers))
            for caller in callers:
                if caller[1] and caller not in visited:
                    visited.add(caller)
                    pending.append(caller)
        return values

    def supplied_targets(self, values, imports, qualified):
        """Follow values through re-exports and returns, never executing a getter."""
        pending = [(path, value, frozenset()) for path, value in sorted(values)]
        seen = set()
        opaque = set()
        targets = set()
        while pending:
            path, value, via = pending.pop()
            derived = any(name.startswith("<call:") for _, name in via)
            if value == "*" and derived:
                # A helper can return a member of its actual module, even
                # when the helper imports none of that module's providers.
                opaque.add(path)
            if (path, value) in via:
                opaque.add(path)
                continue
            if (path, value, derived) in seen:
                continue
            seen.add((path, value, derived))
            self.charge(1)
            if value == "*":
                # The supplied object is the module itself. Its ordinary
                # imports are not automatically additional receivers.
                targets.add((path, "*"))
                continue
            if path in opaque:
                # Its import closure and local values are included below.
                # Avoid expanding all combinations of same-spelled aliases.
                if (path, value) in qualified:
                    targets.add((path, value))
                continue
            result = value.endswith("()")
            symbol = value.removesuffix("()")
            if symbol.count(".") > 64 or len(via) > 64 or "()" in symbol:
                opaque.add(path)
                continue
            found = False
            if result and (path, symbol) in self.returns:
                outcomes = self.returns[path, symbol]
                self.charge(len(outcomes))
                route = via | {(path, value)}
                pending.extend((path, outcome, route) for outcome in sorted(outcomes))
                found = True
            elif not result and (path, symbol) in qualified:
                targets.add((path, symbol))
                found = True
            aliases = self.origins.get(path, {})
            for name, provider, member in sorted(_aliases_for_reference(aliases, symbol)):
                self.charge(1)
                found = True
                if (path, name) in via:
                    opaque.add(path)
                    continue
                if member.startswith(_OPAQUE + "."):
                    member = member[2:]
                if result and member != "*":
                    member += "()"
                pending.append((provider, member, via | {(path, name)}))
            if not found:
                opaque.add(path)
        # A computed lookup can select a namespace through a re-export.
        # Expand each visible module once, including cycles. Keep this
        # fallback separate from proven module arguments and their decoys.
        expanded = set()
        while opaque:
            path = opaque.pop()
            expanded.add(path)
            local = self.returns.get((path, _OPAQUE), ())
            self.charge(len(imports[path]) + len(local))
            targets.update((path, name) for name in local)
            for provider, member in imports[path]:
                targets.add((provider, member))
                # A module, alias or result-producing function can supply
                # another selected provider. A terminal binding cannot.
                if provider not in expanded and (
                    member == "*" or member in self.origins.get(provider, {}) or (provider, member) in self.returns
                ):
                    opaque.add(provider)
        return targets


def _replacements(walk, mutations, candidates, dispatch):
    """A possible replacement invalidates proof without inventing a target."""
    by_member = defaultdict(set)
    qualified = defaultdict(set)
    imports = defaultdict(set)
    for path, aliases in walk.origins.items():
        for bindings in aliases.values():
            for provider, imported in bindings:
                if provider != path:
                    imports[path].add((provider, imported or "*"))
    for path, symbols in candidates.items():
        for symbol in symbols:
            target = path, symbol
            by_member[symbol.rsplit(".", 1)[-1]].add(target)
            qualified[target].add(target)
            qualified[path, symbol.partition(".")[0]].add(target)
            qualified[path, "*"].add(target)
    replaced = set()
    writers = set()
    local_values = set()
    for path, reference, owner in mutations:
        targets = set()
        for provider, symbol in walk.references(path, reference):
            options = qualified.get((provider, symbol.removesuffix(".*")), ())
            walk.charge(len(options))
            targets.update(options)
        receiver, _, member = reference.rpartition(".")
        if not walk.receiver_complete(path, receiver, qualified):
            # A parameter, container lookup or computed receiver can hide an
            # otherwise selected target. A matching member is sufficient to
            # lose certainty, never to prove a new call edge.
            if member != "*":
                targets.update(by_member.get(member, ()))
            else:
                # An opaque namespace can belong to a selected import even
                # when the writer itself declares no callable candidates.
                possible = {(path, "*"), *imports[path]}
                # Defaults and computed receivers need no caller to pass
                # them explicitly. They can still denote re-exported values.
                local_values.add((path, receiver or _OPAQUE))
                if owner:
                    writers.add(owner)
                for key in possible:
                    targets.update(qualified.get(key, ()))
                if not targets:
                    dispatch.uncertain_paths.add(path)
            walk.charge(len(targets))
        if targets:
            replaced.update(targets)
            if owner:
                dispatch.uncertain_owners.add(owner)
    # Do not stop at an intermediate caller that merely forwards a parameter.
    # Share the reverse walk and charge each importing scope only once.
    values = walk.forwarded_values(writers, imports)
    values.update(local_values)
    for key in walk.supplied_targets(values, imports, qualified):
        options = qualified.get(key, ())
        walk.charge(len(options))
        replaced.update(options)
    return replaced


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


def _import_receivers(body, path, modules):
    """A later namespace write may invalidate a module's *final* binding.

    At the first lookup after a direct import the receiver can still be
    proven. Do not extend this proof past an intervening operation.
    """
    imports = set()
    receivers = set()
    for stmt in body:
        if isinstance(stmt, ast.Import):
            for name, binding in import_bindings(stmt).items():
                imports.discard(name)
                if len(modules.candidates(binding["module"], path)) == 1:
                    imports.add(name)
            continue
        if isinstance(stmt, (ast.Assign, ast.Expr)):
            value = stmt.value
            if isinstance(value, ast.Attribute):
                receiver = value.value
            elif isinstance(value, ast.Call) and value.args and isinstance(value.func, ast.Name):
                receiver = value.args[0]
            else:
                receiver = None
            if isinstance(receiver, ast.Name) and receiver.id in imports:
                receivers.add(receiver)
        imports.clear()
    return receivers


@dataclass(frozen=True)
class _PossibleAccess:
    """Only keep the facts needed after all selected aliases have been scanned."""

    owner: Owner | None
    receiver: str
    module: bool
    member: str | None
    attrgetter: bool
    subscript: tuple[str | None, bool] | None
    arguments: tuple[str, ...]


def _literal_name(expr):
    return expr.value if isinstance(expr, ast.Constant) and isinstance(expr.value, str) else None


def _descriptor(properties, member):
    return bool(properties) and (member is None or not properties.isdisjoint(member.split(".")))


def _reflective_accesses(walk, calls, properties, dispatch, mutations, candidates):
    """Resolve possible operations after scanning, independent of file order."""
    # Prefix substitution preserves the last component unless that name
    # itself is an alias. Skip only names that can reach neither a selected
    # callable nor an accessor, even through a chain of renamed imports.
    endpoints = set(_BUILTIN_ACCESS)
    # An unaliased call can only forward a namespace if its definition
    # contains another call or the write itself. Index possible callers
    # before walking their incoming edges, including nested definitions.
    forwarding = {owner for _, _, owner in mutations if owner}
    forwarding.update(site.owner for sites in calls.values() for site in sites if site.owner)
    endpoints.update(symbol.rsplit(".", 1)[-1] for _, symbol in forwarding)
    for symbols in (*walk.origins.values(), *candidates.values()):
        endpoints.update(name.rsplit(".", 1)[-1] for name in symbols)
    for (path, reference), sites in calls.items():
        callers = {site.owner or (path, "") for site in sites}
        arguments = {(path, value) for site in sites for value in site.arguments}
        if reference == _OPAQUE:
            walk.indirect[path].update(callers)
            walk.arguments[path, reference].update(arguments)
            continue
        if reference.rsplit(".", 1)[-1] not in endpoints:
            continue
        aliases = walk.direct.get(path, {})
        if (reference.partition(".")[0] not in aliases and "*" not in aliases
                and (path, reference) not in forwarding and reference.rsplit(".", 1)[-1] not in _BUILTIN_ACCESS):
            continue
        operations = set()
        for provider, symbol in walk.references(path, reference):
            walk.consumers[provider, symbol].update(callers)
            walk.arguments[provider, symbol].update(arguments)
            name = symbol.rsplit(".", 1)[-1]
            if name in _BUILTIN_ACCESS:
                operations.add(name)
            if provider not in walk.origins:
                operations.update(_BUILTIN_ACCESS)
        for name in operations:
            for site in sites:
                member = site.member
                write = name in {"setattr", "delattr"}
                namespace = name == "vars" or name == "getattr" and member == "__dict__"
                if namespace:
                    # A namespace handed to another expression can be updated
                    # through an alias, bound dict method or arbitrary callee.
                    member, write = site.subscript or (None, True)
                if write:
                    mutations.add((path, site.receiver + "." + (member or "*"), site.owner))
                descriptor = site.attrgetter if name == "attrgetter" else _descriptor(properties, member)
                if namespace and site.module:
                    descriptor = False
                if descriptor:
                    if site.owner:
                        dispatch.uncertain_owners.add(site.owner)
                    else:
                        dispatch.uncertain_paths.add(path)


def _scan_references(tree, path, data, modules, properties, seen, dispatch, origins, mutations, module, calls,
                     returns):
    """Locate a missing edge at its lexical owner, including indirect accessors."""
    _reference_aliases(tree, path, modules, origins[path])
    imported = _import_receivers(tree.body, path, modules)
    lines = {fn["line"]: (path, fn["name"]) for key in ("functions", "nested_functions")
             for fn in data.get(key, ())}
    lines.update({fn["line"]: (path, f"{cls['name']}.{fn['name']}")
                  for cls in data.get("classes", ()) for fn in cls.get("methods", ())})

    def unknown(owner):
        if owner is None:
            dispatch.uncertain_paths.add(path)
        else:
            dispatch.uncertain_owners.add(owner)

    # Do not let a local parameter borrow a same-named import. Only an
    # unshadowed instance receiver supplies its own class as a destination.
    receivers = {}
    method_names = {name for _, name in lines.values()}
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for method in cls.body:
            if isinstance(method, _FUNCTION) and not method.decorator_list:
                args = method.args.posonlyargs + method.args.args
                if args and args[0].arg not in _scope_names(method.body).bound:
                    receivers[method] = args[0].arg, cls.name

    def receiver_name(expr):
        while isinstance(expr, ast.Subscript):
            expr = expr.value
        reference = _dotted(expr)
        if reference.partition(".")[0] in parameters:
            return ""
        return reference

    def mutation(receiver, member, owner):
        reference = receiver_name(receiver)
        mutations.add((path, reference + "." + (member if isinstance(member, str) else "*"), owner))

    pending: list[tuple[ast.AST, Owner | None, set[str], tuple[str, str] | None, set[str]]] = [
        (tree, None, _module_names(module, path, data, modules), None, set()),
    ]
    namespace_uses = {}
    defaults = defaultdict(set)
    forwarded = {fn.body[-1]: _forwarded_names(fn) for fn in tree.body if isinstance(fn, _FUNCTION)}
    # Include local declarations that escape as values in the per-file
    # fallback. A plain invocation does not expose its callee's namespace.
    local_names = {name.partition(".")[0] for name in method_names}
    invoked = set()
    copied = {}
    while pending:
        expr, owner, names, instance, parameters = pending.pop()
        if isinstance(expr, (ast.Return, ast.Yield, ast.YieldFrom)) and owner:
            actuals = forwarded.get(expr, ()) if isinstance(expr, ast.Return) else ()
            if actuals:
                for child in ast.walk(expr):
                    if isinstance(child, ast.Call):
                        copied[child] = actuals
            for value in _value_references(expr.value):
                if value not in actuals:
                    returns[owner].add(value)
                if value in actuals or value.partition(".")[0] in parameters:
                    returns[owner].update(defaults[owner])
        if parameters and isinstance(expr, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            # The file-wide may-alias index can see an unrelated import with
            # this name. A lexical parameter is an additional opaque source,
            # even when it reaches the write through several assignments.
            targets = expr.targets if isinstance(expr, ast.Assign) else [expr.target]
            for target in targets:
                for alias, value in _assignment_references(target, expr.value):
                    if value.partition(".")[0] in parameters:
                        origins[path][alias].add((path, _OPAQUE))
        if isinstance(expr, (*_FUNCTION, ast.Lambda)):
            # Defaults and decorators run before binding the new parameters.
            # A captured nested body has its own owner. If the extractor
            # omitted it, an unproved access still qualifies the parent.
            expressions = _definition_expressions(expr)
            pending.extend((child, owner, names, instance, parameters) for child in expressions)
            nested = parameters | _parameters(expr.args)
            if isinstance(expr, ast.Lambda):
                pending.append((expr.body, owner, set(), None, nested))
            else:
                # The public call census skips nested definitions entirely,
                # including decorator invocation and calls in defaults.
                if owner and (expr.decorator_list or any(
                    isinstance(node, ast.Call) for value in expressions for node in ast.walk(value)
                )):
                    unknown(owner)
                body_owner = lines.get(expr.lineno, owner)
                for default in (*expr.args.defaults, *expr.args.kw_defaults):
                    defaults[body_owner].update(_value_references(default))
                scope = _scope_names(expr.body)
                nested.update((scope.bound & module.keys()) - scope.globals)
                local = names - nested - scope.bound
                pending.extend((child, body_owner, local, receivers.get(expr), nested) for child in expr.body)
            continue
        elif isinstance(expr, ast.ClassDef):
            names = names - _scope_names(expr.body).bound
        elif isinstance(expr, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            names = set()
        pending.extend((child, owner, names, instance, parameters) for child in ast.iter_child_nodes(expr))
        if isinstance(expr, ast.Call):
            invoked.add(expr.func)
        if isinstance(expr, ast.Name) and isinstance(expr.ctx, ast.Load) and expr not in invoked and expr.id in local_names:
            returns[path, _OPAQUE].add(expr.id)
        if isinstance(expr, ast.Attribute):
            if (expr.attr in properties and expr not in seen
                    and not (isinstance(expr.value, ast.Name) and expr.value.id in names)):
                unknown(owner)
            if isinstance(expr.ctx, (ast.Store, ast.Del)) and expr not in seen:
                if instance and isinstance(expr.value, ast.Name) and expr.value.id == instance[0]:
                    if f"{instance[1]}.{expr.attr}" in method_names:
                        mutations.add((path, f"{instance[1]}.{expr.attr}", owner))
                else:
                    mutation(expr.value, expr.attr, owner)
            if expr.attr == "__dict__":
                member, write = namespace_uses.get(expr, (None, True))
                if write:
                    mutation(expr.value, member, owner)
                if expr.value not in imported and _dotted(expr.value) not in names and _descriptor(properties, member):
                    unknown(owner)
        if isinstance(expr, ast.Subscript):
            namespace_uses[expr.value] = _literal_name(expr.slice), isinstance(expr.ctx, (ast.Store, ast.Del))
        if isinstance(expr, ast.Call) and (expr.args or expr.keywords):
            arguments = tuple(value for arg in (*expr.args, *(k.value for k in expr.keywords))
                              for value in _value_references(arg))
            # A selected helper can return any of its arguments through a
            # local alias, unpacking, nested call or opaque expression. Keep
            # actuals with this occurrence, not every invocation of that
            # callable. Expand them only when its result reaches a writer.
            site = returns[path, _call_site(expr)]
            reference = _dotted(expr.func)
            site.add(reference + "()" if reference else _OPAQUE)
            for value in arguments:
                if value in copied.get(expr, ()):
                    site.update(defaults[owner])
                else:
                    site.add(value)
            if expr.args and isinstance(expr.func, ast.Attribute) and expr.func.attr == "setdefault":
                # This operation cannot replace an existing declaration.
                namespace_uses[expr.func.value] = _literal_name(expr.args[0]), False
            if not reference and isinstance(expr.func, ast.Attribute):
                reference = expr.func.attr
            if not reference or reference in parameters:
                calls[path, _OPAQUE].add(_PossibleAccess(owner, "", False, None, False, None, arguments))
            if reference:
                if not expr.args:
                    # Preserve keyword-only uses when joining callers to
                    # possible writer imports. No positional accessor here.
                    calls[path, reference].add(_PossibleAccess(owner, "", False, None, False, None, arguments))
                    continue
                receiver = receiver_name(expr.args[0])
                calls[path, reference].add(_PossibleAccess(
                    owner, receiver, receiver in names or expr.args[0] in imported,
                    _literal_name(expr.args[1]) if len(expr.args) > 1 else None,
                    any(_descriptor(properties, _literal_name(arg)) for arg in expr.args), namespace_uses.get(expr),
                    arguments,
                ))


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
            caller = edge["from"]["file"], edge["from"]["symbol"]
            dispatch.uncertain_owners.add(caller)
            dispatch.replaced_functions.discard(caller)


def _missing_writer_targets(source, inventory, missing, modules, ordinary):
    """Retain every entry and internal target, including implicit console roots.

    Captured imports can additionally expose a directly supplied root even
    when that callable has neither an incoming call nor an entry declaration.
    """
    from .drift_reachability import _selected_entry_owners
    from .extraction_service import resolve_call_edges

    entries = _selected_entry_owners(source)
    if entries is None:
        return ordinary
    reachable = {(row["file"], row["symbol"]) for edge in resolve_call_edges(inventory)
                 for row in (edge["to"], *edge.get("candidates", ()))}
    providers = set()
    for path in missing:
        data = inventory.get(path)
        if not data or not source.admission.complete:
            return ordinary
        for item in data.get("imports", ()):
            module = item["module"]
            providers.update(modules.candidates(module, path))
            if item.get("type") == "from":
                child = module + ("" if module.endswith(".") else ".") + item["name"]
                providers.update(modules.candidates(child, path))
    return entries | reachable | {owner for owner in ordinary if owner[0] in providers}


def build_dispatch(source: DriftSource, inventory: dict) -> Dispatch:
    """Narrow duplicate groups only against verified selected Python bytes."""
    dispatch = Dispatch()
    snapshot = source.snapshot
    paths = snapshot.language_paths("python")
    if source.inventory.source_snapshot is not snapshot or inventory != source.inventory.inventory:
        dispatch.uncertain_paths.update(paths)
        return dispatch
    modules = PythonModuleIndex.build({path: inventory.get(path, {}) for path in paths})
    properties = set()
    inherited = set()
    candidates = defaultdict(set)
    origins = defaultdict(lambda: defaultdict(set))
    mutations = set()
    calls = defaultdict(set)
    returns = defaultdict(set)
    ordinary = set()
    for path in paths:
        data = inventory.get(path, {})
        names = Counter(fn["name"] for key in ("functions", "nested_functions") for fn in data.get(key, ()))
        candidates[path].update(name for name, count in names.items() if count > 1)
        candidates[path].update(fn["name"] for fn in data.get("functions", ()))
        ordinary.update((path, fn["name"]) for fn in data.get("functions", ()) if names[fn["name"]] == 1)
        bindings = data.get("python_bindings", {})
        for cls in data.get("classes", ()):
            methods = cls.get("methods", ())
            for fn in methods:
                decorators = fn.get("decorators", ())
                descriptor = any(d.rsplit(".", 1)[-1] == "property"
                                 or bindings.get(d, {}).get("name") == "property" for d in decorators)
                if descriptor:
                    properties.add(fn["name"])
                    if cls.get("bases"):
                        inherited.add(fn["name"])
                candidates[path].add(f"{cls['name']}.{fn['name']}")
    remaining = 128 << 20
    scanned = set()
    for path in sorted(paths):
        # A selected file with no declarations can still replace a provider.
        # Verify and scan its bytes independently of record eligibility.
        try:
            content = read_guarded(snapshot.root / path, min(remaining, 4 << 20)).content
            remaining -= len(content)
            if digest(content) != snapshot.captured_content_hashes.get(path):
                raise ValueError("Selected Python source changed")
            try:
                text = content.decode("utf-8")
            except UnicodeDecodeError:
                text = content.decode("cp1252")
            tree = ast.parse(text)
            module = _scope(tree.body)
            seen = set()
            data = inventory.get(path)
            if not data:
                data = {"python_bindings": {}}
            elif (data.get("language") != "python" or path not in source.admission.paths
                  or not source.admission.paths[path].complete or not valid_python_constructor_facts(data)):
                dispatch.uncertain_paths.add(path)
                data = {"python_bindings": {}}
            elif candidates[path] or properties and data.get("classes"):
                _collect(dispatch, tree, path, data, modules, seen, module, properties - inherited)
            _scan_references(tree, path, data, modules, properties, seen, dispatch, origins, mutations, module, calls,
                             returns)
            scanned.add(path)
        except (KnowledgeStorageError, OSError, ValueError, RecursionError, SyntaxError) as exc:
            if isinstance(exc, KnowledgeStorageError) and exc.code == "storage-limit":
                cap = "4 MiB per file" if remaining >= 4 << 20 else "128 MiB cumulative"
                dispatch.limits.add(f"Dispatch source read limit ({cap})")
            dispatch.uncertain_paths.add(path)
    try:
        walk = _AliasWalk(origins, returns=returns)
        _reflective_accesses(walk, calls, properties, dispatch, mutations, candidates)
        replaced = _replacements(walk, mutations, candidates, dispatch)
    except ValueError as exc:
        dispatch.limits.add(str(exc))
        dispatch.uncertain_paths.update(paths)
        scanned.clear()
        replaced = set()
    if scanned != set(paths):
        # Missing mutation evidence defeats negative proofs for all candidate
        # providers. Ordinary calls outside those groups remain independent.
        referenced = _missing_writer_targets(source, inventory, set(paths) - scanned, modules, ordinary)
        replaced.update((p, s) for p, values in candidates.items() for s in values
                        if (p, s) not in ordinary or (p, s) in referenced
                        or s in inventory[p].get("all_exports", ()))
    dispatch.replaced_functions = (replaced & ordinary) - dispatch.uncertain_owners
    _invalidate(dispatch, inventory, replaced)
    return dispatch
