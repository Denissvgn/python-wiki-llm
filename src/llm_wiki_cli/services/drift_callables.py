"""Private, source-bound evidence for Python calls without a function record.

Construction is split into local synthetic operations and *required* delegates.
A delegate is a graph edge, not evidence that the callee was evaluated. An
unproven class or guard has no entry and must remain unknown at the use site.
"""

from __future__ import annotations

import ast
import builtins
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from types import SimpleNamespace

from ..extractors.python_bindings import _scope_names, import_bindings, valid_python_constructor_facts
from ..extractors.python_extractor import (
    _extract_data_effects, _extract_import_aliases, _extract_module_globals, _is_main_guard,
)
from .drift_snapshots import DriftEndpoint
from .python_imports import PythonModuleIndex
from .python_stdlib import python_stdlib_module_names
from .source_snapshot import _sha256_bytes

Owner = tuple[str, str]


@dataclass(frozen=True)
class CallableProof:
    kind: str
    line: int
    delegates: tuple[Owner, ...]
    effects: dict[str, list[dict]]


class _Unknown(ValueError):
    """No static proof for this declaration."""


def _require(condition):
    if not condition:
        raise _Unknown()


def _record(rows, node):
    matches = [row for row in rows if row["name"] == node.name]
    _require(len(matches) == 1 and matches[0]["line"] == node.lineno)
    return matches[0]


def _plain_function(node):
    return (isinstance(node, ast.FunctionDef) and not node.decorator_list
            and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(node)))


_EXCEPTIONS = {f"builtins.{name}" for name, value in vars(builtins).items()
               if isinstance(value, type) and issubclass(value, BaseException)}
_FACTORIES = {f"builtins.{name}" for name in
              ("tuple", "dict", "list", "set", "frozenset", "int", "float", "bool", "str", "bytes", "object")}
_STANDARD = {"enum", "dataclasses", "builtins", "typing", "collections", "collections.abc", "functools",
             "types", "ast", "pathlib", "threading"}
_DISPATCH = {"__new__", "__getattr__", "__getattribute__", "__setattr__", "__delattr__",
             "__init_subclass__", "__class__", "__bases__", "__annotations__", "__classcell__"}
_CONSTRUCTOR_WRITES = (_DISPATCH - {"__class__", "__annotations__"}) | {
    "__init__", "__post_init__", "__call__", "_missing_",
}
_SETTERS = {"setattr", "delattr", "__setattr__", "__delattr__"}


def _reference(expr):
    parts = []
    while isinstance(expr, ast.Attribute):
        parts.append(expr.attr)
        expr = expr.value
    return (expr.id, *reversed(parts)) if isinstance(expr, ast.Name) else ()


_RESULT = "()"  # Not a legal Python identifier.
_PRODUCERS = (ast.FunctionDef, ast.AsyncFunctionDef)
_ITERATION = {"builtins.next", "builtins.iter", "builtins.anext", "builtins.aiter"}
_IMPLICIT = "<implicit>"
_MEMBERS = "<members>"
_ACCESS = "<attribute>"
_ATTRIBUTE_HOOKS = {"__getattr__", "__getattribute__"}


def _arguments(expr):
    """Ordinary names used to track potentially aliased call targets."""
    if isinstance(expr, (ast.Name, ast.Attribute)):
        ref = _reference(expr)
        if ref:
            yield ref
    elif isinstance(expr, (ast.NamedExpr, ast.Starred, ast.Subscript)):
        yield from _arguments(expr.value)
    elif isinstance(expr, ast.IfExp):
        yield from _arguments(expr.body)
        yield from _arguments(expr.orelse)
    elif isinstance(expr, (ast.List, ast.Tuple, ast.Set, ast.Dict, ast.BoolOp)):
        for value in ast.iter_child_nodes(expr):
            yield from _arguments(value)


_VARARGS = "*args"
_VARKW = "**kwargs"
_KEYWORDS = "**"


def _parameter_slots(args):
    """Yield each formal once, its accepted call slots and its possible default."""
    positional = args.posonlyargs + args.args
    defaults = [None] * (len(positional) - len(args.defaults)) + args.defaults
    for i, (arg, default) in enumerate(zip(positional, defaults)):
        slots = (i,) if i < len(args.posonlyargs) else (i, arg.arg, _KEYWORDS)
        yield arg, slots, default
    if args.vararg:
        yield args.vararg, (_VARARGS,), None
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        yield arg, (arg.arg, _KEYWORDS), default
    if args.kwarg:
        yield args.kwarg, (_VARKW, _KEYWORDS), None


def _candidate_slots(bindings, fn, slot):
    """An unpacked positional argument can fill any remaining positional slot."""
    if isinstance(slot, tuple):
        first, = slot
        while (fn, first) in bindings:
            yield first
            first += 1
        yield _VARARGS
    elif (fn, slot) in bindings:
        yield slot
    else:
        yield _VARARGS if isinstance(slot, int) else _VARKW


class _ValueScope(set[str]):
    """Potentially shadowed names, with separate identities for comprehension targets."""

    def __init__(self, tree, module):
        super().__init__()
        self.locals = {}
        self.deferred = defaultdict(set)
        self.parameters = defaultdict(set)
        self.packed = set()
        self.defaults = {}
        # A formal is a node in the value graph, not a string shared with
        # unrelated functions. Return paths and relay arguments can therefore
        # join through ordinary aliases, including recursive calls.
        methods = {method for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
                   for method in cls.body if isinstance(method, _PRODUCERS)}
        named = {n.name for n in ast.walk(tree) if isinstance(n, (*_PRODUCERS, ast.ClassDef))}
        self.providers = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                named.update(import_bindings(node))
                for name, binding in import_bindings(node).items():
                    if not module or module.modules.candidates(binding["module"], module.path):
                        self.providers.add(name)
            elif isinstance(node, (ast.MatchAs, ast.MatchStar, ast.ExceptHandler)) and node.name:
                named.add(node.name)
            elif isinstance(node, ast.MatchMapping) and node.rest:
                named.add(node.rest)
        for fn in ast.walk(tree):
            if isinstance(fn, _PRODUCERS) and fn not in methods:
                args = fn.args
                scope = _scope_names(fn.body)
                bound = {name: f"<local {fn.lineno}>{name}"
                         for name in scope.bound - named - scope.globals - scope.nonlocals}
                for arg, slots, default in _parameter_slots(args):
                    key = f"<arg {arg.lineno},{arg.col_offset}>{arg.arg}"
                    bound[arg.arg] = key
                    for slot in slots:
                        self.parameters[fn.name, slot].add((key,))
                    if arg is args.vararg or arg is args.kwarg:
                        self.packed.add(key)
                    if default is not None:
                        self.defaults[key] = default
                for statement in fn.body:
                    self._bind(statement, bound)
        # Outer expressions are visited before inner ones. Nested bindings
        # replace only their own uses, never the outer iterable expression.
        for expr in ast.walk(tree):
            if not isinstance(expr, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
                continue
            bound = {}
            for generator in expr.generators:
                self._bind(generator.iter, bound)
                for target in _unpacked(generator.target):
                    if isinstance(target, ast.Name):
                        bound[target.id] = f"<{target.lineno},{target.col_offset}>{target.id}"
                        self.locals[target] = bound[target.id]
                for condition in generator.ifs:
                    self._bind(condition, bound)
            for value in (expr.key, expr.value) if isinstance(expr, ast.DictComp) else (expr.elt,):
                self._bind(value, bound)

        # Retain selected instance sources when an opaque selector obscures
        # the member read. Include aliases without making the constructor
        # itself an exposure of the class object.
        dependents = defaultdict(set)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) and node.value:
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in targets:
                    for part in _unpacked(target):
                        if isinstance(part, ast.Name):
                            for value in ast.walk(node.value):
                                if isinstance(value, ast.Name) and isinstance(value.ctx, ast.Load):
                                    dependents[self.locals.get(value, value.id)].add(self.locals.get(part, part.id))
        for names in (self.packed, self.providers):
            pending = list(names)
            while pending:
                new = dependents[pending.pop()] - names
                names.update(new)
                pending.extend(new)

    def _bind(self, value, bound):
        if bound:
            for node in ast.walk(value):
                if isinstance(node, ast.Name) and node.id in bound:
                    self.locals[node] = bound[node.id]


def _lambda_name(node):
    return f"<lambda {node.lineno},{node.col_offset}>"


