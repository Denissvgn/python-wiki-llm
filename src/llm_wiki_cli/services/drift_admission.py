"""Reconcile a cold drift capture against the selected paths and helper batches."""

from __future__ import annotations

import json
import math
import subprocess
import time
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
from types import MappingProxyType

from llm_wiki_engine.canonical_json import compact_bytes

from ..extractors.common import (
    GENERATED_JAVASCRIPT_BUNDLE_LANGUAGE,
    chunk_source_files_for_cli,
    inventory_language_for_path,
)
from ..extractors.native_diagnostics import _unique_object
from .api_contracts import _OPENAPI_INPUT_LIMIT
from .drift_evidence import Collector
from .extraction_service import ExtractorStatus, InventoryResult
from .extractor_registry import EXTRACTOR_REGISTRY
from .helper_runtime import required_helper_languages
from .source_snapshot import (
    KNOWN_UNSUPPORTED_LANGUAGE_EXTENSIONS, SourceSnapshot, format_unsupported_source_summary,
)

_LANGUAGES = {
    *EXTRACTOR_REGISTRY, *KNOWN_UNSUPPORTED_LANGUAGE_EXTENSIONS,
    "javascript", GENERATED_JAVASCRIPT_BUNDLE_LANGUAGE,
}
# These causes lie in the file itself, so a sync meets them as well and leaves
# the file out. A failed read or an interrupted helper says nothing about it.
_FILE_CAUSES = frozenset({"syntax-error", "source-decode-failed", "extraction-error"})
# The Go and Rust helpers never report files in the directories that their own
# toolchains ignore. A missing response for any other file remains a gap.
_SKIPPING_HELPERS = frozenset({"go", "rust"})
_SKIPPED_DIRECTORIES = frozenset({"testdata", "vendor"})


@dataclass(frozen=True)
class PathOutcome:
    language: str
    state: str
    batch: int | None = None  # One-based, within the language and snapshot.
    reason: str | None = None
    recovery: str | None = None

    @property
    def complete(self) -> bool:
        return self.state in {"extracted", "no-documentable-content", "admitted"}

    @property
    def supported(self) -> bool:
        return self.state != "unsupported"

    @property
    def left_out(self) -> bool:
        """The generator writes no page for this file, whoever runs it."""
        return self.state in {"unsupported", "unreadable", "skipped"}


@dataclass(frozen=True)
class Admission:
    """One outcome for every requested path, including every absent response.

    The generator leaves out a file in an unsupported language, one that cannot
    be parsed and one that its extractor skips. Such a file keeps its outcome,
    but the comparison lacks nothing.
    """

    paths: Mapping[str, PathOutcome]

    @property
    def complete(self) -> bool:
        return all(item.complete or item.left_out for item in self.paths.values())

    @property
    def readable(self) -> bool:
        """Every file in a supported language was read, without exceptions."""
        return all(item.complete for item in self.paths.values() if item.supported)

    @property
    def unsupported(self) -> frozenset[str]:
        return frozenset(path for path, item in self.paths.items() if not item.supported)

    @property
    def left_out(self) -> frozenset[str]:
        return frozenset(path for path, item in self.paths.items() if item.left_out)

    def _requests(self, scope, languages, unread=False):
        if not isinstance(scope, str) or not scope.strip() or isinstance(languages, (str, bytes)):
            raise ValueError("Expected a snapshot scope and collection of languages")
        selected = None if languages is None else set(languages)
        if selected is not None and (not selected or not selected <= _LANGUAGES):
            raise ValueError("Expected known source languages")
        found = False
        for path, outcome in self.paths.items():
            if ((not outcome.left_out or unread and outcome.supported) if selected is None
                    else outcome.language in selected):
                found = True
                source = compact_bytes([scope, outcome.language, path]).decode()
                yield Collector("extraction", source), outcome
        if not found:
            # Only a verified empty selection can reach this branch. Even an
            # extractor that returned no diagnostics has planned path rows.
            source = compact_bytes([scope, sorted(selected) if selected is not None else None, None])
            yield Collector("extraction", source.decode()), None

    def collectors(
        self, *, scope: str, languages: Iterable[str] | None = None, unread: bool = False,
    ) -> list[Collector]:
        """The roster depends only on source selection, independent of responses.

        A question about the source itself has to include the unread files.
        """
        return [request for request, _ in self._requests(scope, languages, unread)]

    def evidence(
        self, rule: str, *, scope: str, languages: Iterable[str] | None = None, unread: bool = False,
    ) -> list[dict]:
        return [
            request.row(rule, observed=0, emitted=0) if item is None else
            request.row(rule, observed=1, emitted=int(item.complete),
                        reason=item.reason, recovery=item.recovery)
            for request, item in self._requests(scope, languages, unread)
        ]

    def language_evidence(self, rule: str, *, scope: str) -> tuple[Collector, dict]:
        """Name the files that no extractor reads in a single row."""
        languages: dict[str, list[str]] = {}
        for path in sorted(self.unsupported):
            languages.setdefault(self.paths[path].language, []).append(path)
        summary: dict[str, dict[str, object]] = {
            language: {"count": len(paths), "paths": paths} for language, paths in languages.items()
        }
        request = Collector("languages", scope)
        return request, request.row(
            rule, observed=len(self.paths), emitted=len(self.paths) - len(self.unsupported),
            reason=format_unsupported_source_summary(summary) or None,
            recovery="Review these files separately. Generated pages do not describe them" if summary else None,
        )

    def file_evidence(self, rule: str, *, scope: str) -> tuple[Collector, dict]:
        """Name the files that their own extractor could not read or skips."""
        supported = {path: item for path, item in self.paths.items() if item.supported}
        missed = sorted((path, item.reason) for path, item in supported.items() if item.left_out)
        request = Collector("files", scope)
        return request, request.row(
            rule, observed=len(supported), emitted=len(supported) - len(missed),
            reason=f"Files without a page: {named_paths(f'{path} ({why})' for path, why in missed)}" if missed else None,
            recovery="Correct a file that cannot be parsed, or exclude it with a source selection" if missed else None,
        )


