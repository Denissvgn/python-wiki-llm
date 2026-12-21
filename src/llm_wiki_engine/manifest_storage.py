"""Bounded legacy and maintenance roots with immutable field catalogs.

Each catalog is a bounded tree of canonical JSON byte segments. Splitting by
bytes also bounds unusually large individual source records and policy values.
The full API reconstructs logical v5/v7; the selected header never validates
an unread maintenance ledger.
"""

from __future__ import annotations

from .layout import DEFAULT_LAYOUT

import base64
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any
import zlib

from llm_wiki_engine.canonical_json import canonical_chunks
from llm_wiki_engine.immutable import freeze
from .knowledge_storage import (
    MAX_EXPANDED_BYTES, KnowledgeStorageError, canonical_bytes, decode_bytes,
    digest, logical_digest, _hash, _fail_limit,
)
from .sync_manifest import ManifestArtifactHashes

VERSION = 6
MAINTENANCE_VERSION = 8
SUPPORTED_PAIRS = {(6, 5), (8, 7)}
MAINTENANCE_FIELDS = ("maintenance_state",)
MAINTENANCE_HEADER_FIELDS = {"adoption_id", "maintenance_state_hash"}
ROOT_LIMIT = 65_536
OBJECT_LIMIT = 65_536
INLINE_LIMIT = 8_192
DIRECTORY = ".llm-wiki-manifest/objects"
OBJECT_NAME = re.compile(r"\.llm-wiki-manifest/objects/([0-9a-f]{2})/\1[0-9a-f]{62}\.json\Z")
CATALOG_SCHEMA = "llm-wiki-manifest-catalog/v1"
FIELDS = ("sources", "surfaces", "generation_inputs", "page_source_mappings", "evidence_baselines", "tombstones")
Reader = Callable[[str, int], bytes]
DecodeObserver = Callable[[str, bytes], None]
SEGMENT_LIMIT = 32_768
SEGMENT_FLOOR = 4_096
_SEGMENT_WINDOW = 24
_SEGMENT_MASK = 0xFF
_SEGMENT_ANCHOR = re.compile(rb"[,}\]]")


def object_path(commitment: str) -> str:
    _hash(commitment, "manifest.catalog.hash")
    return f"{DIRECTORY}/{commitment[7:9]}/{commitment[7:]}.json"


def _descriptor(value: object) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != {"hash", "bytes", "expanded_bytes"}:
        raise KnowledgeStorageError("manifest.catalog", "invalid descriptor")
    _hash(value["hash"], "manifest.catalog.hash")
    if (type(value["bytes"]) is not int or not 0 < value["bytes"] <= OBJECT_LIMIT
            or type(value["expanded_bytes"]) is not int or not 0 < value["expanded_bytes"] <= MAX_EXPANDED_BYTES):
        raise KnowledgeStorageError("manifest.catalog", "invalid size", code="storage-limit")
    return value


def validate_catalog(raw: bytes) -> dict[str, Any]:
    node = decode_bytes(raw, limit=OBJECT_LIMIT, field="manifest.catalog")
    if canonical_bytes(node) != raw or node.get("schema_version") != CATALOG_SCHEMA:
        raise KnowledgeStorageError("manifest.catalog", "invalid canonical catalog")
    if node.get("kind") == "data":
        if set(node) != {"schema_version", "kind", "data"} or not isinstance(node["data"], str):
            raise KnowledgeStorageError("manifest.catalog", "invalid data segment")
        try:
            value = base64.b64decode(node["data"], validate=True)
        except ValueError as exc:
            raise KnowledgeStorageError("manifest.catalog", "invalid base64 segment") from exc
        if not value or len(value) > SEGMENT_LIMIT or base64.b64encode(value).decode("ascii") != node["data"]:
            raise KnowledgeStorageError("manifest.catalog", "invalid segment size or encoding")
    elif node.get("kind") == "branch":
        if (set(node) != {"schema_version", "kind", "children"}
                or not isinstance(node["children"], list) or not 2 <= len(node["children"]) <= 128):
            raise KnowledgeStorageError("manifest.catalog", "invalid branch")
        for child in node["children"]:
            _descriptor(child)
    else:
        raise KnowledgeStorageError("manifest.catalog", "unknown node kind")
    return node