def _values(expr, module, shadow):
    """Possible class-bearing value paths, including inputs to opaque operations.

    Keep a call step distinct from its callee. A container or unsupported
    operation may expose any constituent, even through a subsequent method.
    """
    if (expr is None or isinstance(expr, (ast.Constant, ast.JoinedStr))
            or isinstance(expr, ast.UnaryOp) and isinstance(expr.op, ast.Not)
            or isinstance(expr, ast.Compare) and all(isinstance(op, (ast.Is, ast.IsNot, ast.In, ast.NotIn))
                                                    for op in expr.ops)):
        return
    if isinstance(expr, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
        yield from _values(expr.elt, module, shadow)
        return
    if isinstance(expr, ast.DictComp):
        yield from _values(expr.key, module, shadow)
        yield from _values(expr.value, module, shadow)
        return
    if isinstance(expr, ast.Lambda):
        yield (_lambda_name(expr),)
        return
    if isinstance(expr, ast.Name):
        yield (shadow.locals.get(expr, expr.id),)
        return
    if isinstance(expr, ast.Attribute):
        for ref in _values(expr.value, module, shadow):
            yield (*ref, expr.attr)
        return
    # Module namespaces and their aliases can expose any selected member.
    namespace = member = None
    if isinstance(expr, ast.Subscript):
        namespace, member = expr.value, expr.slice
    elif (isinstance(expr, ast.Call) and isinstance(expr.func, ast.Attribute)
          and expr.func.attr == "get" and len(expr.args) == 1):
        namespace, member = expr.func.value, expr.args[0]
    if isinstance(namespace, ast.Attribute) and namespace.attr == "__dict__":
        namespace = namespace.value
    elif isinstance(namespace, ast.Call) and module and len(namespace.args) == 1:
        try:
            namespace = namespace.args[0] if module.resolve(namespace.func, shadow) == "builtins.vars" else None
        except _Unknown:
            namespace = None
    else:
        namespace = None
    if namespace:
        for ref in _values(namespace, module, shadow):
            yield (*ref, member.value if isinstance(member, ast.Constant) and isinstance(member.value, str) else "*")
        return
    if isinstance(expr, ast.Call):
        target = None
        if module:
            try:
                target = module.resolve(expr.func, shadow)
            except _Unknown:
                pass
        if target in {"builtins.isinstance", "builtins.issubclass"}:
            return
        if target == "builtins.type" and len(expr.args) == 1:
            for ref in _values(expr.args[0], module, shadow):
                yield (*ref, "__class__")
            return
        if target == "builtins.getattr" and len(expr.args) >= 2:
            member = expr.args[1]
            for ref in _values(expr.args[0], module, shadow):
                yield (*ref, member.value if isinstance(member, ast.Constant) and isinstance(member.value, str) else "*")
            for default in expr.args[2:]:
                yield from _values(default, module, shadow)
            return
        for ref in _values(expr.func, module, shadow):
            yield (*ref, _RESULT)
        if target == "functools.partial" and expr.args:
            # A bound constructor remains a callable, not the class itself.
            key = f"<partial {expr.lineno},{expr.col_offset}>"
            for ref in _values(expr.args[0], module, shadow):
                shadow.deferred[key, _RESULT].add((*ref, _RESULT))
            yield (key,)
        if target in {"builtins.classmethod", "builtins.staticmethod"} and expr.args:
            yield from _values(expr.args[0], module, shadow)
        if target is None:
            # Unknown selection through a callback can expose the same
            # members as a direct read of a supplied receiver.
            for arg in (*expr.args, *(kw.value for kw in expr.keywords)):
                for ref in _values(arg, module, shadow):
                    formal = isinstance(expr.func, ast.Name) and ref[0].startswith("<arg ")
                    if _MEMBERS not in ref and (formal or ref[0] in shadow.providers or ref[0] in shadow.packed):
                        yield (*ref, _MEMBERS)
            if isinstance(expr.func, ast.Attribute):
                for ref in _values(expr.func.value, module, shadow):
                    if ref[0] in shadow.packed:
                        yield ref
        if not isinstance(expr.func, (ast.Name, ast.Attribute, ast.Lambda)):
            # An opaque selection may return a member of its input, even
            # when no visible attribute syntax names it at the call site.
            for arg in (*expr.args, *(kw.value for kw in expr.keywords)):
                for ref in _values(arg, module, shadow):
                    yield (*ref, "*")
        # Ordinary arguments already have their own escape check at this
        # call. Also follow inputs to calls exempted from that check.
        if target in _ITERATION or target in {"builtins.tuple", "builtins.vars"}:
            for arg in expr.args:
                yield from _values(arg, module, shadow)
        if ((target == "builtins.iter" and len(expr.args) == 2)
                or (target in {"builtins.map", "builtins.property"} and expr.args)):
            for ref in _values(expr.args[0], module, shadow):
                yield (*ref, _RESULT)
        return
    if isinstance(expr, ast.Yield):
        # The yielded value leaves via the producer. This expression itself
        # receives a value supplied by send(), checked at the sending call.
        return
    if isinstance(expr, (ast.NamedExpr, ast.Starred, ast.Subscript, ast.Await, ast.YieldFrom)):
        yield from _values(expr.value, module, shadow)
    elif isinstance(expr, ast.IfExp):
        yield from _values(expr.body, module, shadow)
        yield from _values(expr.orelse, module, shadow)
    else:
        for value in ast.iter_child_nodes(expr):
            yield from _values(value, module, shadow)


def _produced_values(fn, module, shadow):
    """Include every value a caller could obtain by calling, iterating or awaiting.

    Follow nested expressions even when the enclosing result is inert. A
    yield inside a comparison, for example, is independently observable.
    Nested declarations evaluate their defaults here but own their bodies.
    """
    pending: list[ast.AST]
    if isinstance(fn, ast.Lambda):
        yield from _values(fn.body, module, shadow)
        pending = [fn.body]
    else:
        pending = list(fn.body)
    while pending:
        node = pending.pop()
        if isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)):
            yield from _values(node.value, module, shadow)
        if isinstance(node, ast.Lambda):
            pending.append(node.args)
        elif isinstance(node, (*_PRODUCERS, ast.ClassDef)):
            body = set(node.body)
            pending.extend(child for child in ast.iter_child_nodes(node) if child not in body)
        else:
            pending.extend(ast.iter_child_nodes(node))


def _unpacked(target):
    """Every binding can receive a produced value when positions are unknown."""
    if isinstance(target, (ast.Tuple, ast.List)):
        for element in target.elts:
            yield from _unpacked(element)
    elif isinstance(target, ast.Starred):
        yield from _unpacked(target.value)
    elif target is not None:
        yield target


def _pattern_bindings(pattern, subjects, module, shadow, results):
    """Connect captures to all possible contents, without relying on a case matching."""
    if isinstance(pattern, (ast.MatchAs, ast.MatchStar)) and pattern.name:
        results[pattern.name,].update(subjects)
    if isinstance(pattern, ast.MatchMapping) and pattern.rest:
        results[pattern.rest,].update(subjects)
    if isinstance(pattern, ast.MatchClass):
        # Positional patterns read __match_args__ dynamically. Retain the
        # whole subject and every possible member when the name is unknown.
        instances = {(*ref, _RESULT) for ref in _values(pattern.cls, module, shadow)}
        for name, child in zip(["*"] * len(pattern.patterns) + pattern.kwd_attrs,
                               pattern.patterns + pattern.kwd_patterns):
            _require(len(subjects) + len(instances) <= 100_000)
            members = {(*ref, name) for ref in subjects | instances}
            _pattern_bindings(child, members | subjects, module, shadow, results)
    else:
        for child in ast.iter_child_nodes(pattern):
            if isinstance(child, ast.pattern):
                _pattern_bindings(child, subjects, module, shadow, results)


def _member_results(cls, name, values, results):
    results[cls, name, _RESULT].update(values)
    results[cls, _RESULT, name, _RESULT].update(values)
    if name in _ATTRIBUTE_HOOKS:
        results[cls, _RESULT, _ACCESS].update(values)
    if name.startswith("__") and name.endswith("__"):
        results[cls, _RESULT, _IMPLICIT].update(values)


def _class_members(node):
    """Include alternatives in control flow, keeping nested declarations separate."""
    pending = list(node.body)
    while pending:
        member = pending.pop()
        if isinstance(member, (*_PRODUCERS, ast.ClassDef, ast.Assign, ast.AnnAssign)):
            yield member
        elif not isinstance(member, ast.expr):
            pending.extend(ast.iter_child_nodes(member))


def _class_results(node, module, shadow, results):
    """Over-approximate explicit and implicit member results from selected syntax."""
    cls = node.name
    for keyword in node.keywords:
        if keyword.arg == "metaclass":
            for ref in _values(keyword.value, module, shadow):
                results[cls, _ACCESS].add((*ref, _RESULT, _ACCESS))
    for member in _class_members(node):
        if isinstance(member, ast.ClassDef):
            results[cls, member.name].add((member.name,))
            results[cls, _RESULT, member.name].add((member.name,))
        elif isinstance(member, _PRODUCERS):
            values = set(_produced_values(member, module, shadow))
            args = member.args.posonlyargs + member.args.args
            if args:
                # A receiver-qualified read or assignment also belongs to this
                # instance. Keep the unqualified alternatives for shadowing.
                receiver = args[0].arg
                values.update({(cls, _RESULT, *ref[1:]) for ref in values if ref[0] == receiver and len(ref) > 1})
                if member.decorator_list and (receiver,) in values:
                    values.add((cls,))
                for statement in ast.walk(member):
                    if isinstance(statement, (ast.Assign, ast.AnnAssign)):
                        targets = statement.targets if isinstance(statement, ast.Assign) else [statement.target]
                        for target in targets:
                            ref = _reference(target)
                            if len(ref) == 2 and ref[0] == receiver:
                                stored = set(_values(statement.value, module, shadow))
                                results[cls, _RESULT, ref[1]].update(stored)
                                results[cls, _RESULT, _MEMBERS].update(stored)
            _member_results(cls, member.name, values, results)
            if member.decorator_list:
                results[cls, _RESULT, member.name].update(values)
                results[cls, _RESULT, _MEMBERS].update(values)
        elif isinstance(member, (ast.Assign, ast.AnnAssign)):
            targets = member.targets if isinstance(member, ast.Assign) else [member.target]
            for binding in targets:
                for name in _unpacked(binding):
                    if isinstance(name, ast.Name):
                        values = set(_values(member.value, module, shadow))
                        results[cls, name.id].update(values)
                        results[cls, _RESULT, name.id].update(values)
                        results[cls, _RESULT, _MEMBERS].update(values)
                        # A function assigned to a class is also a method,
                        # whether obtained from the module or class namespace.
                        if name.id.startswith("__") and name.id.endswith("__"):
                            calls = {(*value, _RESULT) for value in values}
                            calls.update((cls, *value, _RESULT) for value in values if len(value) == 1)
                            _member_results(cls, name.id, calls, results)


def _aliases(tree):
    """Possible aliases only. Never use these flow-insensitive edges as proof of identity."""
    aliases = defaultdict(set)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name):
                    aliases[target.id].update(_arguments(node.value))
    return aliases


def _read_only_parameters(module, tree, shadow):
    """Prove direct uses of a type argument without allowing aliases or handoff."""
    safe = set()
    if not module:
        return safe
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list or not module.local(fn):
            continue
        args = fn.args.posonlyargs + fn.args.args
        names = {arg.arg for arg in args}
        for parent in ast.walk(fn):
            if not names:
                break
            if isinstance(parent, ast.Name) and parent.id in {"locals", "vars", "eval", "exec"}:
                names.clear()
                break
            for node in ast.iter_child_nodes(parent):
                if not isinstance(node, ast.Name) or node.id not in names:
                    continue
                if isinstance(parent, ast.Attribute) and parent.attr == "__name__" and isinstance(parent.ctx, ast.Load):
                    continue
                if isinstance(parent, ast.Call) and len(parent.args) == 2 and parent.args[1] is node:
                    try:
                        if module.resolve(parent.func, shadow) in {"builtins.isinstance", "builtins.issubclass"}:
                            continue
                    except _Unknown:
                        pass
                names.discard(node.id)
        safe.update(((module.path, fn.name), i) for i, arg in enumerate(args) if arg.arg in names)
    return safe


