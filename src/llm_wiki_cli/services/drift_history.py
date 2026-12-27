"""Prove legacy entry transfers over immutable, Git-verified endpoint blobs.

Only use inside open_drift_snapshots. A proof is local to that invocation.
Never read approvals or migration assertions from the proposed tree.
"""

from __future__ import annotations

import ast
import sys
import time
import tomllib
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path
from urllib.parse import urlsplit

from markdown_it import MarkdownIt

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest
from llm_wiki_engine.knowledge_links import _build_page_registry, _classify_target
from llm_wiki_engine.knowledge_storage import MAX_OBJECT_BYTES
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.markdown_sections import GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, collect_wiki_pages

from ..extractors.python_bindings import _definition_expressions, _parameters, _scope_names
from ..extractors.python_extractor import _is_main_guard
from . import entrypoints
from .drift_admission import named_paths
from .drift_lookups import LookupLimits
from .drift_report import _require
from .drift_sections import RecordedOwnership, _identity, _wiki_root
from .drift_snapshots import DriftEndpoint, DriftSnapshots
from .extraction_service import _allocated_workflows, _caller_components
from .python_imports import PythonModuleIndex
from .workflow_migration import (
    WorkflowDestination,
    has_generated_surface_shape,
    has_neutral_generated_behavior,
    rendered_workflow_references,
    rewrite_workflow_links,
)

_Binding = tuple[str, str, str]
_ERRORS = (ValueError, KeyError, IndexError, TypeError, AttributeError, OSError, RecursionError, SyntaxError, OverflowError)


@dataclass(frozen=True)
class HistoricalProof:
    moves: Mapping[str, str]
    bindings: Mapping[str, _Binding]
    limitations: tuple[str, ...]


class _History:
    """One bounded read of retained Markdown, including non-registry documents."""

    def __init__(self, endpoint: DriftEndpoint, recorded: RecordedOwnership, wiki_dir: str,
                 limits: LookupLimits, deadline: float):
        self.endpoint = endpoint
        self.recorded = recorded
        self.root = _wiki_root(endpoint, wiki_dir)
        verified = recorded._verified
        if (not verified or verified.identity != _identity(endpoint)
                or verified.budget.session.root != self.root
                or verified.snapshot.manifest_hash != recorded.manifest_hash
                or not endpoint.accepted.admission.complete):
            raise ValueError("unverified entry ownership")
        self.pages = verified.pages
        self.modules = {path: row["module_page"] for path, row in verified.manifest.sources.items()}
        self.inventory = endpoint.accepted.inventory.inventory
        self.deadline = deadline
        # Reserve a second read for rechecks and bound retained text on both sides.
        allowance = min(limits.bytes // 2, limits.total_bytes // 2, limits.memory_bytes // 8,
                        limits.total_decoded_bytes, limits.recheck_bytes)
        _require(allowance > 0, "historical byte budget")
        reader = StorageReadSession(self.root, max_bytes=allowance)
        self.docs: dict[str, str] = {}
        with reader.phase():
            for path in self.root.rglob("*"):
                self.check_time()
                if path.suffix.casefold() != ".md" or not path.is_file():
                    continue
                relative = path.relative_to(self.root)
                if (relative.parts[0] == "legacy"
                        or relative.parts[0].startswith(DEFAULT_LAYOUT.page_move_recovery_prefix)):
                    continue
                _require(len(self.docs) < min(limits.records, limits.total_records, limits.recheck_operations),
                         "historical document budget")
                key = relative.as_posix()
                self.docs[key] = reader.read(key, MAX_OBJECT_BYTES).decode("utf-8")
        self.remaining = allowance - reader.bytes_read
        reader.maximum += reader.bytes_read
        reader.recheck()

    def check_time(self) -> None:
        _require(time.monotonic() < self.deadline, "historical time budget")

    def source(self, path: str) -> bytes:
        snapshot = self.endpoint.accepted.snapshot
        expected = snapshot.captured_content_hashes.get(path)
        _require(expected and self.remaining > 0, "uncaptured or oversized historical source")
        with (snapshot.root / path).open("rb") as stream:
            raw = stream.read(min(self.remaining, 4 << 20) + 1)
        self.remaining -= len(raw)
        _require(self.remaining >= 0 and len(raw) <= 4 << 20 and sha256_digest(raw) == expected,
                 "unverified historical source")
        return raw


