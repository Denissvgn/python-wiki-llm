"""Immutable indexed ZIP containers for unchanged logical knowledge objects.

Selected readers authenticate bounded member ranges, not an entire archive.
Full readers additionally validate ZIP structure and exact locator membership.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Mapping, MutableMapping
import hashlib
import io
import json
import re
import struct
from typing import Any, NoReturn
import zipfile
import zlib

from .knowledge_storage import (
    COLLECTIONS, MAX_EXPANDED_BYTES, MAX_OBJECT_BYTES, MAX_READ_OBJECTS, MAX_ROOT_BYTES,
    OBJECT_SCHEMA, KnowledgeStorageError, KnowledgeStorePlan,
    KnowledgeStoreReader, build_knowledge_store, canonical_bytes, decode_bytes, digest,
    parse_store_root, _fields, _hash, _integer, _fail_limit,
)
from llm_wiki_engine.progress import observed_phase

PACKED_SCHEMA = "llm-wiki-knowledge/v3"
LOCAL_PACKED_SCHEMA = "llm-wiki-knowledge/v4"
PACKED_SCHEMAS = (PACKED_SCHEMA, LOCAL_PACKED_SCHEMA)
LOCAL_PACK_PROFILE = "local-v1"
LOCAL_PACK_TARGET_BYTES = 1_048_576
# The fine profile keeps the v4 layout with smaller packs, so a sync that
# changes a few members rewrites far fewer bytes. Releases that only know
# ``local-v1`` refuse it at the root instead of misreading it.
FINE_PACK_PROFILE = "local-v2"
FINE_PACK_TARGET_BYTES = 131_072
LOCAL_PACK_PROFILES = frozenset({LOCAL_PACK_PROFILE, FINE_PACK_PROFILE})
LOCAL_INDEX_ROWS = 24
# The fine profile locates a member by its place in the logical tree, so its
# locator rows are small and change only when the tree gains or loses a node.
FINE_INDEX_ROWS = 96
SLOT_KIND = "slots"
PACK_INDEX_SCHEMA = "llm-wiki-knowledge-pack-index/v1"
PAGE_INDEX_SCHEMA = "llm-wiki-knowledge-pack-index/v2"
INDEX_PAGE_DIRECTORY = ".llm-wiki-knowledge/index-pages"
INDEX_PAGE_BYTES = 1_048_576
INDEX_PAGE_NAME = re.compile(r"\.llm-wiki-knowledge/index-pages/([0-9a-f]{2})/(\1[0-9a-f]{62})\.bin\Z")
PACK_DIRECTORY = ".llm-wiki-knowledge/packs"
PACK_INDEX_DIRECTORY = ".llm-wiki-knowledge/pack-index"
PACK_TARGET_BYTES = 4_194_304
MAX_PACK_BYTES = 8_388_608
MAX_INDEX_BYTES = 65_536
MAX_PACK_MEMBERS = 512
MAX_DIRECTORY_BYTES = 262_144
FINE_FORMATS = frozenset({"packed-v4-fine", "packed-v4-fine-deflate"})
PACKED_FORMATS = frozenset({"packed-v3", "packed-v3-deflate", "packed-v4", "packed-v4-deflate"}) | FINE_FORMATS
INDEX_NAME = re.compile(r"\.llm-wiki-knowledge/pack-index/([0-9a-f]{2})/\1[0-9a-f]{62}\.json\Z")
PACK_NAME = re.compile(r"\.llm-wiki-knowledge/packs/([0-9a-f]{2})/(\1[0-9a-f]{62})-knowledge-pack-(root|[01]{1,64})\.zip\Z")
_BITS = re.compile(r"[01]{0,64}\Z")
_HEX = re.compile(r"[0-9a-f]{64}\Z")
_MEMBER = re.compile(r"(" + "|".join(COLLECTIONS) + r")/(root|[0-9a-f]{1,128})\.json\Z")
_LOCAL_HEADER = struct.Struct("<4s5H3I2H")
_END = struct.Struct("<4s4H2IH")
_CENTRAL = struct.Struct("<4s6H3I5H2I")
RangeReader = Callable[[str, int, int, int], bytes]


def _fail(field: str, message: str, code: str = "storage-invalid") -> NoReturn:
    raise KnowledgeStorageError(field, message, code=code)


def _bits(hexadecimal: str) -> str:
    return format(int(hexadecimal, 16), "0256b")


def _bucket(member: str) -> str:
    return _bits(hashlib.sha256(member.encode("ascii")).hexdigest())


_CATALOG_START = b'{"children":'


def _is_catalog(content: bytes) -> bool:
    """Tell a catalog node from a records node by its canonical first key."""
    return content.startswith(_CATALOG_START)


def _kinded_route(name: str, catalog: bool) -> str:
    """Route a fine-profile member: one bit for its node kind, then its name hash.

    Catalog nodes are small and most of them change whenever any leaf below
    them does. Routing them apart keeps them in a few packs of their own, so
    they no longer force the rewrite of the data packs they used to share.
    """
    return ("1" if catalog else "0") + _bucket(name)


def _bucket_holds(bucket: str, name: str, kinded: bool | None) -> bool:
    """Check a member name against its pack bucket under one routing rule.

    ``kinded`` False is routing by name hash alone, True is the fine profile's
    kind bit followed by the name hash, and None accepts either for callers
    that inspect a pack without knowing its profile.
    """
    bits = _bucket(name)
    by_name = bits.startswith(bucket)
    by_kind = not bucket or bits.startswith(bucket[1:])
    return by_name if kinded is False else by_kind if kinded else by_name or by_kind


def _member_name(raw: bytes) -> str:
    node = decode_bytes(raw, limit=MAX_OBJECT_BYTES, field="member")
    prefix = node.get("prefix")
    if (node.get("schema_version") != OBJECT_SCHEMA or node.get("collection") not in COLLECTIONS
            or not isinstance(prefix, str) or re.fullmatch(r"[0-9a-f]{0,128}", prefix) is None
            or node.get("kind") not in {"catalog", "records"}):
        _fail("member", "not a logical knowledge object")
    return f"{node['collection']}/{prefix or 'root'}.json"


def slot_key(collection: str, prefix: str) -> str:
    """Identify the place a reader reaches a logical object through.

    ``prefix`` is the route the parent catalog hands down: the parent's own
    prefix plus one digit, or empty for a collection root. It names the place,
    not the content, so it survives every change to the object stored there.
    """
    return hashlib.sha256(f"{collection}/{prefix or 'root'}".encode("ascii")).hexdigest()


def _member_slots(names) -> dict[str, str]:
    """Map each member name to the slot its parent catalog routes to."""
    parsed = {}
    known: dict[str, set[str]] = defaultdict(set)
    for name in names:
        collection, stem = name[:-5].split("/", 1)
        prefix = "" if stem == "root" else stem
        parsed[name] = collection, prefix
        known[collection].add(prefix)
    slots = {}
    for name, (collection, prefix) in parsed.items():
        route = ""
        if prefix:
            for length in range(len(prefix) - 1, -1, -1):
                if prefix[:length] in known[collection]:
                    route = prefix[:length + 1]
                    break
            else:
                _fail(name, "logical member has no parent catalog")
        slots[name] = slot_key(collection, route)
    if len(set(slots.values())) != len(slots):
        _fail("members", "logical members share a routing slot")
    return slots


def pack_path(descriptor: Mapping[str, Any]) -> str:
    identity = descriptor["hash"][7:]
    return f"{PACK_DIRECTORY}/{identity[:2]}/{identity}-knowledge-pack-{descriptor['bucket'] or 'root'}.zip"


def index_path(commitment: str) -> str:
    value = _hash(commitment, "index.hash")[7:]
    return f"{PACK_INDEX_DIRECTORY}/{value[:2]}/{value}.json"


def index_page_path(commitment):
    value = _hash(commitment, "index-page.hash")[7:]
    return f"{INDEX_PAGE_DIRECTORY}/{value[:2]}/{value}.bin"


def _index_descriptor(value: Any, *, paged: bool = False) -> dict[str, Any]:
    item = _fields(value, {"hash", "bytes", "count"} | ({"extent"} if paged else set()), "index")
    _hash(item["hash"], "index.hash")
    _integer(item["bytes"], "index.bytes", MAX_INDEX_BYTES, 1)
    _integer(item["count"], "index.count", MAX_READ_OBJECTS, 1)
    if paged:
        extent = _fields(item["extent"], {"container", "offset", "file_bytes"}, "index.extent")
        _hash(extent["container"], "index.extent.container")
        _integer(extent["offset"], "index.extent.offset", INDEX_PAGE_BYTES)
        _integer(extent["file_bytes"], "index.extent.file_bytes", INDEX_PAGE_BYTES, 1)
        if extent["offset"] + item["bytes"] > extent["file_bytes"]:
            _fail("index.extent", "page range exceeds its container")
    return item


def _pack_descriptor(value: Any) -> dict[str, Any]:
    item = _fields(value, {"hash", "bytes", "bucket", "members", "expanded_bytes"}, "pack")
    _hash(item["hash"], "pack.hash")
    _integer(item["bytes"], "pack.bytes", MAX_PACK_BYTES, 22)
    _integer(item["members"], "pack.members", MAX_PACK_MEMBERS, 1)
    _integer(item["expanded_bytes"], "pack.expanded_bytes", MAX_PACK_BYTES, 1)
    if not isinstance(item["bucket"], str) or not _BITS.fullmatch(item["bucket"]):
        _fail("pack.bucket", "invalid stable hash prefix")
    return item


def parse_packed_root(raw: bytes) -> dict[str, Any]:
    root = decode_bytes(raw, limit=MAX_ROOT_BYTES, field="root")
    _fields(root, {"schema_version", "store", "packing"}, "root")
    if root["schema_version"] not in PACKED_SCHEMAS:
        _fail("schema_version", "unsupported packed storage version", "unsupported-schema-version")
    parse_store_root(canonical_bytes(root["store"]))
    local = root["schema_version"] == LOCAL_PACKED_SCHEMA
    packing = _fields(root["packing"], {"compression", "catalog", "pack_catalog", "objects", "packs"}
                      | ({"profile"} if local else set()), "packing")
    if local and packing["profile"] not in LOCAL_PACK_PROFILES:
        _fail("packing.profile", "unsupported locality profile", "unsupported-schema-version")
    if not isinstance(packing["compression"], str) or packing["compression"] not in {"stored", "deflate"}:
        _fail("packing.compression", "unsupported compression method")
    _index_descriptor(packing["catalog"], paged=local)
    _index_descriptor(packing["pack_catalog"], paged=local)
    for key in ("objects", "packs"):
        _integer(packing[key], "packing." + key, MAX_READ_OBJECTS, 1)
    if (packing["objects"] != packing["catalog"]["count"] or packing["packs"] > packing["objects"]
            or packing["packs"] != packing["pack_catalog"]["count"]):
        _fail("packing", "invalid declared membership counts")
    return root


def packed_format(root: Mapping[str, Any]) -> str:
    """Return the explicitly adopted physical format of a validated packed root."""
    version = "packed-v4" if root["schema_version"] == LOCAL_PACKED_SCHEMA else "packed-v3"
    if root["packing"].get("profile") == FINE_PACK_PROFILE:
        version += "-fine"
    return version + ("-deflate" if root["packing"]["compression"] == "deflate" else "")


def packed_family(root: Mapping[str, Any]) -> str:
    """Return the reader family, which the fine profile shares with packed-v4."""
    return "packed-v4" if root["schema_version"] == LOCAL_PACKED_SCHEMA else "packed-v3"


def _zip_bytes(members: Mapping[str, bytes], compression: str) -> tuple[bytes, dict[str, list[Any]]]:
    output = io.BytesIO()
    method = zipfile.ZIP_STORED if compression == "stored" else zipfile.ZIP_DEFLATED
    coordinates = {}
    with zipfile.ZipFile(output, "w", compression=method, compresslevel=6, allowZip64=False) as archive:
        for name, raw in sorted(members.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, raw, compress_type=method, compresslevel=6)
            coordinates[digest(raw)[7:]] = [name, info.header_offset, info.compress_size, len(raw), info.CRC]
    return output.getvalue(), coordinates


def _zip_reusing(members: Mapping[str, bytes], compression: str,
                reusable: Mapping[str, tuple[bytes, int]]) -> tuple[bytes, dict[str, list[Any]]]:
    """Write the pinned ZIP profile, copying verified compressed payloads verbatim."""
    output = io.BytesIO()
    central = io.BytesIO()
    coordinates = {}
    method = 0 if compression == "stored" else 8
    for name, raw in sorted(members.items()):
        retained = reusable.get(name)
        if retained is not None:
            body, crc = retained
        else:
            crc = zlib.crc32(raw)
            if method == 8:
                encoder = zlib.compressobj(6, zlib.DEFLATED, -15)
                body = encoder.compress(raw) + encoder.flush()
            else:
                body = raw
        position = [name, output.tell(), len(body), len(raw), crc]
        coordinates[digest(raw)[7:]] = position
        output.write(_member_header(position, compression))
        output.write(body)
        central.write(struct.pack("<4s6H3I5H2I", b"PK\x01\x02", 788, 20, 0, method, 0, 33,
                                  crc, len(body), len(raw), len(name), 0, 0, 0, 0,
                                  0o100644 << 16, position[1]))
        central.write(name.encode("ascii"))
    offset = output.tell()
    directory = central.getvalue()
    output.write(directory)
    output.write(_END.pack(b"PK\x05\x06", 0, 0, len(members), len(members), len(directory), offset, 0))
    return output.getvalue(), coordinates


@observed_phase("packed_store")
def build_packed_store(payload: Mapping[str, Any], *, compression: str = "stored", prior=None, objects=None,
                       profile: str = "standard") -> KnowledgeStorePlan:
    if not isinstance(compression, str) or compression not in {"stored", "deflate"}:
        _fail("compression", "must be stored or deflate")
    if not isinstance(profile, str) or profile not in {"standard", *LOCAL_PACK_PROFILES}:
        _fail("profile", "unsupported packing profile")
    from contextlib import nullcontext
    from .storage_spool import ByteSpool
    with ByteSpool() if objects is not None else nullcontext(None) as staging:
        logical = build_knowledge_store(payload, objects=staging)
        return _pack_logical(logical, compression, prior, objects, profile)


def _pack_logical(logical, compression, prior, objects, profile="standard"):
    local = profile in LOCAL_PACK_PROFILES
    fine = profile == FINE_PACK_PROFILE
    target_bytes = (FINE_PACK_TARGET_BYTES if profile == FINE_PACK_PROFILE
                    else LOCAL_PACK_TARGET_BYTES if local else PACK_TARGET_BYTES)
    members = {name: path for path, name in logical.member_names.items()}
    sizes = {name: len(logical.objects[path]) for name, path in members.items()}
    if len(members) != len(logical.objects):
        _fail("members", "logical identities collide")
    files = {} if objects is None else objects
    locations: dict[str, tuple[dict[str, Any], list[Any]]] = {}
    pack_directory: dict[str, dict[str, Any]] = {}
    prior_reader = None
    reused_packs = reused_members = 0
    if prior is not None:
        from .knowledge_artifacts import require_validated_artifacts, validated_artifact_bytes
        require_validated_artifacts(prior)
        _, previous_root = validated_artifact_bytes(prior)
        if json.loads(previous_root).get("schema_version") in PACKED_SCHEMAS:
            previous = parse_packed_root(previous_root)
            if (previous["packing"]["compression"] == compression
                    and previous["packing"].get("profile", "standard") == profile):
                prior_reader = PackedKnowledgeStoreReader(previous_root, lambda path, _: prior.storage_objects[path])

    def previous_member(name, content):
        if prior_reader is None:
            return None
        if fine:
            found = prior_reader._named_member(name)
            if found is None:
                return None
            descriptor, position = found
            _, offset, compressed, expanded, crc = position
            if expanded != len(content) or crc != zlib.crc32(content):
                return None
            raw = prior_reader._pack(descriptor)[offset:offset + 30 + len(name) + compressed]
            try:
                decode_member(raw, position, compression, digest(content), verify_name=False)
            except KnowledgeStorageError:
                return None
            return descriptor, position
        key = digest(content)[7:]
        try:
            descriptor, position = prior_reader._find(key)
        except KnowledgeStorageError as exc:
            if "has no member" in exc.message or "has no routing branch" in exc.message:
                return None
            raise
        if position[0] != name or position[3] != len(content):
            _fail("reuse", "prior logical identity differs")
        return descriptor, position

    routes = ({name: _kinded_route(name, _is_catalog(logical.objects[path])) for name, path in members.items()}
              if fine else {name: _bucket(name) for name in members})

    def pack(group: dict[str, str], prefix: str):
        nonlocal reused_packs, reused_members
        # Size on uncompressed data bounds both stored and expanded packs.
        upper_size = 22 + sum(sizes[name] + 76 + 2 * len(name) for name in group)
        if (upper_size > target_bytes or len(group) > MAX_PACK_MEMBERS) and len(group) > 1:
            if len(prefix) >= 64:
                _fail("pack", "colliding logical members exceed pack limits", "storage-limit")
            groups: dict[str, dict[str, str]] = defaultdict(dict)
            for name, raw in group.items():
                groups[routes[name][len(prefix)]][name] = raw
            for bit, child in sorted(groups.items()):
                pack(child, prefix + bit)
            return
        if upper_size > MAX_PACK_BYTES:
            _fail_limit(next(iter(group)), "member and ZIP headers exceed the 8 MiB pack ceiling (bytes)",
                        upper_size, MAX_PACK_BYTES)
        encoded = {name: logical.objects[path] for name, path in group.items()}
        previous = {name: location for name, content in encoded.items()
                    if (location := previous_member(name, content)) is not None}
        descriptors = {location[0]["hash"] for location in previous.values()}
        descriptor = next(iter(previous.values()))[0] if previous else None
        if (len(previous) == len(group) and len(descriptors) == 1 and descriptor is not None
                and descriptor["bucket"] == prefix and descriptor["members"] == len(group)):
            assert prior_reader is not None
            raw = prior_reader._pack(descriptor)
            coordinates = {digest(encoded[name])[7:]: position for name, (_, position) in previous.items()}
            reused_packs += 1
        elif previous:
            assert prior_reader is not None
            reusable = {}
            for name, (old_descriptor, position) in previous.items():
                _, offset, size, _, crc = position
                start = offset + 30 + len(name)
                reusable[name] = (prior_reader._pack(old_descriptor)[start:start + size], crc)
            raw, coordinates = _zip_reusing(encoded, compression, reusable)
        else:
            raw, coordinates = _zip_bytes(encoded, compression)
        reused_members += len(previous)
        if len(raw) > MAX_PACK_BYTES:
            _fail_limit("pack", "encoded pack exceeds the 8 MiB ceiling (bytes)", len(raw), MAX_PACK_BYTES)
        descriptor = {"hash": digest(raw), "bytes": len(raw), "bucket": prefix,
                      "members": len(group), "expanded_bytes": sum(sizes[name] for name in group)}
        files[pack_path(descriptor)] = raw
        pack_directory[prefix] = descriptor
        for key, position in coordinates.items():
            locations[key] = (descriptor, position)

    pack(members, "")

    def index(group: dict[str, Any], prefix: str, kind: str):
        node = {"schema_version": PACK_INDEX_SCHEMA, "kind": kind, "prefix": prefix, kind: group}
        raw = canonical_bytes(node)
        if len(raw) > MAX_INDEX_BYTES or (local and len(group) > LOCAL_INDEX_ROWS):
            if len(prefix) >= 64 or len(group) <= 1:
                _fail("index", "unsplittable routing node", "storage-limit")
            groups: dict[str, dict[str, Any]] = defaultdict(dict)
            for key, entry in group.items():
                route = key if kind == "members" else hashlib.sha256(key.encode("ascii")).hexdigest()
                groups[_bits(route)[len(prefix)]][key] = entry
            node = {"schema_version": PACK_INDEX_SCHEMA, "kind": "catalog", "prefix": prefix,
                    "children": {bit: index(child, prefix + bit, kind) for bit, child in sorted(groups.items())}}
            raw = canonical_bytes(node)
        files[index_path(digest(raw))] = raw
        return {"hash": digest(raw), "bytes": len(raw), "count": len(group)}

    if fine:
        slots = _member_slots(members)
        member_directory = {slots[position[0]]: [descriptor["bucket"], position[0]]
                            for descriptor, position in locations.values()}
        catalog, pack_catalog = _paged_indexes(member_directory, pack_directory, files,
                                               member_kind=SLOT_KIND, rows=FINE_INDEX_ROWS, isolate=True)
    else:
        member_directory = {key: [descriptor["bucket"], *position] for key, (descriptor, position) in locations.items()}
        if local:
            catalog, pack_catalog = _paged_indexes(member_directory, pack_directory, files)
        else:
            catalog = index(member_directory, "", "members")
            pack_catalog = index(pack_directory, "", "packs")
    pack_count = len(pack_directory)
    root = canonical_bytes({"schema_version": LOCAL_PACKED_SCHEMA if local else PACKED_SCHEMA, "store": json.loads(logical.root_bytes),
                            "packing": {"compression": compression, "catalog": catalog, "pack_catalog": pack_catalog,
                                        "objects": len(locations), "packs": pack_count,
                                        **({"profile": profile} if local else {})}})
    parse_packed_root(root)
    if len(files) > MAX_READ_OBJECTS:
        _fail_limit("packing", "physical store exceeds its object bound", len(files), MAX_READ_OBJECTS)
    physical_bytes = sum(map(len, files.values()))
    if physical_bytes > MAX_EXPANDED_BYTES:
        _fail_limit("packing", "physical store exceeds its byte bound", physical_bytes, MAX_EXPANDED_BYTES)
    return KnowledgeStorePlan(root, files, {"packs": pack_count, "indexes": len(files) - pack_count,
        "objects": len(locations), "physical_bytes": physical_bytes,
        "logical_object_bytes": sum(sizes.values()),
        "reused_packs": reused_packs, "reused_members": reused_members,
        "encoded_members": len(locations) - reused_members})


def _paged_indexes(members, packs, files, *, member_kind="members", rows=LOCAL_INDEX_ROWS, isolate=False):
    """Pack locator pages bottom-up, so every extent has an acyclic commitment.

    With ``isolate`` each member leaf gets a container of its own. A leaf that
    did not change then keeps its container, and so its extent in the page
    above it, however many of its neighbours changed.
    """
    levels = defaultdict(list)

    def tree(group, prefix, kind):
        node = {"schema_version": PAGE_INDEX_SCHEMA, "kind": kind, "prefix": prefix, kind: group}
        children = {}
        height = 0
        bound = rows if kind == member_kind else LOCAL_INDEX_ROWS
        if len(group) > bound or len(canonical_bytes(node)) > MAX_INDEX_BYTES:
            if len(prefix) >= 64 or len(group) <= 1:
                _fail("index", "unsplittable routing page", "storage-limit")
            groups = defaultdict(dict)
            for key, value in group.items():
                route = key if kind != "packs" else hashlib.sha256(key.encode("ascii")).hexdigest()
                groups[_bits(route)[len(prefix)]][key] = value
            children = {bit: tree(child, prefix + bit, kind) for bit, child in sorted(groups.items())}
            height = 1 + max(child["height"] for child in children.values())
        item = {"node": node, "children": children, "height": height, "count": len(group), "descriptor": None}
        levels[height].append(item)
        return item

    roots = tree(members, "", member_kind), tree(packs, "", "packs")
    for height in sorted(levels):
        encoded = []
        for item in sorted(levels[height], key=lambda i: (i["node"]["kind"], i["node"]["prefix"])):
            node = item["node"]
            if item["children"]:
                node = {"schema_version": PAGE_INDEX_SCHEMA, "kind": "catalog", "prefix": node["prefix"],
                        "children": {bit: child["descriptor"] for bit, child in item["children"].items()}}
            raw = canonical_bytes(node)
            if len(raw) > MAX_INDEX_BYTES:
                _fail("index", "routing page exceeds the byte bound", "storage-limit")
            encoded.append((item, raw))
        group, size = [], 0

        def emit(batch):
            raw = b"".join(content for _, content in batch)
            commitment = digest(raw)
            files[index_page_path(commitment)] = raw
            offset = 0
            for item, content in batch:
                item["descriptor"] = {"hash": digest(content), "bytes": len(content), "count": item["count"],
                    "extent": {"container": commitment, "offset": offset, "file_bytes": len(raw)}}
                offset += len(content)
        for item, raw in encoded:
            alone = isolate and height == 0 and item["node"]["kind"] == member_kind
            if group and (alone or size + len(raw) > INDEX_PAGE_BYTES):
                emit(group)
                group, size = [], 0
            group.append((item, raw))
            size += len(raw)
            if alone:
                emit(group)
                group, size = [], 0
        if group:
            emit(group)
    return tuple(root["descriptor"] for root in roots)


def _coordinates(value: Any, kinded: bool | None = False) -> tuple[str, list[Any]]:
    if not isinstance(value, list) or len(value) != 6:
        _fail("member", "invalid member coordinates")
    bucket, name, offset, compressed, expanded, crc = value
    if not isinstance(bucket, str) or not _BITS.fullmatch(bucket):
        _fail("member", "invalid stable pack bucket")
    if not isinstance(name, str) or not _MEMBER.fullmatch(name) or not _bucket_holds(bucket, name, kinded):
        _fail("member", "member name or stable bucket differs")
    _integer(offset, "member.offset", MAX_PACK_BYTES)
    _integer(compressed, "member.compressed", MAX_PACK_BYTES, 1)
    _integer(expanded, "member.bytes", MAX_OBJECT_BYTES, 1)
    _integer(crc, "member.crc", 0xffffffff)
    if offset + 30 + len(name) + compressed > MAX_PACK_BYTES - 22:
        _fail("member", "member range lies outside its pack")
    return bucket, value[1:]


def _named_coordinates(value: Any) -> tuple[str, str]:
    """Validate a locator row that names a member and leaves its range to the pack."""
    if not isinstance(value, list) or len(value) != 2:
        _fail("member", "invalid named member coordinates")
    bucket, name = value
    if not isinstance(bucket, str) or not _BITS.fullmatch(bucket):
        _fail("member", "invalid stable pack bucket")
    if not isinstance(name, str) or not _MEMBER.fullmatch(name) or not _bucket_holds(bucket, name, True):
        _fail("member", "member name or stable bucket differs")
    return bucket, name


def inspect_index_pages(raw: bytes, relative: str) -> dict[str, Any]:
    """Validate intrinsic page-container syntax without claiming reachability."""
    match = INDEX_PAGE_NAME.fullmatch(relative)
    if match is None or not 0 < len(raw) <= INDEX_PAGE_BYTES or digest(raw)[7:] != match[2]:
        _fail("index-pages", "invalid content-addressed page container")
    count = 0
    for line in raw.splitlines(keepends=True):
        node = decode_bytes(line, limit=MAX_INDEX_BYTES, field=relative)
        kind, prefix = node.get("kind"), node.get("prefix")
        if kind not in {"catalog", "members", "packs", SLOT_KIND} or not isinstance(prefix, str) or not _BITS.fullmatch(prefix):
            _fail(relative, "invalid routing page")
        field = "children" if kind == "catalog" else kind
        _fields(node, {"schema_version", "kind", "prefix", field}, relative)
        if node["schema_version"] != PAGE_INDEX_SCHEMA or canonical_bytes(node) != line:
            _fail(relative, "routing pages must be canonical v2 objects")
        entries = node[field]
        if not isinstance(entries, dict) or not entries:
            _fail(relative, "routing page requires entries")
        if kind == "catalog":
            if not set(entries) <= {"0", "1"} or len(prefix) >= 64:
                _fail(relative, "invalid page branches")
            for descriptor in entries.values():
                _index_descriptor(descriptor, paged=True)
        else:
            if len(entries) > (FINE_INDEX_ROWS if kind == SLOT_KIND else LOCAL_INDEX_ROWS):
                _fail(relative, "routing page exceeds its row bound")
            for key, value in entries.items():
                if kind != "packs":
                    if not _HEX.fullmatch(key):
                        _fail(relative, "invalid logical object key")
                    _named_coordinates(value) if kind == SLOT_KIND else _coordinates(value)
                    route = key
                else:
                    _pack_descriptor(value)
                    if key != value["bucket"]:
                        _fail(relative, "pack bucket differs")
                    route = hashlib.sha256(key.encode("ascii")).hexdigest()
                if not _bits(route).startswith(prefix):
                    _fail(relative, "routing key exceeds its prefix")
        count += 1
    return {"pages": count, "bytes": len(raw)}


def _position(value: Any, descriptor: dict[str, Any],
              kinded: bool | None = False) -> tuple[dict[str, Any], list[Any]]:
    bucket, position = _coordinates(value, kinded)
    name, offset, compressed, expanded, _ = position
    if (descriptor["bucket"] != bucket or offset + 30 + len(name) + compressed > descriptor["bytes"] - 22
            or expanded > descriptor["expanded_bytes"]):
        _fail("member", "member range differs from its pack descriptor")
    return descriptor, value[1:]


def _member_header(position: list[Any], compression: str) -> bytes:
    name, _, compressed, expanded, crc = position
    return _LOCAL_HEADER.pack(b"PK\x03\x04", 20, 0, 0 if compression == "stored" else 8,
                              0, 33, crc, compressed, expanded, len(name), 0) + name.encode("ascii")


def decode_member(raw: bytes, position: list[Any], compression: str, commitment: str | None,
                  *, verify_name: bool = True) -> bytes:
    name, _, compressed, expanded, crc = position
    method = 0 if compression == "stored" else 8
    if len(raw) != 30 + len(name) + compressed or not raw.startswith(_member_header(position, compression)):
        _fail("member", "ZIP header differs from authenticated coordinates")
    if raw[30:30 + len(name)] != name.encode("ascii"):
        _fail("member", "ZIP member name differs from its locator")
    body = raw[30 + len(name):]
    if method == 8:
        try:
            decoder = zlib.decompressobj(-15)
            content = decoder.decompress(body, expanded + 1)
        except zlib.error as exc:
            raise KnowledgeStorageError("member", "invalid DEFLATE member") from exc
        if len(content) > expanded:
            _fail_limit("member", "DEFLATE stream exceeds its declared expansion (at least, bytes)",
                        len(content), expanded)
        if len(content) != expanded or not decoder.eof or decoder.unconsumed_tail or decoder.unused_data:
            _fail("member", "DEFLATE stream exceeds or differs from its declared expansion", "storage-limit")
    else:
        content = body
    if (len(content) != expanded or zlib.crc32(content) != crc
            or (commitment is not None and digest(content) != commitment)):
        _fail("member", "member checksum, size or logical commitment differs")
    if verify_name and _member_name(content) != name:
        _fail("member", "logical object identity differs from its member name")
    return content


def _pack_structure(raw: bytes, descriptor: dict[str, Any], compression: str,
                    kinded: bool | None = None) -> dict[str, list[Any]]:
    """Check all container/header bytes; member content validation is separate."""
    _pack_descriptor(descriptor)
    if len(raw) != descriptor["bytes"] or digest(raw) != descriptor["hash"]:
        _fail("pack", "pack checksum or size differs")
    footer = _END.unpack(raw[-22:])
    sig, disk, start_disk, count_here, count, directory_bytes, start, comment = footer
    if (sig != b"PK\x05\x06" or disk or start_disk or comment or count_here != count
            or count != descriptor["members"] or directory_bytes > MAX_DIRECTORY_BYTES
            or start + directory_bytes != len(raw) - 22):
        _fail("pack", "unsupported or unbounded ZIP directory")
    positions = {}
    previous_name = ""
    offset = expanded_total = 0
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            infos = archive.infolist()
            if len(infos) != count:
                _fail("pack", "directory membership differs")
            for info in infos:
                name = info.filename
                if (not _MEMBER.fullmatch(name) or info.orig_filename != name or name <= previous_name or info.header_offset != offset
                        or info.flag_bits or info.extra or info.comment or info.volume or info.reserved
                        or info.create_system != 3 or info.create_version != 20 or info.extract_version != 20
                        or info.external_attr != 0o100644 << 16 or info.internal_attr
                        or info.date_time != (1980, 1, 1, 0, 0, 0)
                        or info.compress_type != (0 if compression == "stored" else 8)):
                    _fail("pack", "noncanonical ZIP metadata, order or membership")
                value = [descriptor["bucket"], name, offset, info.compress_size, info.file_size, info.CRC]
                _, position = _position(value, descriptor, kinded)
                end = offset + 30 + len(name) + info.compress_size
                if raw[offset:offset + 30 + len(name)] != _member_header(position, compression):
                    _fail("pack", "local header differs from its complete directory")
                positions[name] = position
                previous_name, offset = name, end
                expanded_total += info.file_size
                if expanded_total > MAX_PACK_BYTES:
                    _fail_limit("pack", "expanded pack exceeds its ceiling (bytes)", expanded_total, MAX_PACK_BYTES)
    except (zipfile.BadZipFile, zlib.error, struct.error, UnicodeError) as exc:
        raise KnowledgeStorageError("pack", "invalid ZIP archive") from exc
    if offset != start or expanded_total != descriptor["expanded_bytes"]:
        _fail("pack", "directory offset or expanded total differs")
    return positions


def validate_pack(raw: bytes, descriptor: dict[str, Any], compression: str,
                  kinded: bool | None = None) -> dict[str, list[Any]]:
    """Validate a whole archive and each logical member, inflating each once."""
    result = {}
    for position in _pack_structure(raw, descriptor, compression, kinded).values():
        name, offset, compressed, _, _ = position
        content = decode_member(raw[offset:offset + 30 + len(name) + compressed], position, compression, None)
        key = digest(content)[7:]
        if key in result:
            _fail("pack", "duplicate logical object")
        result[key] = position
    return result


def inspect_pack(raw: bytes, relative: str) -> dict[str, Any]:
    """Recognize a complete generated archive for diagnostics and orphan cleanup."""
    match = PACK_NAME.fullmatch(relative)
    if match is None or not 22 <= len(raw) <= MAX_PACK_BYTES or digest(raw)[7:] != match[2]:
        _fail("pack", "unrecognized archive identity")
    footer = _END.unpack(raw[-22:])
    if (footer[0] != b"PK\x05\x06" or footer[1] or footer[2] or footer[3] != footer[4]
            or not 0 < footer[4] <= MAX_PACK_MEMBERS or footer[5] > MAX_DIRECTORY_BYTES
            or footer[6] + footer[5] != len(raw) - 22 or footer[7]):
        _fail("pack", "unbounded ZIP directory", "storage-limit")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            infos = archive.infolist()
            if not infos or len(infos) > MAX_PACK_MEMBERS or infos[0].compress_type not in {0, 8}:
                _fail("pack", "unsupported archive membership or compression")
            compression = "stored" if infos[0].compress_type == 0 else "deflate"
            descriptor = {"hash": digest(raw), "bytes": len(raw), "bucket": "" if match[3] == "root" else match[3],
                          "members": len(infos), "expanded_bytes": sum(i.file_size for i in infos)}
    except (zipfile.BadZipFile, UnicodeError) as exc:
        raise KnowledgeStorageError("pack", "invalid ZIP archive") from exc
    positions = validate_pack(raw, descriptor, compression)
    return {"descriptor": descriptor, "compression": compression, "objects": len(positions)}


class PackedKnowledgeStoreReader(KnowledgeStoreReader):
    def __init__(self, root_bytes: bytes, read_file: Callable[[str, int], bytes], *,
                 read_range: RangeReader | None = None, meter_indexes: bool = False, **limits):
        packed = parse_packed_root(root_bytes)
        self.storage_format = packed_family(packed)
        self.packing = packed["packing"]
        self._member_kind = SLOT_KIND if self.packing.get("profile") == FINE_PACK_PROFILE else "members"
        self._kinded = self._member_kind == SLOT_KIND
        self._slot: tuple[str, str] | None = None
        self._slots: dict[str, str] = {}
        self._directories: dict[str, dict[str, list[Any]]] = {}
        self._pack_buckets: dict[str, dict[str, Any]] | None = None
        self.read_file = read_file
        self.read_range = read_range
        self.physical_objects: MutableMapping[str, bytes] = {}
        self._indexes: MutableMapping[str, dict[str, Any]] = {}
        self._index_extents: dict[str, dict[str, Any]] = {}
        self._verified_index_containers: set[str] = set()
        self._pack_descriptors: dict[str, dict[str, Any]] = {}
        self._selected_locations: dict[str, tuple[dict[str, Any], list[Any]]] = {}
        self._verified_pack_hashes: set[str] = set()
        self._physical_bytes = len(root_bytes)
        self._meter_indexes = meter_indexes
        super().__init__(canonical_bytes(packed["store"]), self._read_member, **limits)
        self.bytes_read += len(root_bytes) - len(self.root_bytes)
        self.root_bytes = root_bytes
        self._check_budget()

    def _physical(self, path: str, size: int) -> bytes:
        if path not in self.physical_objects:
            if self._physical_bytes + size > self.max_bytes:
                _fail_limit("read", "physical storage budget exhausted (bytes)",
                            self._physical_bytes + size, self.max_bytes, budget=True)
            if len(self.physical_objects) >= self.max_objects:
                _fail_limit("read", "physical storage budget exhausted (objects)",
                            len(self.physical_objects) + 1, self.max_objects, budget=True)
            raw = self.read_file(path, size)
            if not isinstance(raw, bytes):
                _fail(path, "physical reads must return immutable bytes")
            self._physical_bytes += len(raw)
            if len(raw) != size:
                _fail(path, "physical file size differs")
            self.physical_objects[path] = raw
        if len(self.physical_objects[path]) != size:
            _fail(path, "inconsistent physical file size")
        return self.physical_objects[path]

    def _index(self, descriptor: dict[str, Any], prefix: str, leaf_kind: str = "members") -> dict[str, Any]:
        paged = self.packing.get("profile") in LOCAL_PACK_PROFILES
        _index_descriptor(descriptor, paged=paged)
        path = index_path(descriptor["hash"])
        if paged:
            previous = self._index_extents.setdefault(path, descriptor)
            if previous != descriptor:
                _fail(path, "inconsistent page extent")
            extent = descriptor["extent"]
            container = index_page_path(extent["container"])
            if path in self._indexes:
                raw = None
            elif self.read_range is None:
                content = self._physical(container, extent["file_bytes"])
                if extent["container"] not in self._verified_index_containers:
                    if digest(content) != extent["container"]:
                        _fail(container, "index container checksum differs")
                    self._verified_index_containers.add(extent["container"])
                raw = content[extent["offset"]:extent["offset"] + descriptor["bytes"]]
            else:
                if self._physical_bytes + descriptor["bytes"] > self.max_bytes:
                    _fail("read", "index page budget exhausted", "storage-budget-exhausted")
                raw = self.read_range(container, extent["offset"], descriptor["bytes"], extent["file_bytes"])
                self._physical_bytes += len(raw)
        else:
            raw = self._physical(path, descriptor["bytes"])
        node = self._indexes.get(path)
        if node is None:
            if raw is None or len(raw) != descriptor["bytes"]:
                _fail(path, "index page size differs")
            if digest(raw) != descriptor["hash"]:
                _fail(path, "routing index checksum differs")
            if self._meter_indexes:
                if self.bytes_read + len(raw) > self.max_bytes:
                    _fail("decoded_bytes", "routing index exceeds allowance", "storage-budget-exhausted")
                self.bytes_read += len(raw)
            node = decode_bytes(raw, limit=MAX_INDEX_BYTES, field=path)
            if paged and canonical_bytes(node) != raw:
                _fail(path, "index pages must use canonical JSON")
            _fields(node, {"schema_version", "prefix", "kind"} |
                    ({"children"} if node.get("kind") == "catalog" else {leaf_kind}), path)
            if node["schema_version"] != (PAGE_INDEX_SCHEMA if paged else PACK_INDEX_SCHEMA) or node["prefix"] != prefix or not _BITS.fullmatch(prefix):
                _fail(path, "routing schema or prefix differs")
            if node["kind"] == "catalog":
                children = node["children"]
                if not isinstance(children, dict) or not children or not set(children) <= {"0", "1"} or len(prefix) >= 64:
                    _fail(path, "invalid routing children")
                for child in children.values():
                    _index_descriptor(child, paged=paged)
            elif node["kind"] == leaf_kind:
                members = node[leaf_kind]
                if not isinstance(members, dict) or not members:
                    _fail(path, "invalid member table")
                if (self.packing.get("profile") in LOCAL_PACK_PROFILES
                        and len(members) > (FINE_INDEX_ROWS if leaf_kind == SLOT_KIND else LOCAL_INDEX_ROWS)):
                    _fail(path, "locality index exceeds its row bound", "storage-limit")
                for key, value in members.items():
                    if leaf_kind != "packs":
                        if not _HEX.fullmatch(key):
                            _fail(path, "invalid logical object key")
                        route = key
                        _named_coordinates(value) if leaf_kind == SLOT_KIND else _coordinates(value)
                    else:
                        _pack_descriptor(value)
                        if key != value["bucket"]:
                            _fail(path, "pack key differs from its stable bucket")
                        route = hashlib.sha256(key.encode("ascii")).hexdigest()
                        previous = self._pack_descriptors.setdefault(value["hash"], value)
                        if previous != value:
                            _fail(path, "inconsistent pack descriptor")
                    if not _bits(route).startswith(prefix):
                        _fail(path, "member key lies outside its routing prefix")
            else:
                _fail(path, "unsupported routing kind")
            self._indexes[path] = node
        if node["prefix"] != prefix or node["kind"] not in {"catalog", leaf_kind}:
            _fail(path, "routing node reused at a different prefix")
        count = len(node[leaf_kind]) if node["kind"] == leaf_kind else sum(d["count"] for d in node["children"].values())
        if count != descriptor["count"]:
            _fail(path, "routing member count differs")
        return node

    def _find_entry(self, key: str, leaf_kind: str) -> Any:
        prefix = ""
        descriptor = self.packing["pack_catalog" if leaf_kind == "packs" else "catalog"]
        route = key if leaf_kind != "packs" else hashlib.sha256(key.encode("ascii")).hexdigest()
        while True:
            node = self._index(descriptor, prefix, leaf_kind)
            if node["kind"] == leaf_kind:
                if key not in node[leaf_kind]:
                    _fail("index", "required logical object has no member")
                return node[leaf_kind][key]
            bit = _bits(route)[len(prefix)]
            if bit not in node["children"]:
                _fail("index", "required logical object has no routing branch")
            prefix, descriptor = prefix + bit, node["children"][bit]

    def _find(self, key: str) -> tuple[dict[str, Any], list[Any]]:
        value = self._find_entry(key, "members")
        return _position(value, self._find_entry(value[0], "packs"))

    def _directory(self, descriptor: dict[str, Any]) -> dict[str, list[Any]]:
        """Return member coordinates from a pack's own ZIP directory.

        A whole-file reader validates the complete archive. A range reader
        fetches only the footer and the directory; what it learns is then
        proven by the member header and content commitment on every read.
        """
        known = self._directories.get(descriptor["hash"])
        if known is not None:
            return known
        compression = self.packing["compression"]
        read_range = self.read_range
        if read_range is None:
            positions = _pack_structure(self._pack(descriptor), descriptor, compression, self._kinded)
        else:
            path, size = pack_path(descriptor), descriptor["bytes"]

            def fetch(offset: int, length: int) -> bytes:
                if self._physical_bytes + length > self.max_bytes:
                    _fail("read", "pack directory budget exhausted", "storage-budget-exhausted")
                raw = read_range(path, offset, length, size)
                self._physical_bytes += len(raw)
                if len(raw) != length:
                    _fail(path, "pack directory range differs")
                return raw

            try:
                sig, disk, start_disk, here, count, directory_bytes, start, comment = _END.unpack(fetch(size - 22, 22))
            except struct.error as exc:
                raise KnowledgeStorageError("pack", "invalid ZIP footer") from exc
            if (sig != b"PK\x05\x06" or disk or start_disk or comment or here != count
                    or count != descriptor["members"] or not 0 < directory_bytes <= MAX_DIRECTORY_BYTES
                    or start + directory_bytes != size - 22):
                _fail("pack", "unsupported or unbounded ZIP directory")
            directory = fetch(start, directory_bytes)
            positions, cursor = {}, 0
            method = 0 if compression == "stored" else 8
            for _ in range(count):
                if cursor + _CENTRAL.size > len(directory):
                    _fail("pack", "truncated ZIP directory")
                fields = _CENTRAL.unpack_from(directory, cursor)
                name_bytes = directory[cursor + _CENTRAL.size:cursor + _CENTRAL.size + fields[10]]
                cursor += _CENTRAL.size + fields[10]
                try:
                    name = name_bytes.decode("ascii")
                except UnicodeError as exc:
                    raise KnowledgeStorageError("pack", "invalid ZIP member name") from exc
                if (fields[0] != b"PK\x01\x02" or fields[4] != method or fields[11] or fields[12]
                        or len(name_bytes) != fields[10] or name in positions):
                    _fail("pack", "noncanonical ZIP directory entry")
                value = [descriptor["bucket"], name, fields[16], fields[8], fields[9], fields[7]]
                positions[name] = _position(value, descriptor, self._kinded)[1]
            if cursor != len(directory):
                _fail("pack", "ZIP directory has trailing data")
        self._directories[descriptor["hash"]] = positions
        return positions

    def _locate(self, slot: str) -> tuple[dict[str, Any], list[Any]]:
        """Resolve a tree slot to its pack and the member's range inside it."""
        bucket, name = _named_coordinates(self._find_entry(slot, SLOT_KIND))
        descriptor = self._find_entry(bucket, "packs")
        position = self._directory(descriptor).get(name)
        if position is None:
            _fail("index", "located member is absent from its pack")
        return _position([bucket, *position], descriptor, True)

    def _named_member(self, name: str) -> tuple[dict[str, Any], list[Any]] | None:
        """Find a member by name through the pack catalog alone, or return None."""
        if self._pack_buckets is None:
            table: dict[str, dict[str, Any]] = {}

            def walk(descriptor, prefix):
                node = self._index(descriptor, prefix, "packs")
                if node["kind"] == "packs":
                    table.update(node["packs"])
                else:
                    for bit, child in node["children"].items():
                        walk(child, prefix + bit)
            walk(self.packing["pack_catalog"], "")
            self._pack_buckets = table
        bits = _bucket(name)
        routes = ("0" + bits, "1" + bits) if self._kinded else (bits,)
        for route in routes:
            for length in range(65):
                descriptor = self._pack_buckets.get(route[:length])
                if descriptor is not None:
                    position = self._directory(descriptor).get(name)
                    if position is not None:
                        return descriptor, position
                    break
        return None

    def _pack(self, descriptor: dict[str, Any]) -> bytes:
        raw = self._physical(pack_path(descriptor), descriptor["bytes"])
        if descriptor["hash"] not in self._verified_pack_hashes:
            if digest(raw) != descriptor["hash"]:
                _fail("pack", "pack checksum differs")
            self._verified_pack_hashes.add(descriptor["hash"])
        return raw

    def _read_member(self, logical_path: str, maximum: int) -> bytes:
        key = logical_path.rsplit("/", 1)[-1][:-5]
        if self._member_kind == SLOT_KIND:
            if self._slot is None:
                _fail("member", "logical object was requested outside its tree route")
            slot = slot_key(*self._slot)
            if self._slots.setdefault(slot, key) != key:
                _fail("member", "one tree route resolves to two logical objects")
            descriptor, position = self._locate(slot)
        else:
            descriptor, position = self._find(key)
        name, offset, compressed, expanded, _ = position
        if expanded > maximum:
            _fail("member", "expanded object differs from its logical descriptor", "storage-limit")
        length = 30 + len(name) + compressed
        if self.read_range is None:
            raw = self._pack(descriptor)[offset:offset + length]
        else:
            if self._physical_bytes + length > self.max_bytes:
                _fail("read", "member read budget exhausted", "storage-budget-exhausted")
            raw = self.read_range(pack_path(descriptor), offset, length, descriptor["bytes"])
            self._physical_bytes += len(raw)
        content = decode_member(raw, position, self.packing["compression"], "sha256:" + key, verify_name=False)
        self._selected_locations[key] = descriptor, position
        return content

    def _node(self, desc, collection, prefix):
        self._slot = collection, prefix
        try:
            node = super()._node(desc, collection, prefix)
        finally:
            self._slot = None
        expected_name = f"{collection}/{node['prefix'] or 'root'}.json"
        located = self._selected_locations[desc["hash"][7:]]
        if located[1][0] != expected_name:
            _fail("member", "logical object identity differs from its member name")
        bucket = located[0]["bucket"]
        if self._kinded and bucket and (bucket[0] == "1") != (node["kind"] == "catalog"):
            _fail("member", "logical object is stored in a pack for the other node kind")
        return node

    def materialize(self, *, audit_routes: bool = True) -> dict[str, Any]:
        payload = super().materialize(audit_routes=audit_routes)
        self.audit_containers()
        return payload

    def audit_containers(self) -> None:
        """Reconcile all captured logical members with complete archive routing."""
        locations = {}
        pack_locations = {}
        def walk(descriptor, prefix, kind, output):
            node = self._index(descriptor, prefix, kind)
            if node["kind"] == kind:
                for key, value in node[kind].items():
                    if key in output:
                        _fail("index", "duplicate routed object")
                    output[key] = value
            else:
                for bit, child in node["children"].items():
                    walk(child, prefix + bit, kind, output)
        walk(self.packing["catalog"], "", self._member_kind, locations)
        walk(self.packing["pack_catalog"], "", "packs", pack_locations)
        if any(value[0] not in pack_locations for value in locations.values()):
            _fail("index", "member references an absent pack bucket")
        if self._member_kind == SLOT_KIND:
            if set(locations) != set(self._slots):
                _fail("index", "locator slots differ from the routes of the complete logical store")
            resolved = {}
            for slot, (bucket, name) in locations.items():
                descriptor = pack_locations[bucket]
                position = self._directory(descriptor).get(name)
                if position is None or self._slots[slot] in resolved:
                    _fail("index", "located member is absent from its pack or routed twice")
                resolved[self._slots[slot]] = _position([bucket, *position], descriptor, True)
            locations = resolved
        else:
            locations = {key: _position(value, pack_locations[value[0]]) for key, value in locations.items()}
        expected = {path.rsplit("/", 1)[-1][:-5] for path in self.objects}
        if set(locations) != expected or len(locations) != self.packing["objects"]:
            _fail("index", "locator membership differs from the complete logical store")
        if len(self._pack_descriptors) != self.packing["packs"]:
            _fail("packing", "pack count differs")
        actual = {}
        buckets = []
        verified = {}
        for key, (descriptor, position) in self._selected_locations.items():
            slot = descriptor["hash"], position[0]
            if slot in verified:
                _fail("packing", "duplicate logical member name")
            verified[slot] = key, position
        for descriptor in self._pack_descriptors.values():
            buckets.append(descriptor["bucket"])
            for name, position in _pack_structure(self._pack(descriptor), descriptor, self.packing["compression"], self._kinded).items():
                observed = verified.get((descriptor["hash"], name))
                if observed is None or observed[1] != position:
                    _fail("index", "archive member was not validated at its committed coordinates")
                key = observed[0]
                if key in actual:
                    _fail("packing", "logical object duplicated across packs")
                actual[key] = descriptor, position
        ordered = sorted(buckets)
        if any(b.startswith(a) for a, b in zip(ordered, ordered[1:])):
            _fail("packing", "pack bucket boundaries overlap")
        if actual != locations:
            _fail("index", "locator coordinates differ from complete archive membership")
        containers = defaultdict(list)
        for descriptor in self._index_extents.values():
            extent = descriptor["extent"]
            containers[extent["container"]].append((extent["offset"], descriptor["bytes"], extent["file_bytes"]))
        for commitment, extents in containers.items():
            position = 0
            content = self._physical(index_page_path(commitment), extents[0][2])
            if digest(content) != commitment:
                _fail("index", "index container checksum differs")
            for offset, size, file_bytes in sorted(extents):
                if offset != position or file_bytes != len(content):
                    _fail("index", "index container has gaps, overlaps or inconsistent extents")
                position += size
            if position != len(content):
                _fail("index", "index container has uncommitted trailing data")

    def _select_payload(self, selectors, *, max_records, collections, selector_collections=None):
        payload = super()._select_payload(selectors, max_records=max_records, collections=collections,
                                          selector_collections=selector_collections)
        payload.update(schema_version="llm-wiki-knowledge-slice/v2" if collections is None else "llm-wiki-knowledge-slice/v3",
                       storage_format=self.storage_format,
                       archive_validation_scope="selected-members")
        payload["work"]["physical_bytes"] = self._physical_bytes
        return payload

    def statistics(self) -> dict[str, Any]:
        return {**super().statistics(), "physical_packs": self.packing["packs"],
                "physical_indexes": sum(bool(INDEX_NAME.fullmatch(p) or INDEX_PAGE_NAME.fullmatch(p)) for p in self.physical_objects)}

    def release_capture(self) -> None:
        super().release_capture()
        self.physical_objects.clear()
        self._indexes.clear()
        self._index_extents.clear()
        self._verified_index_containers.clear()
        self._pack_descriptors.clear()
        self._selected_locations.clear()
        self._verified_pack_hashes.clear()
        self._slots.clear()
        self._directories.clear()
        self._pack_buckets = None


