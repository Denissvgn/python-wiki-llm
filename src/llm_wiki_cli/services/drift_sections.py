"""Discover committed wiki sections for source-relative selectors on one endpoint."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Set
from dataclasses import dataclass, field
from pathlib import Path
import re

from llm_wiki_engine import knowledge_storage_access
from llm_wiki_engine.canonical_json import compact_bytes
from llm_wiki_engine.immutable import freeze
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_artifacts import (
    KnowledgeArtifactError,
    _decode_json_object,
    validate_surface_index_bytes,
)
from llm_wiki_engine.knowledge_governance import GOVERNANCE_FILENAME, parse_governance_ledger
from llm_wiki_engine.knowledge_model import _parse_bundle
from llm_wiki_engine.knowledge_packs import PACKED_SCHEMAS, open_knowledge_store
from llm_wiki_engine.knowledge_storage import (
    LOGICAL_SCHEMA,
    MAX_EXPANDED_BYTES,
    ROOT_FILENAME,
    KnowledgeStorageError,
    canonical_bytes,
    digest,
)
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.maintenance_projection import BINDING_KEY, validate_maintenance_binding
from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME
from llm_wiki_engine.maintenance_state import maintenance_state_hash
from llm_wiki_engine.manifest_storage import ManifestStoreReader
from llm_wiki_engine.section_ownership import observe_page_sections
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.sync_manifest import (
    MANIFEST_FILENAME, PRODUCER_BASIS_INCOMPATIBLE, SyncManifest, SyncManifestError,
)
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface_index import SURFACE_INDEX_FILENAME

from . import drift_lookups
from .change_selection import _safe_diff_path
from .documentation_queries import surface_page_records
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .governed_names import names_by_identity
from .drift_lookups import DriftLookups, LookupBudgetError, LookupLimits, LookupPartition, LookupSnapshot, Row
from .drift_section_budget import SectionBudget
from .drift_snapshots import DriftEndpoint
from .sync_analysis import SyncOwnershipError, _RecordedEntityPages, _recorded_entity_pages

# These are planning targets. The hard reader and join limits still apply
# to every partition, including an unusually large single source.
_PARTITION_SOURCES = 128
_PARTITION_PAGES = 320


@dataclass(frozen=True)
class ObservedSection:
    """One exact page/section coordinate. A governance UID belongs to the page."""

    source: str
    path: str
    locator: str
    uid: str | None
    heading_path: tuple[str, ...]
    page_locator: str
    page_kind: str
    retained: bool
    entity_name: str | None
    occurrence: int | None
    ownership: str


@dataclass(frozen=True)
class SectionDiscovery:
    """Only verified negative lookups appear in missing. Failed reads stay unknown."""

    sections: tuple[ObservedSection, ...]
    missing: tuple[str, ...]
    evidence: RuleFacts
    snapshot: LookupSnapshot | None
    fallback: str | None
    work: Mapping[str, int]
    exhausted: str | None = None
    completion: str | None = None
    continuation: SectionContinuation | None = None
    names: Mapping[str, Set[str]] = field(default_factory=dict)  # All names of each identity in the governance ledger.


def _wiki_root(endpoint: DriftEndpoint, wiki_dir: str) -> Path:
    root = endpoint.root
    prefix = "" if wiki_dir == "." else portable_path_key(wiki_dir) + "/"
    if any(portable_path_key(path).startswith(prefix) for path in (*endpoint.links, *endpoint.submodules)):
        raise KnowledgeStorageError("wiki", "link or submodule inside endpoint wiki", code="storage-unsafe-path")
    wiki = root if wiki_dir == "." else locate_exact_repository_path(root, _safe_diff_path(wiki_dir))
    if wiki is None or not wiki.is_dir():
        raise KnowledgeStorageError("wiki", "missing endpoint wiki", code="storage-missing")
    return wiki


def _bound(session: StorageReadSession, path: str, expected: str) -> bytes:
    raw = session.read(path, MAX_EXPANDED_BYTES)
    if digest(raw) != expected:
        raise KnowledgeStorageError(path, "lookup generation changed", code="storage-mixed-generation")
    return raw


def _check_budget(work: dict[str, int], field: str, count: int, maximum: int) -> None:
    if work[field] + count > maximum:
        dimension = "records" if field == "records_read" else field
        work[dimension + "_denied"] = count
        raise drift_lookups.LookupBudgetError(dimension)
    work[field] += count


_JSON_TOKENS = re.compile(rb'"(?:[^"\\]++|\\.)*+"|[{}\[\]:,]')
_MAPPINGS = {"sources", "page_source_mappings", "evidence_baselines", "tombstones"}


def _owner_count(raw: bytes, fields: set[str] | None = None) -> int:
    """Preflight canonical owner maps and arrays without constructing their values.

    A catalog field is a single object. Inline fields are immediate children
    of the root. The strict decoder and final cardinality check remain required.
    """
    selected = {b'"' + name.encode() + b'"' for name in fields or ()}
    depth = count = 0
    active = array = False
    for token in _JSON_TOKENS.finditer(raw):
        symbol = raw[token.start()]
        if symbol == ord('"'):
            if depth == 1 and fields:
                active = token.group() in selected
        elif symbol in b"[{":
            if depth == 2 and active and symbol == ord("{") and array:
                count += 1
            if depth == 1:
                array = symbol == ord("[")
            depth += 1
        elif symbol in b"]}":
            depth -= 1
        elif symbol == ord(":") and ((depth == 1 and fields is None)
                                    or (depth == 2 and active and not array)):
            count += 1
    return count


def _verify_owner_root(
    session: StorageReadSession, manifest: SyncManifest, root: bytes, payload: Row,
    limits: LookupLimits, work: dict[str, int], decoded: int,
) -> None:
    """Validate evaluated ownership even when no source selection follows."""
    schema = payload["schema_version"]
    if schema == LOGICAL_SCHEMA:
        bundle = payload["bundle"]
        extensions = payload.get("extensions", {})
        binding = extensions.get(BINDING_KEY)
        if BINDING_KEY in extensions:
            _check_budget(work, "records_read", 1, limits.records)
            binding = validate_maintenance_binding(binding)
    else:
        # Dispatch, physical root parsing, and both passes over the embedded
        # logical root in the packed format. No data object has been read yet.
        nested = len(canonical_bytes(payload["store"])) if schema in PACKED_SCHEMAS else 0
        _check_budget(work, "decoded_bytes", 2 * (len(root) + nested), min(decoded, limits.bytes))
        expansion = limits.expanded_bytes - work["expanded_bytes"]
        if expansion <= 0:
            raise LookupBudgetError("expanded_bytes")
        reader = open_knowledge_store(
            root, session.read, read_range=session.read_range, meter_indexes=True,
            max_bytes=len(root) + min(decoded, limits.bytes) - work["decoded_bytes"],
            max_expanded_bytes=expansion, max_selected_records=limits.records - work["records_read"],
        )
        bundle = reader.root["bundle"]
        try:
            selection = reader._select_payload(
                ["extension:" + BINDING_KEY], max_records=1, collections=("extensions",),
            )
        finally:
            work["decoded_bytes"] += reader.bytes_read - len(root)
            work["expanded_bytes"] += reader.expanded_bytes
            work["records_read"] += reader.selected_record_count
        rows = selection["records"]["extensions"]
        if not selection["lookup_complete"] or len(rows) > 1:
            raise ValueError("Ambiguous maintenance binding")
        binding = validate_maintenance_binding(rows[0]["value"]) if rows else None
    knowledge_storage_access.verify_bundle_commitments(
        root, _parse_bundle(bundle, "bundle"), manifest.artifact_hashes,
    )
    state = manifest.maintenance_state
    if ((state is None) != (binding is None)
            or (binding is not None and state is not None and (
                binding["adoption_id"] != state["adoption_id"]
                or binding["state_hash"] != maintenance_state_hash(state)))):
        raise KnowledgeStorageError("maintenance", "unbound store", code="storage-mixed-generation")


def _owners(
    session: StorageReadSession, limits: LookupLimits, work: dict[str, int], decoded: int,
) -> tuple[SyncManifest, Mapping[str, Row], dict[str, str], dict[str, set[str]], LookupSnapshot, Mapping[str, Row], str]:
    """Bind the independent owner roster to the generation paged by the lookup."""
    def before_decode(name: str, content: bytes) -> None:
        _check_budget(work, "decoded_bytes", len(content), min(decoded, limits.bytes))
        if name in _MAPPINGS:
            _check_budget(work, "records_read", _owner_count(content), limits.records)

    def reserve_expansion(size: int) -> None:
        _check_budget(work, "expanded_bytes", size, limits.expanded_bytes)

    raw = session.read(MANIFEST_FILENAME, MAX_EXPANDED_BYTES)
    manifest_hash = digest(raw)
    before_decode("manifest", raw)
    _check_budget(work, "records_read", _owner_count(raw, _MAPPINGS), limits.records)
    payload = _decode_json_object(raw, "manifest")
    if payload.get("version") in {6, 8}:
        reader = ManifestStoreReader(payload, session.read, before_decode=before_decode,
                                     charge_expansion=reserve_expansion)
        manifest = SyncManifest.from_payload(reader.materialize())
        manifest.storage_version = payload["version"]
        manifest.storage_objects = reader.objects
    else:
        manifest = SyncManifest.from_payload(payload)
    marker = manifest.artifact_hashes
    if marker is None:
        raise KnowledgeStorageError("manifest", "unbound lookup", code="storage-mixed-generation")
    snapshot = LookupSnapshot(marker.knowledge_index_hash, manifest_hash, marker.surface_index_hash)
    adoption = knowledge_storage_access._captured_adoption_marker(session, before_decode=before_decode)
    state = manifest.maintenance_state
    if ((adoption is None) != (state is None)
            or (adoption is None) != (marker.maintenance_adoption_hash is None)
            or (adoption is not None and state is not None
                and (adoption["adoption_id"] != state["adoption_id"]
                     or digest(session.observations[ADOPTION_FILENAME].content) != marker.maintenance_adoption_hash))):
        raise KnowledgeStorageError("maintenance", "unbound adoption", code="storage-mixed-generation")
    root = _bound(session, ROOT_FILENAME, marker.knowledge_index_hash)
    before_decode("root", root)
    root_payload = _decode_json_object(root, "root")
    schema = root_payload["schema_version"]
    surface_bytes = _bound(session, SURFACE_INDEX_FILENAME, marker.surface_index_hash)
    before_decode("surface", surface_bytes)
    _check_budget(work, "records_read", _owner_count(surface_bytes, {"pages", "flows"}), limits.records)
    surface = validate_surface_index_bytes(surface_bytes)
    pages = surface_page_records(surface)
    expected = (len(pages) + len(surface["flows"]) + len(manifest.page_source_mappings)
                + len(manifest.sources) + len(manifest.evidence_baselines) + len(manifest.tombstones))
    uids, names = {}, {}
    if marker.governance_hash is not None:
        ledger = _bound(session, GOVERNANCE_FILENAME, marker.governance_hash)
        before_decode("governance", ledger)
        _check_budget(work, "records_read", _owner_count(ledger, {"concepts"}), limits.records)
        governance = parse_governance_ledger(_decode_json_object(ledger, "governance"))
        allocations, names = governance.concepts, names_by_identity(governance)
        expected += len(allocations)
        uids = {allocation.locator: uid for uid, allocation in allocations.items()}
        if len(uids) != len(allocations):
            raise ValueError("Ambiguous governance identity")
    if work["records_read"] != expected:
        raise ValueError("Owner cardinality differs from its preflight")
    work["metadata_expanded_bytes"] = work["expanded_bytes"]
    _verify_owner_root(session, manifest, root, root_payload, limits, work, decoded)
    drift_lookups.check_absent_authorities(session)
    by_path = {page["canonical_path"]: page for page in pages}
    if len({portable_path_key(path) for path in by_path}) != len(pages):
        raise ValueError("Ambiguous canonical page")
    for source, info in manifest.sources.items():
        path = f"modules/{info['module_page']}.md"
        if manifest.page_source_mappings[path].source_path != source or by_path[path]["source_path"] != source:
            raise ValueError("Missing or incompatible module owner")
    flows = {flow["id"]: flow for flow in surface["flows"]}
    if len(flows) != len(surface["flows"]):
        raise ValueError("Ambiguous recorded flow entry point")
    return manifest, by_path, uids, names, snapshot, flows, schema


def _identity(endpoint: DriftEndpoint) -> str:
    # The accepted profile commits the policy SHA and digest. A local
    # inspection without a Git endpoint cannot share its identity.
    return digest(compact_bytes([
        "section-owners/v1", getattr(endpoint, "sha", None), getattr(endpoint, "profile", None),
        dict(getattr(endpoint, "helpers", {})),
    ]))


@dataclass(frozen=True)
class _Owners:
    identity: str
    snapshot: LookupSnapshot
    manifest: SyncManifest
    pages: Mapping[str, Row]
    uids: Mapping[str, str]
    names: Mapping[str, Set[str]]
    flows: Mapping[str, Row]
    entities: _RecordedEntityPages
    budget: SectionBudget
    schema: str


def _load_owners(endpoint: DriftEndpoint, budget: SectionBudget) -> _Owners:
    session = budget.session
    limits, decoded = budget.begin()
    part = {"records_read": 0, "expanded_bytes": 0, "decoded_bytes": 0}
    try:
        with session.phase():
            manifest, pages, uids, names, snapshot, flows, schema = _owners(session, limits, part, decoded)
    except KnowledgeStorageError as exc:
        if exc.code != "storage-budget-exhausted":
            raise
        # A full read must expand these same catalog fields.
        skipped = "skipped-expanded-limit" if exc.field == "expanded_bytes" else None
        raise LookupBudgetError(budget.dimension(exc.field, limits), fallback=skipped) from exc
    finally:
        part["metadata_decoded_bytes"] = part["decoded_bytes"]
        part.setdefault("metadata_expanded_bytes", part["expanded_bytes"])
        budget.account(part)
    budget.work["owner_records"] = part["records_read"]
    budget.work["owner_expanded_bytes"] = part["expanded_bytes"]
    budget.recheck(owner=True)
    drift_lookups.check_absent_authorities(session)
    return _Owners(_identity(endpoint), snapshot, manifest, freeze(pages), freeze(uids), names,
                   freeze(flows), _recorded_entity_pages(manifest), budget, schema)


@dataclass(frozen=True)
class RecordedOwnership:
    modules: frozenset[str]
    sources: Mapping[str, str]
    manifest_hash: str
    flow_entries: Mapping[str, tuple[str, str, str]]
    _verified: _Owners | None = field(default=None, compare=False, repr=False)

    @property
    def flows(self) -> Mapping[str, Row]:
        """Committed surface rows by entry ID, including unbound observations."""
        return self._verified.flows if self._verified else {}

    @property
    def manifest(self) -> SyncManifest | None:
        """Rendering must consume the same verified metadata as section discovery."""
        return self._verified.manifest if self._verified else None

    @property
    def managed(self) -> Mapping[str, str]:
        """Flow and workflow pages with their source. A sync never writes one without a source."""
        pages = self._verified.pages if self._verified else {}
        return freeze({path: page["source_path"] for path, page in pages.items()
                       if page["kind"] in ("flows", "workflows") and page["source_path"]})

    def source_at(self, path: str) -> str | None:
        return self.sources.get(portable_path_key(path))

    def occupants(self, paths: Iterable[str]) -> set[str]:
        """Find the prior owners of proposed destinations, including tombstones."""
        return {source for path in paths if (source := self.source_at(path))}


@dataclass(frozen=True)
class OwnerFailure:
    """Keep the original failed charge instead of retrying an unavailable basis."""

    field: str
    code: str
    fallback: str | None
    work: Mapping[str, int]


def read_recorded_ownership(
    endpoint: DriftEndpoint, wiki_dir: str, *, limits: LookupLimits = LookupLimits(),
    on_failure: Callable[[OwnerFailure], None] | None = None,
) -> RecordedOwnership | None:
    """Use only the accepted base to seed empty-module retention.

    The caller must reconcile this hash with discovery before relying on
    those destinations. A missing hash supplies no evidence of absence.
    """
    budget = None
    try:
        budget = SectionBudget(_wiki_root(endpoint, wiki_dir), limits)
        verified = _load_owners(endpoint, budget)
        manifest, pages = verified.manifest, verified.pages
        sources = {portable_path_key(path): page["source_path"] for path, page in pages.items()
                   if page["kind"] in ("flows", "workflows") and page["source_path"]}
        for path, owner in manifest.page_source_mappings.items():
            page = pages[path]
            if page["source_path"] != owner.source_path and not (
                path in manifest.tombstones and page["source_path"] is None
            ):
                raise ValueError("Inconsistent page ownership")
            sources[portable_path_key(path)] = owner.source_path
        entries = {}
        for path, page in pages.items():
            if page["kind"] == "flows" and (flow := verified.flows.get(page["id"])):
                entry = flow["entry_point"]
                if entry["source_path"] and entry["symbol"]:
                    entries[path] = (entry["source_path"], entry["symbol"], flow["category"])
        # A sync goes on to describe a file that has lost all symbols. One that
        # was gone counts as new when it comes back.
        return RecordedOwnership(frozenset(manifest.sources), freeze(sources), verified.snapshot.manifest_hash,
                                 freeze(entries), verified)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError) as exc:
        if on_failure:
            on_failure(OwnerFailure(
                getattr(exc, "field", "owners"), getattr(exc, "code", "storage-invalid"),
                getattr(exc, "fallback", None), freeze(budget.work) if budget else {},
            ))
        return None


def _consistent_owner(
    manifest: SyncManifest, page: Row, source: str, concept: Row | None,
    uid: str | None, derived: list[str], fallback: str | None,
) -> bool:
    path = page["canonical_path"]
    if page["source_path"] != source and not (path in manifest.tombstones and page["source_path"] is None):
        return False
    structural = page["kind"] in ("modules", "entities")
    if structural and path not in manifest.page_source_mappings:
        return False
    # Flat full queries can return a source-attributed flow from the
    # surface alone. Its section owner and identity still have to match.
    if concept is None:
        return fallback is not None and not structural and not derived
    if structural:
        basis = (manifest.tombstones[path].last_valid_basis if path in manifest.tombstones
                 else manifest.evidence_baselines[path].basis)
        if concept["source_path"] != (basis.source_path if basis else None):
            return False
    return (
        concept["canonical_path"] == path and concept["page_kind"] == page["kind"]
        and concept["page_id"] == page["id"] and concept["mcp_uri"] == page["mcp_uri"]
        and concept.get("uid") == uid and concept["source_path"] in (None, source)
        and derived == ([source] if concept["source_path"] else [])
    )


def _join(
    session: StorageReadSession, result: DriftLookups, selected: set[str],
    limits: LookupLimits, work: dict[str, int], owners: _Owners, decoded: int,
) -> tuple[list[ObservedSection], list[str]]:
    manifest, pages, uids = owners.manifest, owners.pages, owners.uids
    records = result.records
    mappings = manifest.page_source_mappings
    retained = manifest.tombstones
    expected = {path: page for path, page in pages.items() if page["source_path"] in selected}
    returned = {row["canonical_path"]: row for row in records["pages"]}
    if returned != expected or len(returned) != len(records["pages"]):
        raise ValueError("Missing or incompatible surface page")
    # Retained pages may have no live surface source. Their last recorded
    # coordinate is still required, even when the file itself disappeared.
    for path, owner in mappings.items():
        if owner.source_path in selected:
            expected[path] = pages[path]
    locators = {page["mcp_uri"] for page in expected.values()}
    concepts = {row["locator"]: row for row in records["concepts"]}
    if len(concepts) != len(records["concepts"]) or concepts.keys() - locators:
        raise ValueError("Unexpected concept owner")
    relationships: dict[str, list[str]] = defaultdict(list)
    for row in records["relationships"]:
        if (row["kind"] != "derived_from" or row["from"] not in concepts
                or row["resolution"] != "resolved" or row["origin"] != "extracted"
                or row["target"]["target_class"] != "source"):
            raise ValueError("Invalid source relationship")
        relationships[row["from"]].append(row["target"]["source_path"])
    sections: dict[str, list[Row]] = defaultdict(list)
    for row in records["sections"]:
        if row["page_locator"] not in locators:
            raise ValueError("Unknown section owner")
        sections[row["page_locator"]].append(row)

    found: list[ObservedSection] = []
    issues: list[str] = []
    if retained.keys() - mappings.keys():
        issues.append("Retained pages lack source provenance")
    for path, page in sorted(expected.items()):
        locator = page["mcp_uri"]
        kind = page["kind"]
        concept = concepts.get(locator)
        mapping = mappings.get(path)
        source = mapping.source_path if mapping else page["source_path"]
        former = retained.get(path)
        if (concept is None and former is not None and former.unknown_reason == PRODUCER_BASIS_INCOMPATIBLE
                and page["source_path"] is None and not relationships[locator]):
            # Another version of the generator cannot vouch for the source of
            # a former page. The index records none, and nothing depends on it.
            continue
        if source not in selected or (uids and locator not in uids) or not _consistent_owner(
            manifest, page, source, concept, uids.get(locator), relationships[locator], result.fallback,
        ):
            issues.append(f"Inconsistent source identity for {path}")
            continue
        if mapping is not None and path not in retained:
            if mapping.entity_name is not None and mapping.occurrence is not None:
                try:
                    recorded = owners.entities.resolve((source, mapping.entity_name, mapping.occurrence))
                except SyncOwnershipError:
                    recorded = None
            else:
                recorded = manifest.sources[source].get("module_page")
            if recorded != page["id"]:
                issues.append(f"Ambiguous source coordinate for {path}")
                continue
        # A committed page hash alone does not establish that its persisted
        # section list is exhaustive. Recompute the coordinates on these bytes.
        content = session.observations[path].content
        _check_budget(work, "decoded_bytes", len(content), min(decoded, limits.bytes))
        markdown = decode_markdown_bytes(content)
        observed = observe_page_sections(markdown, locator, kind).sections
        _check_budget(work, "records_read", len(observed), limits.records)
        work["join_records"] = work.get("join_records", 0) + len(observed)
        actual = [{**item.to_payload(), "canonical_path": path} for item in observed]
        captured = sorted(sections[locator], key=lambda row: row["ordinal"])
        if not actual or compact_bytes(actual) != compact_bytes(captured):
            issues.append(f"Incomplete section locators for {path}")
            continue
        found.extend(ObservedSection(
            source, path, item.locator, uids.get(locator), item.heading_path, locator, kind,
            path in retained, mapping.entity_name if mapping else None,
            mapping.occurrence if mapping else None, item.ownership.value,
        ) for item in observed)
    return found, issues


@dataclass(frozen=True)
class SectionContinuation:
    """Single-use, in-process cursor. Never accept serialized state as evidence."""

    binding: str
    offset: int
    _run: _SectionRun = field(repr=False)


def _binding(
    endpoint: DriftEndpoint, paths: tuple[str, ...], wiki: Path, scope: str, rule: str,
    limits: LookupLimits, owners: _Owners,
) -> str:
    if (owners.identity != _identity(endpoint) or owners.budget.session.root != wiki
            or owners.budget.limits != limits):
        raise KnowledgeStorageError("owners", "different lookup basis", code="storage-mixed-generation")
    return digest(compact_bytes([
        "section-join/v1", owners.identity, vars(owners.snapshot), scope, rule, paths,
        vars(limits), _PARTITION_SOURCES, _PARTITION_PAGES,
    ]))


def _partition_ends(paths: tuple[str, ...], owners: _Owners, flat: bool) -> tuple[int, ...]:
    """Partition ordered selectors before loading any source relationships."""
    if flat:
        return (len(paths),)
    counts = Counter(page["source_path"] for page in owners.pages.values())
    counts.update(owner.source_path for path, owner in owners.manifest.page_source_mappings.items()
                  if owners.pages[path]["source_path"] is None)
    ends = []
    start = pages = 0
    for i, path in enumerate(paths):
        if i > start and (i - start >= _PARTITION_SOURCES or pages + counts[path] > _PARTITION_PAGES):
            ends.append(i)
            start, pages = i, 0
        pages += counts[path]
    return (*ends, len(paths))


class _SectionRun:
    """Advance the source selector cursor only after its whole join succeeds."""

    def __init__(
        self, owners: _Owners, budget: SectionBudget, paths: tuple[str, ...], binding: str,
    ):
        self.owners = owners
        self.budget = budget
        self.paths = paths
        self.binding = self.chain = binding
        self.flat = owners.schema == LOGICAL_SCHEMA
        self.ends = _partition_ends(paths, owners, self.flat)
        self.offset = 0
        self.accepted = 0
        self.found: list[ObservedSection] = []
        self.issues: list[str] = []
        self.fallback: str | None = None
        self.pending: SectionContinuation | None = None

    def advance(self, rule: str, request: Collector, page_size: int) -> None:
        budget = self.budget
        number = budget.work["partitions"]
        end = self.ends[number]
        if (self.ends[number - 1] if number else 0) != self.offset or not self.offset < end <= len(self.paths):
            raise ValueError("Invalid source partition")
        selectors = self.paths[self.offset:end]
        key = digest(compact_bytes([self.chain, number, self.offset, end, selectors]))
        limits, decoded = budget.begin(flat=self.flat)
        partition = LookupPartition(key, budget.session, self.owners.snapshot,
                                    tuple(self.owners.pages.values()), decoded,
                                    self.owners.schema, self.owners.manifest)
        part: dict[str, int] = {}
        budget.work["attempts"] += 1
        try:
            result = drift_lookups.collect_drift_lookups(
                budget.session.root, selectors, rule=rule, request=request, scope=request.source,
                page_size=page_size, limits=limits, partition=partition,
            )
            if (not isinstance(result, DriftLookups) or result.snapshot != self.owners.snapshot
                    or result.partition != key):
                raise ValueError("Missing or stale partition")
            part = dict(result.work)
            self.fallback = result.fallback
            count = sum(len(rows) for rows in result.records.values())
            if (part["result_records"] != count or count > limits.records
                    or result.evidence != request.row(rule, observed=count, emitted=count)):
                raise ValueError("Incomplete lookup response")
            selected = set(selectors)
            found, issues = _join(budget.session, result, selected, limits, part, self.owners, decoded)
            mapped = {item.source for item in found}
            rows = result.records["paths"]
            if (len(rows) != len(selectors) or {row["path"] for row in rows} != selected
                    or any(row["mapped"] is not (row["path"] in mapped) for row in rows)):
                issues.append("Incomplete source mapping")
            joined = compact_bytes([vars(item) for item in found])
            if len(joined) > budget.window:
                raise LookupBudgetError("memory_bytes")
            self.chain = digest(compact_bytes([key, count, digest(joined), sorted(mapped)]))
            self.accepted += count
            self.found.extend(found)
            self.issues.extend(issues)
            budget.work["joined_bytes"] += len(joined)
            budget.work["partitions"] += 1
            self.offset = end
        except LookupBudgetError as exc:
            if not part:
                part = dict(exc.work)
                self.fallback = exc.fallback
            dimension = budget.dimension(exc.field, limits)
            # Only the working window is splittable. Retained evidence is
            # admitted by begin() and rechecked by finish(), outside this retry.
            if not self.flat and end - self.offset > 1 and dimension in {
                "records", "result_records", "bytes", "decoded_bytes",
                "expanded_bytes", "slice_expanded_bytes", "result_bytes", "memory_bytes",
            }:
                # Retry only smaller, disjoint source windows. The failed
                # attempt is still charged by finally, including any result
                # pages read before the join exceeded its allowance.
                middle = (self.offset + end) // 2
                self.ends = (*self.ends[:number], middle, *self.ends[number:])
                return
            raise LookupBudgetError(dimension) from exc
        finally:
            budget.account(part or partition.progress)

    def finish(self, rule: str, request: Collector) -> SectionDiscovery:
        work = self.budget.work
        if (self.offset != len(self.paths) or work["partitions"] != len(self.ends)
                or len({s.locator for s in self.found}) != len(self.found)):
            raise ValueError("Incomplete or overlapping section partitions")
        self.budget.recheck()
        session = self.budget.session
        drift_lookups.check_absent_authorities(session)
        mapped = {item.source for item in self.found}
        missing = () if self.issues else tuple(path for path in self.paths if path not in mapped)
        count = self.accepted
        row = request.row(
            rule, observed=None, emitted=len(self.found), reason=self.issues[0],
            recovery="Verify source ownership and regenerate the section index",
        ) if self.issues else request.row(rule, observed=count, emitted=count)
        facts = RuleFacts(rule, "v1", (request,), (row,), limitations=tuple(self.issues))
        stamp = digest(compact_bytes([self.binding, self.chain, self.offset, missing])) if not self.issues else None
        self.budget.check_time()
        return SectionDiscovery(tuple(self.found), missing, facts, self.owners.snapshot, self.fallback,
                                freeze(work), completion=stamp, names=self.owners.names)


def discover_sections(
    endpoint: DriftEndpoint, paths: Iterable[str], *, wiki_dir: str, scope: str,
    rule: str = "section-lookup", page_size: int = 100, limits: LookupLimits = LookupLimits(),
    recorded: RecordedOwnership | OwnerFailure | None = None, pause_after: int | None = None,
    continuation: SectionContinuation | None = None,
) -> SectionDiscovery:
    """Read only the endpoint's repository-relative wiki. Selectors are source-relative.

    A caller may yield between source partitions, within the lifetime of the
    open endpoint. Delivery page size never changes partition ownership.
    """
    request = Collector("lookup", scope, limits.total_records, limits.total_records)
    run = None
    work: dict[str, int] = {}
    fallback = exhausted = None
    try:
        if isinstance(paths, (str, bytes, Mapping)):
            raise ValueError("Expected source path collection")
        if pause_after is not None and (type(pause_after) is not int or pause_after < 1):
            raise ValueError("Expected a positive number of partitions")
        selected: set[str] = set()
        for index, path in enumerate(paths, 1):
            if index * 2 > limits.selectors:
                raise LookupBudgetError("selectors")
            selected.add(_safe_diff_path(path))
        ordered = tuple(sorted(selected))
        if isinstance(recorded, OwnerFailure) and (ordered or recorded.field != "wiki"):
            work = dict(recorded.work)
            if recorded.code == "storage-budget-exhausted":
                raise LookupBudgetError(recorded.field, work, recorded.fallback)
            raise KnowledgeStorageError(recorded.field, "ownership read failed", code=recorded.code)
        try:
            wiki = _wiki_root(endpoint, wiki_dir)
        except KnowledgeStorageError as exc:
            if ordered or continuation or exc.code != "storage-missing":
                raise
            wiki = None
        if not ordered and continuation is None:
            # There are no selectors, but a present wiki can still supply an
            # ownership roster to history, retention or view consumers.
            if wiki is not None:
                if isinstance(recorded, RecordedOwnership) and recorded._verified:
                    _binding(endpoint, (), wiki, scope, rule, limits, recorded._verified)
                    budget = recorded._verified.budget.fork()
                    work = budget.work
                    budget.recheck()
                    drift_lookups.check_absent_authorities(budget.session)
                else:
                    budget = SectionBudget(wiki, limits)
                    work = budget.work
                    _load_owners(endpoint, budget)
            request = Collector("lookup", scope, applicable=False)
            row = request.row(rule, observed=0, emitted=0, reason="No affected source paths")
            return SectionDiscovery((), (), RuleFacts(rule, "v1", (request,), (row,)), None, None, freeze(work))
        if wiki is None or isinstance(recorded, OwnerFailure):
            raise ValueError("Missing wiki basis")
        if continuation is not None:
            pending = continuation._run
            if (continuation is not pending.pending or recorded is not None
                    or continuation.binding != pending.chain or continuation.offset != pending.offset
                    or pending.binding != _binding(endpoint, ordered, wiki, scope, rule, limits, pending.owners)):
                raise ValueError("Stale section continuation")
            pending.pending = None
            run = pending
        else:
            if recorded is None:
                budget = SectionBudget(wiki, limits)
                work = budget.work
                owners = _load_owners(endpoint, budget)
            else:
                verified = recorded._verified
                if verified is None or verified.snapshot.manifest_hash != recorded.manifest_hash:
                    raise ValueError("Unbound owner roster")
                owners = verified
                budget = owners.budget.fork()
            binding = _binding(endpoint, ordered, wiki, scope, rule, limits, owners)
            run = _SectionRun(owners, budget, ordered, binding)
        work = run.budget.work
        initial = work["partitions"]
        while run.offset < len(ordered):
            if work["partitions"] - initial == pause_after:
                run.pending = SectionContinuation(run.chain, run.offset, run)
                row = request.exhausted(rule, emitted=0, continuation=run.chain)
                facts = RuleFacts(rule, "v1", (request,), (row,), limitations=("Section lookup interrupted",))
                return SectionDiscovery((), (), facts, None, run.fallback, freeze(work), continuation=run.pending)
            run.advance(rule, request, page_size)
        return run.finish(rule, request)
    except (KnowledgeStorageError, KnowledgeArtifactError, SyncManifestError) as exc:
        if exc.code == "storage-budget-exhausted":
            fallback = run.fallback if run else getattr(exc, "fallback", None)
            error = LookupBudgetError(exc.field, work, fallback)
            work = dict(error.work)
            exhausted = error.field
            gap = dict(drift_lookups.lookup_gap(rule, request, error))
        else:
            gap = dict(drift_lookups.lookup_gap(rule, request, exc))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError, IndexError):
        gap = request.unavailable(rule, "Invalid section lookup", "Verify the endpoint wiki and its source mappings")
    facts = RuleFacts(rule, "v1", (request,), (gap,), limitations=(gap["reason"],))
    return SectionDiscovery((), (), facts, None, fallback, freeze(work), exhausted)