def _behavior(text: str) -> str:
    """Require a single, real, final Behavior section. Keep authored bytes exact."""
    tokens = MarkdownIt("commonmark").parse(text)
    headings = [(token, tokens[i + 1].content) for i, token in enumerate(tokens)
                if token.type == "heading_open" and token.tag in {"h1", "h2"}]
    sections = [token for token, name in headings if name.casefold() == "behavior"]
    generated = [(token, name) for token, name in headings if token.level == 0 and token.tag == "h2"
                 and name in {"Sequence", "Call sequence"}]
    _require(len(generated) == 1, "ambiguous generated section")
    _require(len(sections) == 1 and sections[0] is headings[-1][0] and sections[0].tag == "h2"
             and sections[0].level == 0, "ambiguous Behavior")
    lines = text.split("\n")
    span = sections[0].map
    if not span:
        raise ValueError("unpositioned Behavior")
    start = span[0]
    _require(lines[start] == "## Behavior", "noncanonical Behavior")
    token, heading = generated[0]
    if not token.map:
        raise ValueError("unpositioned generated section")
    marker = ("<!-- Auto-generated from static call edges.",) if heading == "Call sequence" else (
        "<!-- Auto-generated static call-chain projection.", "<!-- Auto-detected call chain.",
    )
    # The optional overview precedes the marker on newer flow pages.
    # Require the actual comment inside this section, never a code sample.
    begin = token.map[1]
    end = next(other.map[0] for other, _ in headings if other.map and other.map[0] >= begin)
    _require(sum(1 for item in tokens if item.type == "html_block" and item.level == 0 and item.map
                 and begin <= item.map[0] < end and item.content.startswith(marker)) == 1,
             "missing generated section marker")
    _require(lines[start + 1] == "", "ambiguous Behavior boundary")
    body = "\n".join(lines[start + 2:])
    _require(body.strip(), "empty Behavior")
    return body


def _workflows(side: _History):
    owners = defaultdict(list)
    for name, source, symbol, row in _allocated_workflows(side.inventory):
        owners[source, symbol].append((WorkflowDestination(name, source, symbol), row["modules_touched_paths"]))
    return owners


def _workflow_move(old, base, head, before, after):
    page = base.pages[old]
    source, name = page["source_path"], page["id"]
    _require(page["kind"] == "workflows" and old == canonical_path(PageKind.WORKFLOWS, name)
             and source and base.recorded.source_at(old) == source, "missing base owner")
    matches = [(owner, touched) for (file, _), group in before.items() if file == source
               for owner, touched in group if name in {owner.legacy, owner.name}
               and owner.accepts(name, source, base.docs[old])]
    _require(len(matches) == 1, "ambiguous base workflow")
    (original, prior_modules), = matches
    key = source, original.symbol
    if key not in after:
        return None  # A real retirement is handled by the normal roster comparison.
    _require(len(after[key]) == 1, "ambiguous successor")
    (successor, current_modules), = after[key]
    new = successor.path
    if new == old:
        return None  # A missing live page has not been migrated.
    _require(not any(portable_path_key(path) == portable_path_key(new) for path in base.docs)
             and not any(portable_path_key(item.path) == portable_path_key(old)
                         for group in after.values() for item, _ in group), "occupied or missing successor")
    for side, path, touched in ((base, old, prior_modules), (head, new, current_modules)):
        modules = sorted({side.modules[relative] for relative in touched})
        links = ", ".join(f"[{page}](../modules/{page}.md)" for page in modules)
        _require(side.docs[path].split("\n", 4)[3] == "**Modules involved:** " + links,
                 "unverified workflow module links")
        _require(sum(symbol == original.symbol for symbol, _, _ in
                     _caller_components(side.inventory[source])) == 1, "ambiguous declaration")
    _require(head.pages[new]["source_path"] == source and head.recorded.source_at(new) == source
             and successor.accepts(successor.name, source, head.docs[new]), "invalid successor")
    return new


