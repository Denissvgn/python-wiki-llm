"""Opt-in, job-local inspection of a captured static call graph.

The legacy trace has its own ordering and limits. Here breadth-first expansion
gives every owner its shortest root-relative distance. Each incoming call site
is still emitted, including duplicate edges and edges that close cycles.
Inspection never recovers discarded collector observations or proves dispatch.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, deque
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field, replace
from time import monotonic_ns
from typing import Any

from llm_wiki_engine.canonical_json import CHUNK_BYTES, canonical_chunks, compact_bytes, sha256_digest
from llm_wiki_engine.immutable import freeze
from llm_wiki_engine.knowledge_evidence import is_valid_sha256
from llm_wiki_engine.query_request_format import DocumentationQueryError

from ..extractors.common import inventory_language_for_path
from .analysis_capture import _CapturedAnalysis
from .entrypoints import build_flow_context
from .extraction_service import ExtractorStatus, InventoryResult, _caller_components
from .extractor_registry import EXTRACTOR_REGISTRY
from .flow_followup import validate_request
from .inventory_cache import provider_inputs

_PROFILE = "llm-wiki-flow-inspection-profile/v1"
_SCHEMA = "llm-wiki-flow-inspection/v1"
_MAX_DECLARATIONS = 100_000
_MAX_EDGES = 250_000
_Owner = tuple[str, str]


@dataclass(frozen=True)
class FlowInspectionProfile:
    """Trusted inspection settings. No overrides are read from project files.

    Depth and fan-out apply to each expanded owner. Page bytes bound the compact
    UTF-8 steps array. Job bytes count each delivered compact step once. Work
    counts root lookups, distinct owner visits per walk and edge occurrences.
    The index has its own admission bounds. Active time excludes caller delays.
    """

    schema_version: str = _PROFILE
    max_hops: int = 12
    page_rows: int = 48
    page_bytes: int = 32 * 1024
    max_fanout: int = 4096
    max_nodes: int = _MAX_DECLARATIONS
    max_edges: int = _MAX_EDGES
    max_work: int = 1_000_000
    max_bytes: int = 64 << 20
    max_index_bytes: int = 128 << 20
    max_milliseconds: int = 30_000

    def __post_init__(self):
        if type(self.schema_version) is not str or self.schema_version != _PROFILE:
            raise ValueError("Unsupported inspection profile version")
        for key, value in vars(self).items():
            if key == "schema_version":
                continue
            maximum = getattr(FlowInspectionProfile, key)
            minimum = 2 if key == "page_bytes" else 1
            if type(value) is not int or not minimum <= value <= maximum:
                raise ValueError(f"Expected {key} from {minimum} to {maximum}")


@dataclass
class _InspectionWalk:
    root: _Owner
    gaps: Counter[str] = field(default_factory=Counter)
    digest: hashlib._Hash = field(default_factory=hashlib.sha256)
    emitted: int = 0
    cursor: str | None = None
    pending: bytes | None = None


def _declarations(inventory: dict) -> Iterator[tuple[_Owner, int]]:
    """Use the resolver's coordinates, including Go receivers and guards."""
    for path, data in inventory.items():
        for cls in data.get("classes", ()):
            yield (path, cls["name"]), 0
        if data.get("main_block") and not data.get("main_block_calls"):
            yield (path, "__main__"), 0
        for symbol, record, _ in _caller_components(data):
            file = record.get("source_file", path) if data.get("language") == "go" else path
            yield (file, symbol), len(record.get("calls", ()))