def _segment_end(buffer: bytearray) -> int:
    """Return where the segment starting ``buffer`` ends.

    The cut follows a JSON delimiter whose preceding bytes hash to a fixed
    pattern, so it depends on nearby content and not on the offset. Records
    added or removed earlier in a field therefore leave later segments, and
    their committed objects, byte-identical.
    """
    end = min(len(buffer), SEGMENT_LIMIT)
    for match in _SEGMENT_ANCHOR.finditer(buffer, SEGMENT_FLOOR, end):
        stop = match.end()
        if zlib.crc32(buffer[stop - _SEGMENT_WINDOW:stop]) & _SEGMENT_MASK == 0:
            return stop
    return end


def content_segments(parts: Iterable[bytes]) -> Iterator[bytes]:
    """Regroup a byte stream into content-defined segments of bounded size."""
    buffer = bytearray()
    for part in parts:
        buffer += part
        while len(buffer) >= SEGMENT_LIMIT:
            stop = _segment_end(buffer)
            yield bytes(buffer[:stop])
            del buffer[:stop]
    while buffer:
        stop = _segment_end(buffer)
        yield bytes(buffer[:stop])
        del buffer[:stop]


@dataclass(frozen=True)
class ManifestStore:
    root_bytes: bytes
    objects: Mapping[str, bytes]


def build_manifest_store(payload: Mapping[str, Any]) -> ManifestStore:
    logical_version = payload.get("version")
    if type(logical_version) is not int or logical_version not in {5, 7}:
        raise KnowledgeStorageError("manifest", "requires a complete v5 or v7 logical value")
    if logical_version == 7:
        from .sync_manifest import SyncManifest
        SyncManifest.from_payload(dict(payload))
    fields = (*FIELDS, *MAINTENANCE_FIELDS) if logical_version == 7 else FIELDS
    objects: dict[str, bytes] = {}
    encoded_size = 0

    def put(node: dict[str, Any], size: int) -> dict[str, Any]:
        nonlocal encoded_size
        raw = canonical_bytes({"schema_version": CATALOG_SCHEMA, **node})
        if len(raw) > OBJECT_LIMIT:
            _fail_limit("manifest.catalog", "catalog exceeds its byte limit", len(raw), OBJECT_LIMIT)
        if size > MAX_EXPANDED_BYTES:
            _fail_limit("manifest.catalog", "catalog exceeds its expanded byte limit", size, MAX_EXPANDED_BYTES)
        commitment = digest(raw)
        name = object_path(commitment)
        if name not in objects:
            encoded_size += len(raw)
            if encoded_size > MAX_EXPANDED_BYTES:
                _fail_limit("manifest.catalog", "aggregate catalog byte limit exceeded", encoded_size, MAX_EXPANDED_BYTES)
            if len(objects) >= 100_000:
                _fail_limit("manifest.catalog", "aggregate catalog object limit exceeded", len(objects) + 1, 100_000)
            objects[name] = raw
        return {"hash": commitment, "bytes": len(raw), "expanded_bytes": size}

    def catalog(value: object) -> dict[str, Any]:
        leaves = [put({"kind": "data", "data": base64.b64encode(part).decode("ascii")}, len(part))
                  for part in content_segments(canonical_chunks(value, chunk_bytes=SEGMENT_LIMIT))]
        expanded = sum(d["expanded_bytes"] for d in leaves)
        if expanded > MAX_EXPANDED_BYTES:
            _fail_limit("manifest.catalog", "expanded field exceeds limit (bytes)", expanded, MAX_EXPANDED_BYTES)
        while len(leaves) > 1:
            following = []
            for i in range(0, len(leaves), 128):
                group = leaves[i:i + 128]
                following.append(group[0] if len(group) == 1 else
                                 put({"kind": "branch", "children": group}, sum(d["expanded_bytes"] for d in group)))
            leaves = following
        return leaves[0]

    header: dict[str, Any] = ({name: payload[name] for name in MAINTENANCE_HEADER_FIELDS} if logical_version == 7 else {})
    catalogs = {}
    expanded_size = 0
    for name in fields:
        value = payload[name]
        # Policy and surface configuration are usually small. Large policy is
        # committed separately and charged to the selected request's budget.
        if name in {"generation_inputs", "surfaces"}:
            parts = iter(canonical_chunks(value, chunk_bytes=INLINE_LIMIT))
            first = next(parts)
            if next(parts, None) is None and len(first) <= INLINE_LIMIT:
                header[name] = value
                continue
        catalogs[name] = catalog(value)
        expanded_size += catalogs[name]["expanded_bytes"]
        if expanded_size > MAX_EXPANDED_BYTES:
            _fail_limit("manifest", "expanded catalogs exceed aggregate limit (bytes)", expanded_size, MAX_EXPANDED_BYTES)
    root = {"version": MAINTENANCE_VERSION if logical_version == 7 else VERSION, "logical_version": logical_version, "logical_hash": logical_digest(payload),
            "header": header, "catalogs": catalogs}
    if "artifact_hashes" in payload:
        root["artifact_hashes"] = payload["artifact_hashes"]
    raw = canonical_bytes(root)
    if len(raw) > ROOT_LIMIT:
        _fail_limit("manifest", "commit root exceeds its limit (bytes)", len(raw), ROOT_LIMIT)
    return ManifestStore(raw, freeze(objects))