@dataclass
class _MutationPaths:
    imports: dict
    aliases: dict
    writes: list
    escapes: set
    classes: set
    conditional: dict
    receivers: set
    opaque: set
    parameters: dict
    arguments: dict
    indirect: set
    queries: set
    mutators: set
    local_functions: set
    results: dict
    bases: dict
    formals: set
    read_only: set
    member_writes: set
    calls: dict
    forwarded: dict
    bindings: dict


def _receiver_arguments(expr):
    """Every possible value must have a name. An empty path denotes a gap."""
    if isinstance(expr, ast.Constant):
        return
    if isinstance(expr, ast.Starred):
        yield from _receiver_arguments(expr.value)
    elif isinstance(expr, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
        for value in ast.iter_child_nodes(expr):
            if isinstance(value, ast.expr):
                yield from _receiver_arguments(value)
    else:
        yield _reference(expr)


def _dispatch_receiver(expr):
    """Track the class even for writes to its method's implementation."""
    while isinstance(expr, ast.Attribute):
        if expr.attr in _CONSTRUCTOR_WRITES:
            return _reference(expr.value)
        expr = expr.value
    return None


def _literal_member(expr, module, shadow):
    """Reduce only unshadowed, literal lookups to an ordinary reference."""
    if not module:
        return ()
    if isinstance(expr, ast.Call) and len(expr.args) == 2:
        call, member, builtin = expr, expr.args[1], "builtins.getattr"
    elif isinstance(expr, ast.Subscript) and isinstance(expr.value, ast.Call) and len(expr.value.args) == 1:
        call, member, builtin = expr.value, expr.slice, "builtins.vars"
    else:
        return ()
    if call.keywords or not isinstance(member, ast.Constant) or not isinstance(member.value, str):
        return ()
    try:
        if module.resolve(call.func, shadow) == builtin:
            owner = _reference(call.args[0])
            if owner:
                return (*owner, member.value)
    except _Unknown:
        pass
    return ()


def _compared_name(module, functions, shadow, callee, index, active=()):
    """Prove a slot-name argument is only used for equality checks."""
    _require(module and isinstance(callee, ast.Name) and callee.id not in shadow)
    fn = functions.get(callee.id)
    _require(fn and module.local(fn) and _plain_function(fn) and fn not in active and len(active) < 16)
    args = fn.args.posonlyargs + fn.args.args
    _require(index < len(args))
    name = args[index].arg
    checked = {fn.name}
    for parent in ast.walk(fn):
        if isinstance(parent, ast.Name):
            _require(parent.id not in {"exec", "eval", "vars", "locals"})
        for node in ast.iter_child_nodes(parent):
            if not isinstance(node, ast.Name) or node.id != name:
                continue
            if isinstance(parent, ast.Compare) and all(isinstance(op, (ast.Eq, ast.NotEq)) for op in parent.ops):
                continue
            if not isinstance(parent, ast.Call):
                raise _Unknown()
            _require(len(checked) == 1 and node in parent.args
                     and not any(isinstance(arg, ast.Starred) for arg in parent.args))
            checked.update(_compared_name(module, functions, shadow, parent.func, parent.args.index(node),
                                          (*active, fn)))
    return checked


def _mutator_names(imports, assignments):
    """Possible setter aliases. A competing binding cannot rule out a write."""
    names = set(_SETTERS)
    names.update(name for name, bindings in imports.items()
                 if any(symbol in names for _, symbol in bindings))
    dependents = defaultdict(set)
    for binding, value in assignments:
        if not isinstance(binding, ast.Name):
            continue
        for ref in _arguments(value):
            dependents[ref[-1]].add(binding.id)
        if (isinstance(value, ast.Call) and len(value.args) == 2
                and isinstance(value.args[1], ast.Constant) and value.args[1].value in names):
            names.add(binding.id)
    pending = list(names)
    while pending:
        new = dependents[pending.pop()] - names
        names.update(new)
        pending.extend(new)
    return names


def _receiver_ref(value, module, functions, shadow, queries):
    ref = _reference(value) or _literal_member(value, module, shadow)
    if ref or not module or not isinstance(value, ast.Call) or not isinstance(value.func, ast.Name):
        return ref
    fn = functions.get(value.func.id)
    if (fn and fn.name not in shadow and module.local(fn) and _plain_function(fn)
            and len(fn.body) == 1 and isinstance(fn.body[0], ast.Return)
            and not (fn.args.args or fn.args.posonlyargs or fn.args.kwonlyargs or fn.args.kwarg or fn.args.vararg)):
        queries.add(fn.name)
        return _reference(fn.body[0].value)
    return ()


def _constant_loop_members(tree):
    """Exclude direct loop uses only when every iteration supplies an inert name."""
    safe = set()
    for loop in ast.walk(tree):
        if (not isinstance(loop, ast.For) or not isinstance(loop.target, ast.Name)
                or not isinstance(loop.iter, (ast.List, ast.Tuple))
                or not all(isinstance(v, ast.Constant) and isinstance(v.value, str)
                           and v.value not in _CONSTRUCTOR_WRITES for v in loop.iter.elts)
                or loop.target.id in _scope_names(loop.body).bound):
            continue
        for stmt in loop.body:
            if not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda,
                                      ast.comprehension)) for n in ast.walk(stmt)):
                safe.update(n for n in ast.walk(stmt) if isinstance(n, ast.Name) and n.id == loop.target.id)
    return safe


def _mutation_paths(tree, module):
    """Keep possible bindings, including alternatives that cannot prove identity."""
    imports = defaultdict(set)
    pending = []
    escapes = set()
    member_writes = set()
    shadow = _ValueScope(tree, module)
    formals = set()
    calls = []
    receivers = set()
    opaque = set()
    direct = set()
    parameters = defaultdict(set)
    arguments = defaultdict(set)
    callees = set()
    indirect = set()
    stores = set()
    assignments = []
    defaults = []
    members = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node not in callees:
            indirect.add(node.id)
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load) and node not in callees:
            indirect.add(node.attr)
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.isidentifier():
            indirect.add(node.value)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for name, binding in import_bindings(node).items():
                imports[name].add((binding["module"], binding["name"]))
                if binding["name"] and binding["name"] != name:
                    indirect.add(binding["name"])
                if node not in tree.body:
                    shadow.add(name)
        elif isinstance(node, ast.arg):
            shadow.add(node.arg)
            formals.add(node.arg)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for binding in targets:
                if isinstance(binding, (ast.Tuple, ast.List)) and isinstance(node.value, (ast.Tuple, ast.List)):
                    if len(binding.elts) == len(node.value.elts) and not any(
                            isinstance(e, ast.Starred) for e in (*binding.elts, *node.value.elts)):
                        assignments.extend(zip(binding.elts, node.value.elts))
                        continue
                assignments.append((binding, node.value))
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and node.name:
            shadow.add(node.name)
            opaque.add(node.name)
        elif isinstance(node, ast.MatchMapping) and node.rest:
            shadow.add(node.rest)
            opaque.add(node.rest)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            shadow.add(node.id)
            stores.add(node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node not in tree.body:
            shadow.add(node.name)
        elif isinstance(node, ast.arguments):
            defaults.extend((*node.defaults, *node.kw_defaults))
        elif isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)):
            pending.append(_reference(node))
            # Replacing an ordinary method may change an initializer's
            # delegated behavior just as replacing __init__ itself would.
            members.append(node.value)
            receiver = _dispatch_receiver(node)
            if receiver is not None:
                receivers.add(receiver)
        elif isinstance(node, ast.Call):
            callees.add(node.func)
            calls.append(node)
    for default in defaults:
        escapes.update(_values(default, module, shadow))
    for member in members:
        member_writes.update(_values(member, module, shadow))
    safe = _read_only_parameters(module, tree, shadow)
    conditional = defaultdict(set)
    inputs = defaultdict(set)
    forwarded = defaultdict(set)
    functions = {s.name: s for s in tree.body if isinstance(s, ast.FunctionDef)}
    queries = set()
    mutators = _mutator_names(imports, assignments)
    inert = _constant_loop_members(tree)
    callback_scope = False
    for node in calls:
        name = _reference(node.func)
        target = None
        if module:
            try:
                target = module.resolve(node.func, shadow)
            except _Unknown:
                # The sole module declaration can follow a deferred caller.
                if isinstance(node.func, ast.Name) and node.func.id not in shadow:
                    fn = functions.get(node.func.id)
                    if fn and module.local(fn):
                        target = (module.path, node.func.id)
        if name:
            if isinstance(target, tuple):
                identity = target
            elif name[0] in imports or len(name) > 1:
                # An opaque qualified call still exposes its arguments, but
                # it is not evidence of a direct call to a same-named local.
                identity = (None, ".".join(name) if len(name) > 1 else f"<import>.{name[0]}")
            else:
                identity = (None, name[0])
            # Keep argument positions. A member name and replacement value
            # are not additional mutation receivers.
            unpacked = False
            for i, value in enumerate(node.args):
                unpacked |= isinstance(value, ast.Starred)
                key = (identity, None if unpacked else i)
                ref = _receiver_ref(value, module, functions, shadow, queries)
                if ref:
                    arguments[key].add(ref)
                else:
                    arguments[key].update(_receiver_arguments(value))
            for kw in node.keywords:
                arguments[identity, kw.arg].update(_receiver_arguments(kw.value))
        if target in _ITERATION or target in {"builtins.isinstance", "builtins.issubclass", "builtins.getattr",
                                            "builtins.tuple", "builtins.vars", "dataclasses.field"}:
            continue
        mutator = (target in {"builtins.setattr", "builtins.delattr"}
                   or name and name[-1] in mutators)
        if target == "functools.partial" and len(node.args) > 1:
            wrapped = _reference(node.args[0])
            if wrapped and wrapped[-1] in mutators:
                receivers.add(_receiver_ref(node.args[1], module, functions, shadow, queries))
        member = node.args[1] if len(node.args) > 1 else None
        attr = member.value if isinstance(member, ast.Constant) and isinstance(member.value, str) else "*"
        if attr in _CONSTRUCTOR_WRITES:
            try:
                queries.update(_compared_name(module, functions, shadow, node.func, 1))
            except _Unknown:
                # An unknown callable may itself be an alias of setattr/delattr.
                receivers.add(_receiver_ref(node.args[0], module, functions, shadow, queries))
        if node.args and mutator:
            ref = _receiver_ref(node.args[0], module, functions, shadow, queries)
            if attr == "*" and member not in inert:
                # Dynamic names can target any dispatch slot. A method-local
                # parameter or loop variable can also carry a selected class
                # from the surrounding namespace or an incoming argument.
                if isinstance(node.args[0], ast.Name) and any(
                        node.args[0].id in _scope_names(method.body).bound
                        or any(a.arg == node.args[0].id for a in method.args.args)
                        for cls in tree.body if isinstance(cls, ast.ClassDef)
                        for method in cls.body if isinstance(method, ast.FunctionDef)
                        and any(n is node for n in ast.walk(method))):
                    callback_scope = True
                else:
                    receivers.add(ref)
            if ref:
                pending.append((*ref, attr))
        # A class given to an unverified callee may be modified through a
        # parameter, regardless of the callee's spelling or import alias.
        minimum = 0
        spread = False
        for i, arg in enumerate(node.args):
            spread |= isinstance(arg, ast.Starred)
            slot = (minimum,) if spread else minimum
            minimum += not isinstance(arg, ast.Starred)
            if i == 0 and target in {"typing.cast", "functools.partial"}:
                continue
            values = set(_values(arg, module, shadow))
            if isinstance(target, tuple):
                inputs[target, slot].update(values)
                if not spread:
                    conditional[target, i].update(values)
                    continue
            escapes.update(values)
        for keyword in node.keywords:
            values = set(_values(keyword.value, module, shadow))
            escapes.update(values)
            if isinstance(target, tuple):
                inputs[target, keyword.arg or _KEYWORDS].update(values)
    aliases = _aliases(tree)
    results = defaultdict(set)
    bases = defaultdict(set)
    for key, default in shadow.defaults.items():
        results[key,].update(_values(default, module, shadow))
    methods = {method for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
               for method in cls.body if isinstance(method, _PRODUCERS)}
    for node in ast.walk(tree):
        if isinstance(node, _PRODUCERS) and node not in methods:
            values = set(_produced_values(node, module, shadow))
            results[node.name, _RESULT].update(values)
            for _, slots, _ in _parameter_slots(node.args):
                for slot in slots:
                    forwarded[node.name, slot].add(())
        elif isinstance(node, ast.Lambda):
            results[_lambda_name(node), _RESULT].update(_produced_values(node, module, shadow))
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension, ast.withitem)):
            if isinstance(node, ast.withitem):
                binding, source = node.optional_vars, node.context_expr
            else:
                binding, source = node.target, node.iter
            values = set(_values(source, module, shadow))
            for target in _unpacked(binding):
                key = (shadow.locals[target],) if target in shadow.locals else _reference(target)
                if key:
                    results[key].update(values)
        elif isinstance(node, ast.ClassDef):
            for base in node.bases:
                bases[node.name].update(_values(base, module, shadow))
            _class_results(node, module, shadow, results)
        elif isinstance(node, ast.Match):
            subjects = set(_values(node.subject, module, shadow))
            for case in node.cases:
                _pattern_bindings(case.pattern, subjects, module, shadow, results)
    for binding, value in assignments:
        for target in _unpacked(binding):
            subject = target.value if isinstance(target, ast.Subscript) else target
            key = (shadow.locals[subject],) if subject in shadow.locals else _reference(subject)
            if key:
                values = set(_values(value, module, shadow))
                results[key].update(values)
                if len(key) == 2 and key[1].startswith("__") and key[1].endswith("__"):
                    _member_results(*key, {(*ref, _RESULT) for ref in values}, results)
        if isinstance(binding, ast.Name):
            ref = _reference(value) or _literal_member(value, module, shadow)
            if ref:
                aliases[binding.id].add(ref)
                direct.add(binding)
    results.update(shadow.deferred)
    opaque.update(node.id for node in stores - direct)
    if receivers:
        for fn in tree.body:
            if isinstance(fn, ast.FunctionDef):
                positional = [*fn.args.posonlyargs, *fn.args.args]
                for i, arg in enumerate([*positional, *fn.args.kwonlyargs]):
                    parameters[arg.arg].add((fn.name, i))
                defaults = [None] * (len(positional) - len(fn.args.defaults)) + list(fn.args.defaults)
                for i, default in enumerate([*defaults, *fn.args.kw_defaults]):
                    if default:
                        arguments[(None, fn.name), i].update(_receiver_arguments(default))
    classes = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    if callback_scope:
        escapes.update((name,) for name in classes | imports.keys())
    return _MutationPaths(imports, aliases, pending, escapes,
                          classes, conditional, receivers, opaque, parameters, arguments, indirect, queries,
                          mutators - _SETTERS,
                          {fn for fn, node in functions.items() if module and module.local(node) and fn not in shadow},
                          results, bases, formals, safe, member_writes, inputs, forwarded, shadow.parameters)


