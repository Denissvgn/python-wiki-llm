"""Captured source/semantic-section joins and pure durable reconciliation.

No source, Markdown, or ledger is reopened here. Absence needs an explicit
capture; omitted declarations and unselected inputs cannot prove deletion.
"""

from __future__ import annotations

from llm_wiki_engine.integrations import attributes

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass
import os
from typing import Any, Callable

from llm_wiki_engine.immutable import freeze
from llm_wiki_engine.io import MarkdownEncodingError, decode_markdown_bytes
from llm_wiki_engine.integrations import provider
from llm_wiki_engine.knowledge_evidence import DECLARATIONS_KEY, IMPLEMENTATION_KEY
from .maintenance_state import (
    MaintenanceError,
    canonical_hash,
    maintenance_core,
    new_identity,
    section_rename_gap,
    validate_maintenance_adoption,
    validate_maintenance_state,
    _maintenance_reconciliation,
    _has_reconciliation_owner,
)
from .knowledge_storage import digest
from llm_wiki_engine.markdown_sections import section_locator, parse_markdown_document
from llm_wiki_engine.section_ownership import SectionOwnership, observe_page_sections


# The host's implementation analysis supplies these (see integrations).
def validate_concept_implementation(*args, **kwargs):
    return provider("implementation_evidence").validate_concept_implementation(*args, **kwargs)


def validate_implementation_evidence(*args, **kwargs):
    return provider("implementation_evidence").validate_implementation_evidence(*args, **kwargs)


def comparison_id(*args, **kwargs):
    return provider("implementation_analysis").comparison_id(*args, **kwargs)


def captured_semantic_sections(
    markdown: str, page_locator: str, page_kind, *, raw_content: bytes | None = None
) -> dict:
    """Exact raw section bytes joined to existing normalized ownership locators."""
    encoding = "utf-8"
    raw = markdown.encode("utf-8") if raw_content is None else raw_content
    if not isinstance(raw, bytes):
        raise MaintenanceError(
            "prose-encoding-unavailable", "captured Markdown must be bytes"
        )
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError:
        encoding = "cp1252"
        try:
            decoded = raw.decode(encoding)
        except UnicodeDecodeError as exc:
            raise MaintenanceError(
                "prose-encoding-unavailable",
                "captured Markdown encoding is unsupported",
            ) from exc

    def normalize(text):
        return text.replace("\r\n", "\n").replace("\r", "\n")

    if normalize(decoded) != normalize(markdown):
        raise MaintenanceError(
            "prose-encoding-unavailable",
            "Markdown text differs from its captured byte preimage",
        )
    markdown = decoded
    owned = observe_page_sections(markdown, page_locator, page_kind)
    document = parse_markdown_document(markdown, page_locator)
    offsets, raw_index = [0], 0
    while raw_index < len(markdown):
        raw_index += 2 if markdown[raw_index : raw_index + 2] == "\r\n" else 1
        offsets.append(raw_index)
    byte_offsets = [0]
    for character in markdown:
        byte_offsets.append(byte_offsets[-1] + len(character.encode(encoding)))
    spans = {section.locator: section for section in document.sections}
    result = {}
    for section in owned.sections:
        if (
            section.ownership is not SectionOwnership.SEMANTIC
            or section.locator not in spans
        ):
            continue
        span = spans[section.locator]
        selected = raw[
            byte_offsets[offsets[span.start]] : byte_offsets[offsets[span.end]]
        ]
        result[section.locator] = {
            "locator": section.locator,
            "prose_hash": digest(selected),
        }
    return result


def owner_key(coordinate, target) -> str:
    return canonical_hash({"coordinate": coordinate, "target": target})


def _has_registration_basis(observed):
    return (
        observed["presence"] == observed["target_presence"] == "present"
        and observed["basis"]["source_hash"] is not None
        and observed["basis"]["prose_hash"] is not None
    )


@dataclass(frozen=True)
class MaintenanceCapture:
    by_owner: Mapping[str, dict[str, Any]]
    missing_source_paths: frozenset[str] = frozenset()
    known_absent_pages: frozenset[str] = frozenset()
    captured_paths: frozenset[str] = frozenset()
    complete_pages: frozenset[str] = frozenset()
    issues: tuple[dict[str, Any], ...] = ()
    source_backed_semantic_total: int = 0
    tracked_semantic_total: int = 0
    # Fallback observations can update their existing owner, never create a second one.
    retained_owner_keys: frozenset[str] = frozenset()
    # Includes semantic targets even when their source evidence cannot be joined.
    semantic_targets: Mapping[str, dict[str, Any]] | None = None

    def __post_init__(self):
        object.__setattr__(self, "by_owner", freeze(dict(self.by_owner)))
        object.__setattr__(self, "issues", freeze(tuple(self.issues)))
        object.__setattr__(self, "retained_owner_keys", frozenset(self.retained_owner_keys))
        if self.semantic_targets is not None:
            object.__setattr__(self, "semantic_targets", freeze(dict(self.semantic_targets)))

    def can_register(self, key, observed):
        return key not in self.retained_owner_keys and _has_registration_basis(observed)

    def to_payload(self) -> dict:
        return {
            "by_owner": deepcopy(self.by_owner),
            "missing_source_paths": sorted(self.missing_source_paths),
            "known_absent_pages": sorted(self.known_absent_pages),
            "captured_paths": sorted(self.captured_paths),
            "complete_pages": sorted(self.complete_pages),
            "issues": deepcopy(list(self.issues)),
            "source_backed_semantic_total": self.source_backed_semantic_total,
            "tracked_semantic_total": self.tracked_semantic_total,
        }