class ManifestStoreReader:
    def __init__(self, root: Mapping[str, Any], read: Reader, *,
                 before_decode: DecodeObserver | None = None,
                 charge_expansion: Callable[[int], None] | None = None):
        required = {"version", "logical_version", "logical_hash", "header", "catalogs"}
        if (not required <= set(root) <= required | {"artifact_hashes"}
                or type(root.get("version")) is not int or type(root.get("logical_version")) is not int
                or (root.get("version"), root.get("logical_version")) not in SUPPORTED_PAIRS
                or len(canonical_bytes(root)) > ROOT_LIMIT):
            raise KnowledgeStorageError("manifest", "invalid indexed commit root")
        _hash(root["logical_hash"], "manifest.logical_hash")
        header, catalogs = root["header"], root["catalogs"]
        fields = set(FIELDS) | (set(MAINTENANCE_FIELDS) if root["logical_version"] == 7 else set())
        metadata = MAINTENANCE_HEADER_FIELDS if root["logical_version"] == 7 else set()
        if root["logical_version"] == 7:
            from .maintenance_state import validate_maintenance_adoption
            if not isinstance(header, dict) or not metadata <= set(header):
                raise KnowledgeStorageError("manifest.header", "adopted header commitments are missing")
            validate_maintenance_adoption({
                "schema_version": "llm-wiki-maintenance-adoption/v1",
                "adoption_id": header["adoption_id"],
                "min_manifest_version": 7,
                "features": {"implementation_evidence": 1, "maintenance_state": 1, "ordinary_acknowledgment": 1},
            })
            _hash(header["maintenance_state_hash"], "manifest.header.maintenance_state_hash")
        if (not isinstance(header, dict) or not isinstance(catalogs, dict)
                or set(header) - ({"generation_inputs", "surfaces"} | metadata)
                or set(header) & set(catalogs) or (set(header) - metadata) | set(catalogs) != fields):
            raise KnowledgeStorageError("manifest", "invalid header or field catalog")
        for name, value in header.items():
            if name in metadata:
                continue
            if not isinstance(value, dict) or len(canonical_bytes(value)) > INLINE_LIMIT:
                raise KnowledgeStorageError("manifest.header", "invalid inline field")
        for value in catalogs.values():
            _descriptor(value)
        if root["logical_version"] == 7:
            from .maintenance_state import LIMITS
            if catalogs["maintenance_state"]["expanded_bytes"] > LIMITS["state_bytes"]:
                _fail_limit("manifest.maintenance_state", "declared state expansion exceeds 64 MiB (bytes)",
                            catalogs["maintenance_state"]["expanded_bytes"], LIMITS["state_bytes"])
        expanded = sum(d["expanded_bytes"] for d in catalogs.values())
        if expanded > MAX_EXPANDED_BYTES:
            _fail_limit("manifest", "expanded catalogs exceed aggregate limit (bytes)", expanded, MAX_EXPANDED_BYTES)
        self.root, self.read = root, read
        self.before_decode = before_decode
        self.charge_expansion = charge_expansion
        self.objects: dict[str, bytes] = {}
        self.nodes = 0

    def _chunks(self, desc: dict[str, Any], depth: int = 0):
        self.nodes += 1
        if depth > 8:
            _fail_limit("manifest.catalog", "tree exceeds limits (depth)", depth, 8)
        if self.nodes > 100_000:
            _fail_limit("manifest.catalog", "tree exceeds limits (nodes)", self.nodes, 100_000)
        path = object_path(desc["hash"])
        raw = self.objects.get(path)
        if raw is None:
            raw = self.read(path, desc["bytes"])
            if len(raw) != desc["bytes"] or digest(raw) != desc["hash"]:
                raise KnowledgeStorageError(path, "catalog commitment mismatch")
            self.objects[path] = raw
        if len(raw) != desc["bytes"]:
            raise KnowledgeStorageError(path, "inconsistent catalog size commitment")
        if self.before_decode:
            self.before_decode("catalog", raw)
        node = validate_catalog(raw)
        if node["kind"] == "data":
            value = base64.b64decode(node["data"], validate=True)
            if len(value) != desc["expanded_bytes"]:
                raise KnowledgeStorageError(path, "segment size mismatch")
            yield value
        else:
            if sum(d["expanded_bytes"] for d in node["children"]) != desc["expanded_bytes"]:
                raise KnowledgeStorageError(path, "branch expansion mismatch")
            for child in node["children"]:
                yield from self._chunks(child, depth + 1)

    def field(self, name: str) -> dict[str, Any]:
        if name in self.root["header"]:
            return self.root["header"][name]
        if self.charge_expansion:
            self.charge_expansion(self.root["catalogs"][name]["expanded_bytes"])
        raw = b"".join(self._chunks(self.root["catalogs"][name]))
        if self.before_decode:
            self.before_decode(name, raw)
        value = decode_bytes(raw, limit=MAX_EXPANDED_BYTES, field=f"manifest.{name}")
        if logical_digest(value) != digest(raw):
            raise KnowledgeStorageError(name, "noncanonical logical catalog")
        return value

    def materialize(self) -> dict[str, Any]:
        logical_version = self.root["logical_version"]
        fields = (*FIELDS, *MAINTENANCE_FIELDS) if logical_version == 7 else FIELDS
        payload = {"version": logical_version, **{name: self.field(name) for name in fields}}
        if logical_version == 7:
            payload.update({name: self.root["header"][name] for name in MAINTENANCE_HEADER_FIELDS})
            from .maintenance_state import maintenance_state_hash
            if maintenance_state_hash(payload["maintenance_state"]) != payload["maintenance_state_hash"]:
                raise KnowledgeStorageError("manifest.maintenance_state", "header state commitment mismatch")
        if "artifact_hashes" in self.root:
            payload["artifact_hashes"] = self.root["artifact_hashes"]
        if logical_digest(payload) != self.root["logical_hash"]:
            raise KnowledgeStorageError("manifest", "logical commitment mismatch")
        return payload