def _producer_scope(receipt: object, capture: dict) -> tuple[dict[str, str], dict[str, str]]:
    """Reconcile selected files with issued analysis roles before issuing a cursor."""
    if (not isinstance(receipt, InventoryResult) or receipt.source_snapshot is None
            or not isinstance(receipt.analysis_components, _CapturedAnalysis)
            or receipt.analysis_components is not capture["producers"]
            or not isinstance(receipt.statuses, dict) or not isinstance(receipt.extractor_registry, dict)):
        raise DocumentationQueryError("Inspection requires an issued producer binding.")
    diagnostic = receipt.analysis_input_status
    if diagnostic is not None:
        reason = diagnostic.get("reason", "unavailable")
        raise DocumentationQueryError(f"Inspection producer unavailable ({reason}).")
    providers = provider_inputs(receipt.analysis_components)
    if providers is None:
        raise DocumentationQueryError("Invalid producer implementation or runtime identity.")

    snapshot = receipt.source_snapshot
    labels: dict[str, str] = {}
    required = {"agent-wiki-cli", "llm-wiki/extractor/infrastructure"}
    # An extractor that returned no rows must not disappear from the selection.
    for language, files in snapshot.files_by_language.items():
        if not files:
            continue
        status = receipt.statuses.get(language)
        if (language not in EXTRACTOR_REGISTRY
                or receipt.extractor_registry.get(language) != EXTRACTOR_REGISTRY[language]
                or not isinstance(status, ExtractorStatus) or status.language != language
                or status.state != "ok" or status.message != ""
                or type(status.files_found) is not int or status.files_found != len(files)):
            raise DocumentationQueryError("Selected source has an unverified extractor producer.")
        required.add("llm-wiki/extractor/" + language)
        for file in files:
            path = file.rel_path
            if (file.language != language or path in labels
                    or not is_valid_sha256(snapshot.captured_content_hashes.get(path))):
                raise DocumentationQueryError("Missing or ambiguous source producer binding.")
            labels[path] = inventory_language_for_path(language, path)
    if (labels.keys() != set(snapshot.all_source_paths) or capture["inventory"] != receipt.inventory
            or any(path not in labels or row.get("language") != labels[path]
                   for path, row in capture["inventory"].items())):
        raise DocumentationQueryError("Inventory language differs from the selected producer scope.")
    # JavaScript is a separate inventory label for the TypeScript extractor.
    # Both component names must commit to the same parser and helper runtime.
    if "javascript" in labels.values():
        js = "llm-wiki/extractor/javascript"
        required.add(js)
        if providers.get(js) != providers.get("llm-wiki/extractor/typescript"):
            raise DocumentationQueryError("JavaScript and TypeScript producer bindings disagree.")
    if missing := required - providers.keys():
        raise DocumentationQueryError("Missing inspection producer binding: " + ", ".join(sorted(missing)))
    # Successful language batches may silently omit a failed parser input.
    # Unlike the sparse inventory, raw commitments include qualified empty files.
    hashes = receipt.extraction_cache_hashes
    if (not isinstance(hashes, dict) or hashes.keys() != labels.keys()
            or not all(is_valid_sha256(value) for value in hashes.values())):
        raise DocumentationQueryError("Incomplete per-file extraction evidence. Re-extract all selected sources.")
    return labels, hashes


