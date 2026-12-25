"""Compare verified Python boundary edges and explicitly selected dependency files."""

from __future__ import annotations

import ast
import json
import re
import tomllib
from collections import Counter, defaultdict, deque
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from llm_wiki_engine.canonical_json import compact_text
from llm_wiki_engine.knowledge_storage import KnowledgeStorageError, digest
from llm_wiki_engine.knowledge_storage_io import read_guarded
from llm_wiki_engine.source_selection import (
    SourceSelectionError,
    locate_exact_repository_path,
)
from llm_wiki_engine.validation import nearest_path_scope, portable_path_key

from .change_selection import _safe_diff_path
from .dependencies import _is_python_requirements_manifest_name
from .dependency_versions import _normal_python
from .drift_evidence import Collector
from .drift_facts import FactChange, RuleFacts, SourceFact
from .drift_snapshots import DriftEndpoint, DriftSnapshots
from .imports import build_module_path_resolver
from .packages import discover_packages, stamp_inventory_packages
from .python_stdlib import python_stdlib_module_names

_MAX_INPUT_BYTES = 16 * 1024 * 1024
_MAX_DECLARATION_CHARS = 16 * 1024
_QUALIFY_IMPORT = "Repair extraction or use an approved static import and scope"
_QUALIFY_MANIFEST = "Use an explicit supported static declaration and repeat comparison"

# Python inventories retain the original module, the imported name and the import kind.
_Import = tuple[str, str, str]
_Edge = tuple[str, str]
_Unresolved = tuple[str, str, str, str]
_Declaration = tuple[str, str]


def _paths(values: Iterable[str]) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError("Expected a collection of dependency paths")
    return tuple(sorted({_safe_diff_path(path) for path in values}))


def _artifact(root: Path, path: str) -> bytes | None:
    target = locate_exact_repository_path(root, path)
    return read_guarded(target, _MAX_INPUT_BYTES).content if target is not None else None


def _request(origin: str, scope: str, path: str | None, *, applicable: bool = True) -> Collector:
    return Collector(origin, compact_text([scope, path]), applicable=applicable)


def _boundary_owner(path: str, boundaries: Mapping[str, str]) -> str | None:
    scope = nearest_path_scope(path, boundaries)
    return boundaries[scope] if scope is not None else None


def _import_keys(node: ast.Import | ast.ImportFrom) -> Iterable[_Import]:
    if isinstance(node, ast.Import):
        return [(alias.name, alias.asname or alias.name, "import") for alias in node.names]
    module = "." * node.level + (node.module or "")
    return [(module, alias.name, "from") for alias in node.names]


def _import_handler(node: ast.ExceptHandler) -> bool:
    types = node.type.elts if isinstance(node.type, ast.Tuple) else (node.type,)
    return any(
        isinstance(kind, ast.Name) and kind.id in {"ImportError", "ModuleNotFoundError"}
        for kind in types
    )


def _lexical_imports(content: bytes) -> tuple[Counter[_Import], dict[_Import, set[str]], bool]:
    """Recover statement guards and verify that the inventory retained their imports."""
    tree = ast.parse(content)
    counts: Counter[_Import] = Counter()
    roles: dict[_Import, set[str]] = defaultdict(set)
    direct_loaders = {"__import__"}
    loader_modules = {"importlib": "import_module", "builtins": "__import__"}
    module_loaders = {(module, name) for module, name in loader_modules.items()}
    name_reads: set[str] = set()
    attribute_reads: set[tuple[str, str]] = set()
    pending: list[tuple[ast.AST, str]] = [(tree, "unconditional")]
    while pending:
        node, role = pending.pop()
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for key in _import_keys(node):
                counts[key] += 1
                roles[key].add(role)
            for alias in node.names:
                if isinstance(node, ast.Import) and alias.name in loader_modules:
                    module_loaders.add((alias.asname or alias.name, loader_modules[alias.name]))
                if (isinstance(node, ast.ImportFrom) and node.level == 0
                        and (node.module, alias.name) in {
                            ("importlib", "import_module"), ("builtins", "__import__"),
                        }):
                    direct_loaders.add(alias.asname or alias.name)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            name_reads.add(node.id)
        if (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load)
                and isinstance(node.value, ast.Name)):
            attribute_reads.add((node.value.id, node.attr))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            pending.extend(
                (child, "deferred" if field_name == "body" and role != "optional" else role)
                for field_name, value in ast.iter_fields(node)
                for child in (value if isinstance(value, list) else (value,))
                if isinstance(child, ast.AST)
            )
        elif isinstance(node, (ast.Try, ast.TryStar)):
            conditional = "conditional" if role == "unconditional" else role
            optional = any(_import_handler(handler) for handler in node.handlers)
            pending.extend((child, "optional" if optional else conditional) for child in node.body)
            pending.extend(
                (handler, "optional" if _import_handler(handler) else conditional)
                for handler in node.handlers
            )
            pending.extend((child, conditional) for child in (*node.orelse, *node.finalbody))
        else:
            if role == "unconditional" and isinstance(node, (
                ast.If, ast.For, ast.AsyncFor, ast.While, ast.Match, ast.With, ast.AsyncWith,
            )):
                role = "conditional"
            pending.extend((child, role) for child in ast.iter_child_nodes(node))
    # A loader reference can escape in an assignment or argument. Its callers
    # and targets cannot be inferred safely from the static import inventory.
    dynamic = bool(name_reads & direct_loaders or attribute_reads & module_loaders)
    return counts, roles, dynamic


