"""Coherent selected access to a committed sharded knowledge generation."""

from __future__ import annotations

from llm_wiki_engine.integrations import attributes

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any

from llm_wiki_engine.concept_identity import natural_key_for
from .knowledge_envelope import EvaluatedEnvelope
from .knowledge_governance import (
    GOVERNANCE_FILENAME, parse_governance_ledger, lifecycle_state_by_uid,
    _validate_selected_supersession_edges,
)
from llm_wiki_engine.contracts import GOVERNANCE_EXTENSION_KEY, GOVERNANCE_HASH_EXTENSION_KEY
from .knowledge_model import BundleRecord, _parse_bundle
from .knowledge_storage import (
    LOGICAL_SCHEMA, MAX_EXPANDED_BYTES, MAX_OBJECT_BYTES, MAX_ROOT_BYTES, ROOT_FILENAME, STORE_SCHEMA,
    KnowledgeSlice, KnowledgeStorageError, KnowledgeStoreReader, canonical_bytes, digest,
    _selected_collections,
)
from .knowledge_storage_io import StorageReadSession, _absolute_path
from .knowledge_packs import PACKED_SCHEMAS, open_knowledge_store
from .sync_manifest import MANIFEST_FILENAME, ManifestArtifactHashes
from .manifest_storage import ValidatedManifestHeader, read_manifest_header
from .maintenance_protocol import ADOPTION_FILENAME
from llm_wiki_engine.io import decode_markdown_bytes


@dataclass
class ScopedKnowledgeRead:
    """Request-owned observations that require a final authoritative recheck."""

    slice: KnowledgeSlice
    manifest: ValidatedManifestHeader
    markdown: dict[str, str]
    reader: KnowledgeStoreReader = field(repr=False)
    session: StorageReadSession = field(repr=False)
    maintenance_validation: dict[str, Any] | None = field(default=None)
    maintenance_marker_present: bool = field(default=False, repr=False)
    _implementation_inputs: tuple[dict, dict] | None = field(default=None, repr=False)
    _metered_payload: dict[str, Any] | None = field(default=None, repr=False)

    def finish(self) -> dict[str, Any]:
        self.session.recheck()
        marker = self.session.root / ADOPTION_FILENAME
        if not self.maintenance_marker_present and (marker.exists() or marker.is_symlink()):
            raise KnowledgeStorageError("maintenance", "adoption marker appeared during selected read", code="storage-mutation")
        return self.session.receipt()


def capture_knowledge_slice(
    wiki_dir: str | Path, selectors: Iterable[str], *, max_bytes: int = 8_388_608,
    max_records: int = 1000, max_expanded_bytes: int = 16_777_216,
    include_graph: bool = False, collections: Iterable[str] | None = None,
    coalesce_rechecks: bool = False, cancelled=None,
    session: StorageReadSession | None = None, observe_reader=None,
    max_selected_records: int | None = None,
    max_slice_expanded_bytes: int = MAX_EXPANDED_BYTES,
    previous: ScopedKnowledgeRead | None = None,
    selector_collections: Mapping[str, str] | None = None,
    charge_metadata: Callable[[str, int], None] | None = None,
) -> ScopedKnowledgeRead:
    """Capture selected stored observations without enumerating the wiki tree.

    The v6 commit header and policy are read completely. Unread catalogs remain
    unverified; the receipt never represents a full artifact or a live source
    evaluation. The owning request calls ``finish`` before publishing its result.
    An existing session lets several slices share observations and charge all
    reads, even if a capture raises before returning a slice.
    A continuation consumes its previous reader in the same session. Its
    allowances are residual, and only the final recheck accepts those reads.
    A metered caller can also reserve metadata decoding and catalog expansion
    outside the knowledge reader, including repeated work on later slices.
    """
    if type(include_graph) is not bool or isinstance(selectors, (str, bytes)):
        raise KnowledgeStorageError("selectors", "must be a collection of selectors")
    keys = list(selectors)
    if len(keys) > 100 or any(not isinstance(key, str) or not key or len(key) > 16_384 for key in keys):
        raise KnowledgeStorageError("selectors", "requires at most 100 bounded strings")
    if session is None:
        session = StorageReadSession(wiki_dir, max_bytes=max_bytes, coalesce_rechecks=coalesce_rechecks, cancelled=cancelled)
    elif session.root != _absolute_path(Path(wiki_dir)):
        raise KnowledgeStorageError("session", "requires the same wiki root")
    if previous is not None and (session is not previous.session or max_selected_records is None):
        raise KnowledgeStorageError("session", "continuation requires the same bounded read session")
    if include_graph and selector_collections is not None:
        raise KnowledgeStorageError("selectors", "selector projection cannot include implicit graph routes")
    with session.phase():
        return _capture_slice(session, keys, max_bytes, max_records, max_expanded_bytes, include_graph, collections,
                              observe_reader, max_selected_records, max_slice_expanded_bytes, previous,
                              selector_collections, charge_metadata)