@dataclass(frozen=True)
class ValidatedManifestHeader:
    """Policy and artifact commitments only; never a complete sync manifest."""

    generation_inputs: Mapping[str, Any]
    artifact_hashes: ManifestArtifactHashes | None
    storage_version: int
    adoption_id: str | None = None
    maintenance_state_hash: str | None = None
    whole_maintenance_state_validated: bool = False


def read_manifest_header(raw: bytes, read: Reader, *,
                         before_decode: DecodeObserver | None = None,
                         charge_expansion: Callable[[int], None] | None = None) -> ValidatedManifestHeader:
    from .knowledge_artifacts import _decode_json_object
    from .sync_manifest import SyncManifest, validate_manifest_policy
    root = _decode_json_object(raw, "manifest")
    if root.get("version") not in {VERSION, MAINTENANCE_VERSION}:
        if root.get("version") == 7 and len(raw) > ROOT_LIMIT:
            raise KnowledgeStorageError("manifest", "selected flat v7 read exceeds 64 KiB; use full validation or explicit indexed v8 adoption", code="storage-limit")
        manifest = SyncManifest.from_payload(root)
        return ValidatedManifestHeader(freeze(manifest.generation_inputs), manifest.artifact_hashes,
            7 if manifest.maintenance_state is not None else 5,
            None if manifest.maintenance_state is None else manifest.maintenance_state["adoption_id"],
            None if manifest.maintenance_state is None else root["maintenance_state_hash"],
            manifest.maintenance_state is not None)
    if len(raw) > ROOT_LIMIT or canonical_bytes(root) != raw:
        raise KnowledgeStorageError("manifest", "invalid v6 root encoding")
    store = ManifestStoreReader(root, read, before_decode=before_decode, charge_expansion=charge_expansion)
    policy = store.field("generation_inputs")
    validate_manifest_policy(policy)
    marker = ManifestArtifactHashes.from_payload(root["artifact_hashes"]) if "artifact_hashes" in root else None
    if root["version"] == 8 and (marker is None or marker.maintenance_adoption_hash is None):
        raise KnowledgeStorageError("manifest", "adopted selected root lacks immutable marker commitment")
    return ValidatedManifestHeader(freeze(policy), marker, root["version"],
        root["header"].get("adoption_id"), root["header"].get("maintenance_state_hash"), False)


