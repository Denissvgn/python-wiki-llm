"""Persistent inventory cache used by lint and CI validation."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from collections.abc import Iterable, Mapping
from io import BytesIO
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any

from .. import __version__ as LLM_WIKI_VERSION
from .extractor_registry import COMPOSE_PATTERNS, DOCKERFILE_PATTERNS
from llm_wiki_engine.path_policy import AGENT_WORKTREE_DIR_PATTERNS, EXCLUDED_DIRS, is_agent_worktree_path
from ..extractors.common import LANGUAGE_EXTENSIONS
from .plugins import lock_path, plugin_store
from .source_snapshot import SourceFile, SourceSnapshot
from llm_wiki_engine.io import write_bytes_atomic
from llm_wiki_engine.canonical_json import canonical_chunks
from llm_wiki_engine.knowledge_evidence import is_valid_sha256
from llm_wiki_engine.knowledge_storage_io import read_guarded
from llm_wiki_engine.progress import observed_phase
from llm_wiki_engine.runtime_output import (
    RuntimeDestination,
    RuntimeOutputError,
    WarningSink,
    prepare_destination,
    stderr_warning,
    warn,
)

CACHE_FILENAME = "llm-wiki-inventory-cache.json"
CACHE_SCHEMA = "inventory-v4"
CACHE_VERSION = 4
RAW_FACT_SCHEMA = "llm-wiki-raw-extraction/v1"
MAX_INVENTORY_BYTES = 64 * 1024 * 1024
ENV_CACHE_DIR = "LLM_WIKI_CACHE_DIR"

# These helpers resolve facts against other files before returning. A hash of
# the barrel or struct alone cannot validate its exports or attached methods.
# The TypeScript extractor also owns JavaScript source files.
METADATA_ONLY_LANGUAGES = frozenset({"typescript", "rust"})
# Explicitly opt in only parsers which return local facts. Go's receiver
# attachment is deferred until the current package inventory has been merged.
LOCAL_FACT_LANGUAGES = frozenset({"python", "go", "haskell"})


@dataclass(frozen=True)
class InventoryCacheOptions:
    """Runtime cache controls for inventory-producing commands."""

    enabled: bool = False
    rebuild: bool = False
    cache_dir: str | None = None
    stats_enabled: bool = False
    destination: RuntimeDestination | None = field(
        default=None, repr=False, compare=False
    )
    warning: WarningSink | None = field(default=None, repr=False, compare=False)


@dataclass
class InventoryCacheStats:
    enabled: bool = False
    path: str | None = None
    status: str = "disabled"
    hits: int = 0
    misses: int = 0
    stale: int = 0
    changed: int = 0
    deleted: int = 0
    fresh_extracted: int = 0
    saved_entries: int = 0
    load_error: str = ""
    failure_stage: str | None = None
    helper_hits: int = 0
    helper_builds: int = 0
    snapshot_hits: int = 0
    snapshot_files: int = 0

    def to_dict(self) -> dict[str, Any]:
        # The existing CI report validates an exact object. Keep the more
        # detailed runtime diagnostics independent of that versioned contract.
        payload = {key: value for key, value in asdict(self).items()
                   if key not in {"helper_hits", "helper_builds", "snapshot_hits", "snapshot_files"}}
        if self.status == "unqualified-helper":
            payload.update(status="invalid", load_error="unqualified-helper: prepared identity unavailable")
        return payload

    def observe_helpers(self, snapshot, registry, analysis, *, only_files=None) -> None:
        """Count qualified artifacts, independently of per-source reuse."""
        from .helper_runtime import current_helper_operation, pinned_helper, required_helper_languages

        if analysis is None:
            return
        operation = current_helper_operation()
        for language in required_helper_languages(snapshot, registry, only_files=only_files):
            if "llm-wiki/extractor/" + language not in analysis:
                continue
            handle = pinned_helper(language, source_root=snapshot.root)
            if operation is not None and handle is not None and operation.take_build(handle):
                self.helper_builds += 1
            else:
                self.helper_hits += 1


def format_cache_stats(stats: InventoryCacheStats) -> list[str]:
    """Return human-readable inventory cache diagnostics."""
    path = stats.path or "(none)"
    lines = [
        "",
        "Cache:",
        "  scope: source inventory (prepared helper artifacts are cached separately)",
        "  per-file cache: TypeScript/JavaScript and Rust retain metadata only",
        f"  status: {stats.status}",
        f"  enabled: {str(stats.enabled).lower()}",
        f"  path: {path}",
        f"  prepared helper artifacts: {stats.helper_hits} reused, {stats.helper_builds} built",
        f"  whole snapshots reused: {stats.snapshot_hits} ({stats.snapshot_files} file(s))",
        (
            "  entries: "
            f"{stats.hits} hit(s), {stats.misses} miss(es), "
            f"{stats.changed} changed, {stats.stale} stale, {stats.deleted} deleted"
        ),
        (
            "  extraction: "
            f"{stats.fresh_extracted} fresh file(s), {stats.saved_entries} saved entries"
        ),
    ]
    if stats.load_error:
        lines.append(f"  note: {stats.load_error}")
    return lines


def _sha256_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _hash_json(value: Any) -> str:
    return _sha256_bytes(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )


def _hash_file(path: Path) -> str | None:
    try:
        hasher = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                hasher.update(chunk)
        return "sha256:" + hasher.hexdigest()
    except OSError:
        return None


def hash_source_file(source_file: SourceFile) -> str | None:
    """Return a content hash for a source file, or None when unreadable."""
    return _hash_file(source_file.abs_path)


def _hash_labeled_files(paths: list[tuple[str, Path]]) -> str:
    hasher = hashlib.sha256()
    for label, path in sorted(paths, key=lambda item: item[0]):
        hasher.update(label.replace("\\", "/").encode("utf-8"))
        hasher.update(b"\0")
        try:
            hasher.update(path.read_bytes())
        except OSError:
            hasher.update(b"<unreadable>")
        hasher.update(b"\0")
    return "sha256:" + hasher.hexdigest()


def _path_has_excluded_part(path: Path) -> bool:
    return not EXCLUDED_DIRS.isdisjoint(path.parts) or is_agent_worktree_path(path)


def _gitignore_fingerprint(root: Path) -> str:
    paths: list[tuple[str, Path]] = []
    if root.exists():
        for gitignore in sorted(root.rglob(".gitignore")):
            try:
                rel = gitignore.relative_to(root)
            except ValueError:
                continue
            if _path_has_excluded_part(rel):
                continue
            paths.append((rel.as_posix(), gitignore))
    return _hash_labeled_files(paths)


def _implementation_fingerprint() -> str:
    package_root = Path(__file__).resolve().parents[1]
    rel_paths = [
        "extractors/common.py",
        "extractors/fastapi_contracts.py",
        "extractors/python_contracts.py",
        "extractors/python_extractor.py",
        "extractors/python_bindings.py",
        "extractors/ts_extractor.py",
        "extractors/go_extractor.py",
        "extractors/rust_extractor.py",
        "extractors/haskell_extractor.py",
        "extractors/ts_scripts/extract.js",
        "extractors/ts_scripts/package.json",
        "extractors/go_scripts/main.go",
        "extractors/go_scripts/go.mod",
        "extractors/haskell_scripts/Main.hs",
        "services/imports.py",
        "services/go_calls.py",
        "services/python_imports.py",
        "services/python_calls.py",
        "services/python_stdlib.py",
        "services/packages.py",
        "services/python_observations.py",
        "services/python_implementation.py",
        "services/extraction_service.py",
        "services/dockerfile_parser.py",
        "extractors/haskell_scripts/Inventory.hs",
        "extractors/haskell_scripts/Parser.hs",
        "extractors/haskell_scripts/Paths.hs",
        "extractors/haskell_scripts/Json.hs",
        "extractors/rust_scripts/Cargo.toml",
        "extractors/rust_scripts/Cargo.lock",
        "extractors/rust_scripts/src/main.rs",
    ]
    return _hash_labeled_files(
        [
            (rel_path, package_root / rel_path)
            for rel_path in rel_paths
            if (package_root / rel_path).exists()
        ]
    )


def _plugin_fingerprint(root: Path) -> str:
    paths: list[tuple[str, Path]] = []
    plugin_lock = lock_path(root)
    if plugin_lock.exists():
        paths.append((plugin_lock.relative_to(root).as_posix(), plugin_lock))

    store = plugin_store(root)
    if store.exists():
        for path in sorted(store.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if _path_has_excluded_part(rel):
                continue
            paths.append((rel.as_posix(), path))
    return _hash_labeled_files(paths)


def _filter_fingerprint() -> str:
    return _hash_json(
        {
            "excluded_dirs": sorted(EXCLUDED_DIRS),
            "agent_worktree_dir_patterns": AGENT_WORKTREE_DIR_PATTERNS,
            "language_extensions": LANGUAGE_EXTENSIONS,
            "dockerfile_patterns": DOCKERFILE_PATTERNS,
            "compose_patterns": COMPOSE_PATTERNS,
        }
    )


def provider_inputs(analysis: object) -> dict[str, dict[str, str]] | None:
    """Keep unknown legacy providers distinct from identified parser inputs."""
    if not isinstance(analysis, Mapping):
        return None
    inputs = {}
    for name, row in analysis.items():
        if (not isinstance(name, str) or not isinstance(row, Mapping)
                or not is_valid_sha256(row.get("implementation"))
                or not is_valid_sha256(row.get("runtime"))):
            return None
        inputs[name] = {key: row[key] for key in ("implementation", "runtime")}
    return inputs


def build_inventory_cache_key(
    src_dir: str | Path,
    source_snapshot: SourceSnapshot,
    *,
    deep: bool,
    include_empty: bool,
    extractor_registry: dict[str, str],
    helper_cache_dir: str | None = None,
) -> dict[str, Any] | None:
    """Return a cache key only if all selected bundled helpers were observed."""
    from .analysis_capture import capture_analysis
    from llm_wiki_engine.analysis_compatibility import digest
    from .domain_pack import current_pack

    languages = {language for language, files in source_snapshot.files_by_language.items() if files}
    analysis = capture_analysis(extractor_registry, source_root=source_snapshot.root,
                                helper_cache_dir=helper_cache_dir, languages=languages)
    providers = provider_inputs(analysis)
    if providers is None:
        return None
    for language in current_pack().helper_toolchain.languages(source_snapshot, extractor_registry):
        if not analysis or "llm-wiki/extractor/" + language not in analysis:
            # Partial observations cannot distinguish an unqualified runtime
            # that produced data from a missing helper that cannot execute.
            return None
    project_root = Path.cwd().resolve()
    active = {"agent-wiki-cli", "llm-wiki/extractor/infrastructure"} | {"llm-wiki/extractor/" + k for k in languages}
    complete = analysis is not None and active <= set(analysis) and not (project_root / ".llm-wiki/plugins.lock.json").exists() and not (source_snapshot.root / ".llm-wiki/plugins.lock.json").exists()
    identity = {k: v for k, v in providers.items() if k in active}
    return {
        "version": CACHE_VERSION,
        "schema": CACHE_SCHEMA,
        "raw_fact_schema": RAW_FACT_SCHEMA,
        "include_tests": sorted(source_snapshot.include_tests),
        "analysis_identity": digest(identity) if complete else digest({"inputs": identity, "legacy_version": LLM_WIKI_VERSION}),
        "src_dir": str(Path(src_dir).resolve()),
        "deep": bool(deep),
        "include_empty": bool(include_empty),
        "python_version": ".".join(str(part) for part in sys.version_info[:3]),
        "extractor_registry": dict(sorted(extractor_registry.items())),
        "metadata_only_languages": sorted(languages & METADATA_ONLY_LANGUAGES),
        "extractor_fingerprint": _implementation_fingerprint(),
        "filter_fingerprint": _filter_fingerprint(),
        "gitignore_fingerprint": source_snapshot.gitignore_fingerprint,
        "source_selection_identity": source_snapshot.source_selection_identity,
        "plugin_lock_fingerprint": _plugin_fingerprint(project_root),
    }


def raw_fact_scope(snapshot: SourceSnapshot, registry: dict[str, str], analysis: dict | None, *,
                   deep: bool, include_empty: bool, include_tests: Iterable[str],
                   include_plugins: bool, source_plugins_only: bool,
                   capture_path_outcomes: bool, retain_empty_paths: tuple[str, ...]) -> str:
    """Portable identity of a raw parser invocation, even with cache I/O off.

    Sidecar capabilities are bound by the bundle contents. A caller requesting
    fewer capabilities can project a verified superset to the same commitment
    as a clean extraction. Resolver inputs are consumed after the merge.
    """
    return _hash_json({
        "schema_version": RAW_FACT_SCHEMA,
        "selection": snapshot.source_selection_identity,
        "gitignore": snapshot.gitignore_fingerprint,
        "filters": _filter_fingerprint(),
        "python_version": list(sys.version_info[:3]),
        "respect_ignores": snapshot.respect_ignores,
        "respect_discovery": snapshot.respect_discovery,
        "snapshot_tests": sorted(snapshot.include_tests),
        "include_tests": sorted(include_tests),
        "deep": deep, "include_empty": include_empty,
        "include_plugins": include_plugins, "source_plugins_only": source_plugins_only,
        "capture_path_outcomes": capture_path_outcomes, "retain_empty_paths": sorted(retain_empty_paths),
        "registry": registry,
        "providers": provider_inputs(analysis),
    })


def _resolve_gitdir_file(git_file: Path) -> Path | None:
    try:
        text = git_file.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    prefix = "gitdir:"
    if not text.lower().startswith(prefix):
        return None
    raw_path = text[len(prefix) :].strip()
    gitdir = Path(raw_path)
    if not gitdir.is_absolute():
        gitdir = git_file.parent / gitdir
    return gitdir.resolve()


def _nearest_git_dir(start: Path) -> Path | None:
    current = start.resolve()
    for candidate in (current, *current.parents):
        dot_git = candidate / ".git"
        if dot_git.is_dir():
            return dot_git
        if dot_git.is_file():
            gitdir = _resolve_gitdir_file(dot_git)
            if gitdir is not None:
                return gitdir
    return None


def resolve_inventory_cache_path(
    src_dir: str | Path,
    cache_dir: str | None = None,
    *,
    env: dict[str, str] | None = None,
) -> Path | None:
    """Resolve the cache file path for a source tree and optional override."""
    env_map = env if env is not None else os.environ
    configured_dir = cache_dir or env_map.get(ENV_CACHE_DIR)
    if configured_dir:
        base = Path(configured_dir).expanduser()
        if not base.is_absolute():
            base = Path.cwd() / base
        return base.resolve() / CACHE_FILENAME

    git_dir = _nearest_git_dir(Path(src_dir))
    if git_dir is None:
        return None
    return git_dir / CACHE_FILENAME


def cache_options_from_args(args) -> InventoryCacheOptions:
    return cache_options_for(
        disabled=bool(getattr(args, "no_cache", False)),
        rebuild=bool(getattr(args, "rebuild_cache", False)),
        cache_dir=getattr(args, "cache_dir", None),
        stats_enabled=bool(getattr(args, "cache_stats", False)),
    )


def cache_options_for(
    *, disabled: bool = False, rebuild: bool = False, cache_dir: str | None = None,
    stats_enabled: bool = False,
) -> InventoryCacheOptions:
    """Validated inventory cache options for one run."""
    if cache_dir is not None and not str(cache_dir).strip():
        raise RuntimeOutputError("--cache-dir must be a non-empty directory path")
    if disabled and (rebuild or cache_dir is not None):
        raise RuntimeOutputError(
            "--no-cache cannot be combined with --cache-dir or --rebuild-cache"
        )
    return InventoryCacheOptions(
        enabled=not disabled,
        rebuild=rebuild,
        cache_dir=cache_dir,
        stats_enabled=stats_enabled,
        warning=stderr_warning,
    )


def prepare_cache_options(
    src_dir: str | Path, options: InventoryCacheOptions | None
) -> InventoryCacheOptions | None:
    if options is None or not options.enabled or options.destination is not None:
        return options
    explicit = options.cache_dir is not None or bool(os.environ.get(ENV_CACHE_DIR))
    try:
        path = resolve_inventory_cache_path(src_dir, options.cache_dir)
    except (OSError, ValueError, RuntimeError) as exc:
        if explicit:
            raise RuntimeOutputError(
                f"Cannot resolve explicit cache destination: {exc}"
            ) from exc
        warn(
            options.warning,
            f"Implicit cache destination unavailable: {exc}. Use --cache-dir.",
        )
        return replace(
            options, destination=RuntimeDestination(None, False, "failed", str(exc))
        )
    return replace(
        options,
        destination=prepare_destination(
            path, kind="cache", explicit=explicit, warning=options.warning
        ),
    )


class InventoryCache:
    """JSON-backed cache for per-file built-in inventory entries."""

    def __init__(self, src_dir: str | Path, options: InventoryCacheOptions):
        options = prepare_cache_options(src_dir, options) or options
        destination = options.destination
        path = destination.path if destination is not None else None
        enabled = bool(
            options.enabled
            and destination is not None
            and path is not None
            and destination.status != "failed"
        )
        self.path = path
        self.options = options
        self.stats = InventoryCacheStats(
            enabled=enabled,
            path=str(path) if path is not None else None,
            status="rebuild"
            if enabled and options.rebuild
            else ("miss" if enabled else "disabled"),
            load_error=destination.error or "" if destination is not None else "",
            failure_stage="preflight"
            if destination is not None and destination.status == "failed"
            else None,
        )

    @property
    def enabled(self) -> bool:
        return self.stats.enabled

    @observed_phase("cache_lookup")
    def load(self, cache_key: dict[str, Any]) -> dict[str, dict]:
        if not self.enabled or self.path is None:
            return {}
        if self.options.rebuild:
            return {}
        if not self.path.exists():
            self.stats.status = "miss"
            return {}

        try:
            raw = json.loads(read_guarded(self.path, MAX_INVENTORY_BYTES).content,
                             object_pairs_hook=_canonical_fields)
            if not isinstance(raw, dict) or not isinstance(raw.get("files"), dict):
                raise ValueError("cache root must contain a files object")
            expected = {key: raw[key] for key in cache_key if key in raw}
            matches = _hash_json(expected) == _hash_json(cache_key)
        except Exception as exc:
            self.stats.status = "corrupt"
            self.stats.load_error = str(exc)
            self.stats.failure_stage = "load"
            warn(
                self.options.warning,
                f"Inventory cache could not be loaded: {exc}; extracting fresh inventory.",
            )
            return {}

        if not matches:
            self.stats.status = "invalid"
            self.stats.stale += len(raw.get("files", {}))
            return {}

        self.stats.status = "loaded"
        return raw["files"]

    def finalize_lookup_status(self) -> None:
        if not self.enabled:
            return
        if self.options.rebuild:
            self.stats.status = "rebuild"
            return
        if self.stats.status in {"corrupt", "invalid"}:
            return
        if self.stats.hits and not (
            self.stats.misses or self.stats.changed or self.stats.stale
        ):
            self.stats.status = "hit"
        elif self.stats.hits:
            self.stats.status = "partial"
        elif self.stats.misses or self.stats.changed or self.stats.stale:
            self.stats.status = "miss"

    @observed_phase("cache_save")
    def save(self, cache_key: dict[str, Any], files: dict[str, dict]) -> None:
        if not self.enabled or self.path is None:
            return
        payload = dict(cache_key)
        payload["producer_version"] = LLM_WIKI_VERSION
        payload["files"] = dict(sorted(files.items()))
        try:
            data = BytesIO()
            for chunk in canonical_chunks(payload):
                if data.tell() + len(chunk) > MAX_INVENTORY_BYTES:
                    raise ValueError("inventory cache exceeds byte limit")
                data.write(chunk)
            write_bytes_atomic(self.path, data.getvalue())
            self.stats.saved_entries = len(files)
        except (OSError, TypeError, ValueError, RecursionError) as exc:
            self.stats.status = "save_failed"
            self.stats.load_error = str(exc)
            self.stats.failure_stage = "save"
            self.stats.saved_entries = 0
            warn(
                self.options.warning,
                f"Inventory cache was not saved at {self.path}: {exc}",
            )


def _canonical_fields(pairs):
    # Hashing sorts object keys. A transport is allowed to reorder them but
    # must not change the order observed by downstream parsers and renderers.
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate inventory field")
        result[key] = value
    return dict(sorted(result.items()))


def cache_representation(value: Any) -> Any:
    """Return *value* exactly as reading it back from the cache file returns it.

    The cache file is JSON with sorted keys, so a served entry has sorted
    mappings, lists instead of tuples and string keys. Analysis that walks a
    mapping would otherwise see one order for a file extracted in this run
    and another for the same file served from the cache.

    A value the cache file cannot hold is returned unchanged; it has no
    cache-served form to match.
    """

    try:
        return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))
    except (TypeError, ValueError, RecursionError):
        return value


def is_valid_cache_entry(entry: Any, source_file: SourceFile, file_hash: str) -> bool:
    if source_file.language not in LOCAL_FACT_LANGUAGES:
        return False
    if not isinstance(entry, dict):
        return False
    if entry.get("language") != source_file.language:
        return False
    if entry.get("source_path") != source_file.rel_path:
        return False
    if entry.get("hash") != file_hash:
        return False
    return isinstance(entry.get("inventory"), dict)


def make_cache_entry(
    source_file: SourceFile, file_hash: str, inventory_entry: dict
) -> dict:
    return {
        "source_path": source_file.rel_path,
        "language": source_file.language,
        "size": source_file.size,
        "mtime_ns": source_file.mtime_ns,
        "hash": file_hash,
        "inventory": inventory_entry,
    }


def extraction_bundle_hash(entry: dict) -> str:
    """Commit every raw analysis value reused together, excluding file metadata."""
    from llm_wiki_engine.knowledge_evidence import hash_json
    return hash_json({key: entry.get(key) for key in (
        "scope", "source_path", "language", "hash", "inventory", "python_observations", "python_implementation",
    )})