def _mapping_values(mapping):
    def get(key):
        return (
            mapping.get(key) if isinstance(mapping, Mapping) else getattr(mapping, key)
        )

    scope = "module" if get("scope") == "module" else "class"
    return {
        "source_path": get("source_path"),
        "qualified_owner": "__module__" if scope == "module" else get("entity_name"),
        "occurrence": 1 if scope == "module" else get("occurrence"),
    }, scope


def _unavailable(evidence, *, reason, source_hash):
    result = deepcopy(evidence)
    result.update(
        status="unavailable",
        unavailable_reason=reason,
        source_hash=source_hash,
        executable_hash=None,
        documentation_hash=None,
    )
    result["aggregation"] = {
        "complete_scope": False,
        "observations_total": 0,
        "observations_returned": 0,
        "truncated": False,
    }
    return validate_implementation_evidence(result)


def _current_evidence(concept, mapping, captures, hashes, selected, analysis_hash):
    coordinate, scope = _mapping_values(mapping)
    source = coordinate["source_path"]
    if source not in selected:
        return None, "source-not-captured"
    validated = validate_concept_implementation(concept)
    primary = validated.get(IMPLEMENTATION_KEY)
    gap = validated.get(DECLARATIONS_KEY)
    files = captures.get("files", {}) if isinstance(captures, Mapping) else {}
    captured = files.get(source, {})
    if (
        isinstance(captures, Mapping)
        and captures.get("schema_version") != "llm-wiki-implementation-observations/v1"
    ):
        raise MaintenanceError(
            "schema-invalid", "unsupported implementation capture envelope"
        )
    if captured:
        descriptor = captured.get("producer")
        if (
            descriptor is None
            or analysis_hash is None
            or descriptor.get("analysis_compatibility_hash") != analysis_hash
        ):
            return None, "unsupported-producer"
        if captured.get("source_hash") != hashes.get(source):
            raise MaintenanceError(
                "source-binding", "source sidecar differs from current byte commitment"
            )
        matched = [
            row["evidence"]
            for row in captured.get("observations", ())
            if row["evidence"]["coordinate"] == coordinate
            and row["evidence"]["scope"] == scope
        ]
        if len(matched) == 1:
            live = validate_implementation_evidence(matched[0])
            if (
                live["source_hash"] != hashes.get(source)
                or live["producer"] != descriptor
            ):
                raise MaintenanceError(
                    "producer-binding", "declaration differs from its captured file"
                )
            return live, live["unavailable_reason"]
        primary = None
    if primary is not None:
        if primary["coordinate"] != coordinate or primary["scope"] != scope:
            raise MaintenanceError(
                "coordinate-binding",
                "captured implementation differs from exact page mapping",
            )
        if (
            analysis_hash is None
            or primary["producer"]["analysis_compatibility_hash"] != analysis_hash
        ):
            return None, "unsupported-producer"
        if primary["source_hash"] != hashes.get(source):
            raise MaintenanceError(
                "source-binding",
                "captured implementation differs from source byte commitment",
            )
        return primary, primary["unavailable_reason"]
    if gap and gap["owner"] != {"coordinate": coordinate, "scope": scope}:
        raise MaintenanceError(
            "coordinate-binding", "implementation gap differs from exact page owner"
        )
    reason = gap["bounds"]["reason"] if gap else "legacy-evidence-absent"
    if captured:
        reason = captured.get("reason") or (
            "observation-limit"
            if captured.get("bounds", {}).get("truncated")
            else "ambiguous-owner"
        )
    descriptor = captured.get("producer") if isinstance(captured, Mapping) else None
    if (
        descriptor is None
        or analysis_hash is None
        or descriptor.get("analysis_compatibility_hash") != analysis_hash
    ):
        return None, "unsupported-producer"
    if captured.get("source_hash") != hashes.get(source):
        raise MaintenanceError(
            "source-binding", "unavailable capture differs from source byte commitment"
        )
    # A qualified captured file can describe an unavailable mapped declaration.
    # Zero counts here mean zero evaluated detail observations, not complete scope.
    evidence = {
        "schema_version": "llm-wiki-implementation-evidence/v1",
        "coordinate": coordinate,
        "scope": scope,
        "status": "unavailable",
        "producer": dict(descriptor),
        "comparison_id": comparison_id(descriptor),
        "source_hash": hashes.get(source),
        "executable_hash": None,
        "documentation_hash": None,
        "aggregation": {
            "complete_scope": False,
            "observations_total": 0,
            "observations_returned": 0,
            "truncated": False,
        },
        "unavailable_reason": reason or "ambiguous-owner",
    }
    return validate_implementation_evidence(evidence), reason