@dataclass
class _Graph:
    selected: set[str]
    hard_gaps: set[str] = field(default_factory=set)
    edges: dict[_Edge, set[str]] = field(default_factory=lambda: defaultdict(set))
    origins: dict[_Edge, set[_Import]] = field(default_factory=lambda: defaultdict(set))
    unsettled: dict[str, set[_Import]] = field(default_factory=lambda: defaultdict(set))
    possible_targets: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    unresolved: dict[_Unresolved, set[tuple]] = field(default_factory=lambda: defaultdict(set))

    def can_compare_edge(self, edge: _Edge, other: _Graph) -> bool:
        source, target = edge
        return source not in self.hard_gaps and (
            target not in self.selected
            or (target not in self.possible_targets.get(source, ())
                and not (other.origins.get(edge, set()) & self.unsettled.get(source, set())))
        )


def _resolve_graph(
    endpoint: DriftEndpoint,
    boundaries: Mapping[str, str],
    planned: Mapping[str, Collector],
    rule: str,
) -> tuple[_Graph, list[dict]]:
    source = endpoint.accepted
    paths = source.admission.paths
    python = {path for path, outcome in paths.items() if outcome.language == "python"}
    incomplete = {path for path in python if not paths[path].complete}
    graph = _Graph(python)
    evidence: list[dict] = []
    if not planned:
        return graph, evidence
    inventory = {path: dict(source.inventory.inventory.get(path, {"language": "python"}))
                 for path in python}
    for path in incomplete:
        inventory[path]["imports"] = []
    if incomplete:
        # Keep admitted paths with failed extraction in the candidate index. Otherwise a
        # surviving alias can look uniquely resolved simply because another candidate failed.
        packages = discover_packages(str(source.snapshot.root), source_snapshot=source.snapshot)
        stamp_inventory_packages(
            inventory, packages, source_paths=tuple(python), project_root=source.snapshot.root,
        )
    resolver = build_module_path_resolver(inventory)
    stdlib = python_stdlib_module_names()

    for path, request in planned.items():
        outcome = paths[path]
        if outcome.language != "python":
            reason = "Boundary import resolution is unsupported for this source language"
        elif not outcome.complete:
            reason = "Import extraction is incomplete"
        else:
            reason = None
        if reason:
            graph.hard_gaps.add(path)
            evidence.append(request.unavailable(rule, reason, _QUALIFY_IMPORT))
            continue

        raw_imports = inventory[path].get("imports", [])
        try:
            content = read_guarded(source.snapshot.root / path, _MAX_INPUT_BYTES).content
            if digest(content) != source.snapshot.captured_content_hashes[path]:
                raise ValueError("Import source identity changed")
            counts, roles, dynamic = _lexical_imports(content)
            captured = Counter((item["module"], item["name"], item["type"]) for item in raw_imports)
            if captured != counts:
                raise ValueError("Import inventory differs from parsed source")
        except (KnowledgeStorageError, KeyError, TypeError, ValueError, SyntaxError, RecursionError):
            graph.hard_gaps.add(path)
            evidence.append(request.unavailable(
                rule, "Lexical import scopes could not be verified", _QUALIFY_IMPORT,
            ))
            continue

        owner = _boundary_owner(path, boundaries)
        missing = 0
        for key, modes in roles.items():
            module, name, kind = key
            reference = (module, name if kind == "from" else module, kind)
            candidates = resolver.import_candidates(module, name, path, import_type=kind)
            parents = resolver.candidates(module, path) if kind == "from" else set()
            if len(parents) > 1:
                candidates |= parents
            status = None
            if len(candidates) > 1:
                status = "ambiguous"
            elif (candidates | parents) & incomplete:
                status = "target-unavailable"
                candidates |= parents & incomplete
            elif not candidates and module.split(".", 1)[0] not in stdlib:
                status = "unresolved"

            if status:
                missing += counts[key]
                graph.unsettled[path].add(reference)
                graph.possible_targets[path].update(candidates)
                identity = (path, *reference)
                graph.unresolved[identity].add((status, tuple(sorted(modes)), tuple(sorted(candidates))))
            elif candidates:
                target, = candidates
                target_owner = _boundary_owner(target, boundaries)
                if target_owner is not None and owner != target_owner:
                    edge = (path, target)
                    graph.edges[edge].update(modes)
                    graph.origins[edge].add(reference)
        if dynamic:
            graph.unresolved[(path, "", "", "dynamic")].add(("runtime-import", (), ()))
        unresolved = bool(missing or dynamic)
        evidence.append(request.row(
            rule,
            observed=None if dynamic else counts.total(),
            emitted=counts.total() - missing,
            reason="Ambiguous, unresolved or runtime imports remain" if unresolved else None,
            recovery=_QUALIFY_IMPORT if unresolved else None,
        ))
    return graph, evidence