def named_paths(paths: Iterable[str], limit: int = 5) -> str:
    names = sorted(paths)
    return ", ".join(names[:limit]) + (f" and {len(names) - limit} more" if len(names) > limit else "")


def spec_outcomes(
    root: Path, files: Mapping[str, str], required: tuple[str, ...],
) -> Mapping[str, PathOutcome]:
    """Admit bytes from the verified Git tree. Parsing belongs to the API rule."""
    outcomes = {}
    for path in required:
        if path not in files:
            outcomes[path] = PathOutcome(
                "openapi", "unavailable", reason="Missing required OpenAPI input",
                recovery="Restore the required spec or review the configured path",
            )
        elif (size := (root / path).stat().st_size) > _OPENAPI_INPUT_LIMIT:
            outcomes[path] = PathOutcome(
                "openapi", "unavailable",
                reason=f"OpenAPI input is {size} bytes, limit {_OPENAPI_INPUT_LIMIT} bytes",
                recovery="Reduce the required spec within the input limit and repeat",
            )
        else:
            outcomes[path] = PathOutcome("openapi", "admitted")
    return MappingProxyType(outcomes)


class CaptureBudget:
    """Charge all Git reads, preparation and repeated helper runs to one deadline."""

    def __init__(self, seconds: float | None):
        if seconds is not None and (type(seconds) not in (int, float)
                                    or not math.isfinite(seconds) or seconds <= 0):
            raise ValueError("Expected a positive finite capture timeout in seconds")
        self.seconds = seconds
        self.deadline = None if seconds is None else time.monotonic() + seconds

    def remaining(self) -> float:
        if self.deadline is None:
            return math.inf
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Snapshot capture exceeded the {self.seconds}s job budget")
        return remaining


def _named_declarations(records) -> bool:
    return isinstance(records, list) and all(
        isinstance(item, dict) and isinstance(item.get("name"), str) and item["name"]
        for item in records
    )