def _setuptools_backend(side: _History, project: dict) -> None:
    """Support declarative discovery or a direct wheel-hook re-export only."""
    root = side.endpoint.proposed.snapshot.root
    _require(not any((root / p).exists() for p in ("setup.py", "setup.cfg")), "mixed setup configuration")
    build = project.get("build-system", {})
    backend = build.get("build-backend", "setuptools.build_meta")
    if backend == "setuptools.build_meta":
        _require("backend-path" not in build, "unverified backend search path")
        return
    # A wrapper need not be selected for analysis. Use only its immutable
    # endpoint tree, rechecked by open_drift_snapshots, never an import.
    _require(build.get("backend-path") == ["."] and backend.isidentifier()
             and not (root / backend).exists(), "unknown build backend")
    with (root / (backend + ".py")).open("rb") as stream:
        raw = stream.read(min(side.remaining, 4 << 20) + 1)
    side.remaining -= len(raw)
    _require(side.remaining >= 0 and len(raw) <= 4 << 20, "oversized build backend")
    provider = None
    delegated = False
    postponed = False
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            continue
        if isinstance(node, ast.ImportFrom) and node.module == "setuptools" and not node.level:
            item, = node.names
            _require(not provider and item.name == "build_meta"
                     and not any((root / p).exists() for p in ("setuptools.py", "setuptools")),
                     "ambiguous backend import")
            provider = item.asname or item.name
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom) and node.module == "__future__":
                postponed |= any(item.name == "annotations" for item in node.names)
            modules = ([item.name for item in node.names] if isinstance(node, ast.Import)
                       else [node.module] if not node.level else [])
            _require(modules and all(name and name in sys.stdlib_module_names
                                     and not (root / name).exists() and not (root / (name + ".py")).exists()
                                     for name in modules)
                     and all(item.name != "*" and (item.asname or item.name) not in {provider, "build_wheel"}
                             for item in node.names), "unverified backend imports")
        elif isinstance(node, ast.FunctionDef):
            defaults = [*node.args.defaults, *node.args.kw_defaults]
            _require(postponed and node.name not in {provider, "build_wheel"} and not node.decorator_list
                     and all(item is None or isinstance(item, ast.Constant) for item in defaults),
                     "dynamic backend definition")
        elif isinstance(node, ast.Assign):
            target, = node.targets
            _require(isinstance(target, ast.Name) and target.id != provider
                     and isinstance(node.value, ast.Attribute) and isinstance(node.value.value, ast.Name)
                     and node.value.value.id == provider and node.value.attr == target.id, "dynamic wheel hook")
            if isinstance(target, ast.Name) and target.id == "build_wheel":
                delegated = True
        else:
            raise ValueError("dynamic build backend")
    _require(delegated, "unverified wheel hook")


# Only model initialization using these standard-library facilities. Neither
# import machinery nor arbitrary code obtained from a package is trusted.
_IMPORTS = {
    "__future__.annotations", "importlib", "importlib.metadata", "pathlib.Path", "tomllib", "re",
    "collections.abc.Iterator", "collections.abc.Mapping", "contextlib.contextmanager",
    "contextvars.ContextVar", "types.MappingProxyType", "types.ModuleType",
}
_CALLS = {
    "any", "bool", "dict", "isinstance", "len", "list", "sorted", "str", "tuple", "hash",
    "TypeError", "ValueError", "AttributeError", "Path", "MappingProxyType", "ContextVar",
}
_MEMBERS = {
    "Distribution", "discover", "resolve", "parent", "metadata", "read_text", "is_file",
    "name", "loads", "get_all", "strip", "get", "items", "compile", "fullmatch", "update",
}


