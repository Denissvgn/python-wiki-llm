# maintenance_projection Module

**Path:** `src/llm_wiki_engine/maintenance_projection.py`

## Description

Bounded inspection projections of the separately owned maintenance ledger.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_storage` | `canonical_bytes` |
| `.maintenance_evidence` | `captured_semantic_sections` |
| `.maintenance_state` | `LIMITS`, `MaintenanceError`, `canonical_hash`, `maintenance_core`, `validate_maintenance_adoption`, `validate_maintenance_state`, `_identity` |
| `__future__` | `annotations` |
| `collections.abc` | `Mapping` |
| `copy` | `deepcopy` |
| `dataclasses` | `replace` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/maintenance_projection.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/maintenance_projection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (9) |
| Outbound | `src` (3) |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_fields` | `(value, fields, label)` | — | — |
| `validate_maintenance_binding` | `(value) -> dict` | — | — |
| `_parts` | `(concept)` | — | — |
| `validate_maintenance_concept_projection` | `(concept, *, binding, state = None) -> dict` | — | — |
| `project_maintenance_knowledge` | `(knowledge, state, marker)` | — | Derive root/concept projections; history remains exclusively in the owner. |
| `validate_maintenance_projection` | `(knowledge, state = None, marker = None, *, complete = True, raw_content_by_page = None) -> None` | — | — |
| `validate_maintenance_prose` | `(state, knowledge, raw_content_by_page, *, selected_paths = None) -> None` | — | Validate supplied exact pages; unavailable prose makes no byte claim. |