def captured_observations_from_knowledge(
    knowledge,
    *,
    content_by_page,
    page_source_mappings,
    captures=None,
    source_content_hashes=None,
    captured_paths=None,
    missing_source_paths=(),
    analysis_compatibility_hash=None,
    section_ownership=None,
    previous_state=None,
    known_absent_pages=(),
    raw_content_by_page=None,
    former_pages=(),
) -> MaintenanceCapture:
    """Join actual current captures; unavailable old owners retain honest gaps.

    ``content_by_page`` supplies exact captured Markdown. Pages omitted from it
    remain unobserved unless separately listed in ``known_absent_pages``.
    ``former_pages`` belong to declarations that are gone. They keep their text,
    and nothing on them is observed as current.
    Source absence similarly requires ``missing_source_paths``. No declaration
    disappears merely because the bounded sidecar omitted its row.
    """
    core = maintenance_core()
    hashes = dict(source_content_hashes or {})
    selected = frozenset(captured_paths if captured_paths is not None else hashes)
    missing = frozenset(missing_source_paths)
    absent_pages = frozenset(known_absent_pages)
    if missing & set(hashes) or absent_pages & set(content_by_page):
        raise MaintenanceError(
            "capture-contradiction",
            "input cannot be both present and explicitly absent",
        )
    old_state = (
        validate_maintenance_state(previous_state)
        if previous_state is not None
        else None
    )
    current = {path: mapping for path, mapping in page_source_mappings.items() if path not in former_pages}
    placed = {canonical_hash(_mapping_values(mapping)[0]) for mapping in current.values()}
    observations, issues, semantic_by_page, evidence_by_coordinate = {}, [], {}, {}
    semantic_targets = {}
    retained = set()
    concepts = knowledge.concepts if hasattr(knowledge, "concepts") else knowledge
    for concept in concepts:
        if isinstance(concept, Mapping):
            path, locator, kind = (
                concept["document"]["canonical_path"],
                concept["locator"],
                concept["document"]["page_kind"],
            )
        else:
            path, locator, kind = (
                concept.document.canonical_path,
                concept.locator,
                concept.document.page_kind.value,
            )
        if path not in content_by_page:
            continue
        mapping = current.get(path)
        if mapping is not None and kind in {"modules", "entities"}:
            current_evidence, current_reason = _current_evidence(
                concept,
                mapping,
                captures,
                hashes,
                selected,
                analysis_compatibility_hash,
            )
            current_coordinate, _ = _mapping_values(mapping)
            if current_evidence is not None:
                evidence_by_coordinate[canonical_hash(current_coordinate)] = (
                    current_evidence
                )
        try:
            if raw_content_by_page is not None and path not in raw_content_by_page:
                raise MaintenanceError(
                    "prose-encoding-unavailable", "captured Markdown bytes are absent"
                )
            semantic = captured_semantic_sections(
                content_by_page[path],
                locator,
                kind,
                raw_content=raw_content_by_page[path]
                if raw_content_by_page is not None
                else None,
            )
        except MaintenanceError as exc:
            issues.append({"canonical_path": path, "reason": exc.code})
            continue
        semantic_by_page[path] = semantic
        if mapping is None or kind not in {"modules", "entities"}:
            continue
        coordinate, _ = _mapping_values(mapping)
        for section in semantic.values():
            target = {"canonical_path": path, "section_locator": section["locator"], "ownership": "semantic"}
            semantic_targets[owner_key(coordinate, target)] = target
        evidence, reason = current_evidence, current_reason
        coordinate, scope = _mapping_values(mapping)
        if evidence is None:
            issues.append(
                {
                    "canonical_path": path,
                    "coordinate": coordinate,
                    "scope": scope,
                    "reason": reason,
                }
            )
            continue
        if reason is not None:
            issues.append(
                {
                    "canonical_path": path,
                    "coordinate": coordinate,
                    "scope": scope,
                    "reason": reason,
                }
            )
        evidence_by_coordinate[canonical_hash(coordinate)] = evidence
        for section in semantic.values():
            target = {
                "canonical_path": path,
                "section_locator": section["locator"],
                "ownership": "semantic",
            }
            observed = core.observation(evidence, section["prose_hash"], target=target)
            observations[owner_key(coordinate, target)] = observed
    if old_state is not None:
        for record_id, old in old_state["observations"].items():
            key = owner_key(old["coordinate"], old["target"])
            if key in observations:
                continue
            source, path = (
                old["coordinate"]["source_path"],
                old["target"]["canonical_path"],
            )
            page_semantics = semantic_by_page.get(path)
            target_exists = (
                page_semantics is not None
                and old["target"]["section_locator"] in page_semantics
            )
            confirmed_target_missing = path in absent_pages or (
                page_semantics is not None and not target_exists
            )
            target_presence = (
                "present" if target_exists
                else "deleted" if confirmed_target_missing
                else old["target_presence"]
            )
            prose = (
                page_semantics[old["target"]["section_locator"]]["prose_hash"]
                if target_exists and page_semantics is not None
                else None
            )
            if source in missing or (
                source in selected and canonical_hash(old["coordinate"]) not in placed
                and old["presence"] != "ambiguous"
            ):
                evidence = _unavailable(
                    old["implementation"], reason="missing-source", source_hash=None
                )
                presence = "deleted"
            elif canonical_hash(old["coordinate"]) in evidence_by_coordinate:
                evidence = evidence_by_coordinate[canonical_hash(old["coordinate"])]
                presence = old["presence"]
                if presence == "deleted":
                    evidence = _unavailable(
                        old["implementation"], reason="missing-source", source_hash=None
                    )
                if presence == "ambiguous":
                    evidence = _unavailable(
                        old["implementation"],
                        reason="ambiguous-owner",
                        source_hash=hashes.get(source),
                    )
            else:
                # Unknown current source/prose does not retain an active ack.
                # A historical producer may remain only in explicitly unavailable evidence.
                evidence = _unavailable(
                    old["implementation"],
                    reason="unsupported-producer",
                    source_hash=hashes.get(source) if source in selected else None,
                )
                presence = old["presence"]
                if presence == "deleted":
                    evidence = _unavailable(
                        old["implementation"], reason="missing-source", source_hash=None
                    )
                if presence == "ambiguous":
                    evidence = _unavailable(
                        old["implementation"],
                        reason="ambiguous-owner",
                        source_hash=hashes.get(source) if source in selected else None,
                    )
                issues.append(
                    {
                        "record_id": record_id,
                        "canonical_path": path,
                        "coordinate": old["coordinate"],
                        "reason": "current-owner-not-qualified",
                    }
                )
            observed = core.observation(
                evidence,
                prose,
                presence=presence,
                target=old["target"],
                target_presence=target_presence,
            )
            observations[key] = observed
            retained.add(key)
    return MaintenanceCapture(
        observations,
        missing,
        absent_pages,
        selected,
        frozenset(content_by_page),
        tuple(issues),
        len(semantic_targets),
        sum(key in retained or _has_registration_basis(observations[key]) for key in semantic_targets.keys() & observations.keys()),
        frozenset(retained),
        semantic_targets,
    )