def open_knowledge_store(root_bytes: bytes, read_file: Callable[[str, int], bytes], *,
                         read_range: RangeReader | None = None, meter_indexes: bool = False,
                         **limits) -> KnowledgeStoreReader:
    version = json.loads(root_bytes).get("schema_version")
    if version in PACKED_SCHEMAS:
        return PackedKnowledgeStoreReader(root_bytes, read_file, read_range=read_range,
                                          meter_indexes=meter_indexes, **limits)
    return KnowledgeStoreReader(root_bytes, read_file, **limits)


def physical_objects(reader: KnowledgeStoreReader) -> Mapping[str, bytes]:
    return reader.physical_objects if isinstance(reader, PackedKnowledgeStoreReader) else reader.objects


def build_storage(payload: Mapping[str, Any], storage_format: str, *, prior=None, objects=None) -> KnowledgeStorePlan:
    if storage_format in PACKED_FORMATS:
        return build_packed_store(payload, compression="deflate" if storage_format.endswith("-deflate") else "stored", prior=prior, objects=objects,
                                  profile=(FINE_PACK_PROFILE if storage_format in FINE_FORMATS
                                           else LOCAL_PACK_PROFILE if storage_format.startswith("packed-v4") else "standard"))
    if storage_format == "sharded-v2":
        return build_knowledge_store(payload, objects=objects)
    _fail("format", "unsupported object storage format")