class _PackageSearch(ast.NodeVisitor):
    """Check import-time code, including direct calls into captured registration modules."""

    def __init__(self, side: _History, index: PythonModuleIndex, path: str, depth: int = 0):
        side.check_time()
        _require(depth < 8, "package import depth")
        self.side = side
        self.index = index
        self.depth = depth
        self.tree = ast.parse(side.source(path))
        self.functions = {node.name: node for node in self.tree.body if isinstance(node, ast.FunctionDef)}
        self.classes = {node.name for node in self.tree.body if isinstance(node, ast.ClassDef)}
        self.bound = Counter(name for item in self.tree.body for name in _scope_names([item]).bound)
        protected = _CALLS | {"object", "LookupError", "property", "contextmanager"}
        _require(protected.isdisjoint(self.classes | self.functions.keys()), "shadowed package builtin")
        self.reserved = protected | self.classes | self.functions.keys()
        self.providers: dict[str, _PackageSearch] = {}
        self.checked: set[str] = set()
        self.methods: dict[str, ast.FunctionDef] = {}
        self.visit(self.tree)

    def generic_visit(self, node: ast.AST) -> None:
        if isinstance(node, (ast.Match, ast.Lambda, ast.AsyncFunctionDef, ast.Global, ast.Nonlocal,
                             ast.With, ast.AsyncWith, ast.Delete)):
            raise ValueError("dynamic package initialization")
        if isinstance(node, ast.ExceptHandler) and node.name:
            _require(not node.name.startswith("__") and node.name not in self.reserved, "exception binding")
        super().generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        # Even a read can hand out the live search list or package namespace.
        _require((not node.id.startswith("__") or node.id in {"__name__", "__file__", "__all__",
                                                              "__version__", "__slots__"})
                 and (node.id not in {"__name__", "__file__"} or isinstance(node.ctx, ast.Load))
                 and node.id not in {"globals", "locals", "vars", "exec", "eval", "getattr", "setattr",
                                     "delattr", "dir", "open", "breakpoint"}
                 and node.id not in self.functions and node.id not in self.providers
                 and (isinstance(node.ctx, ast.Load) or node.id not in self.reserved),
                 "package namespace escape")

    def visit_Attribute(self, node: ast.Attribute) -> None:
        _require(isinstance(node.ctx, ast.Load) and node.attr in _MEMBERS
                 or bool(self.methods) and isinstance(node.value, ast.Name) and node.value.id in {"self", "other"}
                 and node.attr.startswith("_") and not node.attr.startswith("__"), "unknown package object")
        self.visit(node.value)

    def visit_Import(self, node: ast.Import | ast.ImportFrom) -> None:
        base = node.module if isinstance(node, ast.ImportFrom) else ""
        if isinstance(node, ast.ImportFrom) and (node.level or not base):
            raise ValueError("relative package initializer import")
        for item in node.names:
            _require(not item.asname and not item.name.startswith("__"), "ambiguous package import")
            module = f"{base}.{item.name}" if base else item.name
            if module in _IMPORTS:
                top = module.split(".")[0]
                root = self.side.endpoint.proposed.snapshot.root
                _require(not self.index.candidates(top, "") and not (root / "src" / f"{top}.py").exists()
                         and not (root / "src" / top).exists(), "shadowed standard library")
                continue
            # Support from package import submodule only when both providers
            # are unique, captured and themselves safe to initialize.
            if not base or "." in base or item.name in self.providers or item.name in self.reserved:
                raise ValueError("unverified package import")
            parent = self._module(base, f"src/{base}/__init__.py")
            parent._check_export(item.name)
            self.providers[item.name] = self._module(module, f"src/{base}/{item.name}.py")

    visit_ImportFrom = visit_Import

    def _module(self, name: str, path: str) -> _PackageSearch:
        _require(self.index.candidates(name, "") == {path}, "ambiguous package provider")
        return _PackageSearch(self.side, self.index, path, self.depth + 1)

    def _check_export(self, name: str) -> None:
        _require(not self.bound[name], "shadowed package child")
        # A lazy export guarded by a *different* literal name cannot supply
        # this child. The remaining lookup must raise AttributeError.
        if hook := self.functions.get("__getattr__"):
            arg, = hook.args.args
            branch, failure = hook.body
            if not isinstance(branch, ast.If) or branch.orelse:
                raise ValueError("dynamic package export")
            test = branch.test
            _require(isinstance(test, ast.Compare) and isinstance(test.left, ast.Name)
                     and test.left.id == arg.arg and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq)
                     and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value != name
                     and isinstance(failure, ast.Raise) and isinstance(failure.exc, ast.Call)
                     and isinstance(failure.exc.func, ast.Name) and failure.exc.func.id == "AttributeError",
                     "dynamic package export")
            self.visit(failure)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        _require(node in self.tree.body and not node.keywords and not node.decorator_list
                 and not node.name.startswith("__") and self.bound[node.name] == 1
                 and all(isinstance(base, ast.Name) and base.id in {"object", "LookupError"} for base in node.bases),
                 "dynamic package class")
        # A class namespace is executable. Only accept declarations, never
        # aliases that could expose an unchecked method under an allowed name.
        pending = list(reversed(node.body))
        while pending:
            item = pending.pop()
            if isinstance(item, ast.FunctionDef):
                _require(item.name not in self.methods and item.name not in self.reserved
                         and item.name not in self.providers, "shadowed package class binding")
                self.methods[item.name] = item
            elif isinstance(item, ast.If) and isinstance(item.test, ast.Constant):
                pending.extend(reversed(item.orelse))
                pending.extend(reversed(item.body))
            elif isinstance(item, ast.Assign):
                _require(len(item.targets) == 1 and isinstance(item.targets[0], ast.Name)
                         and item.targets[0].id == "__slots__"
                         and isinstance(item.value, ast.Tuple)
                         and all(isinstance(v, ast.Constant) and isinstance(v.value, str) for v in item.value.elts),
                         "unverified package class binding")
            else:
                _require(isinstance(item, ast.Pass) or isinstance(item, ast.Expr)
                         and isinstance(item.value, ast.Constant), "dynamic package class body")
        for method in self.methods.values():
            self.visit(method)
        self.methods.clear()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        method = self.methods.get(node.name) is node
        _require(method or node in self.tree.body and self.bound[node.name] == 1,
                 "ambiguous package function")
        _require(not node.name.startswith("__") or node.name in {
            "__init__", "__getattr__", "__eq__", "__hash__", "__repr__",
        }, "special package hook")
        _require(all(isinstance(d, ast.Name) and d.id in {"property", "contextmanager"}
                     for d in node.decorator_list), "dynamic package decorator")
        for expression in _definition_expressions(node):
            # Defaults and annotations are evaluated in the class namespace.
            _require(not method or not any(isinstance(n, ast.Name) and n.id in self.methods
                                           for n in ast.walk(expression)), "package method escape")
            self.visit(expression)
        # A private read can invoke a property or expose a bound method,
        # even when the class declares the method inside a conditional.
        if method and (node.name.startswith("_") or node.name in _MEMBERS):
            self._body(node)

    def _body(self, function: ast.FunctionDef) -> None:
        # A parameter or a nested definition can hide an otherwise trusted
        # builtin, registration function or provider for the entire scope.
        local = _parameters(function.args) | _scope_names(function.body).bound
        _require(local.isdisjoint(self.reserved | self.providers.keys()), "shadowed package call")
        for statement in function.body:
            self.visit(statement)

    def _call(self, name: str) -> None:
        self.side.check_time()
        if name in self.checked:
            return
        function = self.functions[name]
        _require(not function.decorator_list and self.bound[name] == 1, "ambiguous registration function")
        self.checked.add(name)
        self._body(function)

    def visit_Call(self, node: ast.Call) -> None:
        target = node.func
        if isinstance(target, ast.Name):
            if target.id == "sorted":
                # The key is called implicitly. Unpacked keywords can hide it.
                for keyword in node.keywords:
                    _require(keyword.arg == "reverse" or (
                        keyword.arg == "key" and isinstance(keyword.value, ast.Constant)
                        and keyword.value.value is None
                    ), "unverified package sort callback")
            if target.id in self.functions:
                self._call(target.id)
            else:
                _require(target.id in _CALLS or target.id in self.classes, "unknown package call")
        elif isinstance(target, ast.Attribute):
            if isinstance(target.value, ast.Name) and target.value.id in self.providers:
                self.providers[target.value.id]._call(target.attr)
            else:
                _require(target.attr in _MEMBERS, "unverified package method")
                self.visit(target)
        else:
            raise ValueError("dynamic package call")
        for argument in [*node.args, *node.keywords]:
            self.visit(argument)