def _event(state, record_id, kind, **fields):
    return {
        "schema_version": "llm-wiki-maintenance-event/v1",
        "kind": kind,
        "record_id": record_id,
        "expected_state_hash": canonical_hash(state),
        **fields,
    }


def reconcile_pending_maintenance(
    previous_state,
    marker,
    capture: MaintenanceCapture,
    *,
    confirmed_transfers=(),
    ambiguous_transfers=(),
    allocate_id: Callable[[], str] = new_identity,
    planned_record_ids: dict[str, str] | None = None,
) -> dict:
    """Preserve history, apply explicit transfer proofs, and reopen captured work.

    The transaction owner captures/locks/rechecks inputs and persists newly
    allocated IDs once. Unchanged replay allocates nothing and changes no bytes.
    """
    guard = validate_maintenance_adoption(marker)
    core = maintenance_core()
    if not isinstance(capture, MaintenanceCapture):
        raise TypeError("capture must be an owned MaintenanceCapture")

    def id_for_owner(key):
        # A sync's preview and write must pack the same new record bytes.
        if planned_record_ids is None:
            return allocate_id()
        if key not in planned_record_ids:
            planned_record_ids[key] = allocate_id()
        return planned_record_ids[key]

    if previous_state is None:
        initial = {}
        for key, observed in capture.by_owner.items():
            if capture.can_register(key, observed):
                record_id = id_for_owner(key)
                if record_id in initial:
                    raise MaintenanceError(
                        "record-collision", "record allocator reused an opaque identity"
                    )
                initial[record_id] = deepcopy(observed)
        return core.initial_state(guard, initial)
    with _reconciling(previous_state, core) as operation:
        return _reconcile_existing_maintenance(
            operation, guard, capture, confirmed_transfers, ambiguous_transfers, id_for_owner,
        )


def current_acknowledgments(state) -> list[dict]:
    """Return the acknowledgments that are in effect."""
    return [acknowledgment for record in state["records"].values() for acknowledgment in record["acknowledgment_history"]
            if record["status"] == "acknowledged" and acknowledgment["acknowledgment_id"] == record["current_acknowledgment_id"]]


def repeat_acknowledgments(state, acknowledgments) -> dict:
    """Acknowledge what somebody has acknowledged on a merged branch.

    An acknowledgment names the exact source and text. It only counts here if
    both are the same, down to the last byte.
    """
    pending = {}
    if acknowledgments:
        for record_id, record in state["records"].items():
            current = state["observations"][record_id]
            if (record["status"] == "pending" and current["presence"] == current["target_presence"] == "present"
                    and current["implementation"]["status"] == "available"):
                pending[canonical_hash(current["basis"])] = record_id
    known = {record_id: acknowledgment for acknowledgment in acknowledgments
             if (record_id := pending.get(acknowledgment["basis_hash"])) is not None}
    if not known:
        return state
    with _reconciling(state, maintenance_core()) as operation:
        current = operation._state
        for record_id, acknowledgment in sorted(known.items()):
            basis = deepcopy(acknowledgment["basis"])
            current = operation._apply_owned(current, operation._event_owned(
                current, record_id, "acknowledge", actor=deepcopy(acknowledgment["actor"]), basis=basis), basis)
        return operation.finish()


@contextmanager
def _reconciling(previous_state, core):
    if _has_reconciliation_owner():
        # Public allocation callbacks may reconcile another independent owner.
        # Such nested work uses the strict public transition path and cannot
        # borrow the outer invocation's validation or private mutable state.
        yield _StrictMaintenanceReconciliation(previous_state, core)
        return
    with _maintenance_reconciliation(previous_state, core) as operation:
        yield operation


class _StrictMaintenanceReconciliation:
    def __init__(self, previous_state, core):
        self._core = core
        self._state = validate_maintenance_state(previous_state)

    def _apply_owned(self, state, event, current_basis):
        if state is not self._state:
            raise MaintenanceError("reconciliation-owner", "event belongs to another private owner")
        self._state = self._core.transition(state, event, current_basis)
        return self._state

    def _event_owned(self, state, record_id, kind, **fields):
        return _event(state, record_id, kind, **fields)

    def finish(self):
        self._core.validate_state(self._state)
        return self._state


def _confirm_transfers(operation, current, transfers):
    for transfer in transfers:
        observed = deepcopy(transfer["observation"])
        current = operation._apply_owned(
            current,
            operation._event_owned(
                current,
                transfer["record_id"],
                "confirm-move",
                observation=observed,
                confirmation=deepcopy(transfer["confirmation"]),
            ),
            observed["basis"],
        )
    return current


def _leave_unresolved(operation, current, transfer):
    observed = deepcopy(transfer["observation"])
    return operation._apply_owned(
        current,
        operation._event_owned(
            current, transfer["record_id"], "ambiguous-move",
            observation=observed, candidates=deepcopy(transfer["candidates"]),
        ),
        observed["basis"],
    )