class FlowInspectionJob:
    """One bounded index, one active walk. Starting any root discards its predecessor."""

    def __init__(self, capture: dict, *, receipt: object, profile: FlowInspectionProfile, limit: int):
        if type(profile) is not FlowInspectionProfile:
            raise DocumentationQueryError("Provide a versioned FlowInspectionProfile.", field="profile")
        if type(limit) is not int or limit < 1:
            raise DocumentationQueryError("Invalid query limit.", field="limit")
        start = monotonic_ns()
        profile = replace(profile)
        self._profile = profile
        self._page_rows = min(profile.page_rows, limit)
        self._remaining_ns = profile.max_milliseconds * 1_000_000
        self._deadline = start + self._remaining_ns
        self._work = {"nodes": 0, "edges": 0, "bytes": 0, "work": 0, "index_bytes": 0}
        self._active: tuple[_InspectionWalk, Iterator[bytes]] | None = None
        self._generation = 0

        # Bind the complete input once, before retaining any graph copies.
        # The snapshot, ordering, helper/provider identity, service limit and
        # exact profile are part of this key. Elapsed time and page timings are not.
        if len(capture["edges"]) > _MAX_EDGES:
            raise DocumentationQueryError("index-edge-limit")
        digest = hashlib.sha256()
        chunk_bytes = min(CHUNK_BYTES, max(64, profile.max_index_bytes + 1))

        def bind(value):
            for chunk in canonical_chunks(value, chunk_bytes=chunk_bytes):
                self._work["index_bytes"] += len(chunk)
                if self._work["index_bytes"] > profile.max_index_bytes:
                    raise DocumentationQueryError("index-byte-limit")
                self._check_index_time()
                digest.update(chunk)

        bind([_SCHEMA, asdict(profile), limit, capture])
        # Admit the source roster before allocating its per-path role map.
        bind(_producer_scope(receipt, capture))
        self._basis = "sha256:" + digest.hexdigest()
        self._owners: Counter[_Owner] = Counter()
        calls: Counter[_Owner] = Counter()
        for count, (owner, size) in enumerate(_declarations(capture["inventory"]), 1):
            if count > _MAX_DECLARATIONS:
                raise DocumentationQueryError("index-declaration-limit")
            self._check_index_time()
            self._owners[owner] += 1
            calls[owner] += size
        detached = []
        for edge in capture["edges"]:
            self._check_index_time()
            detached.append(freeze(edge))
        self._adjacency = build_flow_context(detached).adjacency
        if calls != Counter({owner: len(edges) for owner, edges in self._adjacency.items()}):
            raise DocumentationQueryError("Captured call occurrences differ from the inventory.")
        self._work.update(index_declarations=self._owners.total(), index_edges=len(detached))
        self._check_index_time()
        self._remaining_ns -= monotonic_ns() - start

    def _check_index_time(self):
        if monotonic_ns() >= self._deadline:
            raise DocumentationQueryError("index-time-limit")

    def _charge(self, walk: _InspectionWalk, kind: str) -> bool:
        if monotonic_ns() >= self._deadline:
            walk.gaps["time-limit"] += 1
            return False
        if self._work["work"] >= self._profile.max_work:
            walk.gaps["work-limit"] += 1
            return False
        if kind == "nodes" and self._work["nodes"] >= self._profile.max_nodes:
            walk.gaps["node-limit"] += 1
            return False
        if kind == "edges" and self._work["edges"] >= self._profile.max_edges:
            walk.gaps["edge-limit"] += 1
            return False
        if kind != "root":
            self._work[kind] += 1
        self._work["work"] += 1
        return True

    def _rows(self, walk: _InspectionWalk) -> Iterator[dict]:
        if not self._charge(walk, "root"):
            return
        if self._owners[walk.root] != 1:
            walk.gaps["owner-ambiguous" if self._owners[walk.root] else "owner-not-found"] += 1
            return
        if not self._charge(walk, "nodes"):
            return
        yield {"depth": 0, "file": walk.root[0], "symbol": walk.root[1], "kind": "entry"}

        # Queue owners, never entire paths or copies of outgoing slices. Each
        # adjacency list is consumed once and suspended in place across pages.
        queue = deque([(walk.root, 0)])
        seen = {walk.root}
        while queue:
            owner, depth = queue.popleft()
            edges = self._adjacency.get(owner, ())
            if depth == self._profile.max_hops:
                if edges:
                    walk.gaps["depth-limit"] += len(edges)
                continue
            if len(edges) > self._profile.max_fanout:
                walk.gaps["fanout-limit"] += len(edges) - self._profile.max_fanout
            for index in range(min(len(edges), self._profile.max_fanout)):
                if not self._charge(walk, "edges"):
                    return
                edge = edges[index]
                target = edge["to"]["file"], edge["to"]["symbol"]
                yield {"depth": depth + 1, "file": target[0], "symbol": target[1],
                       "kind": edge["kind"], "occurrence": index + 1, "edge": edge}
                if edge["kind"] == "internal":
                    if self._owners[target] != 1:
                        walk.gaps["target-ambiguous" if self._owners[target] else "target-not-found"] += 1
                    elif target not in seen:
                        if not self._charge(walk, "nodes"):
                            return
                        seen.add(target)
                        queue.append((target, depth + 1))
                elif edge["kind"] != "external":
                    walk.gaps["unresolved"] += 1

    def _encoded(self, walk: _InspectionWalk) -> Iterator[bytes]:
        # One bounded lookahead detects a single undeliverable row even at
        # an exact page boundary. Neither a partial row nor a dead cursor escapes.
        for step in self._rows(walk):
            buffer = bytearray()
            for chunk in canonical_chunks(step, chunk_bytes=4096):
                buffer.extend(chunk)
                if len(buffer) + 1 > self._profile.page_bytes:  # replace LF with array brackets
                    walk.gaps["step-byte-limit"] += 1
                    return
            raw = bytes(buffer[:-1])
            if self._work["bytes"] + len(raw) > self._profile.max_bytes:
                walk.gaps["byte-limit"] += 1
                return
            yield raw

    def page(self, value: str, *, continuation: str | None = None) -> dict[str, Any]:
        """Read the next page for an exact coordinate, using only this captured index."""
        root = validate_request(value)
        start = monotonic_ns()
        self._deadline = start + self._remaining_ns
        if continuation is None:
            self._active = None
            self._generation += 1
            walk = _InspectionWalk(root)
            rows = self._encoded(walk)
            walk.pending = next(rows, None)
        else:
            if (type(continuation) is not str or self._active is None
                    or continuation != self._active[0].cursor or root != self._active[0].root):
                raise DocumentationQueryError("Stale or invalid inspection continuation.", field="continuation")
            walk, rows = self._active
            self._active = None

        steps = []
        size = 2
        while walk.pending is not None and len(steps) < self._page_rows:
            raw = walk.pending
            size += len(raw) + bool(steps)
            if size > self._profile.page_bytes:
                break
            steps.append(json.loads(raw))
            self._work["bytes"] += len(raw)
            walk.emitted += 1
            walk.digest.update(raw + b"\n")
            walk.pending = next(rows, None)

        self._remaining_ns -= monotonic_ns() - start
        if self._remaining_ns <= 0:
            walk.gaps["time-limit"] = 1
            walk.pending = None
        observations = "sha256:" + walk.digest.hexdigest()
        walk.cursor = None
        if walk.pending is not None:
            if not steps:
                raise DocumentationQueryError("Stalled inspection continuation.", field="continuation")
            walk.cursor = sha256_digest(compact_bytes([
                self._basis, self._generation, root, walk.emitted, observations, self._work,
            ]))
            self._active = (walk, rows)
        complete = not walk.gaps and walk.cursor is None
        return {
            "schema_version": _SCHEMA, "query": value, "basis": self._basis,
            "requested": asdict(self._profile),
            "effective": {**asdict(self._profile), "page_rows": self._page_rows},
            "steps": steps, "continuation": walk.cursor, "work": dict(self._work),
            "observations_digest": observations,
            "coverage": {
                "scope": "captured-static-call-graph", "runtime_completeness": False,
                "effects": "not-evaluated", "complete": complete,
                "observed": walk.emitted if complete else None, "emitted": walk.emitted,
                "returned": len(steps), "gaps": dict(walk.gaps),
            },
            "next_action": (
                "Continue this root on the same job." if walk.cursor else
                "Review the reported limits and unresolved owners before retrying." if walk.gaps else None
            ),
        }