def _edge_changes(base: _Graph, head: _Graph, boundaries: Mapping[str, str]) -> Iterable[FactChange]:
    for edge in base.edges.keys() | head.edges.keys():
        if not (base.can_compare_edge(edge, head) and head.can_compare_edge(edge, base)):
            continue
        old, new = base.edges.get(edge), head.edges.get(edge)
        if old == new:
            continue
        source, target = edge
        owners = {"from": _boundary_owner(source, boundaries),
                  "to": _boundary_owner(target, boundaries), "target": target}
        before = SourceFact(source, compact_text({**owners, "modes": sorted(old)})) if old else None
        after = SourceFact(source, compact_text({**owners, "modes": sorted(new)})) if new else None
        modes = (old or set()) | (new or set())
        if modes == {"unconditional"}:
            yield FactChange("boundary-edge", compact_text(edge), before, after)
        else:
            category = "optional-edge" if modes == {"optional"} else "conditional-edge"
            yield FactChange(category, compact_text(edge), before, after, True,
                             "Import observations depend on a guard, fallback or deferred execution")

    for key in base.unresolved.keys() | head.unresolved.keys():
        path = key[0]
        if path in base.hard_gaps or path in head.hard_gaps:
            continue
        old, new = base.unresolved.get(key), head.unresolved.get(key)
        if old != new:
            before = SourceFact(path, compact_text(sorted(old))) if old else None
            after = SourceFact(path, compact_text(sorted(new))) if new else None
            yield FactChange("unresolved-import", compact_text(key), before, after, True,
                             "No unique verified internal import target")


_NAME = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
_REQUIREMENT = re.compile(rf"({_NAME})(?:\s*\[\s*({_NAME}(?:\s*,\s*{_NAME})*)\s*\])?\s*(.*)")
_SPECIFIER = re.compile(
    r"(?P<op>~=|==|!=|<=|>=|<|>)[ \t]*v?"
    r"(?:(?P<epoch>[0-9]+)!)?(?P<release>[0-9]+(?:\.[0-9]+)*)"
    r"(?:[-_.]?(?P<pre>a|b|c|rc|alpha|beta|pre|preview)[-_.]?(?P<pre_number>[0-9]+)?)?"
    r"(?:-(?P<post_short>[0-9]+)|[-_.]?(?P<post>post|rev|r)[-_.]?(?P<post_number>[0-9]+)?)?"
    r"(?:[-_.]?(?P<dev>dev)[-_.]?(?P<dev_number>[0-9]+)?)?"
    r"(?:(?P<wildcard>\.\*)|\+(?P<local>[a-z0-9]+(?:[-_.][a-z0-9]+)*))?",
    re.IGNORECASE | re.ASCII,
)
_PRE_LABELS = {"a": "a", "alpha": "a", "b": "b", "beta": "b", "c": "rc",
               "rc": "rc", "pre": "rc", "preview": "rc"}