def _reconcile_existing_maintenance(
    operation, guard, capture, confirmed_transfers, ambiguous_transfers, id_for_owner,
):
    current = operation._state
    core = operation._core
    if current["adoption_id"] != guard["adoption_id"] or current[
        "guard_hash"
    ] != canonical_hash(guard):
        raise MaintenanceError(
            "guard-mismatch", "immutable marker and durable owner disagree"
        )
    if not isinstance(capture, MaintenanceCapture):
        raise TypeError("capture must be an owned MaintenanceCapture")
    current = _confirm_transfers(operation, current, confirmed_transfers)
    unresolved_ids = {
        record_id
        for record_id, record in current["records"].items()
        if record["mapping"]["state"] == "ambiguous"
    }
    # A section whose new place was unclear can be back at its old one.
    restored = set()
    for record_id in unresolved_ids:
        row = current["observations"][record_id]
        key = owner_key(row["coordinate"], row["target"])
        seen = capture.by_owner.get(key)
        if (seen is not None and key not in capture.retained_owner_keys
                and seen["target_presence"] == "present" and _has_known_source(seen)):
            restored.add(record_id)
    unresolved_ids -= restored
    for transfer in ambiguous_transfers:
        unresolved_ids.add(transfer["record_id"])
        current = _leave_unresolved(operation, current, transfer)
    incoming = dict(deepcopy(capture.by_owner))
    existing = {
        owner_key(o["coordinate"], o["target"]): record_id
        for record_id, o in current["observations"].items()
    }
    # The capture does not know yet that a declaration is back. Its sections
    # that have left the page still have the earlier observation.
    returned = {_position(transfer["observation"]["coordinate"]) for transfer in confirmed_transfers}
    for key in capture.retained_owner_keys & existing.keys():
        old, observed = current["observations"][existing[key]], incoming[key]
        if observed["presence"] == "deleted" and old["presence"] == "present" and _position(old["coordinate"]) in returned:
            incoming[key] = core.observation(
                old["implementation"], observed["basis"]["prose_hash"],
                target=observed["target"], target_presence=observed["target_presence"],
            )
    deleted_implementations, divergent_deleted_coordinates = {}, set()
    for historical in current["observations"].values():
        if historical["presence"] != "deleted":
            continue
        coordinate = canonical_hash(historical["coordinate"])
        previous = deleted_implementations.setdefault(coordinate, historical["implementation"])
        if previous != historical["implementation"]:
            divergent_deleted_coordinates.add(coordinate)
    # Observing a known section updates the source of all sections of its
    # declaration, and its end is the end of all. An unclear or new section can
    # only join them after that.
    unclear = {key for key, record_id in existing.items() if current["observations"][record_id]["presence"] == "ambiguous"}
    for key in sorted(incoming.keys() & existing.keys(), key=lambda key: (key in unclear, key)):
        observed, record_id = incoming[key], existing[key]
        old = current["observations"][record_id]
        if record_id in unresolved_ids and old["presence"] == "ambiguous":
            # Nothing is known about its source, but its former place can come and go.
            if old["target_presence"] != observed["target_presence"]:
                candidates = current["records"][record_id]["mapping"]["candidates"]
                current = _leave_unresolved(operation, current, _ambiguous_transfer(
                    record_id, old, candidates, observed["target_presence"],
                ))
            continue
        if record_id in restored:
            current = _confirm_transfers(operation, current, [_confirmed_transfer(current, record_id, observed)])
            continue
        if old["presence"] == "deleted" and (observed["presence"] == "ambiguous" and key in unclear or (
                observed["presence"] == "present"
                and observed["coordinate"] == old["coordinate"] and observed["target"] == old["target"]
                and observed["target_presence"] == "present" and observed["basis"]["prose_hash"] is not None
                and canonical_hash(old["coordinate"]) not in divergent_deleted_coordinates)):
            # Physical prose can be retained or restored without reviving the
            # deleted source identity. Keep its unavailable execution/history;
            # only an explicit transfer may resolve ownership again.
            # Strict deletion synchronizes source peers, so divergent historical
            # producers keep their original conservative unresolved behavior.
            observed = core.observation(
                old["implementation"], observed["basis"]["prose_hash"],
                presence="deleted", target=old["target"], target_presence=observed["target_presence"],
            )
        if observed == old:
            continue
        if observed["presence"] == "deleted":
            current = operation._apply_owned(
                current,
                operation._event_owned(current, record_id, "delete", observation=observed),
                observed["basis"],
            )
        elif old["presence"] != "present" or observed["presence"] != "present":
            # Resolution requires an explicit confirmed/ambiguous transfer.
            continue
        else:
            if (
                observed["target_presence"] == "deleted"
                and old["target_presence"] == "present"
            ):
                # Update shared source first; deleting only the section must
                # leave the peers' prose targets and histories intact.
                refreshed = core.observation(
                    observed["implementation"],
                    old["basis"]["prose_hash"],
                    target=old["target"],
                )
                if refreshed != old:
                    current = operation._apply_owned(
                        current,
                        operation._event_owned(current, record_id, "observe", observation=refreshed),
                        refreshed["basis"],
                    )
                current = operation._apply_owned(
                    current,
                    operation._event_owned(current, record_id, "delete-target", observation=observed),
                    observed["basis"],
                )
            else:
                current = operation._apply_owned(
                    current,
                    operation._event_owned(current, record_id, "observe", observation=observed),
                    observed["basis"],
                )
    possible = {
        owner_key(candidate["coordinate"], candidate["target"])
        for record in current["records"].values() if record["mapping"]["state"] == "ambiguous"
        for candidate in record["mapping"]["candidates"]
    }
    for key in sorted(incoming.keys() - existing.keys() - possible):
        observed = incoming[key]
        if capture.can_register(key, observed):
            current = operation._apply_owned(
                current,
                operation._event_owned(current, id_for_owner(key), "register", observation=observed),
                observed["basis"],
            )
    return operation.finish()


@dataclass(frozen=True)
class MaintenanceTransfers:
    confirmed: tuple[dict[str, Any], ...] = ()
    ambiguous: tuple[dict[str, Any], ...] = ()
    issues: tuple[dict[str, Any], ...] = ()

    def __post_init__(self):
        for name in ("confirmed", "ambiguous", "issues"):
            object.__setattr__(self, name, freeze(tuple(getattr(self, name))))