def current_manifest_format(wiki_dir: str | Path) -> str:
    from .knowledge_storage_io import read_guarded
    from .sync_manifest import MANIFEST_FILENAME
    path = Path(wiki_dir) / MANIFEST_FILENAME
    adoption = path.parent / DEFAULT_LAYOUT.maintenance_adoption
    adopted = adoption.exists() or adoption.is_symlink()
    if not path.exists() and not path.is_symlink():
        if adopted:
            raise KnowledgeStorageError("manifest", "adopted maintenance owner is missing; restore a complete snapshot", code="maintenance-adoption-incomplete")
        if (path.parent / DEFAULT_LAYOUT.manifest_objects).exists():
            raise KnowledgeStorageError("manifest", "indexed manifest root is missing; recover it first")
        return "v5"
    try:
        value = json.loads(read_guarded(path, MAX_EXPANDED_BYTES).content)
        if not isinstance(value, dict):
            raise ValueError("manifest must be an object")
    except (ValueError, UnicodeError):
        if adopted:
            raise KnowledgeStorageError("manifest", "adopted maintenance owner is invalid; restore a complete snapshot", code="maintenance-adoption-incomplete")
        if (path.parent / DEFAULT_LAYOUT.manifest_objects).exists():
            raise KnowledgeStorageError("manifest", "indexed manifest root is invalid; recover it first")
        return "v5"
    version = value.get("version")
    if adopted and version not in {7, MAINTENANCE_VERSION}:
        raise KnowledgeStorageError("manifest", "immutable marker cannot accompany a legacy owner; restore a complete snapshot", code="maintenance-adoption-incomplete")
    if type(version) is int and 1 <= version <= 5:
        return "v5"
    if version == VERSION:
        return "indexed-v6"
    if version == 7:
        return "v7"
    if version == MAINTENANCE_VERSION:
        return "indexed-v8"
    raise KnowledgeStorageError("manifest", "cannot overwrite an unsupported manifest version", code="unsupported-version")
