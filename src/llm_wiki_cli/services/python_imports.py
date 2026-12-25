"""Python import roots and captured module bindings over selected inventory."""

from __future__ import annotations

import posixpath
import sys
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from .python_stdlib import python_stdlib_module_names


def module_binding_imports(file_data: Mapping) -> list[dict]:
    """Dependency imports imply module aliases only with matching binding facts."""
    imports = file_data.get("imports", [])
    bindings = file_data.get("python_bindings")
    if not isinstance(bindings, Mapping):
        return imports  # Legacy inventories have no lexical binding capture.
    selected = []
    for record in imports:
        if not isinstance(record, Mapping):
            continue
        name = record.get("name", "")
        binding_name = record.get("alias") or name.split(".", 1)[0]
        binding = bindings.get(binding_name)
        if not isinstance(binding, Mapping) or binding.get("kind") != "import":
            continue
        if record.get("type") == "from":
            matches = (binding.get("module"), binding.get("name")) == (record.get("module"), name)
        else:
            matches = not binding.get("name") and record.get("module") in binding.get(
                "modules", [binding.get("module")]
            )
        if matches:
            selected.append(record)
    return selected


def is_python_source(filepath: str, data: object = None) -> bool:
    language = data.get("language") if isinstance(data, Mapping) else None
    return language == "python" or (not language and filepath.endswith(".py"))


