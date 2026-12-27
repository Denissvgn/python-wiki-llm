"""Compare accepted Python modules and explicitly selected static API declarations."""

from __future__ import annotations

import ast
import keyword
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from llm_wiki_engine.canonical_json import compact_text
from llm_wiki_engine.validation import require_portable_relative_path

from ..extractors.python_bindings import _scope_names, _walrus_names
from ..extractors.python_contracts import (
    PARAM_VAR_KEYWORD,
    PARAM_VAR_POSITIONAL,
    _field_call,
    _unwrap_annotated,
    expression_to_str,
    extract_parameters,
    normalize_reference,
)
from ..extractors.python_extractor import _extract_import_aliases
from .drift_admission import Admission, PathOutcome
from .drift_evidence import Collector
from .drift_facts import FactChange, RuleFacts, SourceFact
from .drift_snapshots import DriftSnapshots, DriftSource
from .source_snapshot import _sha256_bytes

_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
_FIELD_PROPERTIES = ("default", "default_factory", "value", "alias", "validation_alias",
                     "serialization_alias", "constraints")
_RECOVER_API = "Restore admitted extraction or narrow the protected policy to uniquely supported declarations"


def _export_path(path: str) -> str:
    return require_portable_relative_path(path, required_suffix=".py")


@dataclass(frozen=True)
class PythonExport:
    """One trusted public identity and the places to look for its declaration.

    ``name`` is a top-level class or function, or a directly declared
    ``Class.member``. Paths are relative to the selected source root. An empty
    path tuple searches all accepted Python files. Alternative paths let a
    declaration retain its policy identity across a move.
    """

    identity: str
    name: str
    paths: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.identity, str) or not self.identity or self.identity != self.identity.strip():
            raise ValueError("Expected a normalized public Python identity")
        parts = self.name.split(".") if isinstance(self.name, str) else ()
        if not 1 <= len(parts) <= 2 or any(not part.isidentifier() or keyword.iskeyword(part) for part in parts):
            raise ValueError("Expected a Python declaration or Class.member name")
        if isinstance(self.paths, (str, bytes)):
            raise ValueError("Expected a collection of public Python candidate paths")
        paths = tuple(sorted(_export_path(path) for path in self.paths))
        if len(set(paths)) != len(paths):
            raise ValueError("Duplicate public Python candidate path")
        object.__setattr__(self, "paths", paths)


@dataclass(frozen=True)
class _Namespace:
    direct: Mapping[str, list[ast.stmt]]
    uncertain: set[str]

    @classmethod
    def capture(cls, body: list[ast.stmt], *, members: bool = False) -> _Namespace:
        direct: dict[str, list[ast.stmt]] = defaultdict(list)
        uncertain = set()
        indirect = []
        for statement in body:
            if isinstance(statement, (ast.ClassDef, *_FUNCTIONS)):
                direct[statement.name].append(statement)
            elif members and isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
                direct[statement.target.id].append(statement)
            elif members and isinstance(statement, ast.Assign) and all(isinstance(t, ast.Name) for t in statement.targets):
                for target in statement.targets:
                    if isinstance(target, ast.Name):
                        direct[target.id].append(statement)
            else:
                indirect.append(statement)
                continue
            # Defaults, decorators, bases and value expressions can write to
            # this namespace while the declaration is being created.
            uncertain.update(_walrus_names(statement))
        return cls(direct, uncertain | _scope_names(indirect).bound)

    def locate(self, name: str) -> tuple[ast.stmt | None, str | None]:
        direct = self.direct.get(name, ())
        if len(direct) > 1:
            return None, f"multiple declarations ({len(direct)})"
        if name in self.uncertain or "*" in self.uncertain:
            return None, "conditional, imported or rebound declaration"
        if not direct and "__getattr__" in (self.direct.keys() | self.uncertain):
            return None, "dynamic attribute lookup"
        return (direct[0] if direct else None), None