def unresolved_transfer_message(issues, wiki_dir):
    from llm_wiki_engine.paths import render_shell_command

    lines = ["Unresolved maintenance transfer prevents publication."]
    shown = issues[:5]
    for issue in shown:
        line = f"{issue['reason']} ({issue['canonical_path']}) -> {issue['planned_path']}"
        if "record_id" in issue:
            line += f"  record {issue['record_id']}  {issue['section_locator']}"
        lines.append(line)
    if len(issues) > len(shown):
        lines.append(f"{len(issues) - len(shown)} more unresolved transfers.")
    for record in dict.fromkeys(issue["record_id"] for issue in shown if "record_id" in issue):
        command = render_shell_command(
            ["llm-wiki", "maintenance", "status", "--snapshot", "--wiki-dir", str(wiki_dir), "--record-id", record],
            windows=os.name == "nt",
        )
        lines.append(f"Inspect the recorded source and section with {command}")
    lines.append("Restore the prior page from its matching wiki snapshot and repeat the preview.")
    return "\n".join(lines)


def _prior_records(state, transition, coordinate):
    return [
        (rid, row) for rid, row in state["observations"].items()
        if row["coordinate"] == coordinate
        and (transition.old_path is None or row["target"]["canonical_path"] == transition.old_path)
    ]


def _preimage_issues(transition, prior_records, reason):
    issue = {
        "canonical_path": transition.old_path or transition.final_path,
        "planned_path": transition.final_path,
        "source_path": transition.previous_owner.source_path,
        "reason": reason,
    }
    return [
        {**issue, "record_id": rid, "canonical_path": row["target"]["canonical_path"],
         "section_locator": row["target"]["section_locator"]}
        for rid, row in prior_records
    ] or [issue]


def missing_preimage_message(state, transition, wiki_dir):
    coordinate, _ = _mapping_values(transition.previous_owner)
    issues = _preimage_issues(
        transition, _prior_records(state, transition, coordinate), "previous-semantic-preimage-unavailable",
    )
    return unresolved_transfer_message(issues, wiki_dir)


def _confirmed_transfer(state, record_id, incoming):
    old = state["observations"][record_id]
    return {
        "record_id": record_id,
        "observation": incoming,
        "confirmation": {
            "actor": {"kind": "agent", "actor_id": "agent-wiki-cli/sync", "authority": "ordinary-maintenance"},
            "governance_effect": "none",
            "from_coordinate": deepcopy(old["coordinate"]),
            "to_coordinate": deepcopy(incoming["coordinate"]),
            "from_target": deepcopy(old["target"]),
            "to_target": deepcopy(incoming["target"]),
            "from_basis_hash": canonical_hash(state["records"][record_id]["last_present_basis"]),
            "to_basis_hash": canonical_hash(incoming["basis"]),
        },
    }


def _section_below_title(locator, old_name, new_name):
    """Return the place of a section on its page. The title is the name of the class."""
    title, separator, rest = locator.partition("#section/")[2].partition("/")
    before, after = (section_locator("page", (name,), (1,)).partition("#section/")[2] for name in (old_name, new_name))
    return (after if title == before else title) + separator + rest


def _renamed_target(target, path):
    from urllib.parse import quote

    suffix = target["section_locator"].partition("#")[2]
    locator = f"llm-wiki://{quote(path[:-3], safe='/-._~')}#{suffix}"
    return {**target, "canonical_path": path, "section_locator": locator}


def _renamed_observation(state, record_id, target, *, occurrence=None):
    """Describe a move of the page alone: the recorded source and text at another place.

    What else has changed is observed afterwards. Return ``None`` if the
    record does not prove its own source and text.
    """
    old = state["observations"][record_id]
    evidence = old["implementation"]
    if occurrence is not None:
        evidence = {**evidence, "coordinate": {**evidence["coordinate"], "occurrence": occurrence}}
    incoming = maintenance_core().observation(
        evidence, old["basis"]["prose_hash"], presence=old["presence"],
        target=deepcopy(target), target_presence=old["target_presence"],
    )
    gap = section_rename_gap(state["records"][record_id], old, incoming)
    return incoming if gap is None else None


def _record_keys(state) -> set[str]:
    return {owner_key(row["coordinate"], row["target"]) for row in state["observations"].values()}


_Position = tuple[str, str, int]  # source path, class name, and number among the classes of this name
_Place = tuple[_Position, str]  # with the page


def _position(coordinate) -> _Position:
    return coordinate["source_path"], coordinate["qualified_owner"], coordinate["occurrence"]


def _owner_position(owner) -> _Position:
    return _position(_mapping_values(owner)[0])


class _FreeNumbers:
    """Numbers that no page and no record of a class has."""

    def __init__(self, positions: Iterable[_Position]):
        self._highest: dict[tuple[str, str], int] = {}
        self._given: dict[_Position, _Position] = {}
        for source, name, number in positions:
            self._highest[source, name] = max(number, self._highest.get((source, name), 0))

    def instead_of(self, position: _Position) -> _Position:
        """Return the same new position for all records at this one."""
        if position not in self._given:
            source, name, _ = position
            self._highest[source, name] += 1
            self._given[position] = source, name, self._highest[source, name]
        return self._given[position]