_MARKER_NAMES = frozenset({
    "extra", "implementation_name", "implementation_version", "os_name",
    "platform_machine", "platform_python_implementation", "platform_release",
    "platform_system", "platform_version", "python_full_version", "python_version", "sys_platform",
})
_MARKER_OPERATORS = frozenset({"==", "!=", "<", "<=", ">", ">=", "in", "not in"})
_MARKER_TOKEN = re.compile(
    r"""[ \t]*("[A-Za-z0-9._+ *,!-]*"|'[A-Za-z0-9._+ *,!-]*'|[A-Za-z_][A-Za-z0-9_]*|==|!=|<=|>=|[<>()])"""
)
_HASH_START = re.compile(r"(?<!\S)--hash=")
_HASH = re.compile(r"--hash=sha256:[0-9A-Fa-f]{64}")
_ARCHIVE_SUFFIXES = (
    ".whl", ".zip", ".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tbz", ".tbz2",
    ".tar.xz", ".txz", ".tar.lz", ".tlz", ".tar.lzma",
)


def _decimal(value: str | None) -> str:
    return (value or "").lstrip("0") or "0"


def _normalize_specifier(text: str) -> str:
    match = _SPECIFIER.fullmatch(text)
    if not match:
        raise ValueError("Unsupported dependency version")
    op, pre, post, post_short, dev, wildcard, local = match.group(
        "op", "pre", "post", "post_short", "dev", "wildcard", "local",
    )
    release = [_decimal(part) for part in match["release"].split(".")]
    if ((wildcard or local) and op not in {"==", "!="}
            or wildcard and (pre or post or post_short or dev)
            or op == "~=" and len(release) < 2):
        raise ValueError("Unsupported version qualifier")
    if op != "~=" and not wildcard:
        while len(release) > 1 and release[-1] == "0":
            release.pop()
    epoch = _decimal(match["epoch"])
    suffix = ""
    if pre:
        suffix += _PRE_LABELS[pre.lower()] + _decimal(match["pre_number"])
    if post or post_short:
        suffix += ".post" + _decimal(post_short or match["post_number"])
    if dev:
        suffix += ".dev" + _decimal(match["dev_number"])
    if local:
        parts = re.split(r"[-_.]", local.lower())
        suffix += "+" + ".".join(_decimal(part) if part.isdecimal() else part for part in parts)
    prefix = f"{epoch}!" if epoch != "0" else ""
    return op + prefix + ".".join(release) + suffix + (wildcard or "")


def _marker(text: str) -> list:
    """Parse a bounded marker subset without accepting Python expression syntax."""
    tokens: deque[str] = deque()
    position = 0
    while position < len(text):
        match = _MARKER_TOKEN.match(text, position)
        if not match:
            raise ValueError("Unsupported dependency marker token")
        tokens.append(match[1])
        position = match.end()

    def take() -> str:
        if not tokens:
            raise ValueError("Incomplete dependency marker")
        return tokens.popleft()

    def value() -> list[str]:
        token = take()
        if token in _MARKER_NAMES:
            return ["name", token]
        if token.startswith(("'", '"')):
            return ["value", token[1:-1]]
        raise ValueError("Unsupported dependency marker operand")

    def atom() -> list:
        if tokens and tokens[0] == "(":
            take()
            grouped = junction("or", conjunction)
            if take() != ")":
                raise ValueError("Unclosed dependency marker group")
            return grouped
        left, op = value(), take()
        if op == "not":
            op += " " + take()
        right = value()
        if op not in _MARKER_OPERATORS or left[0] == right[0] == "value":
            raise ValueError("Unsupported dependency marker comparison")
        return [op, left, right]

    def conjunction() -> list:
        return junction("and", atom)

    def junction(op: str, parse: Callable[[], list]) -> list:
        values = [parse()]
        while tokens and tokens[0] == op:
            take()
            values.append(parse())
        return [op, *values] if len(values) > 1 else values[0]

    result = junction("or", conjunction)
    if tokens:
        raise ValueError("Unexpected trailing dependency marker tokens")
    return result