def _exposed_classes(paths, modules, sinks, forwarded=None):
    """Propagate only selected identities across value-producing operations.

    A summary key is a source expression or a lookup on a selected identity.
    Joining the finite sets at each step avoids unrolling recursive aliases
    or concatenating arbitrary sequences of calls. An absent return record
    is distinct from a known function with no class-bearing return.
    """
    methods = defaultdict(set)
    forwarded = forwarded or {}
    roots = {}
    for path, facts in paths.items():
        roots[path] = facts.classes | facts.imports.keys()
        for key in facts.results:
            if key[-1] == _RESULT:
                roots[path].add(key[0])
            if len(key) == 4 and key[1] == key[3] == _RESULT:
                methods[key[2]].add((path, key))

    # Do not materialize demands for ordinary scalar bindings without a
    # path from any class, callable, module or uncertain method dispatch.
    dependents = defaultdict(set)
    for path, facts in paths.items():
        for key, origins in facts.results.items():
            for value in origins:
                dependents[path, value[0]].add((path, key[0]))
                if "*" in roots[path] or any(name in methods for name in value[1:]):
                    roots[path].add(key[0])
    for (provider, key), origins in forwarded.items():
        for path, value in origins:
            dependents[path, value[0]].add((provider, key[0]))
            if "*" in roots[path] or any(name in methods for name in value[1:]):
                roots[provider].add(key[0])
    active = [(path, name) for path, names in roots.items() for name in names]
    while active:
        for path, name in dependents.get(active.pop(), ()):
            if name not in roots[path]:
                roots[path].add(name)
                active.append((path, name))

    def reachable(provider, key):
        names = roots[provider]
        return key[0] == "*" or key[0] in names or "*" in names or any(member in methods for member in key[1:])

    dependencies = defaultdict(set)
    values = {}
    _require(len(sinks) <= 100_000)
    pending = {(path, ref) for path, ref, _ in sinks if reachable(path, ref)}

    def read(provider, key):
        if not reachable(provider, key):
            return ()
        node = provider, key
        if node not in values:
            pending.add(node)
        dependencies[node].add(current)
        return values.get(node, ())

    work = 0
    while pending:
        current = path, ref = pending.pop()
        _require(ref and len(ref) <= 64)
        facts = paths[path]
        root, *rest = ref
        previous = values.setdefault(current, set())
        found = set()
        if (root in facts.classes and (not rest or rest == [_RESULT])) or (*ref, _RESULT) in facts.results:
            # Declaration, constructed instance or callable, respectively.
            found.add(current)
        if root in facts.classes and rest == [_RESULT]:
            if (*ref, _IMPLICIT) in facts.results or facts.bases.get(root):
                found.update(read(path, (*ref, _IMPLICIT)))
        if root in facts.classes and rest and rest[-1] not in {_RESULT, _ACCESS, _IMPLICIT}:
            hook = (*ref[:-1], _ACCESS)
            if hook in facts.results:
                found.update(read(path, hook))
        if root in facts.classes and rest == [_RESULT, _RESULT]:
            found.update(read(path, (root, _RESULT, "__call__", _RESULT)))
        if root in facts.classes and rest == ["__mro__"]:
            found.add((path, (root,)))
        for caller, argument in forwarded.get(current, ()):
            found.update(read(caller, argument))
        if ref[-1] == "*":
            if not rest:
                for name in roots[path] - {"*"}:
                    found.update(read(path, (name,)))
            elif root in facts.classes:
                for key in facts.results:
                    if key[:len(ref) - 1] == ref[:-1] and len(key) >= len(ref) and key[len(ref) - 1] != _RESULT:
                        found.update(read(path, key[:len(ref)]))
        if ref in facts.results:
            for value in facts.results[ref]:
                found.update(read(path, value))
        if rest:
            for base in facts.bases.get(root, ()):
                if rest != [_RESULT]:
                    found.update(read(path, (*base, *rest)))
            if len(rest) > 1 or (root,) in facts.results:
                for owner, value in read(path, ref[:-1]):
                    lookup = owner, (*value, ref[-1])
                    if lookup != current:
                        found.update(read(*lookup))
            if rest == [_RESULT, "__class__"] and root in facts.classes:
                found.add((path, (root,)))
        if len(rest) >= 2 and rest[-1] == _RESULT and rest[-2] != _RESULT:
            # A missing method record may represent a selection from a
            # container, or an unbound receiver with a selected implementation.
            for owner, receiver in read(path, ref[:-2]):
                if not receiver:
                    continue
                method = (*receiver, *rest[-2:])
                if method in paths[owner].results:
                    found.update(read(owner, method))
                if (len(receiver) == 1 and receiver[0] in paths[owner].classes
                        and (method not in paths[owner].results or ref[-3] != receiver[0])):
                    found.add((owner, receiver))
            if (root in facts.formals or root not in facts.imports and root not in facts.classes
                    and (root,) not in facts.results):
                for method in methods.get(rest[-2], ()):
                    found.update(read(*method))
        for module, symbol in (*facts.imports.get(root, ()), *facts.imports.get("*", ())):
            parts = ref if symbol == "*" else (symbol, *rest) if symbol else tuple(rest)
            for index in range(len(parts) + 1):
                for provider in modules.candidates(module, path):
                    if index == len(parts):
                        found.add((provider, ()))
                    else:
                        found.update(read(provider, parts[index:]))
                        if ("__getattr__", _RESULT) in paths[provider].results:
                            found.update(read(provider, ("__getattr__", _RESULT, *parts[index + 1:])))
                if index == len(parts) or parts[index] == _RESULT:
                    break
                module += ("" if module.endswith(".") else ".") + parts[index]
        if not found.issubset(previous):
            work += len(found - previous)
            previous.update(found)
            pending.update(dependencies[current])
        _require(len(values) <= 100_000 and work <= 100_000)

    for path, ref, mode in sinks:
        if not reachable(path, ref):
            continue
        for owner, value in values[path, ref]:
            if not value and mode == "escape":
                yield owner, "*"
            elif len(value) == 1 and value[0] in paths[owner].classes:
                yield owner, value[0]