@dataclass(frozen=True)
class _Module:
    namespace: _Namespace
    inventory: dict
    aliases: Mapping[str, str]

    @classmethod
    def capture(cls, source: DriftSource, path: str) -> _Module:
        data = (source.snapshot.root / path).read_bytes()
        if _sha256_bytes(data) != source.snapshot.captured_content_hashes.get(path):
            raise ValueError("Python input no longer matches the accepted snapshot")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("cp1252")
        tree = ast.parse(text)
        return cls(_Namespace.capture(tree.body), source.inventory.inventory.get(path, {}),
                   _extract_import_aliases(tree))

    def declaration(self, symbol: str) -> tuple[dict | None, str | None]:
        owner, _, member = symbol.partition(".")
        node, reason = self.namespace.locate(owner)
        if reason or node is None:
            return None, reason
        if isinstance(node, ast.ClassDef):
            records = _records(self.inventory.get("classes", ()), owner, node)
            if len(records) != 1:
                return None, "class inventory does not identify one declaration"
            record = records[0]
            if member:
                return self._member(node, record, member)
            return _class_value(node, record), None
        if isinstance(node, _FUNCTIONS) and not member:
            if len(_records(self.inventory.get("functions", ()), owner, node)) == 1:
                return _signature(node, mode="function"), None
            return None, "function inventory does not identify one declaration"
        return None, "unsupported owner or declaration"

    def _member(self, owner: ast.ClassDef, record: dict, member: str) -> tuple[dict | None, str | None]:
        node, reason = _Namespace.capture(owner.body, members=True).locate(member)
        if reason or node is None:
            return None, reason
        if isinstance(node, _FUNCTIONS):
            if len(_records(record.get("methods", ()), member, node)) != 1:
                return None, "method inventory does not identify one declaration"
            decorators = {normalize_reference(item, self.aliases).removeprefix("builtins.")
                          for item in node.decorator_list}
            modes = decorators & {"staticmethod", "classmethod", "property", "functools.cached_property"}
            if len(modes) > 1:
                return None, "ambiguous method binding"
            return _signature(node, mode=next(iter(modes), "method")), None
        if isinstance(node, (ast.AnnAssign, ast.Assign)):
            fields = _records(record.get("attributes", ()), member, node)
            if len(fields) == 1:
                return _field_value(fields[0], node, self.aliases)
        return None, "unsupported class member declaration"


def _records(records: Iterable[dict], name: str, node: ast.stmt) -> list[dict]:
    # The source line joins AST and inventory within one endpoint. It never
    # participates in an identity or compared value.
    return [record for record in records if record.get("name") == name and record.get("line") == node.lineno]


def _digest(value: str) -> str:
    return _sha256_bytes(value.encode("utf-8"))


def _type_value(expression: str) -> str:
    if not expression:
        return ""
    tree = ast.parse(expression, mode="eval")
    # String/byte literals can include private values, even in annotations.
    if any(isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)) for node in ast.walk(tree)):
        return _digest(expression)
    return expression