def _package_module(side: _History, project: dict, source: str) -> str:
    """Prove setuptools would discover this module in the accepted src tree."""
    _setuptools_backend(side, project)
    setuptools = project["tool"]["setuptools"]
    find = setuptools["packages"]["find"]
    # Discovery roots say where packages are found. Setuptools can still
    # ship a different implementation via a root, package or subpackage
    # mapping. Only support the literal src layout and equivalent mappings.
    mappings = setuptools.get("package-dir", {})
    _require(isinstance(mappings, dict) and "package_dir" not in setuptools and all(
        (not key or all(part.isidentifier() for part in key.split(".")))
        and location == ("src/" + key.replace(".", "/") if key else "src")
        for key, location in mappings.items()
    ), "unsupported package-directory override")
    namespaces = find.get("namespaces", True)
    include = find.get("include", ["*"])
    exclude = find.get("exclude", [])
    _require(find["where"] == ["src"] and isinstance(namespaces, bool)
             and find.keys() <= {"where", "include", "exclude", "namespaces"}
             and all(isinstance(group, list) and all(isinstance(p, str) for p in group)
                     for group in (include, exclude))
             and not {"cmdclass", "ext-modules", "ext_modules"}.intersection(setuptools)
             and "scripts" not in project["project"].get("dynamic", []),
             "unknown package layout")
    module = source.removeprefix("src/").removesuffix(".py").replace("/", ".")
    package = module.rpartition(".")[0]
    index = PythonModuleIndex.build(side.inventory)
    root = side.endpoint.proposed.snapshot.root
    _require(source == "src/" + module.replace(".", "/") + ".py" and package
             and all(part.isidentifier() for part in module.split("."))
             and any(fnmatchcase(package, pattern) for pattern in include)
             and not any(fnmatchcase(package, pattern) for pattern in ("ez_setup", "*__pycache__", *exclude))
             and index.candidates(module, "") == {source}
             and not (root / source.removesuffix(".py") / "__init__.py").exists(),
             "unverified package owner")
    # PackageFinder stops at the first directory without an initializer,
    # including ancestors that were not themselves selected for distribution.
    directory = "src"
    components = module.split(".")
    for part, child in zip(components, components[1:]):
        directory += "/" + part
        initializer = directory + "/__init__.py"
        _require(not (root / (directory + ".py")).exists(), "shadowed package")
        if not namespaces or (root / initializer).exists():
            _PackageSearch(side, index, initializer)._check_export(child)
            parent = directory.removeprefix("src/").replace("/", ".")
            _require(index.candidates(parent, "") == {initializer}, "ambiguous package")
    return module