def _normalize_requirement(text: str) -> tuple[str, str]:
    if len(text) > _MAX_DECLARATION_CHARS:
        raise ValueError("Dependency declaration exceeds the text limit")
    declaration, delimiter, marker = text.partition(";")
    match = _REQUIREMENT.fullmatch(declaration.strip())
    if not match:
        raise ValueError("Unsupported dependency declaration")
    name, extras, version = match.groups()
    version = version.strip()
    if version.startswith("(") and version.endswith(")"):
        version = version[1:-1].strip()
    clauses = {_normalize_specifier(term.strip()) for term in version.removesuffix(",").split(",")} if version else set()
    marker = marker.strip(" \t")
    if delimiter and (not marker or len(marker) > 4096):
        raise ValueError("Unsupported dependency marker")
    condition = _marker(marker) if delimiter else None
    return _normal_python(name), compact_text({
        "extras": sorted({_normal_python(part) for part in extras.split(",")}) if extras else [],
        "version": sorted(clauses), "marker": condition,
    })


@dataclass
class _Manifest:
    present: bool
    entries: dict[_Declaration, set[str]] = field(default_factory=lambda: defaultdict(set))
    uncertain: set[_Declaration] = field(default_factory=set)
    omitted: int = 0
    unknown_entries: bool = False
    read_error: str | None = None

    @property
    def complete(self) -> bool:
        return not (self.omitted or self.read_error)

    def unsupported(self) -> None:
        self.unknown_entries = True
        self.omitted += 1

    def add(self, group: str, text: object) -> None:
        if not isinstance(text, str):
            self.unsupported()
            return
        try:
            name, value = _normalize_requirement(text)
        except (ValueError, RecursionError):
            stripped = text.strip()
            match = re.match(_NAME, stripped)
            remainder = stripped[match.end():].lstrip() if match else stripped
            if match and (not remainder or remainder[0] in "[<>=!~(@;"):
                self.uncertain.add((group, _normal_python(match.group())))
                self.omitted += 1
            else:
                self.unsupported()
        else:
            self.entries[(group, name)].add(value)


def _project_manifest(content: bytes, result: _Manifest) -> None:
    data = tomllib.loads(content.decode("utf-8"))
    project = data.get("project", {})
    if not isinstance(project, dict):
        result.unsupported()
        return
    dynamic = project.get("dynamic", [])
    tool = data.get("tool", {})
    if (not isinstance(dynamic, list) or any(not isinstance(item, str) for item in dynamic)
            or "dependencies" in dynamic
            or "optional-dependencies" in dynamic or "dependency-groups" in data
            or not isinstance(tool, dict) or "poetry" in tool):
        result.unsupported()

    optional = project.get("optional-dependencies", {})
    groups: dict[str, object] = {"": project.get("dependencies", [])}
    if not isinstance(optional, dict):
        result.unsupported()
    else:
        for group, values in optional.items():
            name = _normal_python(group)
            if not re.fullmatch(_NAME, group) or name in groups:
                result.unsupported()
            else:
                groups[name] = values
    for group, values in groups.items():
        if not isinstance(values, list):
            result.unsupported()
            continue
        for text in values:
            result.add(group, text)


def _requirements_source(text: str) -> bool:
    """Distinguish source syntax from named distribution requirements."""
    parts = text.split(maxsplit=1)
    if not parts:
        return False
    token = parts[0]
    archive = re.split(r"[;#?\[]", token, maxsplit=1)[0].lower().endswith(_ARCHIVE_SUFFIXES)
    return (
        token.startswith(("-", ".", "/", "~"))
        or "/" in token or "\\" in token or archive
        or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", token) is not None
    )


