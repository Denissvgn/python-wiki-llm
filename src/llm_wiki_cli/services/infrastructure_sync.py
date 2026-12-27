"""Deterministic infrastructure discovery and incremental sync planning.

Infrastructure observations are intentionally separate from the AST inventory.
The persisted state records repository-relative source/page mappings and binds
each rendered observation to both the exact source bytes and the normalized
parser result.  It contains no timestamps, absolute paths, or source literals.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Mapping

from .infrastructure_inventory import infrastructure_page_name
from llm_wiki_engine.knowledge_evidence import (
    ConceptObservationBasis,
    build_infrastructure_observation_basis,
    hash_json,
    is_valid_sha256,
)
from .source_snapshot import SourceSnapshot
from llm_wiki_engine.infrastructure_state import (  # noqa: F401 - the persisted format's names stay available here
    INFRASTRUCTURE_DISCOVERY_ROOT,
    INFRASTRUCTURE_EXTRACTOR_REF,
    INFRASTRUCTURE_GENERATION_INPUT_KEY,
    INFRASTRUCTURE_SYNC_SCHEMA_VERSION,
    InfrastructureSyncError,
    _prior_infrastructure_state,
    _record_mapping,
    _valid_page_path,
    _valid_repository_path,
    infrastructure_evidence_by_page,
    validate_infrastructure_generation_input,
)


def build_infrastructure_page_map(
    source_paths: Mapping[str, object] | tuple[str, ...] | list[str] | set[str],
) -> dict[str, str]:
    """Return collision-safe page paths without changing legacy unique names."""

    paths = sorted(source_paths)
    by_stem: dict[str, list[str]] = {}
    for source_path in paths:
        stem = infrastructure_page_name(source_path)
        by_stem.setdefault(stem, []).append(source_path)
    result: dict[str, str] = {}
    for stem, grouped_paths in sorted(by_stem.items()):
        if len(grouped_paths) == 1:
            result[grouped_paths[0]] = f"infrastructure/{stem}.md"
            continue
        for source_path in grouped_paths:
            result[source_path] = infrastructure_page_names(source_path)[1]
    return result


def infrastructure_page_names(source_path: str) -> tuple[str, str]:
    """Return the usual page path of one source and the path used in a collision."""

    stem = infrastructure_page_name(source_path)
    suffix = hash_json(source_path).removeprefix("sha256:")[:12]
    return f"infrastructure/{stem}.md", f"infrastructure/{stem}__{suffix}.md"


def _source_hash(snapshot: SourceSnapshot, source_path: str) -> str:
    value = snapshot.captured_content_hashes.get(source_path)
    if value is None or not is_valid_sha256(value):
        raise InfrastructureSyncError(
            "infrastructure source was not captured by the source snapshot: "
            f"{source_path}"
        )
    return value


def _observation_hash(info: Mapping[str, object]) -> str:
    return hash_json(
        {
            "schema_version": INFRASTRUCTURE_SYNC_SCHEMA_VERSION,
            "adapter": str(info.get("type") or "unknown"),
            "observation": dict(info),
        }
    )


def _source_record(
    snapshot: SourceSnapshot,
    source_path: str,
    info: Mapping[str, object],
    *,
    page_path: str,
) -> dict[str, object]:
    source_hash = _source_hash(snapshot, source_path)
    observation_hash = _observation_hash(info)
    adapter = str(info.get("type") or "unknown")
    return {
        "state": "current",
        "source_path": source_path,
        "page_path": page_path,
        "adapter": adapter,
        "source_content_hash": source_hash,
        "observation_hash": observation_hash,
        "evidence_basis": {
            "discovery_root": INFRASTRUCTURE_DISCOVERY_ROOT,
            "source_content_hash": source_hash,
            "observation_hash": observation_hash,
            "adapter": adapter,
        },
    }


def current_infrastructure_bases(
    snapshot: SourceSnapshot,
    inventory: Mapping[str, Mapping[str, object]],
) -> dict[str, ConceptObservationBasis]:
    """Build live bases keyed by source path from an evaluated inventory."""

    page_paths = build_infrastructure_page_map(inventory)
    return {
        source_path: build_infrastructure_observation_basis(
            source_path=source_path,
            source_content_hash=_source_hash(snapshot, source_path),
            observation_hash=_observation_hash(info),
            extractor_ref=INFRASTRUCTURE_EXTRACTOR_REF,
        )
        for source_path, info in sorted(inventory.items())
        if source_path in page_paths
    }


def _yaml_candidates(snapshot: SourceSnapshot) -> tuple[str, ...]:
    return tuple(sorted(item.rel_path for item in snapshot.yaml_candidates))


def _candidate_roots(
    snapshot: SourceSnapshot,
    inventory: Mapping[str, Mapping[str, object]],
) -> tuple[str, ...]:
    paths = set(_yaml_candidates(snapshot))
    paths.update(item.rel_path for item in snapshot.dockerfile_candidates)
    paths.update(item.rel_path for item in snapshot.compose_candidates)
    paths.update(inventory)
    roots = {
        str(PurePosixPath(path).parent)
        if str(PurePosixPath(path).parent) != "."
        else INFRASTRUCTURE_DISCOVERY_ROOT
        for path in paths
    }
    roots.add(INFRASTRUCTURE_DISCOVERY_ROOT)
    return tuple(sorted(roots))


def _unsupported_yaml_records(
    snapshot: SourceSnapshot,
    inventory: Mapping[str, Mapping[str, object]],
) -> tuple[dict[str, object], ...]:
    supported = set(inventory)
    from .yaml_syntax import load_yaml_documents

    records = []
    candidates = {item.rel_path: item for item in snapshot.yaml_candidates}
    for path in _yaml_candidates(snapshot):
        if path in supported:
            continue
        _, advisories = load_yaml_documents(candidates[path].abs_path.read_text(errors="replace"))
        record: dict[str, object] = {
            "path": path,
            "source_content_hash": _source_hash(snapshot, path),
            "reason": "invalid-yaml" if advisories else "unrecognized-yaml",
        }
        if advisories:
            record["advisories"] = advisories
        records.append(record)
    return tuple(records)


def _move_key(record: Mapping[str, object]) -> tuple[object, ...]:
    return (
        record.get("adapter"),
        record.get("source_content_hash"),
        record.get("observation_hash"),
    )


def _detect_moves(
    prior_sources: Mapping[str, Mapping[str, object]],
    current_sources: Mapping[str, Mapping[str, object]],
    removed: set[str],
    added: set[str],
) -> dict[str, str]:
    old_by_key: dict[tuple[object, ...], list[str]] = {}
    new_by_key: dict[tuple[object, ...], list[str]] = {}
    for source_path in sorted(removed):
        old_by_key.setdefault(_move_key(prior_sources[source_path]), []).append(
            source_path
        )
    for source_path in sorted(added):
        new_by_key.setdefault(_move_key(current_sources[source_path]), []).append(
            source_path
        )
    moves = {
        old_paths[0]: new_by_key[key][0]
        for key, old_paths in sorted(old_by_key.items(), key=lambda item: repr(item[0]))
        if len(old_paths) == 1 and len(new_by_key.get(key, ())) == 1
    }
    # Two paths can share a page name, such as a/b/Dockerfile and a_b/Dockerfile.
    # The new source then continues the page, whatever else has changed.
    new_pages = {current_sources[path]["page_path"]: path for path in sorted(added - set(moves.values()))}
    for source_path in sorted(removed - moves.keys()):
        successor = new_pages.get(prior_sources[source_path]["page_path"])
        if successor is not None:
            moves[source_path] = successor
    return moves


def _tombstone(
    record: Mapping[str, object],
    *,
    reason: str,
    moved_to: str | None = None,
) -> dict[str, object]:
    result = deepcopy(dict(record))
    result["state"] = "removed"
    result["reason"] = reason
    if moved_to is not None:
        result["moved_to"] = moved_to
    else:
        result.pop("moved_to", None)
    return result


def infrastructure_tombstone_markdown(
    source_path: str,
    record: Mapping[str, object],
) -> str:
    """Render the page that a sync keeps for a removed source."""

    adapter = str(record.get("adapter") or "unknown")
    return (
        f"# Removed infrastructure: {source_path}\n\n"
        "> ⚠️ **Stale observation:** The mapped infrastructure source is no longer "
        "present in the current discovery snapshot.\n\n"
        f"**Path:** `{source_path}`\n"
        f"**Type:** `{adapter}`\n"
        "**Observation State:** `source-removed`\n\n"
        "## Notes\n\n"
        "_Add retained operational context here; this page is not current source "
        "evidence._\n"
    )


def _discovery_status(
    *,
    current_count: int,
    unsupported_count: int,
    candidate_count: int,
) -> str:
    if current_count:
        return "supported-sources"
    if unsupported_count:
        return "unsupported-only"
    if candidate_count:
        return "no-supported-sources"
    return "nothing-discovered"


def _selected_prior_tombstones(
    snapshot: SourceSnapshot,
    raw_tombstones: Mapping[str, Mapping[str, object]],
) -> tuple[
    dict[str, dict[str, object]],
    dict[str, dict[str, object]],
]:
    """Split tombstones at the policy boundary without retaining move leaks."""

    selected: dict[str, dict[str, object]] = {}
    deselected: dict[str, dict[str, object]] = {}
    for source_path, raw_record in raw_tombstones.items():
        record = deepcopy(dict(raw_record))
        if not snapshot.path_is_effectively_selected(source_path):
            deselected[source_path] = record
            continue
        moved_to = record.get("moved_to")
        if (
            record.get("reason") == "source-moved"
            and isinstance(moved_to, str)
            and not snapshot.path_is_effectively_selected(moved_to)
        ):
            # The old source remains in policy, but its historical destination
            # does not.  Preserve only the selected-side removal observation.
            record["reason"] = "source-removed"
            record.pop("moved_to", None)
        selected[source_path] = record
    return selected, deselected


def _pruned_prior_discovery(
    prior_state: Mapping[str, object],
    snapshot: SourceSnapshot,
    *,
    raw_source_count: int,
    selected_source_count: int,
) -> dict[str, object] | None:
    """Return prior discovery metadata with out-of-policy paths removed."""

    raw_discovery = prior_state.get("discovery")
    if not isinstance(raw_discovery, Mapping):
        return None
    raw_unsupported = raw_discovery.get("unsupported_yaml")
    unsupported: list[dict[str, object]] = []
    removed_unsupported_count = 0
    if isinstance(raw_unsupported, (list, tuple)):
        for raw_record in raw_unsupported:
            if not isinstance(raw_record, Mapping):
                removed_unsupported_count += 1
                continue
            source_path = raw_record.get("path")
            if (
                not isinstance(source_path, str)
                or not _valid_repository_path(source_path)
                or not snapshot.path_is_effectively_selected(source_path)
            ):
                removed_unsupported_count += 1
                continue
            unsupported.append(deepcopy(dict(raw_record)))

    raw_roots = raw_discovery.get("roots")
    roots: list[str] = []
    if isinstance(raw_roots, (list, tuple)):
        for raw_root in raw_roots:
            if raw_root == INFRASTRUCTURE_DISCOVERY_ROOT:
                roots.append(INFRASTRUCTURE_DISCOVERY_ROOT)
            elif (
                isinstance(raw_root, str)
                and _valid_repository_path(raw_root)
                and snapshot.path_may_contain_effective_selection(raw_root)
            ):
                roots.append(raw_root)
    if INFRASTRUCTURE_DISCOVERY_ROOT not in roots:
        roots.append(INFRASTRUCTURE_DISCOVERY_ROOT)

    removed_source_count = raw_source_count - selected_source_count
    raw_candidate_count = raw_discovery.get("candidate_count")
    if isinstance(raw_candidate_count, int) and not isinstance(
        raw_candidate_count, bool
    ):
        candidate_count = max(
            0,
            raw_candidate_count
            - removed_source_count
            - removed_unsupported_count,
        )
    else:
        candidate_count = selected_source_count + len(unsupported)
    return {
        "roots": sorted(set(roots)),
        "candidate_count": candidate_count,
        "supported_count": selected_source_count,
        "unsupported_yaml_count": len(unsupported),
        "unsupported_yaml": unsupported,
    }


def _deselection_only_state(
    prior_state: Mapping[str, object],
    snapshot: SourceSnapshot,
    *,
    raw_prior_sources: Mapping[str, Mapping[str, object]],
    prior_sources: Mapping[str, Mapping[str, object]],
    tombstones: Mapping[str, Mapping[str, object]],
) -> dict[str, object]:
    """Prune persisted records without advancing live infrastructure changes."""

    result = deepcopy(dict(prior_state))
    policy = snapshot.source_selection_policy
    if not result or policy is None:
        return result
    result["sources"] = deepcopy(dict(prior_sources))
    result["tombstones"] = deepcopy(dict(tombstones))
    discovery = _pruned_prior_discovery(
        prior_state,
        snapshot,
        raw_source_count=len(raw_prior_sources),
        selected_source_count=len(prior_sources),
    )
    if discovery is not None:
        result["discovery"] = discovery
        unsupported_count = discovery["unsupported_yaml_count"]
        candidate_count = discovery["candidate_count"]
        assert isinstance(unsupported_count, int)
        assert isinstance(candidate_count, int)
        result["status"] = _discovery_status(
            current_count=len(prior_sources),
            unsupported_count=unsupported_count,
            candidate_count=candidate_count,
        )
    return result


@dataclass(frozen=True)
class InfrastructureSyncPlan:
    """One immutable infrastructure regeneration plan."""

    inventory: dict[str, dict]
    prior_sources: dict[str, dict[str, object]]
    current_sources: dict[str, dict[str, object]]
    new_sources: tuple[str, ...]
    changed_sources: tuple[str, ...]
    unchanged_sources: tuple[str, ...]
    removed_sources: tuple[str, ...]
    moved_sources: dict[str, str]
    unsupported_yaml: tuple[dict[str, object], ...]
    discovery_roots: tuple[str, ...]
    next_state: dict[str, object]
    deselection_only_state: dict[str, object]
    state_changed: bool
    deselection_state_changed: bool
    repair_tombstones: tuple[str, ...] = ()
    cleanup_moved_pages: tuple[str, ...] = ()
    deselected_records: dict[str, dict[str, object]] = field(default_factory=dict)

    @property
    def has_deselection_changes(self) -> bool:
        """Return whether policy narrowing changes persisted infrastructure state."""

        return self.deselection_state_changed

    @property
    def deselected_page_paths(self) -> tuple[str, ...]:
        """Return pages owned only by records removed through policy narrowing."""

        candidates = {
            str(record["page_path"])
            for record in self.deselected_records.values()
            if record.get("state") == "current"
            or record.get("reason") == "source-removed"
        }
        retained = {
            str(record["page_path"]) for record in self.current_sources.values()
        }
        raw_tombstones = self.next_state.get("tombstones", {})
        if isinstance(raw_tombstones, Mapping):
            retained.update(
                str(record["page_path"])
                for record in raw_tombstones.values()
                if isinstance(record, Mapping)
                and record.get("reason") == "source-removed"
                and isinstance(record.get("page_path"), str)
            )
        return tuple(sorted(candidates - retained))

    @property
    def affected_count(self) -> int:
        return (
            len(self.new_sources)
            + len(self.changed_sources)
            + len(self.removed_sources)
            + len(self.moved_sources)
            + len(self.repair_tombstones)
            + len(self.cleanup_moved_pages)
            + len(self.deselected_records)
        )

    @property
    def has_changes(self) -> bool:
        return self.state_changed or bool(
            self.new_sources
            or self.changed_sources
            or self.removed_sources
            or self.moved_sources
            or self.repair_tombstones
            or self.cleanup_moved_pages
            or self.deselected_records
        )


def build_infrastructure_sync_plan(
    snapshot: SourceSnapshot,
    inventory: Mapping[str, Mapping[str, object]],
    *,
    generation_inputs: Mapping[str, object] | None = None,
) -> InfrastructureSyncPlan:
    """Compare current infrastructure observations with persisted native state."""

    normalized_inventory = {
        source_path: deepcopy(dict(info))
        for source_path, info in sorted(inventory.items())
    }
    page_paths = build_infrastructure_page_map(normalized_inventory)
    prior_state = _prior_infrastructure_state(generation_inputs)
    raw_prior_sources = _record_mapping(
        prior_state.get("sources"),
        field_name="sources",
    )
    raw_tombstones = _record_mapping(
        prior_state.get("tombstones"),
        field_name="tombstones",
    )
    selection_policy = snapshot.source_selection_policy
    if selection_policy is None:
        prior_sources = raw_prior_sources
        selected_prior_tombstones = raw_tombstones
        deselected_records: dict[str, dict[str, object]] = {}
    else:
        prior_sources = {
            source_path: record
            for source_path, record in raw_prior_sources.items()
            if snapshot.path_is_effectively_selected(source_path)
        }
        selected_prior_tombstones, deselected_records = (
            _selected_prior_tombstones(snapshot, raw_tombstones)
        )
        deselected_records.update(
            {
                source_path: record
                for source_path, record in raw_prior_sources.items()
                if not snapshot.path_is_effectively_selected(source_path)
            }
        )
    deselection_only_state = _deselection_only_state(
        prior_state,
        snapshot,
        raw_prior_sources=raw_prior_sources,
        prior_sources=prior_sources,
        tombstones=selected_prior_tombstones,
    )
    tombstones = deepcopy(selected_prior_tombstones)
    current_sources = {
        source_path: _source_record(
            snapshot,
            source_path,
            info,
            page_path=page_paths[source_path],
        )
        for source_path, info in normalized_inventory.items()
    }
    old_paths = set(prior_sources)
    current_paths = set(current_sources)
    added = current_paths - old_paths
    removed = old_paths - current_paths
    moved = _detect_moves(prior_sources, current_sources, removed, added)
    moved_old = set(moved)
    moved_new = set(moved.values())

    changed = {
        source_path
        for source_path in old_paths & current_paths
        if prior_sources[source_path] != current_sources[source_path]
    }
    unchanged = (old_paths & current_paths) - changed
    unsupported_yaml = _unsupported_yaml_records(snapshot, normalized_inventory)
    discovery_roots = _candidate_roots(snapshot, normalized_inventory)

    for source_path in current_paths:
        tombstones.pop(source_path, None)
    live_pages = {record["page_path"]: source_path for source_path, record in current_sources.items()}
    for source_path, record in tombstones.items():
        # A current source now writes the page that an earlier removal has left.
        if record["page_path"] in live_pages:
            tombstones[source_path] = _tombstone(
                record, reason="source-moved", moved_to=live_pages[record["page_path"]],
            )
    for source_path in sorted(removed - moved_old):
        tombstones[source_path] = _tombstone(
            prior_sources[source_path],
            reason="source-removed",
        )
    for old_path, new_path in sorted(moved.items()):
        tombstones[old_path] = _tombstone(
            prior_sources[old_path],
            reason="source-moved",
            moved_to=new_path,
        )

    candidate_count = len(
        set(_yaml_candidates(snapshot))
        | {item.rel_path for item in snapshot.dockerfile_candidates}
        | {item.rel_path for item in snapshot.compose_candidates}
    )
    next_state: dict[str, object] = {
        "schema_version": INFRASTRUCTURE_SYNC_SCHEMA_VERSION,
        "status": _discovery_status(
            current_count=len(current_sources),
            unsupported_count=len(unsupported_yaml),
            candidate_count=candidate_count,
        ),
        "discovery": {
            "roots": list(discovery_roots),
            "candidate_count": candidate_count,
            "supported_count": len(current_sources),
            "unsupported_yaml_count": len(unsupported_yaml),
            "unsupported_yaml": list(unsupported_yaml),
        },
        "sources": current_sources,
        "tombstones": tombstones,
    }
    return InfrastructureSyncPlan(
        inventory=normalized_inventory,
        prior_sources=prior_sources,
        current_sources=current_sources,
        new_sources=tuple(sorted(added - moved_new)),
        changed_sources=tuple(sorted(changed)),
        unchanged_sources=tuple(sorted(unchanged)),
        removed_sources=tuple(sorted(removed - moved_old)),
        moved_sources=dict(sorted(moved.items())),
        unsupported_yaml=unsupported_yaml,
        discovery_roots=discovery_roots,
        next_state=next_state,
        deselection_only_state=deselection_only_state,
        state_changed=(
            next_state != prior_state
            and bool(prior_state or candidate_count or current_sources)
        ),
        deselection_state_changed=deselection_only_state != prior_state,
        deselected_records=deselected_records,
    )


def with_infrastructure_generation_input(
    generation_inputs: Mapping[str, object],
    plan: InfrastructureSyncPlan,
) -> dict[str, object]:
    """Return generation inputs carrying the plan's deterministic next state."""

    result = deepcopy(dict(generation_inputs))
    result[INFRASTRUCTURE_GENERATION_INPUT_KEY] = deepcopy(plan.next_state)
    return result


def with_infrastructure_deselection_generation_input(
    generation_inputs: Mapping[str, object],
    plan: InfrastructureSyncPlan,
) -> dict[str, object]:
    """Persist only policy pruning, without advancing live infrastructure state."""

    result = deepcopy(dict(generation_inputs))
    if plan.has_deselection_changes:
        result[INFRASTRUCTURE_GENERATION_INPUT_KEY] = deepcopy(
            plan.deselection_only_state
        )
    return result


__all__ = [
    "INFRASTRUCTURE_DISCOVERY_ROOT",
    "INFRASTRUCTURE_EXTRACTOR_REF",
    "INFRASTRUCTURE_GENERATION_INPUT_KEY",
    "INFRASTRUCTURE_SYNC_SCHEMA_VERSION",
    "InfrastructureSyncError",
    "InfrastructureSyncPlan",
    "build_infrastructure_page_map",
    "build_infrastructure_sync_plan",
    "current_infrastructure_bases",
    "infrastructure_evidence_by_page",
    "infrastructure_page_names",
    "infrastructure_tombstone_markdown",
    "validate_infrastructure_generation_input",
    "with_infrastructure_deselection_generation_input",
    "with_infrastructure_generation_input",
]