def normalized_root(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.replace("\\", "/")
    if value.startswith("/") or ":" in value:
        return None
    result = posixpath.normpath(value or ".")
    if result == ".." or result.startswith("../"):
        return None
    return "" if result == "." else result


def under_root(path: str, root: str) -> bool:
    return not root or path == root or path.startswith(root + "/")


@dataclass(frozen=True)
class PythonImportScope:
    root: str
    search_roots: tuple[str, ...]
    declared: bool = False


@dataclass(frozen=True)
class PythonModuleIndex:
    exact: dict[str, frozenset[str]]
    scopes: tuple[PythonImportScope, ...]
    folders: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

    @classmethod
    def build(cls, inventory: Mapping) -> PythonModuleIndex:
        exact: defaultdict[str, set[str]] = defaultdict(set)
        inferred: dict[str, PythonImportScope] = {"": PythonImportScope("", ("",))}
        declared: dict[str, set[str]] = {}
        folders: dict[str, tuple[str, ...]] = {}
        for raw_path, data in inventory.items():
            filepath = str(raw_path).replace("\\", "/")
            if not is_python_source(filepath, data):
                continue
            path = PurePosixPath(filepath)
            exact[path.with_suffix("").as_posix()].add(str(raw_path))
            if path.name == "__init__.py":
                exact[path.parent.as_posix()].add(str(raw_path))
            for index, part in enumerate(path.parts[:-1]):
                if part == "src":
                    root = "/".join(path.parts[:index])
                    source_root = "/".join(path.parts[: index + 1])
                    inferred[root] = PythonImportScope(root, (source_root, root))
            metadata = (
                data.get("python_import_scope") if isinstance(data, Mapping) else None
            )
            if not isinstance(metadata, Mapping):
                continue
            recorded = metadata.get("folder_roots")
            if isinstance(recorded, (list, tuple)):
                nearby = [normalized_root(item) for item in recorded]
                if all(item is not None and under_root(filepath, item) for item in nearby):
                    folders[filepath] = tuple(item for item in nearby if item is not None)
            root = normalized_root(metadata.get("root"))
            roots = metadata.get("search_roots")
            if (
                root is None
                or not under_root(filepath, root)
                or not isinstance(roots, (list, tuple))
            ):
                continue
            normalized = [normalized_root(item) for item in roots]
            if any(item is None for item in normalized):
                continue
            declared.setdefault(root, set()).update(
                item for item in normalized if item is not None
            )
        for root, roots in declared.items():
            inferred[root] = PythonImportScope(root, tuple(sorted(roots)), True)
        return cls(
            {key: frozenset(value) for key, value in exact.items()},
            tuple(
                sorted(
                    inferred.values(), key=lambda scope: (-len(scope.root), scope.root)
                )
            ),
            folders,
        )

    def scope(self, importer: str) -> PythonImportScope:
        return next(item for item in self.scopes if under_root(importer, item.root))

    def candidates(self, module: str, importer: str) -> set[str]:
        module = module.strip().strip('"').strip("'").replace("\\", "/")
        importer = importer.replace("\\", "/")
        if not module:
            return set()
        scope = self.scope(importer)
        if module.startswith("."):
            target = _relative_target(module, importer)
            if target is None or not under_root(target, scope.root):
                return set()
            return set(self.exact.get(target, ()))
        module_path = module.replace(".", "/")
        top = module_path.split("/", 1)[0]
        if top in sys.builtin_module_names:
            return set()
        if not scope.search_roots:
            return set()
        local = self._matches(module_path, scope.search_roots)
        if top in python_stdlib_module_names():
            return local
        # The file's own folder competes with the import roots, because the way
        # a program is started decides which of them Python searches first. A
        # folder further up only explains what nothing else explains.
        folders = self.folders.get(importer, ())
        nearby = self._matches(module_path, folders[:1] if local else folders)
        if "/" not in module_path:
            # stripe.py that imports stripe means the installed package.
            nearby = {path for path in nearby if path.replace("\\", "/") != importer}
        if local or nearby:
            return local | nearby
        candidates: set[str] = set()
        for other in self.scopes:
            if not other.declared or other.root == scope.root:
                continue
            for target in self._matches(module_path, other.search_roots):
                # Declared projects may expose qualified shared packages, not
                # every unrelated standalone file below an arbitrary src/.
                if under_root(target.replace("\\", "/"), other.root) and (
                    "/" in module_path
                    or PurePosixPath(target.replace("\\", "/")).name == "__init__.py"
                ):
                    candidates.add(target)
        return candidates

    def _matches(self, module: str, roots: Iterable[str]) -> set[str]:
        matches: set[str] = set()
        for root in roots:
            path = normalized_root(posixpath.join(root, module))
            if path is not None:
                matches.update(self.exact.get(path, ()))
        return matches


def stamp_folder_roots(
    inventory: Mapping[str, dict],
    source_paths: Iterable[str] = (),
    project_root: str | Path | None = None,
) -> None:
    """Record the folders that explain imports which no import root explains.

    Python searches the folder of the program it runs, so the files in a folder
    of scripts import each other by bare name without packaging metadata. A
    folder with an ``__init__.py`` is a package and never such a folder. That is
    decided here because an inventory usually leaves an empty initializer out.
    Files whose imports need no folder keep their entry unchanged.
    """
    paths = {str(path).replace("\\", "/") for path in (*inventory, *source_paths)}
    modules: set[str] = set()
    packages: dict[str, bool] = {}
    for path in paths:
        if not path.endswith(".py"):
            continue
        folders = _folders_above(path)
        modules.update((path[: -len(".py")], *folders))
        if posixpath.basename(path) == "__init__.py":
            packages[folders[0]] = True

    def is_package(folder: str) -> bool:
        # A selection can leave out an initializer that Python still finds.
        if folder not in packages:
            packages[folder] = project_root is not None and Path(
                project_root, folder, "__init__.py"
            ).is_file()
        return packages[folder]

    index = PythonModuleIndex.build(inventory)
    for raw_path, data in inventory.items():
        path = str(raw_path).replace("\\", "/")
        if not is_python_source(path, data):
            continue
        scope = index.scope(path)
        names = {
            str(record.get("module") or "").split(".", 1)[0]
            for record in data.get("imports") or ()
            if isinstance(record, Mapping)
        } - python_stdlib_module_names() - {""}
        if not names or not scope.search_roots:
            continue
        folders = [item for item in _folders_above(path) if under_root(item, scope.root)]
        reach = 0
        for position, folder in enumerate(folders, start=1):
            targets = {posixpath.join(folder, name) for name in names} - {path[: -len(".py")]}
            if (
                folder not in scope.search_roots
                and not targets.isdisjoint(modules)
                and not is_package(folder)
            ):
                reach = position
        if reach:
            data["python_import_scope"] = {
                **(data.get("python_import_scope") or {}),
                "folder_roots": [item or "." for item in folders[:reach] if not is_package(item)],
            }


def _folders_above(path: str) -> tuple[str, ...]:
    return tuple(
        "" if folder.as_posix() == "." else folder.as_posix()
        for folder in PurePosixPath(path).parents
    )


def _relative_target(module: str, importer: str) -> str | None:
    parent = PurePosixPath(importer).parent
    if module.startswith(("./", "../")):
        return normalized_root(posixpath.join(parent.as_posix(), module))
    dots = len(module) - len(module.lstrip("."))
    if dots - 1 > len(parent.parts):
        return None
    for _ in range(dots - 1):
        parent = parent.parent
    tail = module[dots:].replace(".", "/")
    target = normalized_root(posixpath.join(parent.as_posix(), tail))
    return "__init__" if target == "" else target