def _requirements_manifest(content: bytes, result: _Manifest) -> None:
    pending: list[str] = []
    for line in content.decode("utf-8-sig").splitlines():
        # Pip's inline comments start at whitespace. A quoted marker with a
        # literal outside the supported character set will be qualified as partial.
        line = line.strip()
        body, comment, _ = line.partition("#")
        if comment and (not body or body[-1].isspace()):
            line = body.rstrip()
        if not line:
            continue
        pending.append(line.removesuffix("\\"))
        if line.endswith("\\"):
            continue
        declaration = " ".join(pending)
        pending.clear()
        start = _HASH_START.search(declaration)
        if start and all(_HASH.fullmatch(token) for token in declaration[start.start():].split()):
            declaration = declaration[:start.start()].rstrip()
        if _requirements_source(declaration):
            result.unsupported()
        else:
            result.add("", declaration)
    if pending:
        result.unsupported()


def _manifest(root: Path, path: str) -> _Manifest:
    name = PurePosixPath(path).name
    supported = (
        name == "pyproject.toml"
        or _is_python_requirements_manifest_name(name) or name.endswith("-requirements.txt")
    )
    if not supported:
        return _Manifest(False, read_error="Unsupported dependency manifest format")
    try:
        raw = _artifact(root, path)
        result = _Manifest(raw is not None)
        if raw is not None:
            if name == "pyproject.toml":
                _project_manifest(raw, result)
            else:
                _requirements_manifest(raw, result)
    except (KnowledgeStorageError, SourceSelectionError, ValueError, TypeError, RecursionError):
        return _Manifest(False, read_error="Dependency manifest could not be read or parsed within the input limit")
    return result


def _manifest_row(result: _Manifest, other: _Manifest, request: Collector, rule: str) -> dict:
    if result.read_error:
        return request.unavailable(rule, result.read_error, _QUALIFY_MANIFEST)
    if not result.present and not other.present and not other.read_error:
        return request.unavailable(rule, "Configured dependency manifest is absent from both snapshots",
                                   "Confirm the accepted manifest path")
    emitted = sum(len(values) for values in result.entries.values())
    return request.row(
        rule, observed=emitted + result.omitted, emitted=emitted,
        reason="Unsupported dependency declarations or directives" if result.omitted else None,
        recovery=_QUALIFY_MANIFEST if result.omitted else None,
    )


def _manifest_changes(path: str, base: _Manifest, head: _Manifest) -> Iterable[FactChange]:
    if base.read_error or head.read_error:
        return
    for key in base.entries.keys() | head.entries.keys():
        if key in base.uncertain or key in head.uncertain:
            continue
        group, package = key
        old, new = base.entries.get(key), head.entries.get(key)
        if old == new or (not old and base.unknown_entries) or (not new and head.unknown_entries):
            continue
        old_values = [json.loads(item) for item in sorted(old or ())]
        new_values = [json.loads(item) for item in sorted(new or ())]
        before = SourceFact(path, compact_text(old_values)) if old_values else None
        after = SourceFact(path, compact_text(new_values)) if new_values else None
        category, reason = "direct-dependency", None
        if group:
            category, reason = "optional-dependency", "Declaration belongs to a Python extra"
        elif any(value["marker"] is not None for value in (*old_values, *new_values)):
            category = "conditional-dependency"
            reason = "Declaration applies only when its environment marker matches"
        yield FactChange(
            category, compact_text([path, group, package]), before, after, reason is not None, reason,
        )


def _lock_file(root: Path, path: str) -> tuple[SourceFact | None, str | None]:
    try:
        raw = _artifact(root, path)
    except (KnowledgeStorageError, SourceSelectionError):
        return None, "Lockfile could not be read within the input limit"
    return (SourceFact(path, digest(raw)) if raw is not None else None), None