def _forwarded_inputs(paths):
    """Project actuals through scoped aliases without copying every ordinary argument."""
    origins = defaultdict(set)
    available = defaultdict(set)
    projected = set()
    remaining = 100_000
    for caller, facts in paths.items():
        for group in (facts.escapes, facts.member_writes, *facts.results.values(), *facts.calls.values()):
            for ref in group:
                for size in range(1, len(ref)):
                    projected.add((caller, ref[:size]))

        for ((provider, fn), slot), args in facts.calls.items():
            if provider not in paths:
                continue
            for candidate in _candidate_slots(paths[provider].forwarded, fn, slot):
                for suffix in paths[provider].forwarded.get((fn, candidate), ()):
                    for key in paths[provider].bindings.get((fn, candidate), ((fn, _RESULT),)):
                        remaining -= len(args)
                        _require(remaining >= 0)
                        if suffix:
                            projected.add((provider, key))
                        for arg in args:
                            origins[provider, key].add((caller, (*arg, *suffix)))
        for key, values in facts.results.items():
            if len(key) == 1 or key[-1] == _RESULT:
                for value in values:
                    if len(value) == 1 and value[0].startswith(("<arg ", "<local ")):
                        origins[caller, key].add((caller, value))
    # Resolve callers of each formal in a finite union. Pure relays and
    # local aliases share the same graph as the receiver of the final read.
    consumers = defaultdict(set)
    active = set()
    for destination, sources in origins.items():
        for source in sources:
            if source in origins:
                consumers[source].add(destination)
            else:
                available[destination].add(source)
                active.add(destination)
    while active:
        source = active.pop()
        for destination in consumers[source]:
            additions = available[source] - available[destination]
            if additions:
                remaining -= len(additions)
                _require(remaining >= 0)
                available[destination].update(additions)
                active.add(destination)
    return {key: values for key, values in available.items() if key in projected}


def _modified_imports(paths, modules):
    """Follow writes across modules, including chained re-exports and aliases."""
    pending = [(path, ref, "write", frozenset()) for path, facts in paths.items() for ref in facts.writes if ref]
    pending.extend((path, ref, "escape", frozenset()) for path, facts in paths.items() for ref in facts.escapes)
    pending.extend((path, ref, "receiver", frozenset()) for path, facts in paths.items() for ref in facts.receivers)
    pending.extend((path, ref, "member", frozenset()) for path, facts in paths.items() for ref in facts.member_writes)
    retained = defaultdict(set)
    sinks = set()
    for path, facts in paths.items():
        for (owner, position), refs in facts.conditional.items():
            if owner[0] in paths and (owner, position) in paths[owner[0]].read_only:
                retained[owner].update((path, ref) for ref in refs)
            else:
                pending.extend((path, ref, "escape", frozenset()) for ref in refs)
    # Track possible re-exports before resolving consumers. These names can
    # disqualify an owner, never establish one.
    setters = set().union(*(facts.mutators for facts in paths.values()))
    if setters:
        downstream = defaultdict(set)
        for facts in paths.values():
            for local, imports in facts.imports.items():
                for _, symbol in imports:
                    if symbol:
                        downstream[symbol].add(local)
            for local, refs in facts.aliases.items():
                for ref in refs:
                    downstream[ref[-1]].add(local)
        names = list(setters)
        while names:
            new = downstream[names.pop()] - setters
            setters.update(new)
            names.extend(new)
        for path, facts in paths.items():
            for ((provider, name), index), args in facts.arguments.items():
                if provider in paths and name in paths[provider].local_functions:
                    continue
                if index == 0 and name in setters:
                    pending.extend((path, arg, "receiver", frozenset()) for arg in args)
    seen = set()
    while pending:
        path, ref, mode, via = pending.pop()
        if (path, ref, mode) in seen:
            continue
        _require(ref and len(ref) <= 64 and len(via) <= 64 and len(seen) < 100_000)
        seen.add((path, ref, mode))
        root, *rest = ref
        if path not in paths:
            continue
        facts = paths[path]
        if mode in {"escape", "member"}:
            sinks.add((path, ref, mode))
            continue
        if mode == "receiver":
            # Unlike a possible escape, a dispatch write must have a proven
            # receiver. A chain ending at an opaque value can affect any
            # selected provider, so it invalidates the entire proof set.
            _require(root not in facts.opaque)
            if root in facts.classes:
                _require(not rest)
                yield path, root
            elif root in facts.parameters:
                for function, index in facts.parameters[root]:
                    for caller, other in paths.items():
                        # A passed-around mutator no longer has a closed set
                        # of direct calls whose arguments can be inspected.
                        _require(function not in other.indirect)
                        for owner in ((path, function), (None, function)):
                            for key in (index, root, None):
                                for value in other.arguments.get((owner, key), ()):
                                    _require(value)
                                    pending.append((caller, (*value, *rest), mode, via))
            else:
                _require(root in facts.aliases or root in facts.imports or "*" in facts.imports)
        else:
            _require(root not in facts.queries)
            # A local read-only type check is no longer evidence once the
            # checker itself is replaced, even from a different module.
            if mode == "imported-write":
                yield path, root
            for caller, arg in retained.get((path, root), ()):
                pending.append((caller, arg, "escape", frozenset()))
        # Stop expanding assignment cycles, but still inspect the original
        # import in a binding such as "import model as T; T = T.C".
        if (path, root) not in via:
            for alias in facts.aliases.get(root, ()):
                pending.append((path, (*alias, *rest), mode, via | {(path, root)}))
        wildcard = facts.imports.get("*", ()) if mode != "receiver" or root not in facts.aliases else ()
        for module, symbol in (*facts.imports.get(root, ()), *wildcard):
            parts = ref if symbol == "*" else (symbol, *rest) if symbol else tuple(rest)
            followed = False
            for index, part in enumerate(parts):
                for provider in modules.candidates(module, path):
                    followed = True
                    next_mode = mode if mode == "receiver" else "imported-write"
                    pending.append((provider, parts[index:], next_mode, via))
                module += ("" if module.endswith(".") else ".") + part
            if mode == "receiver":
                _require(followed or root in facts.aliases)
    # Preserve invocation/lookup paths rooted at a selected parameter.
    # The argument is bound in the caller, even across module boundaries.
    forwarded = _forwarded_inputs(paths)
    for provider, key in forwarded:
        paths[provider].results.setdefault(key, set())
    yield from _exposed_classes(paths, modules, sinks, forwarded)


class _CallableModule:
    """Resolve direct bindings only, using the original declaration and captured facts."""

    def __init__(self, path, tree, data, modules):
        self.path = path
        self.data = data
        self.modules = modules
        self.bindings = data["python_bindings"]
        self.lines = {}
        self.counts = Counter()
        self.imports = {}
        self.modified = set()
        self.defaults = {}
        self.classes = {stmt.name: stmt for stmt in tree.body if isinstance(stmt, ast.ClassDef)}
        self.namespace = []
        self.postponed = any(isinstance(s, ast.ImportFrom) and s.module == "__future__"
                             and any(alias.name == "annotations" for alias in s.names) for s in tree.body)
        for statement in tree.body:
            bound = _scope_names([statement]).bound
            self.counts.update(bound)
            for name in bound:
                self.lines[name] = statement.lineno
            if isinstance(statement, (ast.ImportFrom, ast.Import)):
                self.imports.update(import_bindings(statement))
            if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
                target = statement.targets[0]
                if isinstance(target, ast.Name):
                    self.defaults[target.id] = statement.value
            if isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
                self.defaults[statement.target.id] = statement.value
        _require("*" not in self.bindings)
        exposures = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)):
                if isinstance(node.value, ast.Name):
                    self.modified.add((node.value.id, node.attr))
            if isinstance(node, ast.Name) and node.id == "globals":
                exposures.append(node)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                _require(node.func.id != "exec")
                if node.func.id in {"setattr", "delattr"} and node.args and isinstance(node.args[0], ast.Name):
                    self.modified.add((node.args[0].id, "*"))
        if exposures:
            self._namespace_calls(tree, exposures)
        self.type_only = set()
        if self.postponed:
            for statement in tree.body:
                if isinstance(statement, ast.If) and not statement.orelse:
                    try:
                        if self.resolve(statement.test) == "typing.TYPE_CHECKING":
                            self.type_only.update(_scope_names(statement.body).bound)
                    except _Unknown:
                        continue

    def _namespace_calls(self, tree, exposures):
        """Only direct calls to a verified metadata-only visitor may see globals()."""
        _require("globals" not in self.bindings)
        for index, statement in enumerate(tree.body):
            if not isinstance(statement, ast.Expr) or not isinstance(statement.value, ast.Call):
                continue
            call = statement.value
            if not (len(call.args) == 1 and isinstance(call.args[0], ast.Call)
                    and call.args[0].func in exposures):
                continue
            if not isinstance(call.func, ast.Name):
                raise _Unknown()
            _require(all(isinstance(k.value, ast.Constant) for k in call.keywords))
            name = call.func.id
            binding = self.imports.get(name)
            if not binding or not binding["name"]:
                raise _Unknown()
            # The imported name may be explicitly deleted after the call.
            if self.bindings.get(name) != binding:
                _require(self.counts[name] == 2 and any(
                    isinstance(s, ast.Delete) and any(isinstance(t, ast.Name) and t.id == name for t in s.targets)
                    for s in tree.body[index + 1:]))
            else:
                _require(self.counts[name] == 1)
            _require(any(isinstance(s, ast.ImportFrom) and import_bindings(s).get(name) == binding
                         for s in tree.body[:index]))
            candidates = self.modules.candidates(binding["module"], self.path)
            _require(len(candidates) == 1)
            self.namespace.append((next(iter(candidates)), binding["name"]))
            exposures.remove(call.args[0].func)
        _require(not exposures)

    def local(self, node):
        return (self.counts[node.name] == 1 and self.bindings.get(node.name)
                == {"kind": "local", "symbol": node.name})

    def resolve(self, expr, shadow=()) -> str | Owner:
        """Either a known standard-library symbol or one exact selected declaration."""
        member = ""
        if isinstance(expr, ast.Attribute):
            member, expr = expr.attr, expr.value
        if not isinstance(expr, ast.Name) or expr.id in shadow:
            raise _Unknown()
        name = expr.id
        if name not in self.bindings and not self.counts[name] and not member:
            return f"builtins.{name}"
        _require(self.counts[name] == 1 and self.lines[name] < expr.lineno)
        binding = self.bindings.get(name)
        if binding == {"kind": "local", "symbol": name} and not member:
            return self.path, name
        return self.import_target(name, member)

    def import_target(self, name, member="") -> str | Owner:
        binding = self.bindings.get(name)
        _require(binding and binding == self.imports.get(name))
        _require(not any(root == name and (not member or attr in {member, "*"})
                         for root, attr in self.modified))
        module, symbol = binding["module"], binding["name"]
        if member:
            if symbol:
                module = module + ("" if module.endswith(".") else ".") + symbol
            symbol = member
        _require(symbol)
        candidates = self.modules.candidates(module, self.path)
        if module in _STANDARD and not candidates and not self.modules.candidates(module.split(".")[0], self.path):
            return f"{module}.{symbol}"
        _require(len(candidates) == 1)
        return next(iter(candidates)), symbol