def _validate_typescript_batch(output: str, root: Path, paths: list[str]) -> None:
    """Require the diagnostic protocol before the TS adapter merges inventories.

    Drift always requests --include-empty-v1. Even an empty module must have
    its own retained record, unlike the public extractor's sparse mode.
    """
    payload = json.loads(output, object_pairs_hook=_unique_object)
    if (not isinstance(payload, dict)
            or payload.keys() - {"schema_version", "language", "inventory", "outcomes"}
            or payload.get("schema_version") != "llm-wiki-typescript-diagnostics/v1"
            or payload.get("language", "typescript") != "typescript"):
        raise ValueError("Invalid TypeScript diagnostic envelope")
    inventory, outcomes = payload.get("inventory"), payload.get("outcomes")
    if (not isinstance(inventory, dict) or not isinstance(outcomes, dict)
            or outcomes.keys() != set(paths)):
        raise ValueError("Missing or unexpected TypeScript path outcome")
    # ts-morph emits absolute POSIX names. Accept exact relative names too,
    # without resolving arbitrary helper-supplied paths against the host.
    names = {(root / path).as_posix(): path for path in paths}
    records = {}
    for key, entry in inventory.items():
        path = names.get(key, key)
        if path not in outcomes or path in records:
            raise ValueError("Unexpected or duplicate TypeScript inventory path")
        records[path] = entry
    for path, row in outcomes.items():
        if (not isinstance(row, dict)
                or row.keys() - {"extraction_state", "reason", "failure_scope", "retained_empty"}
                or row.get("failure_scope", "file") != "file"):
            raise ValueError("Malformed TypeScript path outcome")
        if row.get("extraction_state") == "failed":
            if (path in records or "retained_empty" in row or row.get("failure_scope") != "file"
                    or row.get("reason") not in ("syntax-error", "source-load-failed", "extraction-error")):
                raise ValueError("Contradictory TypeScript failure")
            continue
        entry = records.get(path)
        if (row.get("extraction_state") != "extracted" or row.get("reason") != "inventory-entry"
                or not isinstance(entry, dict)
                or not _named_declarations(entry.get("classes"))
                or not _named_declarations(entry.get("functions"))
                or any(not _named_declarations(cls.get("methods", [])) for cls in entry["classes"])):
            raise ValueError("Unattributed TypeScript inventory entry")
        # Match the bundled helper's documentable module signals. Missing
        # declarations alone do not prove an empty module.
        has_content = any(entry.get(key) for key in (
            "classes", "functions", "imports", "module_docstring", "exports", "constants",
            "module_calls", "import_gaps",
        ))
        if has_content:
            if "retained_empty" in row or "empty_module" in entry:
                raise ValueError("Contradictory TypeScript empty module")
        elif row.get("retained_empty") is not True or entry.get("empty_module") is not True:
            raise ValueError("Missing TypeScript empty module evidence")


