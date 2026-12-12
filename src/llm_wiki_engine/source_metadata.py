"""Bounded source metadata and independently recoverable classification details.

Only source fields and their commitments are handled here. Packet validation
owns native ordering, full packet integrity and envelope semantics. None of
these operations read the repository or evaluate freshness.
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Mapping
from typing import Any

from .canonical_json import compact_bytes, compact_line_bytes, sha256_digest
from .context_request_format import (
    CONTEXT_KNOWLEDGE_CONCEPT_LIMIT,
    CONTEXT_KNOWLEDGE_PAGE_LIMIT,
)
from .contracts import (
    CONTEXT_METADATA_DETAILS_SCHEMA_VERSION,
    QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION,
)
from .validation import portable_path_key, require_repository_relative_path, require_sha256

SOURCE_METADATA_MAX_BYTES = 1024
_TIERS = ("high", "medium", "low")
_FIELDS = {
    "mode", "omitted_count", "details_truncated", "priority_counts",
    "omitted_priority_counts", "native_only_priorities", "details_digest",
}
_FIELD = "response.source_metadata"


class SourceMetadataError(ValueError):
    """Invalid source projection, classification or detail commitment."""

    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


def _mapping(value: object, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or any(not isinstance(key, str) for key in value):
        raise SourceMetadataError(field, "must be an object with string keys")
    return value


def _digest(value: object, field: str) -> str:
    return require_sha256(
        value, digest_error=SourceMetadataError(field, "must be a canonical SHA-256 digest")
    )


def _hash(domain: str, value: object) -> str:
    return sha256_digest(domain.encode("ascii") + b"\0" + compact_bytes(value))


def changes_digest(changes: Mapping[str, Any]) -> str:
    """Bind the complete resolved changes object after envelope shape checks."""
    return _hash("llm-wiki-context-changes/v4", dict(_mapping(changes, "changes")))


def _bindings(basis: Mapping[str, Any]) -> dict[str, str]:
    basis = _mapping(basis, "basis")
    snapshot = _mapping(basis.get("source_snapshot"), "basis.source_snapshot")
    budget = _mapping(basis.get("budget"), "basis.budget")
    generator = _mapping(basis.get("generator"), "basis.generator")
    return {
        "source_snapshot": _digest(snapshot.get("identity"), "basis.source_snapshot.identity"),
        "request_id": _digest(budget.get("request_id"), "basis.budget.request_id"),
        "changes_digest": _digest(budget.get("changes_digest"), "basis.budget.changes_digest"),
        "policy_digest": _digest(generator.get("policy_digest"), "basis.generator.policy_digest"),
    }


def _tier(value: object, field: str) -> str:
    if not isinstance(value, str) or value not in _TIERS:
        raise SourceMetadataError(field, "must be high, medium or low")
    return value


def _source_path(path: str, field: str) -> str:
    error = SourceMetadataError(field, "requires normalized portable source paths")
    return require_repository_relative_path(
        path, text_error=error, posix_error=error, normalized_error=error,
        reject_delete_character=True,
    )


def _validate_paths(paths: set[str], field: str) -> None:
    # Each parent and case-folded component identifies a unique spelling.
    # Check directory aliases as well as collisions between whole paths.
    names: dict[tuple[int, str], tuple[int, str, bool]] = {}
    for path in paths:
        if path.startswith("~"):
            raise SourceMetadataError(field, "must contain repository-relative paths")
        parts = _source_path(path, field).split("/")
        parent = 0
        for index, part in enumerate(parts):
            is_file = index == len(parts) - 1
            key = parent, portable_path_key(part)
            parent, spelling, was_file = names.setdefault(key, (len(names) + 1, part, is_file))
            if spelling != part or is_file != was_file:
                raise SourceMetadataError(field, "source paths collide or overlap")


def _visible(
    files: Mapping[str, Any], knowledge: Mapping[str, Any],
) -> tuple[dict[str, str], list[str]]:
    returned = {
        path: _tier(_mapping(row, "response.files").get("priority"), "response.files.priority")
        for path, row in _mapping(files, "response.files").items()
    }
    native: set[str] = set()
    if "selection" in _mapping(knowledge, "response.knowledge"):
        field = "response.knowledge.selection"
        selection = _mapping(knowledge["selection"], field)
        for key, limit in (
            ("concepts", CONTEXT_KNOWLEDGE_CONCEPT_LIMIT),
            ("pages", CONTEXT_KNOWLEDGE_PAGE_LIMIT),
        ):
            rows = selection.get(key)
            if not isinstance(rows, list) or len(rows) > limit:
                raise SourceMetadataError(f"{field}.{key}", "requires a bounded array")
            for item in rows:
                path = _mapping(item, f"{field}.{key}").get("source_path")
                if not isinstance(path, str):
                    raise SourceMetadataError(f"{field}.{key}.source_path", "must be a string")
                native.add(path)
    return returned, sorted(native.difference(returned))


def _counts(priorities: Mapping[str, str]) -> dict[str, int]:
    counts = Counter(priorities.values())
    return {tier: counts[tier] for tier in _TIERS}


def _check_size(metadata: Mapping[str, Any]) -> None:
    if len(compact_bytes(metadata)) > SOURCE_METADATA_MAX_BYTES:
        raise SourceMetadataError(_FIELD, "exceeds the canonical byte limit")


def _classification(value: object) -> dict[str, str]:
    priorities = _mapping(value, "source_priorities")
    _validate_paths(set(priorities), "source_priorities")
    return {path: _tier(priorities[path], "source_priorities") for path in sorted(priorities)}


def _priorities_digest(priorities: dict[str, str]) -> str:
    return _hash("llm-wiki-context-source-priorities/v1", priorities)


def _details_digest(bindings: Mapping[str, str], priorities_digest: str, omitted: list[str]) -> str:
    return _hash(CONTEXT_METADATA_DETAILS_SCHEMA_VERSION, {
        **bindings, "priorities_digest": priorities_digest, "omitted_files": omitted,
    })


class SourceMetadataProjection:
    """Copy, validate and hash the full filtered classification once per capture."""

    def __init__(self, source_priorities: Mapping[str, str], basis: Mapping[str, Any]):
        self._bindings = _bindings(basis)
        self._priorities = _classification(source_priorities)
        self._counts = _counts(self._priorities)
        self._priorities_digest = _priorities_digest(self._priorities)

    def project(
        self, files: Mapping[str, Any], knowledge: Mapping[str, Any],
    ) -> dict[str, Any]:
        """Project one candidate before rendering or counting its envelope."""
        returned, native_only = _visible(files, knowledge)
        if any(self._priorities.get(path) != tier for path, tier in returned.items()):
            raise SourceMetadataError("response.files", "must match the classified priorities")
        if any(path not in self._priorities for path in native_only):
            raise SourceMetadataError("response.knowledge", "references an unclassified source")
        omitted = self._omitted(returned)
        counts = _counts(returned)
        metadata = {
            "mode": "compact",
            "omitted_count": len(omitted),
            "details_truncated": bool(omitted),
            "priority_counts": self._counts.copy(),
            "omitted_priority_counts": {tier: self._counts[tier] - counts[tier] for tier in _TIERS},
            "native_only_priorities": [self._priorities[path] for path in native_only],
            "details_digest": _details_digest(self._bindings, self._priorities_digest, omitted),
        }
        _check_size(metadata)
        return metadata

    def _omitted(self, files: Mapping[str, Any]) -> list[str]:
        return [path for path in self._priorities if path not in files]


def _count(value: object, field: str) -> int:
    if type(value) is not int or not 0 <= value < 2**64:
        raise SourceMetadataError(field, "must be an unsigned 64-bit integer")
    return value


def _histogram(value: object, field: str) -> dict[str, int]:
    counts = _mapping(value, field)
    if set(counts) != set(_TIERS):
        raise SourceMetadataError(field, "requires exactly high, medium and low")
    return {tier: _count(counts[tier], field) for tier in _TIERS}


def _validate_bounds(
    response: Mapping[str, Any], returned: Mapping[str, str], omitted: int,
) -> None:
    bounds = _mapping(response.get("bounds"), "response.bounds")
    field = "response.bounds.files"
    files = _mapping(bounds.get("files"), field)
    if (
        set(bounds) != {"files"} or set(files) != {"total", "returned", "truncated"}
        or _count(files["total"], field) != len(returned) + omitted
        or _count(files["returned"], field) != len(returned)
        or files["truncated"] is not bool(omitted)
    ):
        raise SourceMetadataError(field, "must account for all returned and omitted files")
    downgraded = _mapping(response.get("downgraded_files"), "response.downgraded_files")
    if any(
        path not in returned
        or level not in ("deep", "slim", "summary")
        or response["files"][path].get("detail", level) != level
        for path, level in downgraded.items()
    ):
        raise SourceMetadataError("response.downgraded_files", "must describe returned files")
    if response.get("truncated") is not bool(omitted or downgraded):
        raise SourceMetadataError("response.truncated", "must disclose omissions and downgrades")


def validate_source_metadata(
    response: Mapping[str, Any], *, basis: Mapping[str, Any] | None = None,
) -> dict[str, str]:
    """Check all visible source invariants and return the native ordering lookup.

    Supply the packet basis to also verify the commitment whenever every
    classified path is visible. Hidden entries require separate verification.
    """
    response = _mapping(response, "response")
    metadata = _mapping(response.get("source_metadata"), _FIELD)
    if set(metadata) != _FIELDS or metadata["mode"] != "compact":
        raise SourceMetadataError(_FIELD, "requires the exact compact metadata fields")
    _digest(metadata["details_digest"], f"{_FIELD}.details_digest")
    omitted = _count(metadata["omitted_count"], f"{_FIELD}.omitted_count")
    if metadata["details_truncated"] is not bool(omitted):
        raise SourceMetadataError(_FIELD, "details_truncated must disclose omissions")
    counts = _histogram(metadata["priority_counts"], f"{_FIELD}.priority_counts")
    missing = _histogram(metadata["omitted_priority_counts"], f"{_FIELD}.omitted_priority_counts")
    files = _mapping(response.get("files"), "response.files")
    knowledge = _mapping(response.get("knowledge"), "response.knowledge")
    returned, native_only = _visible(files, knowledge)
    _validate_paths(set(returned).union(native_only), _FIELD)
    _validate_bounds(response, returned, omitted)
    actual = _counts(returned)
    if sum(missing.values()) != omitted or any(
        counts[tier] != actual[tier] + missing[tier] for tier in _TIERS
    ):
        raise SourceMetadataError(_FIELD, "priority counts disagree with the source partition")
    vector = metadata["native_only_priorities"]
    if not isinstance(vector, list) or len(vector) != len(native_only):
        raise SourceMetadataError(_FIELD, "requires one tier per distinct native-only source")
    native = {path: _tier(tier, _FIELD) for path, tier in zip(native_only, vector)}
    if any(count > missing[tier] for tier, count in _counts(native).items()):
        raise SourceMetadataError(_FIELD, "native-only tiers exceed omitted counts")
    _check_size(metadata)
    visible = {**returned, **native}
    if basis is not None and omitted == len(native):
        if SourceMetadataProjection(visible, basis).project(files, knowledge) != metadata:
            raise SourceMetadataError(_FIELD, "digest disagrees with visible classification")
    return visible


def recover_source_metadata(
    packet: Mapping[str, Any], source_priorities: Mapping[str, str],
) -> dict[str, Any]:
    """Reconstruct details from a validated compact packet and full classification."""
    packet = _mapping(packet, "packet")
    if packet.get("schema_version") != QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION:
        raise SourceMetadataError("schema_version", "requires a compact packet")
    packet_id = _digest(packet.get("packet_id"), "packet_id")
    response = _mapping(packet.get("response"), "response")
    validate_source_metadata(response)
    projection = SourceMetadataProjection(source_priorities, _mapping(packet.get("basis"), "basis"))
    metadata = projection.project(response["files"], response["knowledge"])
    if response["source_metadata"] != metadata:
        raise SourceMetadataError(_FIELD, "classification does not match packet metadata")
    return {
        "schema_version": CONTEXT_METADATA_DETAILS_SCHEMA_VERSION,
        "packet_id": packet_id,
        **projection._bindings,
        "source_priorities": projection._priorities.copy(),
        "omitted_files": projection._omitted(response["files"]),
        "details_digest": metadata["details_digest"],
    }


def _record(details: Mapping[str, Any] | bytes) -> Mapping[str, Any]:
    if isinstance(details, bytes):
        try:
            value = json.loads(details.decode("utf-8"))
        except (ValueError, RecursionError):
            raise SourceMetadataError("details", "requires canonical UTF-8 JSON") from None
    else:
        value = details
    return _mapping(value, "details")


def _verify_line(details: Mapping[str, Any] | bytes, expected: Mapping[str, Any]) -> None:
    # Comparing original bytes with the reconstructed line also rejects
    # duplicate JSON keys, escaped aliases and noncanonical list ordering.
    if isinstance(details, bytes) and details != compact_line_bytes(expected):
        raise SourceMetadataError("details", "requires canonical UTF-8 JSON with one LF")


def validate_source_metadata_details(details: Mapping[str, Any] | bytes) -> None:
    """Check record consistency alone, without claiming agreement with a packet."""
    record = _record(details)
    names = {"source_snapshot", "request_id", "changes_digest", "policy_digest"}
    if set(record) != names | {
        "schema_version", "packet_id", "source_priorities", "omitted_files", "details_digest",
    } or record["schema_version"] != CONTEXT_METADATA_DETAILS_SCHEMA_VERSION:
        raise SourceMetadataError("details", "requires the exact v1 detail fields")
    _digest(record["packet_id"], "packet_id")
    bindings = {name: _digest(record[name], name) for name in names}
    priorities = _classification(record["source_priorities"])
    omitted = record["omitted_files"]
    if (
        not isinstance(omitted, list)
        or any(not isinstance(path, str) or path not in priorities for path in omitted)
        or sorted(set(omitted)) != omitted
    ):
        raise SourceMetadataError("omitted_files", "must be a sorted unique subset of classified paths")
    if record["details_digest"] != _details_digest(bindings, _priorities_digest(priorities), omitted):
        raise SourceMetadataError("details_digest", "does not match the detail record")
    _verify_line(details, record)


def verify_source_metadata_details(
    packet: Mapping[str, Any], details: Mapping[str, Any] | bytes,
) -> None:
    """Verify a full record against a validated packet, including exact wire bytes."""
    record = _record(details)
    priorities = _mapping(record.get("source_priorities"), "source_priorities")
    expected = recover_source_metadata(packet, priorities)
    if record != expected:
        raise SourceMetadataError("details", "must match the packet and canonical source partition")
    _verify_line(details, expected)