def _metadata_visitor(module, function):
    """Prove a helper walks a namespace without replacing dispatch or bindings."""
    pure = {"id", "set", "tuple", "str", "getattr", "vars", "isinstance", "type"}
    if pure & module.bindings.keys():
        return False
    nested = {s.name for s in function.body if isinstance(s, ast.FunctionDef) and not s.decorator_list}
    args = function.args.posonlyargs + function.args.args
    if not args:
        return False
    namespace = args[0].arg
    sets = {s.target.id: s.target for s in function.body if isinstance(s, ast.AnnAssign)
            and isinstance(s.target, ast.Name) and isinstance(s.value, ast.Call)
            and isinstance(s.value.func, ast.Name) and s.value.func.id == "set"
            and not s.value.args and not s.value.keywords}
    for node in ast.walk(function):
        if isinstance(node, (ast.Global, ast.Nonlocal, ast.ClassDef, ast.Import, ast.ImportFrom,
                             ast.Lambda, ast.Delete, ast.AugAssign, ast.NamedExpr, ast.With)):
            return False
        if isinstance(node, ast.FunctionDef) and node.decorator_list:
            return False
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            if node.id in pure | nested | {namespace} or (node.id in sets and node is not sets[node.id]):
                return False
        if isinstance(node, ast.arg) and node is not args[0] and node.arg in pure | nested | {namespace} | sets.keys():
            return False
        if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store):
            return False
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store) and node.attr != "__module__":
            return False
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in pure | nested:
                continue
            if isinstance(node.func, ast.Attribute) and not node.keywords:
                receiver = node.func.value
                if node.func.attr == "add" and len(node.args) == 1 and isinstance(receiver, ast.Name):
                    if receiver.id in sets and receiver.lineno > sets[receiver.id].lineno:
                        continue
                if node.func.attr == "values" and not node.args:
                    if isinstance(receiver, ast.Name) and receiver.id == namespace:
                        continue
                    if isinstance(receiver, ast.Call) and isinstance(receiver.func, ast.Name):
                        if receiver.func.id == "vars" and len(receiver.args) == 1:
                            continue
                        if (receiver.func.id == "getattr" and len(receiver.args) == 3
                                and isinstance(receiver.args[1], ast.Constant)
                                and receiver.args[1].value == "__dataclass_fields__"
                                and isinstance(receiver.args[2], ast.Dict)):
                            continue
            return False
    return True


def _options(call, choices):
    if not isinstance(call, ast.Call):
        return {}
    _require(not call.args)
    result = {}
    for kw in call.keywords:
        _require(kw.arg in choices and kw.arg not in result)
        result[kw.arg] = kw.value
    return result


def _flag(options, key, default: bool) -> bool:
    if key not in options:
        return default
    value = options[key]
    if not isinstance(value, ast.Constant) or type(value.value) is not bool:
        raise _Unknown()
    return value.value


@dataclass(frozen=True)
class _Field:
    name: str
    line: int
    init: bool
    instance: bool
    has_default: bool
    has_factory: bool
    keyword: bool
    factory: Owner | None
    enum: Owner | None
    imported_default: Owner | None


def _factory(module, value, shadow):
    if isinstance(value, ast.Lambda):
        _require(not _scope_names([ast.Expr(value.body)]).bound
                 and not (value.args.args or value.args.posonlyargs or value.args.kwonlyargs
                          or value.args.vararg or value.args.kwarg))
        call = value.body
        if not isinstance(call, ast.Call):
            raise _Unknown()
        _require(all(k.arg and isinstance(k.value, ast.Constant) for k in call.keywords))
        target = module.resolve(call.func)
        if target == "collections.defaultdict" and len(call.args) == 1:
            _require(module.resolve(call.args[0]) in _FACTORIES)
            return None
        if target == "types.MappingProxyType" and len(call.args) == 1:
            _require(isinstance(call.args[0], ast.Dict) and not call.args[0].keys)
            return None
        _require(not call.args)
    else:
        target = module.resolve(value, shadow)
    if target in _FACTORIES or target == "threading.get_ident":
        return None
    if not isinstance(target, tuple):
        raise _Unknown()
    return target


def _ordinary_alias(module, expr):
    """Keep ordinary generic and union aliases distinct from field-control annotations."""
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.BitOr):
        return _ordinary_alias(module, expr.left) and _ordinary_alias(module, expr.right)
    if isinstance(expr, ast.Constant):
        return expr.value is None
    target = module.resolve(expr.value if isinstance(expr, ast.Subscript) else expr)
    return (isinstance(target, str) and target != "typing.ClassVar"
            and (target.startswith(("typing.", "collections.abc.")) or target in _FACTORIES))


def _ordinary_member(module, name, member, annotation, modified):
    """Prove the assigned type on an ordinary local namespace class."""
    cls = module.classes.get(name)
    _require(cls and module.local(cls) and cls.lineno < annotation.lineno
             and not (cls.decorator_list or cls.bases or cls.keywords)
             and (module.path, name) not in modified and (module.path, "*") not in modified
             and not any(root == name or attr in {member, "*"} for root, attr in module.modified))
    assignments = [stmt for stmt in cls.body if member in _scope_names([stmt]).bound]
    _require(len(assignments) == 1)
    assignment = assignments[0]
    _require(isinstance(assignment, ast.Assign) and len(assignment.targets) == 1
             and isinstance(assignment.targets[0], ast.Name))
    _require(not {n.id for n in ast.walk(assignment.value) if isinstance(n, ast.Name)}
             & _scope_names(cls.body).bound)
    _require(_ordinary_alias(module, assignment.value))


def _union_dispatch(target, providers, modified):
    """Prove type.__or__ and type.__ror__ without invoking a selected metaclass."""
    seen = set()
    pending = [target]
    while pending:
        owner = pending.pop()
        if isinstance(owner, str):
            _require(owner in _FACTORIES | _EXCEPTIONS | {"builtins.type", "builtins.complex"})
            continue
        path, symbol = owner
        _require(path in providers and owner not in modified and (path, "*") not in modified
                 and owner not in seen and len(seen) < 64)
        seen.add(owner)
        provider = providers[path]
        if symbol in provider.imports:
            _require(provider.counts[symbol] == 1)
            pending.append(provider.import_target(symbol))
            continue
        cls = provider.classes.get(symbol)
        _require(cls and provider.local(cls) and not cls.keywords and not getattr(cls, "type_params", None))
        # A decorator may substitute an unrelated object. Permit only the
        # standard dataclass transform on an otherwise ordinary type.
        if cls.decorator_list:
            _require(len(cls.decorator_list) == 1)
            decorator = cls.decorator_list[0]
            head = decorator.func if isinstance(decorator, ast.Call) else decorator
            _require(provider.resolve(head) == "dataclasses.dataclass")
        for base in cls.bases:
            pending.append(provider.resolve(base))


def _field_control(module, annotation, shadow, providers, modified, quoted, *, operand=False):
    """Only proven type names, subscriptions and ordinary unions can be fields."""
    if isinstance(annotation, ast.BinOp) and isinstance(annotation.op, ast.BitOr):
        # String annotations are classified by spelling. Runtime annotations
        # instead execute the operator, including reflected dispatch.
        evaluated = not (module.postponed or quoted)
        for side in (annotation.left, annotation.right):
            control = _field_control(module, side, shadow, providers, modified, quoted, operand=evaluated)
            _require(control not in {"typing.ClassVar", "dataclasses.InitVar", "dataclasses.KW_ONLY"})
        return None
    if isinstance(annotation, ast.Constant) and annotation.value is None:
        return None
    subscribed = isinstance(annotation, ast.Subscript)
    head = annotation.value if subscribed else annotation
    root = _reference(head)
    if not root or root[0] in shadow:
        raise _Unknown()
    name = root[0]
    binding = module.imports.get(name)
    if not binding:
        if len(root) > 1:
            _require(len(root) == 2 and not subscribed)
            _ordinary_member(module, name, root[1], annotation, modified)
            return None
        # A selected __class_getitem__ can return a field-control type.
        # Static aliases and known standard generics have separate proofs.
        if subscribed and name not in module.defaults:
            _require(not module.counts[name] and len(root) == 1
                     and name in {"list", "dict", "tuple", "set", "frozenset", "type"})
        if name in module.defaults:
            _require(module.counts[name] == 1 and _ordinary_alias(module, module.defaults[name]))
        elif module.counts[name]:
            _require(module.counts[name] == 1 and (name in module.type_only
                     or module.bindings.get(name) == {"kind": "local", "symbol": name}))
            if operand:
                _union_dispatch(module.resolve(head, shadow), providers, modified)
        elif operand:
            _union_dispatch(module.resolve(head, shadow), providers, modified)
        return None
    source = binding["module"]
    if source not in _STANDARD and not module.modules.candidates(source, module.path):
        _require(not operand and source.split(".")[0] in python_stdlib_module_names())
        return None
    target = module.resolve(head, shadow)
    seen = set()
    while isinstance(target, tuple):
        path, symbol = target
        _require(path in providers and target not in seen and len(seen) < 64
                 and target not in modified and (path, "*") not in modified)
        seen.add(target)
        provider = providers[path]
        _require(provider.counts[symbol] == 1)
        if symbol in provider.defaults:
            _require(_ordinary_alias(provider, provider.defaults[symbol]))
            return None
        if provider.bindings.get(symbol) == {"kind": "local", "symbol": symbol}:
            _require(not subscribed)
            if operand:
                _union_dispatch(target, providers, modified)
            return None
        target = provider.import_target(symbol)
    if seen and isinstance(head, ast.Attribute) and (module.postponed or quoted):
        # Dataclasses inspect string annotations through the named module.
        # A facade is not the standard module even if it exports the same object.
        _require(target not in {"typing.ClassVar", "dataclasses.InitVar", "dataclasses.KW_ONLY"})
    if operand:
        _require(target.startswith(("typing.", "collections.abc.")) or target in _FACTORIES | _EXCEPTIONS)
    return target