def verify_bundle_commitments(
    raw: bytes, bundle: BundleRecord, marker: ManifestArtifactHashes | None,
) -> ManifestArtifactHashes:
    """Bind the evaluated root to the surface, envelope and separate ledger."""
    if (marker is None or marker.knowledge_index_hash != digest(raw)
            or marker.surface_index_hash != bundle.snapshot.surface_index_hash
            or marker.governance_hash != bundle.snapshot.extensions.get(GOVERNANCE_HASH_EXTENSION_KEY)
            or marker.evaluated_envelope_hash != EvaluatedEnvelope(bundle=bundle).content_hash()):
        raise KnowledgeStorageError("manifest", "does not commit the selected generation", code="storage-mixed-generation")
    return marker


def _capture_slice(session, keys, max_bytes, max_records, max_expanded_bytes, include_graph, collections,
                   observe_reader, max_selected_records, max_slice_expanded_bytes, previous, selector_collections,
                   charge_metadata):
    reader = None

    def reserve(dimension, amount):
        nonlocal max_bytes, max_expanded_bytes
        if charge_metadata is None:
            return
        charge_metadata(dimension, amount)
        if dimension == "decoded_bytes":
            max_bytes -= amount
            if reader is not None:
                reader.max_bytes -= amount
        else:
            max_expanded_bytes -= amount
            if reader is not None:
                reader.max_expanded_bytes -= amount

    def decoding(name, content):
        reserve("decoded_bytes", len(content))

    def expansion(size):
        reserve("expanded_bytes", size)

    def materialize(selection):
        decoding("slice", selection._bytes)
        return selection.to_payload()

    adoption = _captured_adoption_marker(session, before_decode=decoding)
    raw = session.read(ROOT_FILENAME, MAX_ROOT_BYTES)
    decoding("root", raw)
    try:
        root = json.loads(raw)
        schema = root.get("schema_version")
    except (ValueError, AttributeError, UnicodeError) as exc:
        raise KnowledgeStorageError("root", "invalid knowledge root") from exc
    if schema not in (STORE_SCHEMA, *PACKED_SCHEMAS):
        code = "unsupported-schema-version"
        if schema == LOGICAL_SCHEMA:
            # Diagnose only a valid captured flat model; damaged or unknown
            # roots must not receive an adoption hint. This does not audit its
            # companion authority or authorize a migration.
            from .knowledge_artifacts import _decode_json_object
            from .knowledge_model import parse_knowledge_index

            try:
                parse_knowledge_index(_decode_json_object(raw, "knowledge_index"))
            except ValueError:
                pass
            else:
                code = "flat-native-adoption-required"
        raise KnowledgeStorageError("schema_version", "selected native reads require explicit sharded or packed storage adoption",
                                    code=code)
    if previous is None:
        # open_knowledge_store dispatches by decoding the root before the
        # concrete reader charges the root itself.
        decoding("root", raw)
        if charge_metadata and schema in PACKED_SCHEMAS and "store" in root:
            # The packed wrapper validates the nested store once, then the
            # logical store reader parses that same canonical store root.
            reserve("decoded_bytes", 2 * len(canonical_bytes(root["store"])))
        if charge_metadata and len(raw) > max_bytes:
            raise KnowledgeStorageError("decoded_bytes", "root exceeds allowance", code="storage-budget-exhausted")
        reader = open_knowledge_store(raw, session.read, read_range=session.read_range, max_bytes=max_bytes,
                                      meter_indexes=charge_metadata is not None,
                                      max_expanded_bytes=max_expanded_bytes, max_selected_records=max_selected_records,
                                      max_slice_expanded_bytes=max_slice_expanded_bytes)
    else:
        if charge_metadata and max_bytes <= 0:
            raise KnowledgeStorageError("decoded_bytes", "no remaining allowance", code="storage-budget-exhausted")
        reader = previous.reader
        if reader.root_bytes != raw or previous.maintenance_marker_present != (adoption is not None):
            raise KnowledgeStorageError("root", "continuation changed generation", code="storage-mutation")
        reader.next_selection(max_bytes=max_bytes, max_records=max_selected_records,
                              max_expanded_bytes=max_expanded_bytes, max_slice_expanded_bytes=max_slice_expanded_bytes)
    if observe_reader is not None:
        observe_reader(reader)
    manifest_bytes = session.read(MANIFEST_FILENAME, MAX_EXPANDED_BYTES)
    from .knowledge_artifacts import _decode_json_object
    try:
        decoding("manifest", manifest_bytes)
        manifest = read_manifest_header(manifest_bytes, session.read, before_decode=decoding,
                                        charge_expansion=expansion)
        bundle = _parse_bundle(reader.root["bundle"], "bundle")
    except KnowledgeStorageError:
        raise
    except ValueError as exc:
        raise KnowledgeStorageError("manifest", str(exc)) from exc
    marker = verify_bundle_commitments(raw, bundle, manifest.artifact_hashes)
    maintenance_binding = None
    if adoption is not None or manifest.adoption_id is not None:
        from .maintenance_projection import BINDING_KEY, validate_maintenance_binding
        if adoption is None or manifest.adoption_id is None:
            raise KnowledgeStorageError("maintenance", "immutable marker and adopted owner are required together", code="maintenance-owner-incomplete")
        if manifest.storage_version not in {7, 8} or manifest.adoption_id != adoption["adoption_id"] or marker.maintenance_adoption_hash != digest(canonical_bytes(adoption)):
            raise KnowledgeStorageError("maintenance", "selected manifest does not bind immutable adoption", code="storage-mixed-generation")
        binding_slice = reader._select_payload(["extension:" + BINDING_KEY], max_records=1, collections=("extensions",))
        records = binding_slice["records"]["extensions"]
        if not binding_slice["lookup_complete"] or len(records) != 1 or records[0]["value"].get("schema_version") != "llm-wiki-maintenance-binding/v1":
            raise KnowledgeStorageError("maintenance", "selected maintenance root binding is unavailable")
        try:
            maintenance_binding = validate_maintenance_binding(records[0]["value"])
        except (ValueError, TypeError) as exc:
            raise KnowledgeStorageError("maintenance", str(exc)) from exc
        if maintenance_binding["adoption_id"] != manifest.adoption_id or maintenance_binding["state_hash"] != manifest.maintenance_state_hash:
            raise KnowledgeStorageError("maintenance", "projection differs from selected owner commitment", code="storage-mixed-generation")
    if collections is not None:
        if isinstance(collections, (str, bytes)):
            raise KnowledgeStorageError("collections", "requires a collection of record collection names")
        collections = tuple(collections)
        _selected_collections(collections)
    # Only concepts seed graph routes. Materializing requested edges here would
    # repeat their expansion and validation in the final selection and spend
    # its budget twice. Anchors remain captured validation dependencies even
    # when the caller omits concepts from the output projection.
    seed_collections = ("concepts",) if include_graph else collections
    selected = reader.select(keys, max_records=max_records, collections=seed_collections,
                             selector_collections=selector_collections)
    if include_graph:
        seeds = materialize(selected)
        expanded = set(keys)
        for row in seeds["records"]["concepts"]:
            concept = row["value"]
            coordinates = {concept["locator"]}
            governance = concept.get("extensions", {}).get(GOVERNANCE_EXTENSION_KEY)
            if isinstance(governance, dict) and isinstance(governance.get("uid"), str):
                coordinates.add(governance["uid"])
            expanded.add("concept:" + concept["locator"])
            for coordinate in coordinates:
                expanded.update({"out:concept:" + coordinate, "in:concept:" + coordinate})
        if len(expanded) > 100:
            raise KnowledgeStorageError("selectors", "graph expansion exceeds the selector limit", code="storage-budget-exhausted")
        selected = reader.select(expanded, max_records=max_records, collections=collections)
        if not seeds["lookup_complete"]:
            result = materialize(selected)
            result["lookup_complete"] = False
            selected = KnowledgeSlice(canonical_bytes(result))
    selected_payload = materialize(selected)
    from llm_wiki_engine.knowledge_evidence import IMPLEMENTATION_KEY, DECLARATIONS_KEY
    validate_concept_implementation, validate_implementation_collection = attributes("implementation_evidence", "validate_concept_implementation", "validate_implementation_collection")
    observed = [c for c in reader.consumed_concepts.values()
                if set(c.get("extensions", {})) & {IMPLEMENTATION_KEY, DECLARATIONS_KEY}]
    inputs = previous._implementation_inputs if previous is not None else None
    if observed:
        try:
            validate_implementation_collection(observed, producer=bundle.producer, complete=False)
        except (ValueError, TypeError, KeyError) as exc:
            raise KnowledgeStorageError("implementation", str(exc)) from exc
        # v6 currently catalogs whole fields. These reads stay within the
        # request session budget and never claim whole-store validation.
        if inputs is None:
            decoding("manifest", manifest_bytes)
            manifest_payload = _decode_json_object(manifest_bytes, "manifest")
            if manifest.storage_version in {6, 8}:
                from .manifest_storage import ManifestStoreReader
                catalogs = ManifestStoreReader(manifest_payload, session.read, before_decode=decoding,
                                               charge_expansion=expansion)
                sources = catalogs.field("sources")
                mappings = catalogs.field("page_source_mappings")
            else:
                sources = manifest_payload.get("sources", {})
                mappings = manifest_payload.get("page_source_mappings", {})
            inputs = {path: row.get("hash") for path, row in sources.items()}, mappings
        source_hashes, mappings = inputs
        for concept in observed:
            path = concept["document"]["canonical_path"]
            if path not in mappings:
                raise KnowledgeStorageError("implementation", "selected owner mapping is absent")
            try:
                validate_concept_implementation(concept, producer=bundle.producer,
                    source_content_hashes=source_hashes, mapping=mappings[path])
            except (ValueError, TypeError, KeyError) as exc:
                raise KnowledgeStorageError("implementation", str(exc)) from exc
    markdown: dict[str, str] = {}
    raw_markdown: dict[str, bytes] = {}
    for concept in reader.consumed_concepts.values():
        relative = concept["document"]["canonical_path"]
        if relative not in markdown:
            # Reuse an earlier slice's guarded bytes only inside the same
            # request. Every observation is still re-read at finalization.
            prior = session.observations.get(relative) if previous is not None else None
            content = prior.content if prior and len(prior.content) <= MAX_OBJECT_BYTES else session.read(relative, MAX_OBJECT_BYTES)
            decoding("markdown", content)
            try:
                decoded = decode_markdown_bytes(content)
            except UnicodeError as exc:
                raise KnowledgeStorageError(relative, "selected Markdown cannot be decoded") from exc
            if digest(decoded.encode("utf-8")) != concept["facets"]["semantics"]["page_hash"]:
                raise KnowledgeStorageError(relative, "selected Markdown differs from its observation",
                                            code="storage-markdown-mismatch")
            markdown[relative] = decoded
            raw_markdown[relative] = content
    maintenance_validation = None
    from .maintenance_projection import RECORD_KEY, BINDING_KEY

    orphan_projection = any(RECORD_KEY in concept.get("extensions", {}) for concept in reader.consumed_concepts.values()) or any(row["id"] == BINDING_KEY for row in selected_payload["records"]["extensions"])
    if maintenance_binding is None and orphan_projection:
        raise KnowledgeStorageError("maintenance", "selected maintenance projection requires an adopted owner and marker")
    if maintenance_binding is not None:
        from .maintenance_projection import BINDING_KEY, RECORD_KEY, validate_maintenance_projection
        state = None
        if manifest.storage_version == 7:
            decoding("manifest", manifest_bytes)
            state = _decode_json_object(manifest_bytes, "manifest").get("maintenance_state")
        for concept in reader.consumed_concepts.values():
            if RECORD_KEY not in concept.get("extensions", {}):
                raise KnowledgeStorageError("maintenance", "selected adopted concept lacks its record projection")
        try:
            validate_maintenance_projection(
                {"extensions": {BINDING_KEY: maintenance_binding}, "concepts": list(reader.consumed_concepts.values())},
                state=state, marker=adoption, complete=False, raw_content_by_page=raw_markdown if state is not None else None,
            )
        except (TypeError, ValueError) as exc:
            raise KnowledgeStorageError("maintenance", str(exc)) from exc
        maintenance_validation = {
            "adoption_id": manifest.adoption_id, "state_hash": manifest.maintenance_state_hash,
            "validation_scope": "immutable-marker,manifest-header,root-binding,selected-concept-projections",
            "whole_state_validated": manifest.whole_maintenance_state_validated,
            "ledger_record_membership": "selected-records" if state is not None else "not-validated",
        }
    else:
        from .maintenance_projection import RECORD_KEY
        if marker.maintenance_adoption_hash is not None or any(RECORD_KEY in c.get("extensions", {}) for c in reader.consumed_concepts.values()):
            raise KnowledgeStorageError("maintenance", "selected maintenance projection has no adopted authority")
    if marker.governance_hash is not None:
        ledger_bytes = session.read(GOVERNANCE_FILENAME, MAX_OBJECT_BYTES)
        if digest(ledger_bytes) != marker.governance_hash:
            raise KnowledgeStorageError("governance", "authoritative ledger differs from its commitment")
        decoding("governance", ledger_bytes)
        try:
            ledger = parse_governance_ledger(_decode_json_object(ledger_bytes, "governance"))
            states = lifecycle_state_by_uid(ledger)
            for concept in reader.consumed_concepts.values():
                summary = concept.get("extensions", {}).get(GOVERNANCE_EXTENSION_KEY)
                if not isinstance(summary, dict):
                    raise KnowledgeStorageError("governance", "selected concept lacks its identity projection")
                uid = summary.get("uid")
                if not isinstance(uid, str):
                    raise KnowledgeStorageError("governance", "selected concept UID is invalid")
                allocation = ledger.concepts.get(uid)
                if (allocation is None or allocation.locator != concept["locator"]
                        or allocation.concept_kind != concept["concept_kind"]
                        or allocation.natural_key != natural_key_for(concept["concept_kind"], concept["document"]["canonical_path"])):
                    raise KnowledgeStorageError("governance", "selected UID does not belong to this concept")
                expected_aliases = [{"type": item.alias_type, "value": item.value}
                    for item in sorted((a for a in ledger.aliases.values() if a.uid == allocation.uid),
                                       key=lambda a: (a.alias_type, a.value))]
                state, successor, _ = states[allocation.uid]
                if (summary.get("aliases") != expected_aliases or summary.get("lifecycle") != state.value
                        or concept["lifecycle"] != state.value or summary.get("successor_uid") != successor):
                    raise KnowledgeStorageError("governance", "selected identity/lifecycle differs from its authority")
            edges = [row["value"] for row in selected_payload["records"]["edges"]]
            if edges:
                _validate_selected_supersession_edges(
                    edges, states=states,
                    concept_map_hash=reader.root["metadata"]["graph"]["input_hashes"]["concept-map"],
                    governance_hash=marker.governance_hash,
                )
        except ValueError as exc:
            raise KnowledgeStorageError("governance", str(exc)) from exc
    elif any(GOVERNANCE_EXTENSION_KEY in c.get("extensions", {}) for c in reader.consumed_concepts.values()):
        raise KnowledgeStorageError("governance", "selected governance has no committed authority")
    return ScopedKnowledgeRead(selected, manifest, markdown, reader, session, maintenance_validation,
                               adoption is not None, inputs, selected_payload if charge_metadata else None)


def _captured_adoption_marker(session, *, before_decode=None) -> dict[str, Any] | None:
    from .knowledge_artifacts import _decode_json_object
    from .maintenance_state import validate_maintenance_adoption
    try:
        raw = session.read(ADOPTION_FILENAME, 65_536)
    except KnowledgeStorageError as exc:
        if exc.code == "storage-missing":
            return None
        raise
    if before_decode:
        before_decode("adoption", raw)
    try:
        marker = validate_maintenance_adoption(_decode_json_object(raw, ADOPTION_FILENAME))
        if canonical_bytes(marker) != raw:
            raise ValueError("immutable marker bytes are not canonical")
        return marker
    except (TypeError, ValueError) as exc:
        raise KnowledgeStorageError("maintenance", str(exc), code="maintenance-adoption-invalid") from exc