def _goals(places: Iterable[_Place], page_plan) -> tuple[dict[_Place, _Place], dict[_Position, str]]:
    """Map the places that records have to leave to new ones, and each position to its page.

    A record describes a section on the page of one declaration. It goes where
    this page goes, as long as the declaration stays in its file. Otherwise, or
    if nobody knows the page, it stays. It gets a free number if other records
    need its position, or if a declaration with another page has it now.
    """
    places = list(places)
    pages = {_owner_position(item.owner): item.final_path for item in page_plan.transitions}
    pages |= {_owner_position(page.owner): page.final_path for page in page_plan.retained if page.owner.scope != "module"}
    free = _FreeNumbers((*pages, *(position for position, _ in places)))
    # A module has no number of its own, but the records of a former one can
    # need it, because another file has its path now. What is left of a deleted
    # page with the same name has a higher number.
    modules: dict[tuple[tuple[str, str], str], _Position] = {}
    for position, path in sorted(places):
        modules.setdefault((position[:2], path), position)

    def place_of(owner, path) -> _Place:
        position = _owner_position(owner)
        return modules.get((position[:2], path), position) if owner.scope == "module" else position, path

    known = {place_of(item.previous_owner, item.old_path): (_owner_position(item.owner), item.final_path)
             for item in page_plan.transitions if item.previous_owner is not None}
    changed = {_owner_position(item.owner) for item in page_plan.transitions if item.previous_owner != item.owner}
    for page in page_plan.retained:
        place, after = place_of(page.recorded, page.old_path), _owner_position(page.owner)
        if page.owner.scope == "module":
            after = free.instead_of(place[0]) if place[0] in pages else place[0]
        known[place] = after, page.final_path
    goals = {place: known[place] for place in places if place in known and known[place][0][:2] == place[0][:2]}
    expected = {target for (position, _), (target, _) in goals.items() if target != position}
    for position, path in places:
        if (position, path) not in goals and (
                position in expected or position in changed and pages[position] != path):
            goals[position, path] = free.instead_of(position), path
    return goals, pages


def _moved_places(observations, page_plan) -> Iterator[tuple[str, _Position, str]]:
    """Yield each record that has to move, with its new position and page, in a safe order.

    Those that arrive at a position wait until all others have left it. If
    definitions of a class only trade places, nobody can begin. Their records
    stay, and what the pages say now is observed afterwards.
    """
    records: dict[_Place, list[str]] = {}
    for record_id, row in observations.items():
        records.setdefault((_position(row["coordinate"]), row["target"]["canonical_path"]), []).append(record_id)
    goals, pages = _goals(records, page_plan)
    leaving = Counter(position for (position, _), (target, _) in goals.items() if target != position)
    ready: list[_Place] = []
    waiting: dict[_Position, list[_Place]] = {}
    for place, (target, _) in goals.items():
        (waiting.setdefault(target, []) if target != place[0] and leaving[target] else ready).append(place)
    for place in ready:  # This list grows.
        position = place[0]
        if goals[place][0] != position:
            leaving[position] -= 1
            if not leaving[position]:
                ready += waiting.pop(position, [])
    for place in (place for circle in waiting.values() for place in circle):
        goals[place] = place[0], pages.get(*place)
        ready.append(place)
    for place in ready:
        if goals[place] != place:
            yield from ((record_id, *goals[place]) for record_id in records[place])


def _gone_observation(old):
    return maintenance_core().observation(
        _unavailable(old["implementation"], reason="missing-source", source_hash=None), old["basis"]["prose_hash"],
        presence="deleted", target=deepcopy(old["target"]), target_presence=old["target_presence"],
    )


def follow_retained_pages(previous_state, page_plan) -> dict:
    """Let records follow their pages to other names and numbers in the same file.

    The recorded source and text stay the same here. What else has changed is
    observed afterwards. A record counts as deleted while it gets another number.
    """
    if page_plan is None or not (moves := [*_moved_places(previous_state["observations"], page_plan)]):
        return previous_state
    state = validate_maintenance_state(previous_state)
    taken = _record_keys(state)
    with _reconciling(state, maintenance_core()) as operation:
        current = operation._state
        for record_id, position, path in moves:
            old = current["observations"][record_id]
            taken.discard(owner_key(old["coordinate"], old["target"]))
            if old["presence"] == "ambiguous" or old["presence"] == "present" and position != _position(old["coordinate"]):
                gone = _gone_observation(old)
                current = operation._apply_owned(
                    current, operation._event_owned(current, record_id, "delete", observation=gone), gone["basis"])
            incoming = _renamed_observation(
                current, record_id, _renamed_target(old["target"], path), occurrence=position[2])
            if incoming is not None and owner_key(incoming["coordinate"], incoming["target"]) not in taken:
                old = incoming
                current = _confirm_transfers(operation, current, [_confirmed_transfer(current, record_id, incoming)])
            taken.add(owner_key(old["coordinate"], old["target"]))
        return operation.finish()


def _returned_records(state, capture):
    """Confirm each declaration that was gone and is back in its file.

    All records of others have left its position by now. One of its own is
    enough. The others share whether it exists.
    """
    gone: dict[_Position, tuple[str, dict]] = {}
    for record_id, old in state["observations"].items():
        if old["presence"] == "deleted":
            gone.setdefault(_position(old["coordinate"]), (record_id, old))
    current = {}
    for key, row in capture.by_owner.items() if gone else ():
        if key not in capture.retained_owner_keys and _has_known_source(row):
            current.setdefault(_position(row["coordinate"]), row["implementation"])
    for position in sorted(gone.keys() & current.keys()):
        record_id, old = gone[position]
        seen = capture.by_owner[owner_key(old["coordinate"], old["target"])]
        yield _confirmed_transfer(state, record_id, maintenance_core().observation(
            deepcopy(current[position]), seen["basis"]["prose_hash"],
            target=deepcopy(old["target"]), target_presence=seen["target_presence"],
        ))


def _has_known_source(row) -> bool:
    return row["presence"] == "present" and row["basis"]["source_hash"] is not None