def compare_dependencies(
    snapshots: DriftSnapshots,
    *,
    boundaries: Mapping[str, str] | None = None,
    manifests: Iterable[str] = (),
    lockfiles: Iterable[str] = (),
    rule: str = "dependencies",
) -> RuleFacts:
    """Compare accepted static Python facts from both verified commits.

    Boundary keys are source-root-relative directory prefixes (including "." for
    the root). The nearest declared prefix owns a path. Edges require two distinct
    declared owners. Manifest and lockfile paths are exact repository-relative
    inputs. Manifests support static PEP 621 project dependencies, extras and
    explicit requirements files. Lock-only changes require complete unchanged
    declarations from an explicit manifest in the same directory.
    """
    boundaries = dict(boundaries or {})
    for path, owner in boundaries.items():
        if path != ".":
            _safe_diff_path(path)
        if not isinstance(owner, str) or not owner.strip() or owner.strip() != owner:
            raise ValueError("Expected a nonempty normalized boundary identity")
    manifest_paths, lock_paths = _paths(manifests), _paths(lockfiles)
    configured = (*boundaries, *manifest_paths, *lock_paths)
    if len(set(map(portable_path_key, configured))) != len(set(configured)):
        raise ValueError("Ambiguous dependency policy path")
    if set(manifest_paths) & set(lock_paths):
        raise ValueError("A dependency path cannot be both a manifest and a lockfile")

    endpoints = {"base": snapshots.base, "head": snapshots.head}
    collectors: list[Collector] = []
    coverage: list[dict] = []
    changes: list[FactChange] = []
    imports = {}
    extraction = {}
    empty = {}
    declarations = {}
    locks = {}
    for scope, endpoint in endpoints.items():
        imports[scope] = {
            path: _request("dependency-resolution", scope, path)
            for path in endpoint.accepted.admission.paths
            if _boundary_owner(path, boundaries) is not None
        }
        extraction[scope] = (
            endpoint.accepted.admission.collectors(scope=scope, languages=("python",)) if boundaries else []
        )
        empty[scope] = _request("dependency-resolution", scope, None, applicable=bool(boundaries))
        declarations[scope] = {path: _request("dependency-declarations", scope, path) for path in manifest_paths}
        locks[scope] = {path: _request("dependency-lockfile", scope, path) for path in lock_paths}
        collectors.extend(extraction[scope])
        collectors.extend(imports[scope].values() or [empty[scope]])
        collectors.extend(declarations[scope].values())
        collectors.extend(locks[scope].values())

    def collect_graph(scope: str, endpoint: DriftEndpoint) -> _Graph:
        graph, rows = _resolve_graph(endpoint, boundaries, imports[scope], rule)
        if extraction[scope]:
            coverage.extend(endpoint.accepted.admission.evidence(rule, scope=scope, languages=("python",)))
        if rows:
            coverage.extend(rows)
        else:
            coverage.append(empty[scope].row(
                rule, observed=0, emitted=0,
                reason=None if boundaries else "No package boundaries declared",
            ))
        return graph

    base, head = (collect_graph(scope, endpoint) for scope, endpoint in endpoints.items())
    changes.extend(_edge_changes(base, head, boundaries))
    by_directory: dict[PurePosixPath, list[bool]] = defaultdict(list)
    for path in manifest_paths:
        before, after = (_manifest(endpoint.root, path) for endpoint in endpoints.values())
        coverage.extend((
            _manifest_row(before, after, declarations["base"][path], rule),
            _manifest_row(after, before, declarations["head"][path], rule),
        ))
        changes.extend(_manifest_changes(path, before, after))
        by_directory[PurePosixPath(path).parent].append(
            (before.present or after.present) and before.complete and after.complete
            and before.entries == after.entries
        )

    for path in lock_paths:
        (old, old_error), (new, new_error) = (_lock_file(endpoint.root, path) for endpoint in endpoints.values())
        for scope, fact, error in (("base", old, old_error), ("head", new, new_error)):
            request = locks[scope][path]
            if error or (old is None and new is None and not (old_error or new_error)):
                coverage.append(request.unavailable(
                    rule, error or "Configured lockfile is absent from both snapshots",
                    "Confirm the accepted lockfile path and input size",
                ))
            else:
                coverage.append(request.row(rule, observed=int(fact is not None), emitted=int(fact is not None)))
        if not (old_error or new_error) and old != new:
            paired = by_directory[PurePosixPath(path).parent]
            category = "lock-only" if paired and all(paired) else "lockfile"
            changes.append(FactChange(category, path, old, new, True,
                                      "Changed lockfile bytes require review of selected versions and transitive effects"))

    return RuleFacts(rule, "1", tuple(collectors), tuple(coverage), tuple(changes), (
        "Boundary edges cover static Python imports in the accepted source selection",
        "Optional and conditional imports do not establish runtime requirements",
        "Dependency declarations do not establish installed or transitive versions",
    ))