def _decorators(node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    return [_type_value(expression_to_str(item)) for item in node.decorator_list]


def _type_parameters(node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    # The source extractor runs on both pre- and post-PEP 695 interpreters.
    return [_digest(expression_to_str(item)) for item in getattr(node, "type_params", ())]


def _class_value(node: ast.ClassDef, record: dict) -> dict:
    return {
        "kind": "class",
        "class_kind": record["kind"],
        "model_kind": record.get("model_kind"),
        "bases": [_type_value(expression_to_str(base)) for base in node.bases],
        "keywords": [[item.arg, _type_value(expression_to_str(item.value))] for item in node.keywords],
        "type_parameters": _type_parameters(node),
        "decorators": _decorators(node),
    }


def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef, *, mode: str) -> dict:
    parameters = extract_parameters(node.args)
    if mode not in {"function", "staticmethod"} and (node.args.posonlyargs or node.args.args):
        parameters.pop(0)
    return {
        "kind": "signature",
        "binding": mode,
        "async": isinstance(node, ast.AsyncFunctionDef),
        "parameters": [{
            "name": item["name"],
            "kind": item["kind"],
            "type": _type_value(item["type"]),
            "required": "default" not in item and item["kind"] not in {PARAM_VAR_POSITIONAL, PARAM_VAR_KEYWORD},
            **({"default_digest": _digest(item["default"])} if "default" in item else {}),
        } for item in parameters],
        "returns": _type_value(expression_to_str(node.returns)),
        "type_parameters": _type_parameters(node),
        "decorators": _decorators(node),
    }


def _field_type(annotation: ast.expr, aliases: Mapping[str, str]) -> str:
    if isinstance(annotation, ast.Subscript):
        base, metadata = _unwrap_annotated(annotation, aliases)
        retained = [item for item in metadata if _field_call(item, aliases) is None]
        if len(retained) != len(metadata):
            # The extracted field properties represent Field metadata. Keep it
            # out of the type spelling so descriptions and examples stay neutral.
            if not retained:
                return expression_to_str(base)
            inner = ", ".join(expression_to_str(item) for item in [base, *retained])
            return f"{expression_to_str(annotation.value)}[{inner}]"
    return expression_to_str(annotation)


def _field_value(
    record: dict, node: ast.AnnAssign | ast.Assign, aliases: Mapping[str, str],
) -> tuple[dict | None, str | None]:
    properties = {unknown["property"] for unknown in record.get("unknowns", ())}
    unresolved = sorted(name for name in properties if name in _FIELD_PROPERTIES or name.startswith("constraint:"))
    if unresolved:
        return None, "unresolved field properties: " + ", ".join(unresolved)
    annotation = record.get("type", "")
    if annotation and isinstance(node, ast.AnnAssign):
        annotation = _field_type(node.annotation, aliases)
    value = {"kind": "field", "type": _type_value(annotation)}
    value.update({key: record[key] for key in ("required", "nullable") if key in record})
    for key in _FIELD_PROPERTIES:
        if key in record:
            value[key + "_digest"] = _digest(compact_text(record[key]))
    return value, None


def _module_fact(path: str) -> SourceFact:
    return SourceFact(path, compact_text({"kind": "module", "path": PurePosixPath(path).with_suffix("").as_posix()}))


def _moved_modules(removed: list[str], added: list[str]) -> dict[str, str]:
    """Pair files with equal content, such as the empty initializers of packages.

    A single file on each side has moved. Of several, those belong together
    whose paths end alike, if no other pair competes. The rest went and came.
    """
    if len(removed) == len(added) == 1:
        return {removed[0]: added[0]}

    def by_end(paths: set[str], length: int) -> dict[tuple[str, ...], list[str]]:
        groups: dict[tuple[str, ...], list[str]] = defaultdict(list)
        for path in sorted(paths):
            if path.count("/") >= length - 1:
                groups[tuple(path.rsplit("/", length)[-length:])].append(path)
        return groups

    moves: dict[str, str] = {}
    left, right = set(removed), set(added)
    for length in range(max(path.count("/") for path in (*removed, *added)) + 1, 0, -1):
        olds, news = by_end(left, length), by_end(right, length)
        for end in olds.keys() & news.keys():
            if len(olds[end]) == len(news[end]) == 1:
                moves[olds[end][0]] = news[end][0]
            left.difference_update(olds[end])
            right.difference_update(news[end])
    return moves


def _module_changes(
    sides: Mapping[str, DriftSource], departed: Mapping[str, set[str]],
) -> tuple[list[FactChange], dict[str, dict[str, str]]]:
    by_digest: dict[str, dict[str, list[str]]] = {scope: defaultdict(list) for scope in sides}
    gaps: dict[str, dict[str, str]] = {scope: {} for scope in sides}
    for scope, source in sides.items():
        for path in sorted(departed[scope]):
            outcome = source.admission.paths.get(path)
            digest = source.snapshot.captured_content_hashes.get(path)
            if not outcome or not outcome.complete or not digest:
                gaps[scope][path] = f"{path}: candidate module is unavailable"
            # Keep even unadmitted candidates in matching so they cannot make a
            # counterpart with the same bytes look like a deletion or addition.
            if digest:
                by_digest[scope][digest].append(path)

    changes = []
    base, head = by_digest["base"], by_digest["head"]
    for digest in sorted(base.keys() | head.keys()):
        removed, added = base.get(digest, []), head.get(digest, [])
        moves = _moved_modules(removed, added) if removed and added else {}
        for old, new in moves.items():
            if old in gaps["base"] or new in gaps["head"]:
                reason = f"module move counterpart is unavailable: {old}, {new}"
                gaps["base"][old] = gaps["head"][new] = reason
            else:
                changes.append(FactChange("python-module", old, _module_fact(old), _module_fact(new)))
        changes.extend(FactChange("python-module", path, _module_fact(path), None)
                       for path in removed if path not in moves and path not in gaps["base"])
        changes.extend(FactChange("python-module", path, None, _module_fact(path))
                       for path in added if path not in moves.values() and path not in gaps["head"])
    return changes, gaps


def _extract_symbol(
    entry: PythonExport, paths: set[str], source: DriftSource, parsed: dict[str, _Module | None],
) -> tuple[SourceFact | None, str | None]:
    matches = []
    gaps = []
    for path in sorted(paths):
        outcome = source.admission.paths.get(path)
        if not outcome or not outcome.complete:
            gaps.append(f"{path}: extraction unavailable")
            continue
        try:
            if path not in parsed:
                parsed[path] = _Module.capture(source, path)
            module = parsed[path]
            value, reason = module.declaration(entry.name) if module else (None, "exact declaration unavailable")
        except (OSError, SyntaxError, UnicodeError, ValueError, RecursionError):
            if path not in parsed:
                parsed[path] = None
            value, reason = None, "exact declaration unavailable"
        if reason:
            gaps.append(f"{path}: {reason}")
        if value is not None:
            matches.append(SourceFact(path, compact_text(dict(value, symbol=entry.name))))
    if len(matches) > 1:
        gaps.append("ambiguous declaration paths: " + ", ".join(item.source for item in matches))
    if gaps:
        return None, "; ".join(gaps)
    return (matches[0] if matches else None), None


def _exists_exact(root: Path, relative: str, children: dict[Path, set[str]]) -> bool:
    # A configured candidate may have moved to another spelling. Filesystem
    # aliasing on case-insensitive hosts does not establish exact presence.
    directory = root
    for part in PurePosixPath(relative).parts:
        if directory not in children:
            try:
                children[directory] = {child.name for child in directory.iterdir()}
            except (FileNotFoundError, NotADirectoryError):
                children[directory] = set()
        if part not in children[directory]:
            return False
        directory /= part
    return True


def compare_python(
    snapshots: DriftSnapshots, *, public_api: Iterable[PythonExport] = (), rule: str = "python-api",
) -> RuleFacts:
    """Collect selected module changes and allowlisted Python declaration changes."""
    exports = tuple(public_api)
    if any(not isinstance(item, PythonExport) for item in exports):
        raise ValueError("Expected trusted PythonExport policy entries")
    if len({item.identity for item in exports}) != len(exports):
        raise ValueError("Duplicate public Python identity")

    sides = {"base": snapshots.base.accepted, "head": snapshots.head.accepted}
    selected = {scope: set(source.snapshot.language_paths("python")) for scope, source in sides.items()}
    # A file that cannot be parsed was no module, so it can neither come nor go.
    departed = {"base": selected["base"] - selected["head"] - sides["base"].admission.left_out,
                "head": selected["head"] - selected["base"] - sides["head"].admission.left_out}
    candidates = {(scope, entry.identity): paths.intersection(entry.paths) if entry.paths else paths
                  for scope, paths in selected.items() for entry in exports}
    admissions = {}
    for scope, source in sides.items():
        relevant = departed[scope].union(*(candidates[scope, entry.identity] for entry in exports))
        admissions[scope] = Admission({
            path: source.admission.paths.get(path, PathOutcome(
                "python", "unavailable", reason="Missing Python extraction response", recovery=_RECOVER_API,
            )) for path in sorted(relevant)
        })
    modules = {scope: Collector("python-modules", scope) for scope in sides}
    declarations = {(scope, entry.identity): Collector("python-declaration", compact_text([scope, entry.identity]))
                    for scope in sides for entry in exports}
    collectors = [*modules.values(), *declarations.values()]
    for scope, admission in admissions.items():
        collectors.extend(admission.collectors(scope=scope, languages=("python",)))

    changes, gaps = _module_changes(sides, departed)
    rows = []
    parsed: dict[str, dict[str, _Module | None]] = {scope: {} for scope in sides}
    children: dict[str, dict[Path, set[str]]] = {scope: {} for scope in sides}
    for scope in sides:
        rows.extend(admissions[scope].evidence(rule, scope=scope, languages=("python",)))
        problems = gaps[scope]
        rows.append(modules[scope].row(
            rule, observed=len(selected[scope]), emitted=len(selected[scope]) - len(problems),
            reason="; ".join(sorted(set(problems.values()))) or None,
            recovery="Restore complete module evidence or resolve the move identity" if problems else None,
        ))
    for entry in exports:
        facts = {}
        complete = True
        for scope, source in sides.items():
            request = declarations[scope, entry.identity]
            paths = candidates[scope, entry.identity]
            try:
                excluded = sorted(path for path in set(entry.paths) - paths
                                  if _exists_exact(source.snapshot.root, path, children[scope]))
            except OSError:
                fact, reason = None, "could not verify configured Python candidate paths"
            else:
                if excluded:
                    fact, reason = None, "outside the accepted Python selection: " + ", ".join(excluded)
                else:
                    fact, reason = _extract_symbol(entry, paths, source, parsed[scope])
            facts[scope] = fact
            complete &= reason is None
            rows.append(request.row(rule, observed=1, emitted=int(reason is None), reason=reason,
                                    recovery=_RECOVER_API if reason else None))
        if complete and facts["base"] != facts["head"]:
            changes.append(FactChange("python-api", entry.identity, facts["base"], facts["head"]))
    return RuleFacts(rule, "1", tuple(collectors), tuple(rows), tuple(changes))