def _fields(module, node, options, shadow, providers, modified):
    fields = {}
    keyword = _flag(options, "kw_only", False)
    for stmt in node.body:
        if not isinstance(stmt, ast.AnnAssign):
            _require(isinstance(stmt, (ast.Expr, ast.Assign, ast.Pass, ast.FunctionDef, ast.AsyncFunctionDef)))
            continue
        if not isinstance(stmt.target, ast.Name) or not stmt.simple:
            raise _Unknown()
        name = stmt.target.id
        _require(name not in fields and not name.startswith("__"))
        annotation = stmt.annotation
        quoted = False
        if isinstance(annotation, ast.Constant) and isinstance(annotation.value, str):
            quoted = True
            annotation = ast.parse(annotation.value, mode="eval").body
            ast.increment_lineno(annotation, stmt.lineno - 1)
        special = _field_control(module, annotation, shadow, providers, modified, quoted)
        if special == "typing.ClassVar":
            continue
        if special == "dataclasses.KW_ONLY":
            keyword = True
            continue
        opts = {}
        default = stmt.value
        if isinstance(default, ast.Call):
            target = module.resolve(default.func, shadow)
            if target == "dataclasses.field":
                opts = _options(default, {"default", "default_factory", "init", "kw_only",
                                          "repr", "compare", "hash", "metadata", "doc"})
                default = opts.get("default")
            else:
                _require(target in _FACTORIES)
        # Descriptor defaults may intercept the generated assignment.
        has_default = default is not None
        enum = imported_default = None
        if isinstance(default, ast.Name):
            _require(default.id not in shadow and module.counts[default.id] == 1
                     and module.lines[default.id] < stmt.lineno)
            if default.id in module.defaults:
                default = module.defaults[default.id]
            else:
                imported_default = module.resolve(default, shadow)
                _require(isinstance(imported_default, tuple))
                default = None
        if isinstance(default, ast.Attribute):
            enum = module.resolve(default.value, shadow)
            _require(isinstance(enum, tuple))
        elif isinstance(default, ast.Call):
            _require(module.resolve(default.func, shadow) in _FACTORIES)
        elif isinstance(default, (ast.BinOp, ast.UnaryOp)):
            _require(all(isinstance(n, (ast.Constant, ast.BinOp, ast.UnaryOp, ast.operator, ast.unaryop))
                         for n in ast.walk(default)))
        else:
            _require(default is None or isinstance(default, (ast.Constant, ast.Tuple)))
        init = _flag(opts, "init", True)
        factory = None
        if "default_factory" in opts:
            _require(not has_default and special != "dataclasses.InitVar")
            factory = _factory(module, opts["default_factory"], shadow)
        fields[name] = _Field(name, stmt.lineno, init, special != "dataclasses.InitVar",
                              has_default, "default_factory" in opts, _flag(opts, "kw_only", keyword),
                              factory, enum, imported_default)
    return fields


@dataclass(frozen=True)
class _Declaration:
    line: int
    base: str | Owner
    initializer: Owner | None
    post: Owner | None
    fields: dict[str, _Field] | None
    generated: bool
    slots: bool
    members: set[str]
    super_calls: set[str]
    receiver_members: set[str]


def _receiver_dispatch(node, roots):
    """Track members reached via this instance, independent of static edge ownership."""
    methods = defaultdict(list)
    for member in node.body:
        if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods[member.name].append(member)
    pending = list(roots)
    visited = set()
    members = set()
    while pending:
        name = pending.pop()
        if name in visited or name not in methods:
            continue
        visited.add(name)
        _require(len(methods[name]) == 1)
        method = methods[name][0]
        args = method.args.posonlyargs + method.args.args
        _require(args and not method.decorator_list)
        # A local alias is not guaranteed to have a captured self.method
        # edge. Include its members as possible override points too.
        aliases = _aliases(method)
        receivers = {args[0].arg}
        dependents = defaultdict(set)
        for alias, refs in aliases.items():
            for ref in refs:
                if len(ref) == 1:
                    dependents[ref[0]].add(alias)
        work = list(receivers)
        while work:
            fresh = dependents[work.pop()] - receivers
            receivers.update(fresh)
            work.extend(fresh)
        for expr in ast.walk(method):
            if (isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name)
                    and expr.value.id in receivers):
                members.add(expr.attr)
                pending.append(expr.attr)
    return members


def _declaration(module, node, providers, modified):
    _require(module.local(node) and not node.keywords and not getattr(node, "type_params", None))
    record = _record(module.data["classes"], node)
    dispatch = record["python_constructor_dispatch"]
    # Re-qualify precisely these two exclusions below. All other barriers
    # (including mutation, custom allocation and replacement) still apply.
    _require(set(dispatch["reasons"]) <= {"decorated-class", "unsupported-inheritance"})
    _require(not set(dispatch["blocked_members"]) & (_DISPATCH | {"__init__", "__post_init__", "_missing_"}))
    members = _scope_names(node.body).bound
    _require(not members & _DISPATCH)
    methods = {}
    super_calls = set()
    for name in ("__init__", "__post_init__"):
        if name not in members:
            continue
        matches = [s for s in node.body if isinstance(s, ast.FunctionDef) and s.name == name]
        _require(len(matches) == 1 and _plain_function(matches[0]))
        method = matches[0]
        _record(record["methods"], method)
        args = method.args.posonlyargs + method.args.args
        _require(args)
        parents = {child: parent for parent in ast.walk(method) for child in ast.iter_child_nodes(parent)}
        for expr in parents:
            if isinstance(expr, ast.Name) and expr.id == "super":
                call = parents[expr]
                _require("super" not in module.bindings and isinstance(call, ast.Call) and call.func is expr
                         and not call.args and not call.keywords
                         and not any(isinstance(n, ast.arg) and n.arg == "super" for n in parents))
                attr = parents[call]
                _require(isinstance(attr, ast.Attribute) and attr.attr == name
                         and isinstance(parents[attr], ast.Call))
                super_calls.add(name)
        methods[name] = (module.path, f"{node.name}.{name}")
    bases = []
    for expr in node.bases:
        if isinstance(expr, ast.Subscript):
            target = module.resolve(expr.value)
            _require(target in {"collections.abc.MutableMapping", "collections.abc.Mapping"})
            bases.append(target)
        else:
            bases.append(module.resolve(expr))
    enum = bases and bases[-1] in {"enum.Enum", "enum.IntEnum", "enum.StrEnum"}
    if enum:
        _require(bases[:-1] in ([], ["builtins.str"], ["builtins.int"]) and not node.decorator_list)
        _require(not methods and "_missing_" not in members)
        values = [s for s in node.body if isinstance(s, (ast.Assign, ast.AnnAssign))]
        _require(values and all(isinstance(s.value, ast.Constant) for s in values))
        base = "enum"
    else:
        _require(len(bases) <= 1)
        base = bases[0] if bases else "builtins.object"
    fields = None
    generated = False
    slots = False
    if node.decorator_list:
        _require(len(node.decorator_list) == 1)
        decorator = node.decorator_list[0]
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        _require(module.resolve(target) == "dataclasses.dataclass")
        options = _options(decorator, {"init", "repr", "eq", "order", "unsafe_hash", "frozen",
                                       "match_args", "kw_only", "slots", "weakref_slot"})
        for key in options:
            _flag(options, key, False)
        generated = _flag(options, "init", True) and "__init__" not in methods
        slots = _flag(options, "slots", False)
        fields = _fields(module, node, options, members, providers, modified)
        counts = Counter(name for stmt in node.body for name in _scope_names([stmt]).bound)
        _require(all(counts[name] == 1 for name in fields))
        _require(not any(root == node.name and (attr == "*" or attr in fields)
                         for root, attr in module.modified))
    return _Declaration(node.lineno, base, methods.get("__init__"), methods.get("__post_init__"),
                        fields, generated, slots, members, super_calls, _receiver_dispatch(node, methods))


def _guard_path(module, guard, node, call):
    """Resolve direct pathlib writes, including (Path(...) / 'name').write_text(...)."""
    _require(isinstance(node.func, ast.Attribute) and node.func.attr in {"write_bytes", "write_text"})
    receiver = node.func.value
    if isinstance(receiver, ast.Name):
        bound = [s for s in ast.walk(guard) if isinstance(s, ast.Name) and s.id == receiver.id
                 and isinstance(s.ctx, (ast.Store, ast.Del))]
        _require(len(bound) == 1 and bound[0].lineno < node.lineno)
        statements = [s for s in ast.walk(guard) if isinstance(s, ast.Assign) and s.targets == bound]
        _require(len(statements) == 1)
        # A non-dominating assignment in a conditional cannot establish
        # the receiver. Require the same straight-line suite before use.
        _require(any(isinstance(suite, list) and statements[0] in suite and any(
            isinstance(s, ast.Expr) and s.value is node for s in suite[suite.index(statements[0]) + 1:]
        ) for parent in ast.walk(guard) for _, suite in ast.iter_fields(parent)))
        receiver = statements[0].value
    while isinstance(receiver, ast.BinOp) and isinstance(receiver.op, ast.Div):
        _require(isinstance(receiver.right, ast.Constant) and isinstance(receiver.right.value, str))
        receiver = receiver.left
    _require(isinstance(receiver, ast.Call) and module.resolve(receiver.func) == "pathlib.Path")
    return {"kind": "filesystem_write", "line": node.lineno,
            "target": call["attr"] if isinstance(node.func.value, ast.Name) else "pathlib.Path." + node.func.attr}