def _guarded_script(side: _History, source: str, symbol: str) -> str:
    """Reconstruct the narrow, unambiguous src-layout console-script case."""
    marker = side.source("pyproject.toml").decode()
    project = tomllib.loads(marker)
    scripts = project["project"]["scripts"]
    module = _package_module(side, project, source)
    target = f"{module}:{symbol}"
    names = [name for name, value in scripts.items() if value == target]
    _require(len(names) == 1 and symbol == "main", "ambiguous console script")
    name, = names
    parsed = entrypoints._parse_scripts_section(marker)
    _require(len(parsed) == len(scripts) and scripts == {
        item["name"]: item["module"] + ":" + item["attr"] for item in parsed
    }, "ambiguous script declaration")
    entries = entrypoints._detect_process(side.inventory, parsed)
    labels = {entrypoints._slug(name), entrypoints._slug(Path(source).stem)}
    matches = [entry for entry in entries if entrypoints._slug(entry["label"]) in labels]
    _require(len(matches) == 2 and all((e["file"], e["symbol"]) == (source, symbol) for e in matches),
             "ambiguous process label")
    tree = ast.parse(side.source(source))
    declarations = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == symbol]
    pattern = ast.parse('if __name__ == "__main__": main()').body[0]
    guards = [node for node in ast.walk(tree) if isinstance(node, ast.If) and _is_main_guard(node.test)]
    data = side.inventory[source]
    _require(len(guards) == len(declarations) == 1 and declarations[0].lineno < guards[0].lineno
             and guards[0] in tree.body and ast.dump(guards[0]) == ast.dump(pattern)
             and sum(symbol in _scope_names([s]).bound for s in tree.body) == 1
             and not any(isinstance(n, ast.Name) and n.id in {"globals", "exec"} for n in ast.walk(tree))
             and not declarations[0].decorator_list and data["main_block_call_bindings"] ==
             [{"kind": "local", "symbol": symbol}] and data["python_bindings"].get(symbol) ==
             {"kind": "local", "symbol": symbol} and "__name__" not in data["python_bindings"]
             and "*" not in data["python_bindings"], "unverified main guard")
    return name


def _process_move(old: str, base: _History, head: _History) -> tuple[str, _Binding] | None:
    entry = base.recorded.flow_entries.get(old)
    if not entry or entry[2] != "process":
        return None
    source, symbol, _ = entry
    if entry not in head.recorded.flow_entries.values():
        return None
    label = _guarded_script(base, source, symbol)
    _require(label == _guarded_script(head, source, symbol), "changed process label")
    stem = Path(source).stem
    new = canonical_path(PageKind.FLOWS, "process-" + entrypoints._slug(label))
    _require(old == canonical_path(PageKind.FLOWS, "process-" + entrypoints._slug(stem)) and old != new
             and not base.recorded.source_at(new) and new not in base.recorded.flow_entries
             and head.recorded.flow_entries.get(new) == entry, "invalid process destinations")
    for side, path, title, owner in ((base, old, stem, source), (base, new, label, None), (head, new, label, source)):
        page = side.pages[path]
        row = side.recorded.flows[page["id"]]
        text = side.docs[path]
        link = f"**Source:** [{side.modules[source]}](../modules/{side.modules[source]}.md)"
        _require(page["source_path"] == owner and row["category"] == "process" and row["detector"] == "builtin"
                 and row["entry_point"] == {"source_path": owner, "symbol": symbol, "label": title}
                 and text.startswith(f"# {title}\n\n**Entry point:** `{symbol}` (`process`)\n")
                 and has_generated_surface_shape(PageKind.FLOWS, text)
                 and text.split("\n", 4)[3] == (link if owner else "")
                 and text.partition("## Call sequence")[0].count("**Source:**") == int(bool(owner)),
                 "mismatched process evidence")
    return new, entry


