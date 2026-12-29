# maintenance_evidence Module

**Path:** `src/llm_wiki_engine/maintenance_evidence.py`

## Description

Captured source/semantic-section joins and pure durable reconciliation.

No source, Markdown, or ledger is reopened here. Absence needs an explicit
capture; omitted declarations and unselected inputs cannot prove deletion.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_storage` | `digest` |
| `.maintenance_state` | `MaintenanceError`, `canonical_hash`, `maintenance_core`, `new_identity`, `section_rename_gap`, `validate_maintenance_adoption`, `validate_maintenance_state`, `_maintenance_reconciliation`, `_has_reconciliation_owner` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Iterable`, `Iterator`, `Mapping` |
| `contextlib` | `contextmanager` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass` |
| `llm_wiki_engine.immutable` | `freeze` |
| `llm_wiki_engine.integrations` | `attributes`, `provider` |
| `llm_wiki_engine.io` | `MarkdownEncodingError`, `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_evidence` | `DECLARATIONS_KEY`, `IMPLEMENTATION_KEY` |
| `llm_wiki_engine.markdown_sections` | `section_locator`, `parse_markdown_document` |
| `llm_wiki_engine.paths` | `render_shell_command` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `observe_page_sections` |
| `os` | `os` |
| `typing` | `Any`, `Callable` |
| `urllib.parse` | `quote`, `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/maintenance_evidence.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/maintenance_evidence.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (7) |
| Outbound | `src` (9) |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [MaintenanceCapture](../entities/MaintenanceCapture.md) | 124 | — | — |
| [_StrictMaintenanceReconciliation](../entities/StrictMaintenanceReconciliation.md) | 627 | — | — |
| [MaintenanceTransfers](../entities/MaintenanceTransfers.md) | 819 | — | — |
| [_FreeNumbers](../entities/FreeNumbers.md) | 948 | — | Numbers that no page and no record of a class has. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `validate_concept_implementation` | `(*args, **kwargs)` | — | — |
| `validate_implementation_evidence` | `(*args, **kwargs)` | — | — |
| `comparison_id` | `(*args, **kwargs)` | — | — |
| `captured_semantic_sections` | `(markdown: str, page_locator: str, page_kind, *, raw_content: bytes \| None = None) -> dict` | — | Exact raw section bytes joined to existing normalized ownership locators. |
| `owner_key` | `(coordinate, target) -> str` | — | — |
| `_has_registration_basis` | `(observed)` | — | — |
| `_mapping_values` | `(mapping)` | — | — |
| `_unavailable` | `(evidence, *, reason, source_hash)` | — | — |
| `_current_evidence` | `(concept, mapping, captures, hashes, selected, analysis_hash)` | — | — |
| `captured_observations_from_knowledge` | `(knowledge, *, content_by_page, page_source_mappings, captures = None, source_content_hashes = None, captured_paths = None, missing_source_paths = (), analysis_compatibility_hash = None, section_ownership = None, previous_state = None, known_absent_pages = (), raw_content_by_page = None, former_pages = ()) -> MaintenanceCapture` | — | Join actual current captures; unavailable old owners retain honest gaps. |
| `_event` | `(state, record_id, kind, **fields)` | — | — |
| `reconcile_pending_maintenance` | `(previous_state, marker, capture: MaintenanceCapture, *, confirmed_transfers = (), ambiguous_transfers = (), allocate_id: Callable[[], str] = new_identity, planned_record_ids: dict[str, str] \| None = None) -> dict` | — | Preserve history, apply explicit transfer proofs, and reopen captured work. |
| `current_acknowledgments` | `(state) -> list[dict]` | — | Return the acknowledgments that are in effect. |
| `repeat_acknowledgments` | `(state, acknowledgments) -> dict` | — | Acknowledge what somebody has acknowledged on a merged branch. |
| `_reconciling` | `(previous_state, core)` | `@contextmanager` | — |
| `_confirm_transfers` | `(operation, current, transfers)` | — | — |
| `_leave_unresolved` | `(operation, current, transfer)` | — | — |
| `_reconcile_existing_maintenance` | `(operation, guard, capture, confirmed_transfers, ambiguous_transfers, id_for_owner)` | — | — |
| `unresolved_transfer_message` | `(issues, wiki_dir)` | — | — |
| `_prior_records` | `(state, transition, coordinate)` | — | — |
| `_preimage_issues` | `(transition, prior_records, reason)` | — | — |
| `missing_preimage_message` | `(state, transition, wiki_dir)` | — | — |
| `_confirmed_transfer` | `(state, record_id, incoming)` | — | — |
| `_section_below_title` | `(locator, old_name, new_name)` | — | Return the place of a section on its page. The title is the name of the class. |
| `_renamed_target` | `(target, path)` | — | — |
| `_renamed_observation` | `(state, record_id, target, *, occurrence = None)` | — | Describe a move of the page alone: the recorded source and text at another place. |
| `_record_keys` | `(state) -> set[str]` | — | — |
| `_position` | `(coordinate) -> _Position` | — | — |
| `_owner_position` | `(owner) -> _Position` | — | — |
| `_goals` | `(places: Iterable[_Place], page_plan) -> tuple[dict[_Place, _Place], dict[_Position, str]]` | — | Map the places that records have to leave to new ones, and each position to its page. |
| `_moved_places` | `(observations, page_plan) -> Iterator[tuple[str, _Position, str]]` | — | Yield each record that has to move, with its new position and page, in a safe order. |
| `_gone_observation` | `(old)` | — | — |
| `follow_retained_pages` | `(previous_state, page_plan) -> dict` | — | Let records follow their pages to other names and numbers in the same file. |
| `_returned_records` | `(state, capture)` | — | Confirm each declaration that was gone and is back in its file. |
| `_has_known_source` | `(row) -> bool` | — | — |
| `maintenance_transfers_from_page_plan` | `(previous_state, capture: MaintenanceCapture, page_plan, *, previous_raw_content_by_page) -> MaintenanceTransfers` | — | Use verified page owners and captured semantic sections, never names/hashes. |
| `_ambiguous_transfer` | `(record_id, old, references, target_presence)` | — | — |
