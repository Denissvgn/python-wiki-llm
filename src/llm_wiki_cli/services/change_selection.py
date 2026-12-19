"""Portable, explicit change selection and shared source-to-page mapping."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from llm_wiki_engine.context_request_format import (  # re-exported: format checks live there
    portable_path as portable_path,
    validate_changes as validate_changes,
)
from llm_wiki_engine.host import current_host
from llm_wiki_engine.source_selection import SOURCE_SELECTION_PATH
from llm_wiki_engine.validation import require_portable_relative_path
from .bootstrap_runtime import (
    build_entity_occurrence_page_map,
    build_entity_page_map,
    build_module_page_map,
)
from .extraction_service import _git_name_status_paths, _partition_snapshot_git_changes


_COMMIT_ENDPOINT = re.compile(
    r"([^\s~^:?*\\\[\x00-\x1f\x7f]+)(?:[~^][0-9]*|\^\{(?:commit)?\})*"
)
_GIT_OID = re.compile(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?")
_DIFF_HEADER = re.compile(
    rb":(000000|100644|100755|120000|160000) (000000|100644|100755|120000|160000)"
    rb" ([0-9a-f]+) ([0-9a-f]+) (A|D|M|T|R100)"
)
_AMBIGUOUS_REF_WARNING = re.compile(rb"warning: refname '.+' is ambiguous\.")
_DEPRECATED_FSYNC_WARNING = b"warning: core.fsyncObjectFiles is deprecated; use core.fsync instead"
# Git's HFS name comparison skips these code points when checking for .git.
_HFS_IGNORABLE = str.maketrans(
    "", "", "\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
    "\u206a\u206b\u206c\u206d\u206e\u206f\ufeff",
)
_UNSAFE_DIFF_PATH = "Git range contains an unsafe repository-relative path"


@dataclass(frozen=True)
class GitChangeSide:
    """One endpoint entry, with its exact Git and source-relative paths."""

    path: str
    source_path: str | None
    mode: str
    object_id: str
    selection_control: bool


@dataclass(frozen=True)
class GitRangeChange:
    status: str
    before: GitChangeSide | None
    after: GitChangeSide | None


@dataclass(frozen=True)
class GitRangeSelection:
    base_sha: str
    head_sha: str
    source_root: str
    changes: tuple[GitRangeChange, ...]

    @property
    def selection_boundary_changed(self) -> bool:
        return any(
            side.selection_control
            for change in self.changes
            for side in (change.before, change.after)
            if side is not None
        )


def parse_diff_range(diff: str) -> tuple[str, str]:
    """Parse BASE..HEAD with two explicit single-commit expressions."""
    parts = diff.split("..") if isinstance(diff, str) else []
    if len(parts) != 2:
        raise ValueError("--diff requires an explicit BASE..HEAD Git commit range")
    base, head = parts
    for endpoint in (base, head):
        match = _COMMIT_ENDPOINT.fullmatch(endpoint)
        name = match[1] if match else ""
        if (
            not name
            or name.startswith("-")
            or name.endswith(".")
            or "@{" in name
            or any(
                not part or part.startswith(".") or part.endswith(".lock")
                for part in name.split("/")
            )
        ):
            raise ValueError("--diff requires two explicit Git commit endpoints")
    return base, head


def _range_git(repository: str | Path, *arguments: str, error: str) -> bytes:
    host = current_host()
    environment = {
        key: value for key, value in host.environ.items()
        if not key.upper().startswith("GIT_")
    }
    environment.update(
        GIT_ALLOW_PROTOCOL="",
        GIT_ATTR_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_NO_LAZY_FETCH="1",
        GIT_OPTIONAL_LOCKS="0",
        GIT_TERMINAL_PROMPT="0",
        LC_ALL="C",
    )
    # Apple Git otherwise probes DARWIN_USER_TEMP_DIR and can warn even on
    # read-only commands in a stripped or sandboxed environment.
    if sys.platform == "darwin" and not environment.get("TMPDIR") and os.path.isdir("/tmp"):
        environment["TMPDIR"] = "/tmp"
    try:
        result = host.run(
            [
                "git", "--no-pager", "--no-replace-objects",
                "-c", "core.fsmonitor=false",
                "-c", f"core.hooksPath={os.devnull}",
                "-c", "core.warnAmbiguousRefs=true",
                *arguments,
            ],
            cwd=repository,
            env=environment,
            input=b"",
            capture_output=True,
            check=True,
            timeout=30,
        )
    except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
        raise ValueError(error) from exc
    # This legacy fsync option cannot affect object writes in read-only commands.
    diagnostics = set(result.stderr.splitlines()) - {_DEPRECATED_FSYNC_WARNING}
    if diagnostics:
        if (
            arguments[0] == "rev-parse"
            and len(diagnostics) == 1
            and _AMBIGUOUS_REF_WARNING.fullmatch(next(iter(diagnostics)))
        ):
            raise ValueError(error)
        raise ValueError("Git reported an unexpected diagnostic while reading the local --diff range")
    return result.stdout


def _resolve_endpoint(repository: str | Path, endpoint: str, role: str) -> str:
    error = f"Could not resolve the {role} --diff endpoint to an unambiguous local commit"
    raw = _range_git(
        repository, "rev-parse", "--verify", "--end-of-options",
        f"{endpoint}^{{commit}}", error=error,
    )
    oid = raw.removesuffix(b"\n").removesuffix(b"\r")
    if not _GIT_OID.fullmatch(oid) or not oid.strip(b"0"):
        raise ValueError(error)
    return oid.decode("ascii")


def _portable_diff_path(path: str) -> str:
    try:
        return require_portable_relative_path(path)
    except ValueError:
        raise ValueError(_UNSAFE_DIFF_PATH) from None


def _safe_diff_path(path: str) -> str:
    if not isinstance(path, str) or any(
        part.casefold() == "git~1" or part.translate(_HFS_IGNORABLE).casefold() == ".git"
        for part in path.split("/")
    ):
        raise ValueError(_UNSAFE_DIFF_PATH)
    return _portable_diff_path(path)


def _change_side(
    path: str, mode: bytes, oid: bytes, source_root: str, controls: frozenset[str],
) -> GitChangeSide:
    if source_root == ".":
        source_path = path
    elif path == source_root:
        source_path = "."
    elif path.startswith(source_root + "/"):
        source_path = path[len(source_root) + 1 :]
    else:
        source_path = None
    return GitChangeSide(
        path=path,
        source_path=source_path,
        mode=mode.decode("ascii"),
        object_id=oid.decode("ascii"),
        selection_control=path in controls or path.rsplit("/", 1)[-1] == ".gitignore",
    )


def _parse_diff_changes(
    output: bytes, oid_length: int, source_root: str, controls: frozenset[str],
) -> tuple[GitRangeChange, ...]:
    if not output:
        return ()
    error = ValueError("Could not read complete Git endpoint changes")
    if not output.endswith(b"\0"):
        raise error
    records = iter(output[:-1].split(b"\0"))
    changes = []
    try:
        for header in records:
            match = _DIFF_HEADER.fullmatch(header)
            if not match:
                raise error
            old_mode, new_mode, old_oid, new_oid, raw_status = match.groups()
            status = chr(raw_status[0])
            added, deleted = status == "A", status == "D"
            if (
                len(old_oid) != oid_length
                or len(new_oid) != oid_length
                or (old_mode == b"000000") != added
                or (new_mode == b"000000") != deleted
                or (not old_oid.strip(b"0")) != added
                or (not new_oid.strip(b"0")) != deleted
            ):
                raise error
            old_path = _safe_diff_path(next(records).decode("utf-8"))
            new_path = (
                _safe_diff_path(next(records).decode("utf-8")) if status == "R" else old_path
            )
            changes.append(
                GitRangeChange(
                    status,
                    None if added else _change_side(
                        old_path, old_mode, old_oid, source_root, controls,
                    ),
                    None if deleted else _change_side(
                        new_path, new_mode, new_oid, source_root, controls,
                    ),
                )
            )
    except StopIteration:
        raise error from None
    except UnicodeDecodeError:
        raise ValueError("Git range contains a path that is not valid UTF-8") from None
    return tuple(sorted(changes, key=lambda change: (
        change.before.path if change.before else "",
        change.after.path if change.after else "",
        change.status,
    )))


def select_diff_range(
    repository: str | Path,
    diff: str,
    *,
    source_root: str = ".",
    selection_controls: Iterable[str] = (),
) -> GitRangeSelection:
    """Compare two pinned trees and retain repository paths outside the source root.

    Source scope is a repository-relative path and may be absent from either
    commit. A change to an entry at that exact path uses "." as its source path.
    Explicit selection controls are repository-relative paths.
    """
    base, head = parse_diff_range(diff)
    if source_root != ".":
        source_root = _safe_diff_path(source_root)
    controls = {_safe_diff_path(path) for path in selection_controls}
    controls.add(SOURCE_SELECTION_PATH)
    if source_root != ".":
        controls.add(f"{source_root}/{SOURCE_SELECTION_PATH}")
    base_sha = _resolve_endpoint(repository, base, "base")
    head_sha = _resolve_endpoint(repository, head, "head")
    if len(base_sha) != len(head_sha):
        raise ValueError("--diff endpoints use different Git object formats")

    # Exact content matches identify renames without Git's attribute-dependent
    # similarity heuristics. Edited moves are still visible as deletes and adds.
    # Git accepts /dev/null on every platform. Windows' "nul" is relative, so Git
    # would look for it below the current directory.
    raw = _range_git(
        repository, "diff-tree", "-r", "--raw", "-z", "--no-commit-id", "--no-abbrev",
        "--no-relative", "--no-ext-diff", "--no-textconv", "--find-renames=100%",
        "--ignore-submodules=none", "--no-color", "-O/dev/null", base_sha, head_sha, "--",
        error="Could not compare the two local Git endpoint trees",
    )
    return GitRangeSelection(
        base_sha, head_sha, source_root,
        _parse_diff_changes(raw, len(base_sha), source_root, frozenset(controls)),
    )


def changes_from_args(args) -> dict | None:
    base, head = getattr(args, "base", None), getattr(args, "head", None)
    staged, paths = getattr(args, "staged", False), getattr(args, "changed_path", None)
    if sum((bool(base or head), bool(staged), paths is not None)) > 1:
        raise ValueError("Choose one of --base/--head, --staged, or --changed-path")
    if base or head:
        return validate_changes({"mode": "range", "base": base, "head": head})
    if staged:
        return {"mode": "staged"}
    if paths is not None:
        return validate_changes({"mode": "paths", "paths": paths})
    return None


def _git(root, *arguments) -> str:
    try:
        return current_host().run(
            ["git", *arguments],
            input="",
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
            timeout=30,
        ).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError("Could not resolve the requested Git changes") from exc


def source_relative_paths(paths, root, *, prefix=None) -> list[str]:
    """Map repo-relative Git/patch paths through an exact source-root prefix."""
    if prefix is None:
        try:
            prefix = _git(root, "rev-parse", "--show-prefix").rstrip("\n")
        except ValueError:
            prefix = ""
    result = set()
    for raw in paths:
        path = portable_path(raw)
        if prefix:
            if not path.startswith(prefix):
                continue
            path = path[len(prefix) :]
        result.add(path)
    return sorted(result)


def select_changes(root, request, *, snapshot=None) -> dict:
    request = validate_changes(request)
    provenance = dict(request)
    if request["mode"] == "paths":
        paths = request["paths"]
    else:
        args = ["diff", "--name-status", "-z", "--no-ext-diff", "--no-textconv"]
        if request["mode"] == "range":
            identities = {
                field: _git(
                    root,
                    "rev-parse",
                    "--verify",
                    "--end-of-options",
                    f"{request[field]}^{{commit}}",
                ).strip()
                for field in ("base", "head")
            }
            provenance["commits"] = identities
            args += [identities["base"], identities["head"]]
        else:
            args.append("--cached")
            provenance["index_id"] = (
                "sha256:"
                + hashlib.sha256(
                    _git(root, "ls-files", "--stage", "-z").encode("utf-8")
                ).hexdigest()
            )
        paths = source_relative_paths(
            _git_name_status_paths(_git(root, *args, "--")), root
        )
    boundary = False
    if snapshot is not None:
        paths, boundary = _partition_snapshot_git_changes(paths, snapshot)
        if boundary:
            paths = sorted(set(paths) | set(snapshot.all_source_paths))
    paths = sorted(set(paths))
    return {
        "request": provenance,
        "paths": paths,
        "path_basis": "source-root",
        "selection_boundary_changed": boundary,
        "paths_id": "sha256:"
        + hashlib.sha256(
            json.dumps(paths, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
    }


def _patch_path(value: str, *, git_prefix: bool = False) -> str | None:
    if value.startswith('"'):
        quoted = re.match(r'"(?:\\.|[^"\\])*"', value)
        if quoted is None:
            raise ValueError("Malformed quoted patch path")
        trailing = value[quoted.end() :]
        if trailing.strip() and not trailing.startswith("\t"):
            raise ValueError("Malformed quoted patch path")
        try:
            # Preserve literal Unicode as well as Git's octal-escaped UTF-8 bytes.
            value = (
                ast.literal_eval(quoted[0].encode("utf-8").decode("latin-1"))
                .encode("latin-1")
                .decode("utf-8")
            )
        except (ValueError, SyntaxError, UnicodeError):
            raise ValueError("Malformed quoted patch path") from None
    else:
        value = value.split("\t", 1)[0]
    if value == "/dev/null":
        return None
    if git_prefix and value.startswith(("a/", "b/")):
        value = value[2:]
    return portable_path(value)


def _git_patch_header_paths(line: str) -> set[str]:
    # Unquoted Git paths can contain spaces. Prefer an identical pair; renames
    # and copies also carry unambiguous extended headers below.
    pairs = []
    for match in re.finditer(r' (?=b/|"b/)', line):
        try:
            old = _patch_path(line[: match.start()], git_prefix=True)
            new = _patch_path(line[match.end() :], git_prefix=True)
        except ValueError:
            continue
        if old and new:
            if old == new:
                return {old}
            pairs.append({old, new})
    return pairs[0] if len(pairs) == 1 else set()


def patch_paths(text: str) -> list[str]:
    """Read file headers, including binary/mode changes, without reading hunks."""
    paths = set()
    old_remaining = new_remaining = 0
    for line in text.splitlines():
        if line.startswith("diff --git "):
            old_remaining = new_remaining = 0
            paths.update(_git_patch_header_paths(line[len("diff --git ") :]))
            continue
        hunk = re.match(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@", line)
        if hunk:
            old_remaining, new_remaining = (
                int(count) if count is not None else 1 for count in hunk.groups()
            )
            continue
        if old_remaining or new_remaining:
            if line.startswith((" ", "-")):
                old_remaining = max(0, old_remaining - 1)
            if line.startswith((" ", "+")):
                new_remaining = max(0, new_remaining - 1)
            continue
        for prefix in (
            "--- ",
            "+++ ",
            "rename from ",
            "rename to ",
            "copy from ",
            "copy to ",
        ):
            if not line.startswith(prefix):
                continue
            value = _patch_path(
                line[len(prefix) :], git_prefix=prefix in {"--- ", "+++ "}
            )
            if value is not None:
                paths.add(value)
            break
    return sorted(paths)


def affected_page_map(
    paths,
    inventory: Mapping,
    surface_pages=(),
    *,
    page_contents: Mapping[str, str] | None = None,
) -> dict[str, list[str]]:
    """Map exact sources to canonical pages; never match ambiguous suffixes."""
    declared_sources = {}
    for target, content in (page_contents or {}).items():
        label = "Path" if target.startswith("modules/") else "Location"
        if not target.startswith(("modules/", "entities/")):
            continue
        match = re.search(rf"^\*\*{label}:\*\*\s+`([^`\r\n]+)`", content, re.MULTILINE)
        if match is None:
            continue
        source = re.sub(r":\d+$", "", match[1]) if label == "Location" else match[1]
        try:
            declared_sources[portable_path(target)] = portable_path(source)
        except ValueError:
            continue

    inventory = dict(inventory)
    modules = build_module_page_map(inventory)
    entities = build_entity_page_map(inventory)
    occurrences = build_entity_occurrence_page_map(inventory, modules)
    mapped = {path: set() for path in sorted(set(paths))}
    for path in mapped:
        if path not in inventory:
            continue
        mapped[path].add(f"modules/{modules[path]}.md")
        seen = {}
        for item in inventory[path].get("classes", []):
            name = item["name"]
            seen[name] = seen.get(name, 0) + 1
            page = occurrences.get((name, path, seen[name]), entities[(name, path)])
            mapped[path].add(f"entities/{page}.md")
    for page in surface_pages:
        source, target = page.get("source_path"), page.get("canonical_path")
        if not isinstance(source, str) or not isinstance(target, str):
            continue
        try:
            source, target = portable_path(source), portable_path(target)
        except ValueError:
            continue
        if source in mapped:
            mapped[source].add(target)
    # A narrower inventory can reuse another source's canonical name. Existing
    # generated provenance takes precedence over that inferred name or an index.
    for source, pages in mapped.items():
        pages.difference_update(
            target
            for target in list(pages)
            if target in declared_sources and declared_sources[target] != source
        )
    for target, source in declared_sources.items():
        if source in mapped:
            mapped[source].add(target)
    return {path: sorted(pages) for path, pages in mapped.items()}