def _check_behavior(old, new, base, head, moves):
    if old.startswith("workflows/") and all(
        has_neutral_generated_behavior(PageKind.WORKFLOWS, text) for text in (base.docs[old], head.docs[new])
    ):
        return  # Nobody has written about it. Two functions can have the same generated text.
    expected = _behavior(base.docs[old])
    if old.startswith("flows/"):
        neutral = ("This flow starts at `main` and is classified as `process`. The generated call and data-flow "
                   "sections are bounded static projections; runtime conditions and side effects require "
                   "source-level confirmation.")
        transferred = expected.removeprefix(neutral + "\n\n") if expected.rstrip("\n") != neutral else ""
        expected = _behavior(base.docs[new])
        if transferred:
            expected = expected.rstrip("\n") + "\n\n" + transferred
    else:
        expected = rewrite_workflow_links(expected, old, {portable_path_key(k): v for k, v in moves.items()})
    _require(_behavior(head.docs[new]) == expected, "changed Behavior")
    for paragraph in expected.rstrip("\n").split("\n\n"):
        if paragraph.strip():
            head.check_time()
            _require(sum(text.count(paragraph) for text in head.docs.values()) == 1, "duplicated Behavior")


def _reference_context(side, origin, target, reference):
    """Only exact generated roster rows may change labels or collapse."""
    if origin == "index.md" and reference.syntax == "link_open":
        section = "Workflows" if target.startswith("workflows/") else GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING
        if reference.section == section and target in side.docs:
            name = Path(target).stem
            entry = side.docs[target].split("\n", 3)[2].split("`")[1]
            if reference.line == f"- [{name}]({target}) - entry: `{entry}`":
                return "generated:" + entry
    return reference.context


def _links(side, registry, paths, retired, limits):
    refs = Counter()
    # The common registry includes deleted targets so even an unresolved
    # reference on the head can still be attributed to the old destination.
    # A portable alias can strand a reference to a removed page. Only
    # exact spelling provides evidence that its replacement is reachable.
    aliases = {portable_path_key(path): path for path in retired}
    stems = {portable_path_key(Path(path).stem) for path in paths}
    for path, text in side.docs.items():
        side.check_time()
        # A local path or locator must spell the destination stem, unless
        # escaped. Always parse possible encodings and container syntax.
        if not any(char in text for char in "%&\\\t"):
            folded = portable_path_key(text)
            if not any(stem in folded for stem in stems):
                continue
        for reference in rendered_workflow_references(text):
            target = reference.target
            outcome = _classify_target(
                source_path=path, normalized_target=target, is_image=False, registry=registry,
                existing_assets=frozenset(), resolve_local_alias=lambda key: aliases.get(portable_path_key(key)),
            )
            if outcome.canonical_path in paths:
                _require(not reference.raw_tag or reference.context, "unbounded HTML anchor label")
                url = urlsplit(target)
                context = _reference_context(side, path, outcome.canonical_path, reference)
                refs[path, outcome.canonical_path, reference.syntax, url.query, url.fragment, context] += 1
                _require(len(refs) <= limits.records, "historical reference budget")
    return refs


def _retained_origins(base, head, moves, origins):
    """Corroborate a rename only for a unique exact document after link repair.

    A missing guide could have been edited, moved or deleted. Similarity or a
    matching label alone cannot discharge its obligations. Limit this proof to
    siblings so that relative links retain their original resolution context.
    """
    retained = {path: moves.get(path, path) for path in origins if path in moves or path in head.docs}
    missing = origins - retained.keys()
    if not missing:
        return retained
    destinations = {portable_path_key(old): new for old, new in moves.items()}
    incoming = defaultdict(list)
    outgoing = defaultdict(list)
    for path in head.docs.keys() - base.docs.keys() - set(moves.values()):
        head.check_time()
        incoming[Path(path).parent, sha256_digest(head.docs[path].encode())].append(path)
    for path in missing:
        base.check_time()
        expected = rewrite_workflow_links(base.docs[path], path, destinations)
        outgoing[Path(path).parent, sha256_digest(expected.encode())].append(path)
    for key, previous in outgoing.items():
        matches = incoming.get(key, [])
        if len(previous) == len(matches) == 1:
            retained[previous[0]] = matches[0]
    return retained