def maintenance_transfers_from_page_plan(
    previous_state,
    capture: MaintenanceCapture,
    page_plan,
    *,
    previous_raw_content_by_page,
) -> MaintenanceTransfers:
    """Use verified page owners and captured semantic sections, never names/hashes.

    A record without proof for its new place does not follow. It keeps its
    history, and the section at the new place starts with a record of its own.
    """
    from urllib.parse import quote
    (PageTransitionPlan,) = attributes("page_transitions", "PageTransitionPlan")

    if page_plan is None:
        return MaintenanceTransfers()
    state = validate_maintenance_state(previous_state)
    if not isinstance(page_plan, PageTransitionPlan):
        raise TypeError("page_plan must be the verified PageTransitionPlan")
    confirmed, ambiguous, issues = [*_returned_records(state, capture)], [], []
    selected = set()
    taken = _record_keys(state)
    for transition in page_plan.transitions:
        if transition.previous_owner is None:
            continue
        old_coordinate, old_scope = _mapping_values(transition.previous_owner)
        new_coordinate, new_scope = _mapping_values(transition.owner)
        if old_scope != new_scope:
            continue
        if _position(old_coordinate)[:2] == _position(new_coordinate)[:2]:
            # Records describe a position in the file, and have followed the
            # name of its page. What it says now is observed there.
            continue
        prior_records = _prior_records(state, transition, old_coordinate)
        record_ids = {rid for rid, _ in prior_records}
        if selected & record_ids:
            raise MaintenanceError("move-unconfirmed", "one durable owner has multiple page-transition claims")
        selected.update(record_ids)
        raw = (
            previous_raw_content_by_page.get(transition.source_path)  # The file, which can have another name than the page.
            if previous_raw_content_by_page is not None and transition.source_path is not None
            else None
        )
        if raw is None or transition.source_path is None or transition.old_path is None:
            issues.extend(_preimage_issues(transition, prior_records, "previous-semantic-preimage-unavailable"))
            continue
        try:
            text = decode_markdown_bytes(raw)
        except MarkdownEncodingError:
            issues.extend(_preimage_issues(transition, prior_records, "prose-encoding-unavailable"))
            continue
        locator = "llm-wiki://" + quote(transition.old_path[:-3], safe="/-._~")
        old_sections = captured_semantic_sections(
            text,
            locator,
            "modules" if old_scope == "module" else "entities",
            raw_content=raw,
        )
        candidates = [
            deepcopy(value)
            for key, value in capture.by_owner.items()
            if key not in capture.retained_owner_keys and value["coordinate"] == new_coordinate
            and value["target"]["canonical_path"] == transition.final_path
            and value["target_presence"] == "present"
        ]
        for record_id, old in prior_records:
            suffix = _section_below_title(
                old["target"]["section_locator"], old_coordinate["qualified_owner"], new_coordinate["qualified_owner"],
            )
            matches = [
                value
                for value in candidates
                if value["target"]["section_locator"].partition("#section/")[2]
                == suffix
            ]
            if len(matches) == 1 and old["target"]["section_locator"] in old_sections:
                incoming, key = matches[0], owner_key(matches[0]["coordinate"], matches[0]["target"])
                if incoming["implementation"]["status"] == "available" and old["presence"] == "present" and key not in taken:
                    taken.add(key)
                    confirmed.append(_confirmed_transfer(state, record_id, incoming))
                continue
            # A source move can also change the heading ancestry.
            possible = matches or candidates
            references = [
                {"coordinate": value["coordinate"], "target": value["target"]}
                for value in possible
            ]
            if 2 <= len(references) <= 8:
                ambiguous.append(_ambiguous_transfer(record_id, old, references, old["target_presence"]))
    # A plan may expose only newly created owners when source movement is
    # ambiguous. These are uncertainty candidates, never identity proof.
    new_owners = {
        canonical_hash(_mapping_values(item.owner)[0])
        for item in page_plan.transitions
        if item.previous_owner is None
    }
    for record_id, old in state["observations"].items():
        if (
            record_id in selected
            or old["presence"] == "deleted"
            or old["coordinate"]["source_path"] not in capture.missing_source_paths
            or old["implementation"]["scope"] == "module"
        ):
            continue
        suffix = old["target"]["section_locator"].partition("#section/")[2]
        references = [
            {"coordinate": deepcopy(value["coordinate"]), "target": deepcopy(value["target"])}
            for value in capture.by_owner.values()
            if value["presence"] == value["target_presence"] == "present"
            and canonical_hash(value["coordinate"]) in new_owners
            and value["coordinate"]["qualified_owner"]
            == old["coordinate"]["qualified_owner"]
            and value["implementation"]["scope"] == old["implementation"]["scope"]
            and value["target"]["section_locator"].partition("#section/")[2] == suffix
        ]
        if 2 <= len(references) <= 8:
            ambiguous.append(_ambiguous_transfer(
                record_id, old, references,
                "deleted" if old["target"]["canonical_path"] in capture.known_absent_pages else old["target_presence"],
            ))
    # The other sections of a declaration that has left are gone, and so is a
    # section whose new place is unclear. They share whether it exists.
    settled = {transfer["record_id"] for transfer in (*confirmed, *ambiguous)}
    left = {_position(old["coordinate"]) for record_id, old in state["observations"].items() if record_id not in settled}
    ambiguous = [transfer for transfer in ambiguous if _position(transfer["observation"]["coordinate"]) not in left]
    return MaintenanceTransfers(tuple(confirmed), tuple(ambiguous), tuple(issues))


def _ambiguous_transfer(record_id, old, references, target_presence):
    evidence = _unavailable(old["implementation"], reason="ambiguous-owner", source_hash=None)
    return {
        "record_id": record_id,
        "observation": maintenance_core().observation(
            evidence, None, presence="ambiguous", target=old["target"], target_presence=target_presence,
        ),
        "candidates": references,
    }
