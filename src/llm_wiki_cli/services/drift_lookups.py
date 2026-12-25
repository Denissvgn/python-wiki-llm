"""Bound documentation impact lookups to one committed wiki generation."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from llm_wiki_engine import knowledge_storage_access
from llm_wiki_engine.canonical_json import compact_bytes
from llm_wiki_engine.contracts import SECTION_OWNERSHIP_EXTENSION_KEY
from llm_wiki_engine.immutable import freeze
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_artifacts import (
    KnowledgeArtifactError,
    ValidatedKnowledgeArtifacts,
    _decode_json_object,
    validate_knowledge_artifacts,
    validate_surface_index_bytes,
)
from llm_wiki_engine.knowledge_consumption import build_knowledge_read_view
from llm_wiki_engine.knowledge_envelope import hash_markdown_snapshot
from llm_wiki_engine.knowledge_governance import (
    GOVERNANCE_FILENAME,
    parse_governance_ledger,
    validate_governance_projection,
)
from llm_wiki_engine.knowledge_loader import KnowledgeLoadResult
from llm_wiki_engine.knowledge_model import KnowledgeLoadState
from llm_wiki_engine.knowledge_packs import PACKED_SCHEMAS, parse_packed_root
from llm_wiki_engine.knowledge_storage import (
    LOGICAL_SCHEMA,
    MAX_EXPANDED_BYTES,
    MAX_OBJECT_BYTES,
    ROOT_FILENAME,
    STORE_SCHEMA,
    KnowledgeStorageError,
    KnowledgeStoreReader,
    canonical_bytes,
    digest,
    parse_store_root,
)
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME
from llm_wiki_engine.maintenance_projection import validate_maintenance_projection
from llm_wiki_engine.query_request_format import _portable_supplied_path
from llm_wiki_engine.sync_manifest import (
    MANIFEST_FILENAME,
    SyncManifest,
    SyncManifestError,
)
from llm_wiki_engine.wiki_surface_index import SURFACE_INDEX_FILENAME

from .documentation_queries import (
    DocumentationGraphQueryService,
    compact_stored_knowledge_concept,
    compact_stored_source_relationship,
    surface_page_records,
)
from .drift_evidence import Collector, lookup_evidence

_MAX_BYTES = 64 * 1024 * 1024
_MAX_RECORDS = 10_000
_MAX_SELECTORS = 2 * _MAX_RECORDS
_MAX_PAGES = _MAX_RECORDS
_SELECTOR_BATCH_SIZE = 100
_MAX_SLICE_EXPANSION = 16 * 1024 * 1024
_FALLBACK_REASONS = frozenset(
    {"flat-native-adoption-required", "storage-budget-exhausted"}
)
_COLLECTIONS = ("paths", "concepts", "pages", "relationships", "sections")
_IDENTITIES = {
    "paths": "path",
    "concepts": "locator",
    "pages": "canonical_path",
    "sections": "locator",
}
Row = Mapping[str, Any]


class LookupBudgetError(KnowledgeStorageError):
    """Keep actual spent work separate from rejected reservations."""

    def __init__(
        self, field: str, work: Mapping[str, int] | None = None, fallback: str | None = None,
    ):
        dimension = {"value": "expanded_bytes", "read": "bytes"}.get(field, field.replace(" ", "_"))
        self.work = freeze({
            "records_read": 0, "bytes_read": 0, "read_operations": 0, "decoded_bytes": 0,
            "expanded_bytes": 0, "selectors": 0, "selector_batches": 0,
            "recheck_bytes": 0, "recheck_operations": 0, "recheck_bytes_required": 0,
            "fallback_records_required": 0, **(work or {}),
        })
        self.fallback = fallback
        super().__init__(dimension, "lookup work budget exhausted", code="storage-budget-exhausted")


def _budget(field: str) -> LookupBudgetError:
    return LookupBudgetError(field)


def _invalid_page(message: str) -> KnowledgeStorageError:
    return KnowledgeStorageError("lookup", message, code="lookup-pagination-invalid")


def check_absent_authorities(session: StorageReadSession) -> None:
    """Recheck absence as well as the bytes pinned by the storage session."""
    for name in (ADOPTION_FILENAME, GOVERNANCE_FILENAME):
        if name not in session.observations:
            try:
                (session.root / name).lstat()
            except FileNotFoundError:
                continue
            raise KnowledgeStorageError(name, "uncommitted authority", code="storage-mixed-generation")


@dataclass(frozen=True)
class LookupLimits:
    """Bounds for one capture and, separately, a complete source/section join.

    Selectors and result pages never renew. A partition can spend only the
    lesser of the capture allowance and the remaining endpoint allowance.
    """

    bytes: int = _MAX_BYTES
    expanded_bytes: int = _MAX_BYTES
    records: int = _MAX_RECORDS
    selectors: int = _MAX_SELECTORS
    pages: int = _MAX_PAGES
    total_records: int = 100_000
    total_bytes: int = 512 << 20
    total_decoded_bytes: int = 512 << 20
    total_expanded_bytes: int = 256 << 20
    recheck_bytes: int = 128 << 20
    recheck_operations: int = 100_000
    memory_bytes: int = 256 << 20
    milliseconds: int = 120_000
    partitions: int = 128

    def __post_init__(self) -> None:
        for name, value in vars(self).items():
            if type(value) is not int or not 1 <= value <= getattr(LookupLimits, name):
                raise ValueError(f"Invalid lookup {name} limit")


@dataclass(frozen=True)
class LookupSnapshot:
    root_hash: str
    manifest_hash: str
    surface_hash: str


@dataclass(frozen=True)
class LookupPartition:
    """A bounded selection inside one still-provisional section read."""

    key: str
    session: StorageReadSession
    snapshot: LookupSnapshot
    pages: Sequence[Row]
    decoded_bytes: int
    schema: str
    manifest: SyncManifest
    progress: dict[str, int] = field(default_factory=dict, compare=False, repr=False)


@dataclass(frozen=True)
class LookupPage:
    snapshot: LookupSnapshot
    offset: int
    totals: Mapping[str, int]
    records: Mapping[str, Sequence[Row]]
    next_offset: int | None


@dataclass(frozen=True)
class DriftLookups:
    snapshot: LookupSnapshot
    records: Mapping[str, Sequence[Row]]
    evidence: Row
    work: Mapping[str, int]
    fallback: str | None
    partition: str | None = None


@dataclass(frozen=True)
class ImpactLookup:
    snapshot: LookupSnapshot
    records: Mapping[str, Sequence[Row]]
    knowledge: Row
    fallback: str | None
    work: Mapping[str, int]

    def page(self, offset: int, limit: int) -> LookupPage:
        totals = {name: len(rows) for name, rows in self.records.items()}
        end = offset + limit
        return LookupPage(
            self.snapshot,
            offset,
            totals,
            {name: rows[offset:end] for name, rows in self.records.items()},
            end if end < max(totals.values(), default=0) else None,
        )


class _Capture:
    def __init__(self, wiki_root: Path, limits: LookupLimits, partition: LookupPartition | None = None):
        self.partition = partition
        self.session = partition.session if partition else StorageReadSession(
            wiki_root, max_bytes=limits.bytes, coalesce_rechecks=True
        )
        self.start_bytes, self.start_reads = self.session.bytes_read, self.session.reads
        self.decode_limit = min(limits.bytes, partition.decoded_bytes) if partition else limits.bytes
        self.limits = limits
        self.records = self.selectors = self.expanded = self.decoded = 0
        self.metadata_decoded = self.metadata_expanded = 0
        self.last: knowledge_storage_access.ScopedKnowledgeRead | None = None
        self.root_hash = ""
        self.fallback: str | None = None
        self.fallback_records = 0
        self.denied_records = 0
        self.recheck_bytes = self.recheck_operations = 0
        self.batches = 0

    def charge_records(self, count: int) -> None:
        if self.records + count > self.limits.records:
            self.denied_records = count
            raise _budget("records")
        self.records += count

    def charge_metadata(self, dimension: str, amount: int, reader: KnowledgeStoreReader | None = None) -> None:
        """Include non-store decodes and repeated catalog work in the same allowance."""
        if dimension == "decoded_bytes":
            prior = self.metadata_decoded + reader.bytes_read if reader else self.decoded
            if prior + amount > self.decode_limit:
                raise _budget(dimension)
            self.metadata_decoded += amount
            self.decoded = prior + amount
        else:
            prior = self.metadata_expanded + reader.expanded_bytes if reader else self.expanded
            if prior + amount > self.limits.expanded_bytes:
                raise _budget(dimension)
            self.metadata_expanded += amount
            self.expanded = prior + amount

    def batch(
        self, keys: Sequence[str], collections: tuple[str, ...]
    ) -> Iterable[tuple[str, Row]]:
        for start in range(0, max(1, len(keys)), _SELECTOR_BATCH_SIZE):
            batch = keys[start : start + _SELECTOR_BATCH_SIZE]
            if self.selectors + len(batch) > self.limits.selectors:
                raise _budget("selectors")
            self.selectors += len(batch)
            max_records = self.limits.records - self.records
            expansion = self.limits.expanded_bytes - self.expanded
            decoded = self.decode_limit - self.decoded
            if decoded <= 0:
                raise _budget("decoded bytes")
            if max_records <= 0 or expansion <= 0:
                raise _budget("records" if max_records <= 0 else "expanded_bytes")
            readers: list[KnowledgeStoreReader] = []

            def reserve(dimension: str, amount: int) -> None:
                self.charge_metadata(dimension, amount, readers[0] if readers else None)
            # A source also owns its outgoing links. Impact needs its concepts
            # and incoming source references only, never every outgoing edge.
            routes = None
            if collections == ("concepts", "relationships"):
                routes = {key: "concepts" if key.startswith("source:") else "relationships"
                          for key in batch}
            prior_count = self.last.reader.selected_record_count if self.last else 0
            self.batches += 1
            try:
                captured = knowledge_storage_access.capture_knowledge_slice(
                    self.session.root,
                    batch,
                    collections=collections,
                    session=self.session,
                    max_bytes=decoded,
                    max_records=max_records,
                    max_expanded_bytes=expansion,
                    max_slice_expanded_bytes=_MAX_SLICE_EXPANSION,
                    max_selected_records=max_records,
                    observe_reader=readers.append,
                    previous=self.last,
                    selector_collections=routes,
                    charge_metadata=reserve if self.partition else None,
                )
            finally:
                if readers:
                    reader = readers[0]
                    self.expanded = self.metadata_expanded + reader.expanded_bytes
                    self.decoded = self.metadata_decoded + reader.bytes_read
                    self.records += reader.selected_record_count - prior_count
            self.last = captured
            selected = captured._metered_payload if self.partition else captured.slice.to_payload()
            if selected is None:
                raise KnowledgeStorageError("slice", "missing metered selection")
            if selected["root_hash"] != self.root_hash:
                raise KnowledgeStorageError(
                    "root", "selected slice changed generation", code="storage-mutation"
                )
            if selected["selectors"] != sorted(batch) or selected[
                "selected_collections"
            ] != sorted(collections) or selected.get("selector_collections") != routes:
                raise KnowledgeStorageError(
                    "selectors", "selected slice omitted or changed the request"
                )
            if self.records > self.limits.records or not selected["lookup_complete"]:
                raise _budget("records")
            for collection in collections:
                yield from (
                    (collection, row) for row in selected["records"][collection]
                )

    def lookup(
        self, paths: Sequence[str], page_rows: Sequence[Row], *, include_sections: bool
    ) -> dict[str, Iterable[Row]]:
        path_set = set(paths)
        pages = [
            page
            for page in page_rows
            if page["source_path"] in path_set
        ]
        concepts: dict[str, Row] = {}
        relationships: dict[str, Row] = {}
        selectors = [
            selector
            for path in paths
            for selector in ("source:" + path, "in:source:" + path)
        ]
        for collection, row in self.batch(selectors, ("concepts", "relationships")):
            value = row["value"]
            if collection == "concepts":
                concepts[row["id"]] = compact_stored_knowledge_concept(value)
            elif (
                value["kind"] == "derived_from"
                and value["target"].get("source_path") in path_set
            ):
                relationships[row["id"]] = compact_stored_source_relationship(value)
        attributed = {relationship["from"] for relationship in relationships.values()}
        page_owners = {page["mcp_uri"] for page in pages}
        required = attributed | page_owners
        missing = required - concepts.keys()
        if missing:
            for _, row in self.batch(
                ["concept:" + locator for locator in sorted(missing)], ("concepts",)
            ):
                concepts[row["id"]] = compact_stored_knowledge_concept(row["value"])
        if required - concepts.keys():
            raise KnowledgeStorageError(
                "lookup", "committed page or relationship owner is missing"
            )
        concepts = {
            key: value
            for key, value in concepts.items()
            if key in required or value["source_path"] in path_set
        }
        sections: list[Row] = []
        if include_sections and (pages or concepts):
            targets: dict[str, Row] = {page["mcp_uri"]: page for page in pages}
            targets.update(concepts)
            seen = set()
            for _, row in self.batch(
                ["concept:" + locator for locator in sorted(targets)], ("sections",)
            ):
                locator = row["id"]
                if locator not in targets or locator in seen:
                    raise KnowledgeStorageError(
                        "sections", "unexpected or repeated section owner"
                    )
                seen.add(locator)
                sections.extend(self.sections(row["value"], targets[locator]))
            if seen != targets.keys():
                raise KnowledgeStorageError(
                    "sections",
                    "required section ownership is unavailable",
                    code="lookup-coverage-incomplete",
                )
        return {
            "paths": _source_rows(paths),
            "pages": pages,
            "concepts": concepts.values(),
            "relationships": relationships.values(),
            "sections": sections,
        }

    def sections(self, page: Row, target: Row) -> list[Row]:
        path = target["canonical_path"]
        # A selected concept's Markdown was already guarded and checked. Its
        # bytes and file identity remain pinned to the final charged recheck.
        prior = self.session.observations.get(path)
        markdown = prior.content if prior else self.session.read(path, MAX_OBJECT_BYTES)
        if self.partition:
            self.charge_metadata("decoded_bytes", len(markdown))
        _verify_markdown(markdown, path, page["source_hash"])
        self.charge_records(len(page["sections"]))
        return [
            {**section, "page_locator": page["page_locator"], "canonical_path": path}
            for section in page["sections"]
        ]

    def fallback_blocker(self, root: bytes, schema: str, field: str) -> str | None:
        """Reject impossible retries without spending or masking the first failure."""
        if schema == LOGICAL_SCHEMA:
            return None  # The only supported route. Full validation has its own admission checks.
        store = parse_store_root(root) if schema == STORE_SCHEMA else parse_packed_root(root)["store"]
        self.fallback_records = sum(row["count"] for row in store["collections"].values())
        if self.records + self.fallback_records > self.limits.records:
            return "skipped-record-limit"
        if self.expanded >= self.limits.expanded_bytes or field == "value":
            return "skipped-expanded-limit"
        if field == "decoded_bytes" or self.decoded + len(root) > self.limits.bytes:
            return "skipped-decoded-limit"
        if self.session.bytes_read + self.session.recheck_work()["bytes"] > self.limits.bytes:
            return "skipped-byte-limit"
        return None

    def full(
        self, root: bytes, surface: bytes, manifest_bytes: bytes, schema: Any
    ) -> tuple[ValidatedKnowledgeArtifacts, SyncManifest]:
        remaining_expansion = self.limits.expanded_bytes - self.expanded
        remaining_decoded = self.decode_limit - self.decoded
        if remaining_expansion <= 0 or len(root) > remaining_decoded:
            raise _budget(
                "expanded bytes" if remaining_expansion <= 0 else "decoded bytes"
            )
        if schema in (STORE_SCHEMA, *PACKED_SCHEMAS):
            self.charge_records(self.fallback_records)
        else:
            if len(root) > remaining_expansion:
                raise _budget("expanded_bytes")
            if self.partition:
                # The preflight and the flat artifact validator both parse
                # the root. Reserve both before either parser can run.
                self.charge_metadata("decoded_bytes", 2 * len(root) + len(surface))
            payload = _decode_json_object(root, "root")
            self.charge_records(
                sum(
                    len(payload[key])
                    for key in ("concepts", "relationships")
                    if isinstance(payload.get(key), list)
                )
            )
        with self.session.phase():
            manifest = self.partition.manifest if self.partition else SyncManifest.from_payload(
                _decode_json_object(manifest_bytes, "manifest"),
                object_reader=self.session.read,
            )
            artifacts = validate_knowledge_artifacts(
                surface_index_bytes=surface,
                knowledge_index_bytes=root,
                manifest=manifest,
                object_reader=self.session.read,
                max_storage_bytes=remaining_decoded,
                max_storage_expanded_bytes=remaining_expansion,
            )
            marker = manifest.artifact_hashes
            if marker is None or (
                marker.knowledge_index_hash,
                marker.surface_index_hash,
                marker.evaluated_envelope_hash,
                marker.governance_hash,
            ) != (
                artifacts.knowledge_index_hash,
                artifacts.surface_index_hash,
                artifacts.evaluated_envelope_hash,
                artifacts.governance_hash,
            ):
                raise KnowledgeStorageError(
                    "manifest",
                    "does not commit the full generation",
                    code="storage-mixed-generation",
                )
            self.expanded += int(artifacts.storage_statistics.get("expanded_bytes", len(root)))
            if not self.partition:
                self.decoded += len(root) + int(artifacts.storage_statistics.get("logical_object_bytes", 0))
            adoption = knowledge_storage_access._captured_adoption_marker(
                self.session, before_decode=(lambda _, raw: self.charge_metadata("decoded_bytes", len(raw)))
                if self.partition else None,
            )
            adoption_hash = (
                None if adoption is None else digest(canonical_bytes(adoption))
            )
            if marker.maintenance_adoption_hash != adoption_hash or (
                adoption is None
            ) != (manifest.maintenance_state is None):
                raise KnowledgeStorageError(
                    "maintenance",
                    "adoption differs from its committed owner",
                    code="storage-mixed-generation",
                )
            ledger_path = self.session.root / GOVERNANCE_FILENAME
            if (
                marker.governance_hash is not None
                or ledger_path.exists()
                or ledger_path.is_symlink()
            ):
                ledger = self.session.read(GOVERNANCE_FILENAME, MAX_OBJECT_BYTES)
                if self.partition:
                    self.charge_metadata("decoded_bytes", len(ledger))
                if digest(ledger) != marker.governance_hash:
                    raise KnowledgeStorageError(
                        "governance",
                        "ledger differs from its commitment",
                        code="storage-mixed-generation",
                    )
                validate_governance_projection(
                    artifacts.knowledge,
                    ledger=parse_governance_ledger(
                        _decode_json_object(ledger, "governance")
                    ),
                    _validated_artifacts=artifacts,
                )
            markdown_by_page = {}
            decoded_markdown = {}
            for concept in artifacts.knowledge.concepts:
                path = concept.document.canonical_path
                markdown = self.session.read(path, MAX_OBJECT_BYTES)
                if self.partition:
                    self.charge_metadata("decoded_bytes", len(markdown))
                decoded_markdown[path] = _verify_markdown(
                    markdown, path, concept.facets.semantics.page_hash
                )
                markdown_by_page[path] = markdown
            if (
                hash_markdown_snapshot(decoded_markdown)
                != artifacts.knowledge.bundle.snapshot.markdown_snapshot_hash
            ):
                raise KnowledgeStorageError(
                    "markdown",
                    "full lookup differs from its committed Markdown snapshot",
                    code="storage-mixed-generation",
                )
            validate_maintenance_projection(
                artifacts.knowledge,
                state=manifest.maintenance_state,
                marker=adoption,
                raw_content_by_page=markdown_by_page,
            )
        return artifacts, manifest

    def finish(self) -> None:
        if self.partition:
            # The join checks all observations together, including pages from
            # earlier partitions, before it exposes any negative result.
            return
        start = self.session.bytes_read
        reads = self.session.reads
        try:
            self.session.recheck()
        finally:
            self.recheck_bytes = self.session.bytes_read - start
            self.recheck_operations = self.session.reads - reads
        check_absent_authorities(self.session)

    def work(self) -> dict[str, int]:
        return {
            "bytes_read": self.session.bytes_read - self.start_bytes,
            "read_operations": self.session.reads - self.start_reads,
            "expanded_bytes": self.expanded,
            "decoded_bytes": self.decoded,
            "metadata_expanded_bytes": self.metadata_expanded,
            "metadata_decoded_bytes": self.metadata_decoded,
            "records_read": self.records,
            "records_denied": self.denied_records,
            "selectors": self.selectors,
            "selector_batches": self.batches,
            "recheck_bytes": self.recheck_bytes,
            "recheck_operations": self.recheck_operations,
            "recheck_bytes_required": self.session.recheck_work()["bytes"],
            "fallback_records_required": self.fallback_records,
        }


def _verify_markdown(content: bytes, path: str, expected_hash: str) -> str:
    try:
        decoded = decode_markdown_bytes(content)
        actual = digest(decoded.encode("utf-8"))
    except UnicodeError as exc:
        raise KnowledgeStorageError(path, "committed Markdown is not UTF-8") from exc
    if actual != expected_hash:
        raise KnowledgeStorageError(
            path,
            "Markdown differs from its committed observation",
            code="storage-markdown-mismatch",
        )
    return decoded


def _source_rows(paths: Sequence[str]) -> Iterable[Row]:
    return ({"path": path, "present": False, "counts": {}} for path in paths)


def _ordered_rows(rows: Iterable[Row]) -> tuple[Row, ...]:
    return tuple(
        value for _, value in sorted({compact_bytes(row): row for row in rows}.items())
    )


def _full_records(
    capture: _Capture,
    artifacts: ValidatedKnowledgeArtifacts,
    manifest: SyncManifest,
    paths: Sequence[str],
    *,
    include_sections: bool,
    compact: bool,
) -> tuple[dict[str, Iterable[Row]], Row]:
    view = build_knowledge_read_view(
        KnowledgeLoadResult(
            KnowledgeLoadState.VALID,
            artifacts.surface_payload,
            artifacts.knowledge,
            manifest,
            validated_artifacts=artifacts,
        ),
        snapshot_only=True,
    )
    service = DocumentationGraphQueryService(
        {}, surface_index=view.surface, knowledge_view=view, limit=100
    )
    path_set = set(paths)
    pages = [page for page in service.pages if page["source_path"] in path_set]
    locators = {
        row["locator"]
        for path in paths
        for row in service.concepts_by_source_path.get(path, ())
    }
    concepts = [
        compact_stored_knowledge_concept(service.concept_by_locator[locator])
        if compact
        else service.get_concept(locator)["concept"]
        for locator in sorted(locators)
    ]
    relationship_indexes = {
        index
        for path in paths
        for index in service.relationships_by_source_path.get(path, ())
    }
    sections: list[Row] = []
    if include_sections:
        targets = {page["mcp_uri"]: page for page in pages}
        targets.update({concept["locator"]: concept for concept in concepts})
        extension = artifacts.knowledge_payload.get("extensions", {}).get(
            SECTION_OWNERSHIP_EXTENSION_KEY, {}
        )
        section_pages = {
            page["page_locator"]: page for page in extension.get("pages", ())
        }
        if targets.keys() - section_pages.keys():
            raise KnowledgeStorageError(
                "sections",
                "required section ownership is unavailable",
                code="lookup-coverage-incomplete",
            )
        for locator, target in targets.items():
            sections.extend(capture.sections(section_pages[locator], target))
    return {
        "paths": _source_rows(paths),
        "pages": pages,
        "concepts": concepts,
        "sections": sections,
        "relationships": [
            service._compact_knowledge_relationship(index, "outbound")
            for index in relationship_indexes
        ],
    }, service.knowledge_status


def capture_impact_lookup(
    wiki_root: Path,
    paths: Sequence[str],
    *,
    limits: LookupLimits = LookupLimits(),
    include_sections: bool = False,
    compact_fallback: bool = False,
    partition: LookupPartition | None = None,
) -> ImpactLookup:
    """Read the source selectors and all attributed rows on one committed basis."""
    if len(paths) * 2 > limits.selectors:
        raise _budget("selectors")
    capture = _Capture(wiki_root, limits, partition)
    result = None
    try:
        result = _capture_impact(capture, paths, include_sections, compact_fallback)
        return result
    except (KnowledgeStorageError, KnowledgeArtifactError, SyncManifestError) as exc:
        if exc.code != "storage-budget-exhausted":
            raise
        cause = exc.__cause__
        field = cause.field if isinstance(cause, KnowledgeStorageError) and cause.code == exc.code else exc.field
        raise LookupBudgetError(field, capture.work(), capture.fallback) from exc
    finally:
        if partition:
            # Integrity failures can occur after successful decoding. Even
            # when no receipt is returned, the attempt consumed its allowance.
            partition.progress.update(result.work if result else capture.work())


def _capture_impact(
    capture: _Capture, paths: Sequence[str], include_sections: bool, compact_fallback: bool,
) -> ImpactLookup:
    if capture.partition:
        inputs = capture.session.observations
        root = inputs[ROOT_FILENAME].content
        manifest = inputs[MANIFEST_FILENAME].content
        surface = inputs[SURFACE_INDEX_FILENAME].content
        binding = capture.partition.snapshot
        pages = capture.partition.pages
    else:
        with capture.session.phase():
            root = capture.session.read(ROOT_FILENAME, MAX_EXPANDED_BYTES)
            manifest = capture.session.read(MANIFEST_FILENAME, MAX_EXPANDED_BYTES)
            surface = capture.session.read(SURFACE_INDEX_FILENAME, MAX_EXPANDED_BYTES)
        binding = LookupSnapshot(digest(root), digest(manifest), digest(surface))
        pages = surface_page_records(validate_surface_index_bytes(surface))
        capture.charge_records(len(pages))
    capture.root_hash = binding.root_hash
    schema = capture.partition.schema if capture.partition else _decode_json_object(root, "root").get("schema_version")
    try:
        if schema == LOGICAL_SCHEMA:
            raise KnowledgeStorageError(
                "root",
                "full lookup required for flat storage",
                code="flat-native-adoption-required",
            )
        rows = capture.lookup(paths, pages, include_sections=include_sections)
        marker = None if capture.last is None else capture.last.manifest.artifact_hashes
        if marker is None or marker.surface_index_hash != binding.surface_hash:
            raise KnowledgeStorageError(
                "surface",
                "surface differs from the selected generation",
                code="storage-mixed-generation",
            )
        knowledge = {
            "availability": "ready",
            "reason": "selected-records-match-commitments",
            "freshness": "unevaluated (selected read)",
            "freshness_evaluated": False,
            "validation_scope": "selected-records",
            "whole_store_validated": False,
        }
    except KnowledgeStorageError as exc:
        if exc.code not in _FALLBACK_REASONS or schema not in (
            LOGICAL_SCHEMA,
            STORE_SCHEMA,
            *PACKED_SCHEMAS,
        ):
            raise
        if capture.partition and schema != LOGICAL_SCHEMA:
            capture.fallback = "skipped-partition-retry"
        else:
            capture.fallback = capture.fallback_blocker(root, schema, exc.field)
        if capture.fallback:
            raise
        capture.fallback = exc.code
        artifacts, manifest_model = capture.full(root, surface, manifest, schema)
        rows, knowledge = _full_records(
            capture,
            artifacts,
            manifest_model,
            paths,
            include_sections=include_sections,
            compact=compact_fallback,
        )
    if include_sections:
        mapped = {row["source_path"] for row in rows["pages"]}
        mapped.update(row["source_path"] for row in rows["concepts"])
        mapped.update(row["target"]["source_path"] for row in rows["relationships"])
        rows["paths"] = ({"path": path, "mapped": path in mapped} for path in paths)
    records = {name: _ordered_rows(rows[name]) for name in _COLLECTIONS}
    capture.finish()
    return ImpactLookup(binding, records, knowledge, capture.fallback, capture.work())


def exhaust_lookup_pages(
    read: Callable[[int, int], LookupPage],
    *,
    snapshot: LookupSnapshot,
    expected_records: Mapping[str, Sequence[Row]],
    paths: Sequence[str],
    page_size: int,
    limits: LookupLimits,
    progress: dict[str, int] | None = None,
) -> tuple[dict[str, tuple[Row, ...]], dict[str, int]]:
    """Reconcile every result page with the capture that owns its snapshot."""
    if type(page_size) is not int or not 1 <= page_size <= 100:
        raise ValueError("Invalid lookup page size")
    if expected_records.keys() != set(_COLLECTIONS):
        raise _invalid_page("capture is missing a collection")
    # Page producers may share references to the original capture. Detach the
    # expected rows before the first callback can modify any of those values.
    records = freeze({name: tuple(expected_records[name]) for name in _COLLECTIONS})
    totals = {name: len(rows) for name, rows in records.items()}
    if totals["paths"] != len(paths) or {
        row.get("path") for row in records["paths"]
    } != set(paths):
        raise _invalid_page("captured paths differ from lookup scope")
    count = sum(totals.values())
    if progress is None:
        progress = {}
    progress.update(result_records=0, result_pages=0, result_bytes=0)
    if count > limits.records:
        raise _budget("result records")
    identities: dict[str, set[str]] = {name: set() for name in _IDENTITIES}
    offset = read_bytes = 0
    for page_number in range(1, limits.pages + 1):
        page = read(offset, page_size)
        progress["result_pages"] = page_number
        if not isinstance(page, LookupPage):
            raise _invalid_page("required result page is unavailable")
        if not isinstance(page.snapshot, LookupSnapshot):
            raise _invalid_page("invalid result snapshot")
        if page.snapshot != snapshot:
            raise KnowledgeStorageError(
                "lookup",
                "result page changed generation",
                code="storage-mixed-generation",
            )
        if type(page.offset) is not int or page.offset != offset:
            raise _invalid_page("repeated, missing or unordered result page")
        if (
            not isinstance(page.totals, Mapping)
            or page.totals.keys() != totals.keys()
            or any(
                type(total) is not int or total < 0 for total in page.totals.values()
            )
        ):
            raise _invalid_page("invalid result totals")
        if page.totals != totals:
            raise _invalid_page("result totals differ from the capture")
        if (
            not isinstance(page.records, Mapping)
            or page.records.keys() != records.keys()
        ):
            raise _invalid_page("invalid result collections")
        end = offset + page_size
        continuation = end if end < max(totals.values()) else None
        if page.next_offset != continuation or (
            page.next_offset is not None and type(page.next_offset) is not int
        ):
            raise _invalid_page("result continuation skipped or repeated an offset")
        for name, captured in records.items():
            rows = page.records[name]
            expected = captured[offset:end]
            if not isinstance(rows, Sequence) or isinstance(
                rows, (str, bytes, bytearray)
            ):
                raise _invalid_page("invalid result collection rows")
            if len(rows) != len(expected):
                raise _invalid_page("result page did not return its captured rows")
            for row, expected_row in zip(rows, expected, strict=True):
                if not isinstance(row, Mapping):
                    raise _invalid_page("invalid result row")
                if name in _IDENTITIES:
                    identity = row.get(_IDENTITIES[name])
                    if (
                        not isinstance(identity, str)
                        or not identity.strip()
                        or identity in identities[name]
                    ):
                        raise _invalid_page(
                            "result row identity is missing or repeated"
                        )
                    identities[name].add(identity)
                read_bytes += _match_row_bytes(row, expected_row)
                if read_bytes > limits.bytes:
                    raise _budget("result bytes")
                progress["result_bytes"] = read_bytes
                progress["result_records"] += 1
        if continuation is None:
            return records, {
                "result_pages": page_number,
                "result_records": count,
                "result_bytes": read_bytes,
            }
        offset = continuation
    raise _budget("result pages")


def _match_row_bytes(row: Row, expected: Row) -> int:
    try:
        if row == expected:
            encoded = compact_bytes(row)
            # JSON types must match as well. Python treats 0 and False as equal.
            if encoded == compact_bytes(expected):
                return len(encoded)
    except (TypeError, ValueError, RecursionError) as exc:
        raise _invalid_page("invalid result row encoding") from exc
    raise _invalid_page("result row differs from the capture")


def collect_drift_lookups(
    wiki_root: Path,
    paths: Iterable[str],
    *,
    rule: str,
    request: Collector,
    scope: str,
    page_size: int = 100,
    limits: LookupLimits = LookupLimits(),
    partition: LookupPartition | None = None,
) -> DriftLookups:
    """Collect required path and section evidence for the entire supplied scope."""
    if request.source != scope or request.origin != "lookup" or not request.applicable:
        raise ValueError("Lookup collector does not match the requested scope")
    if isinstance(paths, (str, bytes, Mapping)):
        raise ValueError("Lookup paths must be a collection of source paths")
    normalized: set[str] = set()
    for count, path in enumerate(paths, 1):
        if count * 2 > limits.selectors:
            raise _budget("selectors")
        normalized.add(_portable_supplied_path(path))
    selected = tuple(sorted(normalized))
    capture = capture_impact_lookup(
        wiki_root, selected, limits=limits, include_sections=True, compact_fallback=True, partition=partition
    )
    progress = partition.progress if partition else dict(capture.work)
    try:
        records, page_work = exhaust_lookup_pages(
            capture.page,
            snapshot=capture.snapshot,
            expected_records=capture.records,
            paths=selected,
            page_size=page_size,
            limits=limits,
            progress=progress,
        )
    except LookupBudgetError as exc:
        raise LookupBudgetError(exc.field, progress, capture.fallback) from exc
    observed = [row for rows in records.values() for row in rows]
    count = len(observed)
    if request.effective is not None and count > request.effective:
        raise LookupBudgetError("collector_records", progress, capture.fallback)
    evidence = lookup_evidence(
        rule,
        request,
        observed,
        {"total": count, "returned": count, "truncated": False},
        source=scope,
    )
    return DriftLookups(
        capture.snapshot,
        records,
        evidence,
        {**capture.work, **page_work},
        capture.fallback,
        partition.key if partition else None,
    )


def lookup_gap(
    rule: str,
    request: Collector,
    error: KnowledgeStorageError | KnowledgeArtifactError | SyncManifestError,
) -> Row:
    """Translate a typed lookup failure into an explicit F01 coverage gap."""
    if error.code == "storage-budget-exhausted":
        reason = f"Work budget exhausted ({error.field})"
        if isinstance(error, LookupBudgetError) and error.fallback:
            reason += f", fallback {error.fallback}"
        return request.row(
            rule, observed=None, emitted=0, reason=reason,
            recovery="Repeat the affected source lookup within budget and verify any uncovered sources",
        )
    return request.unavailable(
        rule,
        error.code or "lookup-integrity-invalid",
        "Run sync to record edited pages" if error.code == "storage-markdown-mismatch"
        else "Repeat the lookup on a verified wiki generation",
    )