def _guard(module, tree):
    guards = [s for s in ast.walk(tree) if isinstance(s, ast.If) and _is_main_guard(s.test)]
    _require(len(guards) == 1 and guards[0] in tree.body)
    guard = guards[0]
    _require(isinstance(guard.test, ast.Compare) and isinstance(guard.test.ops[0], ast.Eq) and not guard.orelse)
    _require(not {"__name__", "__main__"} & module.bindings.keys())
    _require(not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda))
                     for n in ast.walk(guard)))
    delegates = []
    calls = module.data.get("main_block_calls", [])
    bindings = module.data.get("main_block_call_bindings", [])
    locations = {(n.lineno, n.col_offset): n for n in ast.walk(guard) if isinstance(n, ast.Call)}
    _require(len(calls) == len(bindings) == len(locations))
    extra = []
    for call, binding in zip(calls, bindings):
        node = locations.pop((call["line"], call["column"]), None)
        if node is None:
            raise _Unknown()
        if binding["kind"] == "local":
            name = binding["symbol"]
            _require(module.bindings.get(name) == binding and module.lines[name] < guard.lineno)
            delegates.append((module.path, name))
        if binding["kind"] == "import" and module.modules.candidates(binding["module"], module.path):
            target = module.resolve(node.func)
            _require(isinstance(target, tuple))
            delegates.append(target)
        if binding["kind"] == "unresolved":
            extra.append(_guard_path(module, guard, node, call))
    # Guard assignments are module globals. Reuse the ordinary effect collector
    # with those declarations, including exception handlers and boundary calls.
    names = _scope_names(guard.body).bound
    body = [ast.Global(names=sorted(names)), *guard.body] if names else guard.body
    wrapper = SimpleNamespace(body=body, args=ast.arguments(
        posonlyargs=[], args=[], vararg=None, kwonlyargs=[], kw_defaults=[], kwarg=None, defaults=[],
    ))
    effects = defaultdict(list)
    _extract_data_effects(wrapper, [], _extract_module_globals(tree) | names, _extract_import_aliases(tree),
                          "", observe=lambda kind, row: effects[kind].append(row))
    for row in extra:
        if row not in effects["boundary_effects"]:
            effects["boundary_effects"].append(row)
    return CallableProof("guard", guard.lineno, tuple(delegates), dict(effects))


@dataclass(frozen=True)
class _Construction:
    proof: CallableProof
    fields: dict[str, _Field]
    post: tuple[Owner, ...]
    members: set[str]
    receiver_members: set[str]


def _construct(declaration, parent):
    line = declaration.line
    fields = dict(parent.fields)
    fields.update(declaration.fields or {})
    post = parent.post
    if declaration.post:
        post = (declaration.post,)
        if "__post_init__" in declaration.super_calls:
            _require(parent.post)
            post += parent.post
    members = parent.members | declaration.members
    # A parent's captured self.method() edge or assignment may dispatch to a
    # different implementation or descriptor when called on the subclass.
    _require(not parent.receiver_members & declaration.members)
    if declaration.initializer:
        delegates = (declaration.initializer,)
        if "__init__" in declaration.super_calls and isinstance(declaration.base, tuple):
            _require(parent.proof.kind != "dataclass" or not declaration.post)
            delegates += (declaration.base,)
        proof = CallableProof("initializer", line, delegates, {})
    elif declaration.generated:
        # A property or another descriptor inherited over a field could
        # intercept assignment, even without a custom __setattr__.
        _require(not (fields.keys() & (parent.members - parent.fields.keys())))
        _require(not (parent.fields.keys() & declaration.members - (declaration.fields or {}).keys()))
        effects = defaultdict(list)
        delegates = []
        for field in fields.values():
            if field.init:
                effects["inputs"].append({"name": field.name, "kind": "param",
                                          "parameter_kind": "keyword_only" if field.keyword
                                          else "positional_or_keyword"})
            if field.instance and (field.init or field.has_factory or (declaration.slots and field.has_default)):
                effects["writes"].append({"name": f"self.{field.name}", "kind": "attribute", "line": field.line})
            if field.factory:
                delegates.append(field.factory)
        delegates.extend(post)
        proof = CallableProof("dataclass", line, tuple(delegates), dict(effects))
    else:
        proof = replace(parent.proof, line=line)
        if proof.kind == "dataclass":
            _require(not declaration.members & parent.fields.keys())
            if parent.post and declaration.post:
                proof = replace(proof, delegates=(*proof.delegates[:-len(parent.post)], *post))
    return _Construction(proof, fields, post, members, parent.receiver_members | declaration.receiver_members)


def _base(name):
    if name == "enum":
        kind, inputs = "enum", [{"kind": "param", "name": "value"}]
    elif name in _EXCEPTIONS:
        kind, inputs = "exception", [{"kind": "param", "name": "args", "parameter_kind": "var_positional"}]
    elif name in {"builtins.dict", "builtins.list"}:
        kind, inputs = "collection", [{"kind": "param", "name": "iterable"}]
    else:
        _require(name in {"builtins.object", "ast.NodeVisitor", "collections.abc.MutableMapping",
                          "collections.abc.Mapping"})
        kind, inputs = "object", []
    return _Construction(CallableProof(kind, 0, (), {"inputs": inputs} if inputs else {}), {}, (), set(), set())


def build_callable_owners(endpoint: DriftEndpoint, inventory: dict) -> dict[Owner, CallableProof]:
    """Collect private proofs once per endpoint. Never execute selected code."""
    accepted = endpoint.accepted
    snapshot = accepted.snapshot
    if accepted.inventory.source_snapshot is not snapshot:
        return {}
    paths = snapshot.language_paths("python")
    modules = PythonModuleIndex.build({path: accepted.inventory.inventory.get(path, {}) for path in paths})
    providers = {}
    classes = []
    functions = set()
    guards = {}
    metadata = set()
    mutations = {}
    namespace_calls = {}
    defaults = {}
    remaining = 128 << 20
    for path in sorted(paths):
        # A selected file with no declaration record can still change another
        # module's class. Require complete, source-bound mutation coverage.
        try:
            limit = min(remaining, 4 << 20)
            with (snapshot.root / path).open("rb") as stream:
                content = stream.read(limit + 1)
            remaining -= min(limit, len(content))
            _require(len(content) <= limit)
            _require(_sha256_bytes(content) == snapshot.captured_content_hashes.get(path))
            try:
                source = content.decode("utf-8")
            except UnicodeDecodeError:
                source = content.decode("cp1252")
            tree = ast.parse(source)
            data = inventory.get(path)
            module = None
            if (data and data.get("language") == "python" and valid_python_constructor_facts(data)
                    and data == accepted.inventory.inventory.get(path)
                    and path in accepted.admission.paths and accepted.admission.paths[path].complete):
                try:
                    module = _CallableModule(path, tree, data, modules)
                except _Unknown:
                    pass
            mutations[path] = _mutation_paths(tree, module)
        except (OSError, ValueError, SyntaxError, RecursionError):
            return {}
        if not module or not data:
            continue
        try:
            providers[path] = module
            if module.namespace:
                namespace_calls[path] = module.namespace
            for name, value in module.defaults.items():
                if module.counts[name] != 1:
                    continue
                if isinstance(value, (ast.Constant, ast.Tuple)):
                    defaults[path, name] = None
                elif isinstance(value, ast.Call):
                    try:
                        target = module.resolve(value.func)
                    except _Unknown:
                        continue
                    if isinstance(target, tuple):
                        defaults[path, name] = target
        except (OSError, ValueError, SyntaxError, RecursionError):
            continue
        for node in tree.body:
            try:
                if isinstance(node, ast.ClassDef):
                    classes.append((module, node))
                elif isinstance(node, ast.FunctionDef) and module.local(node) and _plain_function(node):
                    _record(data["functions"], node)
                    functions.add((path, node.name))
                    if not module.namespace and _metadata_visitor(module, node):
                        metadata.add((path, node.name))
            except (_Unknown, SyntaxError, RecursionError):
                continue
        if data.get("main_block"):
            try:
                guards[path, "__main__"] = _guard(module, tree)
            except (_Unknown, RecursionError):
                continue

    try:
        modified = set(_modified_imports(mutations, modules))
    except _Unknown:
        return {}
    metadata.difference_update(modified)
    unsafe = {path for path, helpers in namespace_calls.items() if not metadata.issuperset(helpers)}
    for path in unsafe:
        del providers[path]
    declarations = {}
    for module, node in classes:
        try:
            declarations[module.path, node.name] = _declaration(module, node, providers, modified)
        except (_Unknown, SyntaxError, RecursionError):
            continue
    functions = {owner for owner in functions if owner[0] not in unsafe and owner not in modified}
    resolved = {}
    active = set()

    def resolve(owner):
        if owner in resolved:
            return resolved[owner]
        _require(owner in declarations and owner[0] not in unsafe and owner not in active and len(active) < 100
                 and owner not in modified and (owner[0], "*") not in modified)
        active.add(owner)
        try:
            declaration = declarations[owner]
            base = declaration.base
            parent = resolve(base) if isinstance(base, tuple) else _base(base)
            _require(not isinstance(base, tuple) or parent.proof.kind != "enum")
            result = _construct(declaration, parent)
            for field in result.fields.values():
                if field.enum:
                    enum = resolve(field.enum)
                    _require(enum.proof.kind == "enum" and "__set__" not in enum.members)
                if field.imported_default:
                    _require(field.imported_default in defaults and field.imported_default[0] not in unsafe)
                    _require(field.imported_default not in modified)
                    target = defaults[field.imported_default]
                    if target:
                        _require(not {"__set__", "__delete__"} & resolve(target).members)
                if field.factory and field.factory not in functions:
                    resolve(field.factory)
            resolved[owner] = result
            return result
        finally:
            active.remove(owner)

    for owner in declarations:
        try:
            resolve(owner)
        except _Unknown:
            continue
    proofs = {owner: entry.proof for owner, entry in resolved.items()}
    for owner, guard in guards.items():
        if owner[0] not in unsafe and all(target in functions or target in proofs for target in guard.delegates):
            proofs[owner] = guard
    return proofs
