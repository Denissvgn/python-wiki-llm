"""Discover committed wiki sections for source-relative selectors on one endpoint."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from llm_wiki_engine.canonical_json import compact_bytes
from llm_wiki_engine.immutable import freeze
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_artifacts import (
    KnowledgeArtifactError,
    _decode_json_object,
    validate_surface_index_bytes,
)
from llm_wiki_engine.knowledge_governance import GOVERNANCE_FILENAME, parse_governance_ledger
from llm_wiki_engine.knowledge_storage import (
    MAX_EXPANDED_BYTES,
    MAX_OBJECT_BYTES,
    ROOT_FILENAME,
    KnowledgeStorageError,
    digest,
)
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.section_ownership import observe_page_sections
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME, SyncManifest, SyncManifestError
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface_index import SURFACE_INDEX_FILENAME

from . import drift_lookups
from .change_selection import _safe_diff_path
from .documentation_queries import surface_page_records
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_lookups import DriftLookups, LookupLimits, LookupSnapshot, Row
from .drift_snapshots import DriftEndpoint
from .sync_analysis import SyncOwnershipError, _recorded_entity_pages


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


def _wiki_root(endpoint: DriftEndpoint, wiki_dir: str) -> Path:
    root = endpoint.root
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


def _owners(
    session: StorageReadSession, limits: LookupLimits, work: dict[str, int],
    snapshot: LookupSnapshot | None = None,
) -> tuple[SyncManifest, Mapping[str, Row], dict[str, str], str, Mapping[str, Row]]:
    """Bind the independent owner roster to the generation paged by the lookup."""
    raw = session.read(MANIFEST_FILENAME, MAX_EXPANDED_BYTES)
    manifest_hash = digest(raw)
    payload = _decode_json_object(raw, "manifest")
    expansion = sum(row["expanded_bytes"] for row in payload.get("catalogs", {}).values())
    _check_budget(work, "expanded_bytes", expansion, limits.expanded_bytes)
    manifest = SyncManifest.from_payload(payload, object_reader=session.read)
    marker = manifest.artifact_hashes
    if marker is None or (snapshot is not None and snapshot != LookupSnapshot(
        marker.knowledge_index_hash, manifest_hash, marker.surface_index_hash,
    )):
        raise KnowledgeStorageError("manifest", "unbound lookup", code="storage-mixed-generation")
    _bound(session, ROOT_FILENAME, marker.knowledge_index_hash)
    surface = validate_surface_index_bytes(_bound(session, SURFACE_INDEX_FILENAME, marker.surface_index_hash))
    pages = surface_page_records(surface)
    _check_budget(work, "records_read", len(pages) + len(surface["flows"]) + len(manifest.page_source_mappings)
                  + len(manifest.sources) + len(manifest.evidence_baselines)
                  + len(manifest.tombstones), limits.records)
    uids = {}
    if marker.governance_hash is not None:
        ledger = _bound(session, GOVERNANCE_FILENAME, marker.governance_hash)
        allocations = parse_governance_ledger(_decode_json_object(ledger, "governance")).concepts
        _check_budget(work, "records_read", len(allocations), limits.records)
        uids = {allocation.locator: uid for uid, allocation in allocations.items()}
        if len(uids) != len(allocations):
            raise ValueError("Ambiguous governance identity")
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
    return manifest, by_path, uids, manifest_hash, flows


@dataclass(frozen=True)
class RecordedOwnership:
    modules: frozenset[str]
    sources: Mapping[str, str]
    manifest_hash: str
    flow_entries: Mapping[str, tuple[str, str, str]]

    def source_at(self, path: str) -> str | None:
        return self.sources.get(portable_path_key(path))

    def occupants(self, paths: Iterable[str]) -> set[str]:
        """Find the prior owners of proposed destinations, including tombstones."""
        return {source for path in paths if (source := self.source_at(path))}


def read_recorded_ownership(
    endpoint: DriftEndpoint, wiki_dir: str, *, limits: LookupLimits = LookupLimits(),
) -> RecordedOwnership | None:
    """Use only the accepted base to seed empty-module retention.

    The caller must reconcile this hash with discovery before relying on
    those destinations. A missing hash supplies no evidence of absence.
    """
    try:
        session = StorageReadSession(_wiki_root(endpoint, wiki_dir), max_bytes=limits.bytes)
        with session.phase():
            manifest, pages, _, stamp, flows = _owners(session, limits, {"records_read": 0, "expanded_bytes": 0})
        session.recheck()
        retained = set()
        sources = {portable_path_key(path): page["source_path"] for path, page in pages.items()
                   if page["kind"] in ("flows", "workflows") and page["source_path"]}
        for path, owner in manifest.page_source_mappings.items():
            page = pages[path]
            if page["source_path"] != owner.source_path and not (
                path in manifest.tombstones and page["source_path"] is None
            ):
                return None
            sources[portable_path_key(path)] = owner.source_path
            if owner.scope == "module":
                retained.add(owner.source_path)
        entries = {}
        for path, page in pages.items():
            if page["kind"] == "flows" and (flow := flows.get(page["id"])):
                entry = flow["entry_point"]
                if entry["source_path"] and entry["symbol"]:
                    entries[path] = (entry["source_path"], entry["symbol"], flow["category"])
        return RecordedOwnership(frozenset(retained), freeze(sources), stamp, freeze(entries))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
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
    limits: LookupLimits, work: dict[str, int],
) -> tuple[list[ObservedSection], list[str]]:
    manifest, pages, uids, _, _ = _owners(session, limits, work, result.snapshot)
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

    entity_pages = _recorded_entity_pages(manifest)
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
        if source not in selected or (uids and locator not in uids) or not _consistent_owner(
            manifest, page, source, concept, uids.get(locator), relationships[locator], result.fallback,
        ):
            issues.append(f"Inconsistent source identity for {path}")
            continue
        if mapping is not None and path not in retained:
            if mapping.entity_name is not None and mapping.occurrence is not None:
                try:
                    recorded = entity_pages.resolve((source, mapping.entity_name, mapping.occurrence))
                except SyncOwnershipError:
                    recorded = None
            else:
                recorded = manifest.sources[source].get("module_page")
            if recorded != page["id"]:
                issues.append(f"Ambiguous source coordinate for {path}")
                continue
        # A committed page hash alone does not establish that its persisted
        # section list is exhaustive. Recompute the coordinates on these bytes.
        markdown = decode_markdown_bytes(session.read(path, MAX_OBJECT_BYTES))
        observed = observe_page_sections(markdown, locator, kind).sections
        _check_budget(work, "records_read", len(observed), limits.records)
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


def discover_sections(
    endpoint: DriftEndpoint, paths: Iterable[str], *, wiki_dir: str, scope: str,
    rule: str = "section-lookup", page_size: int = 100, limits: LookupLimits = LookupLimits(),
) -> SectionDiscovery:
    """Read only the endpoint's repository-relative wiki. Selectors are source-relative."""
    request = Collector("lookup", scope, limits.records, limits.records)
    work: dict[str, int] = {}
    fallback = exhausted = None
    try:
        if isinstance(paths, (str, bytes, Mapping)):
            raise ValueError("Expected source path collection")
        selected: set[str] = set()
        for index, path in enumerate(paths, 1):
            if index * 2 > limits.selectors:
                raise drift_lookups.LookupBudgetError("selectors")
            selected.add(_safe_diff_path(path))
        if not selected:
            request = Collector("lookup", scope, applicable=False)
            row = request.row(rule, observed=0, emitted=0, reason="No affected source paths")
            return SectionDiscovery((), (), RuleFacts(rule, "v1", (request,), (row,)), None, None, {})
        wiki = _wiki_root(endpoint, wiki_dir)
        result = drift_lookups.collect_drift_lookups(
            wiki, selected, rule=rule, request=request, scope=scope, page_size=page_size, limits=limits,
        )
        if not isinstance(result, DriftLookups) or not isinstance(result.snapshot, LookupSnapshot):
            raise ValueError("Missing lookup response")
        work = dict(result.work)
        fallback = result.fallback
        count = sum(len(rows) for rows in result.records.values())
        if (work["result_records"] != count or count > limits.records
                or result.evidence != request.row(rule, observed=count, emitted=count)):
            raise ValueError("Incomplete lookup response")
        if work["bytes_read"] >= limits.bytes:
            raise KnowledgeStorageError("bytes", "no remaining budget", code="storage-budget-exhausted")
        session = StorageReadSession(wiki, max_bytes=limits.bytes - work["bytes_read"])
        try:
            with session.phase():
                found, issues = _join(session, result, selected, limits, work)
            before, reads = session.bytes_read, session.reads
            try:
                session.recheck()
            finally:
                work["recheck_bytes"] += session.bytes_read - before
                work["recheck_operations"] += session.reads - reads
        finally:
            work["bytes_read"] += session.bytes_read
            work["read_operations"] += session.reads
            work["recheck_bytes_required"] += session.recheck_work()["bytes"]
        mapped = {item.source for item in found}
        rows = result.records["paths"]
        if (len(rows) != len(selected) or {row["path"] for row in rows} != selected
                or any(row["mapped"] is not (row["path"] in mapped) for row in rows)):
            issues.append("Incomplete source mapping")
        row = request.row(
            rule, observed=None, emitted=len(found), reason=issues[0],
            recovery="Verify source ownership and regenerate the section index",
        ) if issues else dict(result.evidence)
        facts = RuleFacts(rule, "v1", (request,), (row,), limitations=tuple(issues))
        missing = () if issues else tuple(sorted(selected - mapped))
        return SectionDiscovery(tuple(found), missing, facts, result.snapshot, result.fallback, freeze(work))
    except (KnowledgeStorageError, KnowledgeArtifactError, SyncManifestError) as exc:
        if exc.code == "storage-budget-exhausted":
            if isinstance(exc, drift_lookups.LookupBudgetError) and not work:
                work = dict(exc.work)
                fallback = exc.fallback
            exc = drift_lookups.LookupBudgetError(exc.field, work, fallback)
            exhausted = exc.field
        gap = dict(drift_lookups.lookup_gap(rule, request, exc))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
        gap = request.unavailable(rule, "Invalid section lookup", "Verify the endpoint wiki and its source mappings")
    facts = RuleFacts(rule, "v1", (request,), (gap,), limitations=(gap["reason"],))
    return SectionDiscovery((), (), facts, None, fallback, freeze(work), exhausted)
