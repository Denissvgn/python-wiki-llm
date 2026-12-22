"""TypeScript AST extractor for agent-wiki-cli.

Implements :class:`~llm_wiki_cli.extractors.ExtractorProtocol` by delegating
to a bundled Node.js script (``ts_scripts/extract.js``) that uses ``ts-morph``
for TypeScript AST traversal.

Requirements
------------
* Node.js (``node``) on PATH.
* TypeScript dependencies prepared with ``llm-wiki prepare-extractors``.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path, PurePath

from llm_wiki_engine.host import HostCapabilityError, current_host
from .native_diagnostics import _unique_object
from .common import (
    TYPESCRIPT_FAMILY_EXTENSIONS,
    chunk_source_files_for_cli,
    discover_source_files,
    filter_bundled_inventory,
    inventory_language_for_path,
)
from ..services.extractor_helpers import (
    ENV_EXTRACTOR_TIMEOUT,
    extractor_timeout_seconds,
    get_prepared_typescript_root,
    missing_helper_message,
)

_TS_SCRIPTS_DIR = Path(__file__).parent / "ts_scripts"


def _named_declarations(items) -> bool:
    return isinstance(items, list) and all(
        isinstance(item, dict) and isinstance(item.get("name"), str) and item["name"]
        for item in items
    )


def _diagnostic_records(payload: dict, paths: list[str], root: PurePath) -> tuple[dict, dict]:
    """Bind sparse helper results to selected paths, including valid omissions."""
    inventory, outcomes = payload.get("inventory"), payload.get("outcomes")
    if (payload.keys() - {"schema_version", "language", "inventory", "outcomes"}
            or payload.get("language", "typescript") != "typescript"
            or not isinstance(inventory, dict) or not isinstance(outcomes, dict)
            or outcomes.keys() - set(paths)):
        raise ValueError("invalid diagnostic envelope")
    # ts-morph emits forward slashes even on Windows. Do not resolve
    # arbitrary strings from the helper against the current working tree.
    names = {(root / path).as_posix(): path for path in paths}
    records = {}
    for key, entry in inventory.items():
        path = names.get(key, key)
        if path not in outcomes or path in records or not isinstance(entry, dict):
            raise ValueError("unexpected TypeScript inventory path")
        records[path] = entry
    for path, row in outcomes.items():
        if (not isinstance(row, dict)
                or row.keys() - {"extraction_state", "reason", "failure_scope", "retained_empty"}
                or row.get("failure_scope", "file") != "file"):
            raise ValueError("invalid diagnostic row")
        state, reason = row.get("extraction_state"), row.get("reason")
        if state == "extracted" and reason == "inventory-entry":
            record = records.get(path)
            if (not isinstance(record, dict)
                    or not _named_declarations(record.get("classes"))
                    or not _named_declarations(record.get("functions"))
                    or any(not _named_declarations(cls.get("methods", [])) for cls in record["classes"])):
                raise ValueError("missing TypeScript inventory entry")
            if "retained_empty" in row or "empty_module" in record:
                if (row.get("retained_empty") is not True or record.get("empty_module") is not True
                        or any(record.get(key) for key in ("classes", "functions", "imports", "module_docstring",
                                                          "exports", "constants", "module_calls", "import_gaps"))):
                    raise ValueError("invalid retained empty module")
        elif path in records or "retained_empty" in row:
            raise ValueError("unexpected TypeScript inventory entry")
        elif state == "failed" and row.get("failure_scope") == "file" and reason in (
            "syntax-error", "source-load-failed", "extraction-error",
        ):
            continue
        elif row != {"extraction_state": "no-documentable-content", "reason": "no-documentable-content"}:
            raise ValueError("invalid TypeScript omission")
    return {(root / path).as_posix(): entry for path, entry in records.items()}, outcomes


class TypeScriptExtractor:
    """Extractor for TypeScript source files using a Node.js/ts-morph subprocess.

    Implements :class:`~llm_wiki_cli.extractors.ExtractorProtocol`.

    Each returned file entry includes ``"language": "typescript"`` for
    ``.ts``/``.tsx`` files or ``"language": "javascript"`` for
    ``.js``/``.jsx`` files.
    """

    last_error: str | None = None
    def __init__(self) -> None:
        self.last_path_outcomes: dict = {}

    def extract(
        self,
        src_dir: str,
        only_files: list[str] | None = None,
        deep: bool = False,
        source_files: list[str] | None = None,
        helper_cache_dir: str | None = None,
        diagnostics: bool = False,
        include_empty: bool = False,
        retain_empty_paths: tuple[str, ...] = (),
    ) -> dict:
        """Scan *src_dir* for TypeScript files and return an inventory dict.

        Parameters
        ----------
        src_dir:
            Root directory to scan.
        only_files:
            Optional list of paths (relative to *src_dir*) to restrict
            extraction to.  When ``None``, all TypeScript-family files found
            under *src_dir* are scanned.
        deep:
            When ``True``, include enriched data (JSDoc docstrings, attributes,
            method details, imports).  When ``False``, return a slim format.

        Returns
        -------
        dict
            ``{filepath: file_entry}`` where each ``file_entry`` contains at
            minimum ``"classes"``, ``"functions"``, and ``"language"``.
        """
        self.last_error = None
        if include_empty and not diagnostics:
            raise ValueError("empty module retention requires attributable diagnostics")
        self.last_path_outcomes = {}
        # A supplied source roster needs parser evidence even in sparse mode.
        collect = diagnostics or source_files is not None
        source_files = self._resolve_source_files(src_dir, only_files, source_files)
        if not source_files:
            return {}

        helper_root = self._toolchain_root(src_dir, helper_cache_dir)
        if helper_root is None:
            self.last_path_outcomes = {path: {"extraction_state": "unavailable", "reason": "helper-unavailable", "failure_scope": "extractor-batch"} for path in source_files}
            return {}

        inventory: dict = {}
        chunks = chunk_source_files_for_cli(source_files)
        for chunk_index, chunk in enumerate(chunks):
            cmd = self._build_command(src_dir, chunk, deep, helper_root) + self._diagnostic_arguments(collect, include_empty, retain_empty_paths)
            result = self._run_node_extractor(cmd, helper_root)
            if result is None:
                self.last_path_outcomes.update({path: {"extraction_state": "failed", "reason": "extractor-batch-failed", "failure_scope": "extractor-batch"} for path in chunk})
                self._record_unattempted_chunks(chunks[chunk_index + 1:])
                return self._normalize_inventory(src_dir, inventory, helper_root) if diagnostics else {}
            chunk_inventory = self._load_inventory(result, diagnostics=collect, paths=chunk, src_dir=src_dir)
            if self.last_error:
                self.last_path_outcomes.update({path: {"extraction_state": "failed", "reason": "invalid-helper-output", "failure_scope": "extractor-batch"} for path in chunk})
                self._record_unattempted_chunks(chunks[chunk_index + 1:])
                return self._normalize_inventory(src_dir, inventory, helper_root) if diagnostics else {}
            inventory.update(chunk_inventory)
        if not inventory:
            return {}

        return self._normalize_inventory(src_dir, inventory, helper_root)

    def _record_unattempted_chunks(self, chunks: list[list[str]]) -> None:
        for chunk in chunks:
            self.last_path_outcomes.update({path: {"extraction_state": "not-attempted", "reason": "extractor-batch-aborted"} for path in chunk})

    def _diagnostic_arguments(self, diagnostics: bool, include_empty: bool, retain_empty_paths: tuple[str, ...]) -> list[str]:
        arguments = ["--diagnostics-v1"] if diagnostics else []
        if include_empty:
            arguments.append("--include-empty-v1")
        if retain_empty_paths:
            arguments.extend(["--retain-empty-files-v1", json.dumps(retain_empty_paths)])
        return arguments

    def _resolve_source_files(
        self,
        src_dir: str,
        only_files: list[str] | None,
        source_files: list[str] | None,
    ) -> list[str]:
        if source_files is None:
            return discover_source_files(
                src_dir,
                TYPESCRIPT_FAMILY_EXTENSIONS,
                only_files=only_files,
                language="typescript",
            )
        return source_files

    def _toolchain_root(
        self, src_dir: str, helper_cache_dir: str | None = None
    ) -> Path | None:
        from ..services.helper_runtime import current_helper_operation, pinned_helper
        handle = pinned_helper("typescript", source_root=src_dir)
        if handle is not None and helper_cache_dir is not None:
            from ..services.extractor_helpers import resolve_helper_cache_root
            if resolve_helper_cache_root(src_dir, helper_cache_dir) != handle.cache_root:
                self.last_error = "helper cache scope changed during analysis"
                print(f"llm-wiki TypeScript extractor: {self.last_error}", file=sys.stderr)
                return None
        node = handle.runtime_executables.get("node") if handle is not None else shutil.which("node")
        if not node:
            self.last_error = (
                "node not found. Install Node.js (https://nodejs.org) "
                "to enable TypeScript extraction."
            )
            print(f"llm-wiki TypeScript extractor: {self.last_error}", file=sys.stderr)
            return None

        helper_root = get_prepared_typescript_root(src_dir, helper_cache_dir)
        if helper_root is None and helper_cache_dir is None and current_helper_operation() is None:
            # Standalone extractor callers historically prewarm the CWD. An
            # owned operation already selected its caches for the source root.
            helper_root = get_prepared_typescript_root()
        if helper_root is None:
            self.last_error = missing_helper_message(
                "typescript", src_dir, helper_cache_dir
            )
            print(f"llm-wiki TypeScript extractor: {self.last_error}", file=sys.stderr)
            return None

        return helper_root

    def _build_command(
        self,
        src_dir: str,
        source_files: list[str],
        deep: bool,
        helper_root: Path,
    ) -> list[str]:
        from ..services.helper_runtime import pinned_helper
        handle = pinned_helper("typescript", source_root=src_dir)
        cmd = [
            handle.runtime_executables.get("node", "node") if handle is not None else "node",
            str(helper_root / "extract.js"),
            "--src-dir",
            str(Path(src_dir).resolve()),
        ]
        cmd += ["--only-files", ",".join(source_files)]
        cmd += ["--extensions", ",".join(TYPESCRIPT_FAMILY_EXTENSIONS)]
        if deep:
            cmd.append("--deep")

        return cmd

    def _run_node_extractor(
        self, cmd: list[str], helper_root: Path
    ) -> subprocess.CompletedProcess | None:
        timeout_seconds = extractor_timeout_seconds()
        try:
            return current_host().run(
                cmd,
                input="",
                capture_output=True,
                text=True,
                check=True,
                timeout=timeout_seconds,
                cwd=helper_root,
            )
        except HostCapabilityError:
            # A host that grants no subprocesses leaves the helper unavailable.
            self.last_error = "the host does not grant subprocesses"
            return None
        except subprocess.CalledProcessError as exc:
            self.last_error = "extraction failed"
            print(
                f"llm-wiki TypeScript extractor: extraction failed.\n{exc.stderr}",
                file=sys.stderr,
            )
            return None
        except subprocess.TimeoutExpired:
            self.last_error = (
                f"extraction timed out after {timeout_seconds} s; configure "
                f"{ENV_EXTRACTOR_TIMEOUT} to allow more time"
            )
            print(
                f"llm-wiki TypeScript extractor: {self.last_error}.",
                file=sys.stderr,
            )
            return None
        except FileNotFoundError:
            self.last_error = "node executable not found"
            print(
                "llm-wiki TypeScript extractor: node executable not found.",
                file=sys.stderr,
            )
            return None

    def _load_inventory(self, result: subprocess.CompletedProcess, *, diagnostics: bool = False, paths: list[str] | None = None, src_dir: str | None = None) -> dict:
        # Forward any warnings the Node.js script wrote to stderr (e.g. skipped files).
        if result.stderr.strip():
            sys.stderr.write(result.stderr)

        if not result.stdout.strip():
            return {}

        try:
            inventory: dict = json.loads(result.stdout, object_pairs_hook=_unique_object)
        except (ValueError, RecursionError) as exc:
            self.last_error = "malformed JSON output"
            print(
                f"llm-wiki TypeScript extractor: malformed JSON output — {exc}",
                file=sys.stderr,
            )
            return {}

        if not isinstance(inventory, dict):
            self.last_error = "invalid inventory output"
            return {}
        if diagnostics and inventory.get("schema_version") == "llm-wiki-typescript-diagnostics/v1":
            try:
                inventory, outcomes = _diagnostic_records(inventory, paths or [], Path(src_dir or ".").resolve())
            except ValueError:
                self.last_error = "invalid diagnostic output"
                return {}
            self.last_path_outcomes.update(outcomes)
        if not isinstance(inventory, dict) or any(not isinstance(entry, dict) for entry in inventory.values()):
            self.last_error = "invalid inventory output"
            return {}
        for fp, entry in inventory.items():
            entry["language"] = inventory_language_for_path("typescript", fp)

        inventory = filter_bundled_inventory(inventory, _TS_SCRIPTS_DIR)
        return inventory

    def _normalize_inventory(
        self, src_dir: str, inventory: dict, helper_root: Path
    ) -> dict:
        inventory = filter_bundled_inventory(inventory, helper_root)
        inventory = filter_bundled_inventory(
            inventory,
            _TS_SCRIPTS_DIR,
            source_root=src_dir,
        )
        src_root = Path(src_dir).resolve()
        normalized_inventory: dict = {}
        for fp, data in inventory.items():
            try:
                rel = Path(fp).resolve().relative_to(src_root).as_posix()
            except ValueError:
                rel = fp.replace("\\", "/")
            normalized_inventory[rel] = data

        return normalized_inventory