def _check_references(base, head, moves, limits):
    paths = moves.keys() | set(moves.values())
    pages = {p.relative_path: p for side in (base, head) for p in collect_wiki_pages(side.root)
             if p.relative_path in paths}
    _require(paths == pages.keys(), "unregistered transfer")
    registry, _ = _build_page_registry(list(pages.values()))
    before, after = (_links(side, registry, paths, moves, limits) for side in (base, head))
    failed = {target for _, target, *_ in after if target in moves}
    origins = {origin for origin, *_ in before}
    retained = _retained_origins(base, head, moves, origins)
    # References to the pre-existing canonical process also survive the
    # consolidation. Only the two generated index entries may collapse.
    ownership = {path: old for old, new in moves.items() for path in (old, new)}
    for origin, target, *suffix in before:
        old = ownership[target]
        new = moves[old]
        source = retained.get(origin)
        previous = before[origin, old, *suffix]
        existing = before[origin, new, *suffix]
        count = previous + existing
        if old.startswith("flows/") and suffix[-1].startswith("generated:"):
            count = max(previous, existing)
        if source is None or after[source, new, *suffix] < count:
            failed.add(old)
    return failed


def _open_removal(old: str, base: _History, head: _History, limits: LookupLimits) -> str | None:
    """Say what the removal of a page without a proven successor leaves open.

    An entry gets another page once a second one has the same name. If nobody
    has written on the former page, nothing is lost with it, and only a
    reference elsewhere can lead nowhere. A text of its own needs the proof.
    """
    kind = PageKind.FLOWS if old.startswith("flows/") else PageKind.WORKFLOWS
    text = base.docs[old]
    if not has_generated_surface_shape(kind, text):
        return None  # Somebody has written this page, so anybody can remove it.
    _require(has_neutral_generated_behavior(kind, text), "authored Behavior")
    registry, _ = _build_page_registry([p for p in collect_wiki_pages(base.root) if p.relative_path == old])
    origins = {origin for origin, *_ in _links(head, registry, {old}, {old}, limits)}
    return f"Pages still refer to the removed {old}: {named_paths(origins)}" if origins else None


def prove_history(
    snapshots: DriftSnapshots, *, wiki_dir: str, limits: LookupLimits,
    prior: RecordedOwnership | None, current: RecordedOwnership | None,
) -> HistoricalProof:
    """Only prove deleted, previously committed entries with a verified successor."""
    prefix = "" if wiki_dir == "." else wiki_dir + "/"
    changed = {path.removeprefix(prefix) for path in snapshots.changed_paths
               if path.startswith((prefix + "workflows/", prefix + "flows/process-")) and path.endswith(".md")}
    if not changed:
        return HistoricalProof({}, {}, ())
    moves: dict[str, str] = {}
    bindings: dict[str, _Binding] = {}
    gaps = []
    # Both immutable Git trees bind all source and reference blobs. Include
    # the complete set of changed coordinates, even if no target can be chosen.
    review_id = sha256_digest(compact_bytes([
        "entry-migration/v1", snapshots.base.sha, snapshots.head.sha, snapshots.policy_sha,
        snapshots.policy_digest, snapshots.base.profile, wiki_dir, sorted(changed),
    ]))
    review = f"Require trusted migration review for {review_id}"
    try:
        roots = [_wiki_root(side, wiki_dir) for side in (snapshots.base, snapshots.head)]
        removed = sorted(path for path in changed if (roots[0] / path).is_file() and not (roots[1] / path).exists())
        if not removed:
            return HistoricalProof({}, {}, ())
        if not prior or not current:
            raise ValueError("unavailable historical ownership")
        deadline = time.monotonic() + limits.milliseconds / 1000
        base = _History(snapshots.base, prior, wiki_dir, limits, deadline)
        head = _History(snapshots.head, current, wiki_dir, limits, deadline)
        before, after = _workflows(base), _workflows(head)
        for old in removed:
            try:
                if old.startswith("workflows/"):
                    if new := _workflow_move(old, base, head, before, after):
                        moves[old] = new
                elif process := _process_move(old, base, head):
                    new, entry = process
                    moves[old] = new
                    bindings[new] = entry
            except _ERRORS:
                if old not in prior.managed:
                    continue  # No sync has written this page, so anybody can remove it.
                try:
                    gap = _open_removal(old, base, head, limits)
                except _ERRORS:
                    gap = f"Unverified historical owner at {old}. {review}"
                if gap:
                    gaps.append(gap)
        if moves:
            failed = _check_references(base, head, moves, limits)
            for old, new in moves.items():
                try:
                    _check_behavior(old, new, base, head, moves)
                except _ERRORS:
                    failed.add(old)
            for old in sorted(failed):
                new = moves.pop(old)
                bindings.pop(new, None)
                gaps.append(f"Unverified Behavior or retained references at {old} -> {new}. {review}")
        head.check_time()
    except _ERRORS:
        return HistoricalProof({}, {}, (f"Incomplete historical migration evidence. {review}",))
    return HistoricalProof(moves, bindings, tuple(gaps))