class ExtractionPlan:
    """Compare actual invocations and per-path diagnostics with the cold plan."""

    def __init__(self, snapshot: SourceSnapshot, helpers, budget: CaptureBudget):
        self.budget = budget
        self.snapshot = snapshot
        self.chunks = {
            language: chunk_source_files_for_cli(snapshot.language_paths(language))
            for language in required_helper_languages(snapshot, EXTRACTOR_REGISTRY)
        }
        self.blocked = {
            language: (f"Missing trusted prepared {language} helper",
                       "Supply a verified helper prepared outside the target repository")
            for language in self.chunks if language not in helpers
        }
        if any("," in path for path in snapshot.language_paths("typescript")):
            self.blocked["typescript"] = (
                "TypeScript helper cannot safely address a comma-containing path",
                "Rename the path or supply a qualified extractor with literal path support",
            )
        self.languages = {
            name for name, files in snapshot.files_by_language.items()
            if files and name not in self.blocked
        }
        self.attempted = dict.fromkeys(self.chunks, 0)
        self.timeouts: dict[tuple[str, int], str] = {}
        self.invalid_batches: set[tuple[str, int]] = set()

    def run(self, host, language: str, args: list[str], options: dict):
        """Check the exact batch before launching a previously verified helper."""
        index = self.attempted[language]
        if language == "typescript":
            paths = args[args.index("--only-files") + 1].split(",")
        else:
            first = args.index("--diagnostics-v1") + 1
            paths = []
            while first < len(args) and args[first] == "--file-v1":
                paths.append(args[first + 1])
                first += 2
        if index >= len(self.chunks[language]) or paths != self.chunks[language][index]:
            self.blocked[language] = (
                "Helper batch differs from the selected paths",
                "Verify helper chunking and repeat the complete capture",
            )
            raise ValueError("Unexpected drift helper batch")
        self.attempted[language] += 1
        cap = options["timeout"]
        try:
            options["timeout"] = min(cap, self.budget.remaining())
            result = host.run(args, **options)
        except (TimeoutError, subprocess.TimeoutExpired) as exc:
            self.timeouts[language, index + 1] = (
                f"{self.budget.seconds}s job budget"
                if options["timeout"] < cap or (isinstance(exc, TimeoutError)
                                                and self.budget.deadline is not None)
                else f"{cap}s helper limit"
            )
            if isinstance(exc, TimeoutError):
                raise subprocess.TimeoutExpired(args, options["timeout"]) from exc
            raise
        if language == "typescript":
            # Native helpers already enforce chunk ownership in decode_diagnostics.
            # Discard this entire response before aggregation, leaving the adapter
            # free to collect independent later batches. The gap is authoritative.
            try:
                _validate_typescript_batch(result.stdout, self.snapshot.root, paths)
            except (ValueError, TypeError, RecursionError):
                self.invalid_batches.add((language, index + 1))
                return subprocess.CompletedProcess(args, result.returncode, "", result.stderr)
        return result

    def _outcome(self, result, language, path, batch, count) -> PathOutcome:
        label = inventory_language_for_path(language, path)

        def gap(reason, recovery="Repair the input or helper and repeat the full capture",
                state="unavailable"):
            return PathOutcome(label, state, batch, reason, recovery)

        if language in self.blocked:
            return gap(*self.blocked[language])
        if batch is not None:
            if batch > self.attempted[language]:
                return gap(f"{language} helper batch {batch}/{count} not attempted",
                           state="not-attempted")
            if (language, batch) in self.invalid_batches:
                return gap(f"{language} helper batch {batch}/{count} returned invalid diagnostics",
                           "Verify the helper's per-file outcomes and repeat extraction", "failed")
            if timeout := self.timeouts.get((language, batch)):
                return gap(f"{language} helper batch {batch}/{count} timed out ({timeout})",
                           "Repeat within an approved time budget", "failed")
        row = result.path_outcomes.get(path, {})
        state = row.get("extraction_state")
        if state not in {"extracted", "no-documentable-content"}:
            cause = row.get("reason", "outcome-not-reported")
            if state == "failed" and row.get("failure_scope") == "file" and cause in _FILE_CAUSES:
                return gap(cause, "Correct the file or exclude it with a source selection", "unreadable")
            if (language in _SKIPPING_HELPERS and cause == "outcome-not-reported"
                    and any(part in _SKIPPED_DIRECTORIES or part.startswith((".", "_"))
                            for part in PurePosixPath(path).parts[:-1])):
                return gap(f"skipped by the {language} extractor", "Move the file if it needs a page", "skipped")
            prefix = f"{language} helper batch {batch}/{count}" if batch else language
            return gap(f"{prefix} extraction incomplete ({cause})",
                       state="failed" if state == "failed" else "unavailable")
        if ((state == "extracted") != (path in result.inventory)
                or state == "extracted" and result.inventory[path].get("language") != label):
            return gap("Extraction outcome and inventory entry disagree")
        if language == "rust" and count > 1:
            return gap(f"Rust method ownership is incomplete across {count} helper batches",
                       "Use an extractor qualified for cross-batch Rust ownership")
        return PathOutcome(label, state, batch)

    def reconcile(self, result: InventoryResult) -> tuple[InventoryResult, Admission]:
        outcomes: dict[str, PathOutcome] = {}
        statuses = dict(result.statuses)
        for language, files in self.snapshot.files_by_language.items():
            if not files:
                continue
            chunks = self.chunks.get(language)
            batches = chunks or [self.snapshot.language_paths(language)]
            records = {
                path: self._outcome(result, language, path, index if chunks else None, len(batches))
                for index, batch in enumerate(batches, 1) for path in batch
            }
            status = statuses.get(language)
            if (not status or status.files_found != len(files) or status.state != "ok"
                    or status.message) and all(item.complete or item.left_out for item in records.values()):
                # An unattributed failure cannot certify even apparently valid rows.
                records = {
                    path: PathOutcome(item.language, "unavailable", item.batch,
                                      "Incomplete extractor status", "Repeat the full capture")
                    for path, item in records.items()
                }
            failure = next((item for item in records.values() if not (item.complete or item.left_out)), None)
            if failure is not None:
                statuses[language] = ExtractorStatus(
                    language, "failed", len(files), failure.reason or "Incomplete extraction",
                )
            outcomes.update(records)
        if outcomes.keys() != set(self.snapshot.all_source_paths):
            raise ValueError("Selected source paths differ from the extraction plan")
        diagnostics = dict(result.path_outcomes)
        for path, item in outcomes.items():
            if not item.complete:
                diagnostics[path] = {"extraction_state": item.state, "reason": item.reason}
        admitted = {path: entry for path, entry in result.inventory.items() if outcomes[path].complete}
        # Keep the result as the generator sees it. A status for a language
        # without an extractor would hide its copied files from Docker pages.
        for language, files in self.snapshot.unsupported_files_by_language.items():
            for source in files:
                outcomes[source.rel_path] = PathOutcome(
                    language, "unsupported", reason=f"Unsupported source language: {language}",
                    recovery="Review coverage or use a qualified language extractor",
                )
        return (replace(result, statuses=statuses, inventory=admitted, path_outcomes=diagnostics),
                Admission(MappingProxyType(outcomes)))
