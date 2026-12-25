# StorageReadSession

**Location:** `src/llm_wiki_engine/knowledge_storage_io.py:313`
**Kind:** Class
**Bases:** —
**Module:** [knowledge_storage_io](../modules/knowledge_storage_io.md)

## Description

Retains request-owned observations of complete files and pack ranges. It counts actual bytes and read operations, enforces a cumulative budget and rejects inconsistent file identities across members of a pack. Final rechecks reread the consumed bytes through the same guarded filesystem owner; cache reuse never substitutes for this validation.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(wiki_dir: str \| Path, *, max_bytes: int = MAX_EXPANDED_BYTES, max_handles: int = 128, cancelled = None, coalesce_rechecks: bool = False)` | — | — |
| `phase` | `()` | `@contextmanager` | Keep observations provisional until successful phase validation and release. |
| `_read_guarded` | `(*args, **kwargs)` | — | — |
| `reserve_new_rechecks` | `(enabled: bool) -> None` | — | Include new final verification obligations in this capture's byte ceiling. |
| `_available` | `(fresh: bool) -> int` | — | — |
| `read` | `(relative: str, maximum: int) -> bytes` | — | — |
| `recheck` | `() -> None` | — | — |
| `read_range` | `(relative: str, offset: int, length: int, file_bytes: int) -> bytes` | — | Read and retain an authenticated member range, without reading its whole pack. |
| `_remember_range` | `(key, observed)` | — | — |
| `read_ranges` | `(ranges)` | — | Coalesce exact neighbours only: zero speculative or uncharged bytes. |
| `recheck_work` | `()` | — | — |
| `receipt` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["StorageReadSession (src/llm_wiki_engine/knowledge_storage_io.py)"]
    n1["_write (src/llm_wiki_cli/commands/publication_candidate_cmd.py)"]
    n2["_write (src/llm_wiki_cli/commands/publication_cmd.py)"]
    n3["run (src/llm_wiki_cli/commands/reference_cmd.py)"]
    n4["inspect_targets (src/llm_wiki_cli/services/analysis_targets.py)"]
    n5["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n6["_History.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n7["_Capture.__init__ (src/llm_wiki_cli/services/drift_lookups.py)"]
    n8["check_absent_authorities (src/llm_wiki_cli/services/drift_lookups.py)"]
    n9["_narratives (src/llm_wiki_cli/services/drift_ownership.py)"]
    n10["SectionBudget.__init__ (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n11["_bound (src/llm_wiki_cli/services/drift_sections.py)"]
    n12["_join (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/knowledge_storage_io.md"
    click n1 "../modules/publication_candidate_cmd.md"
    click n2 "../modules/publication_cmd.md"
    click n3 "../modules/reference_cmd.md"
    click n4 "../modules/analysis_targets.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_history.md"
    click n7 "../modules/drift_lookups.md"
    click n8 "../modules/drift_lookups.md"
    click n9 "../modules/drift_ownership.md"
    click n10 "../modules/drift_section_budget.md"
    click n11 "../modules/drift_sections.md"
    click n12 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [knowledge_storage_io](../modules/knowledge_storage_io.md) | 12 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_write` | call | [publication_candidate_cmd](../modules/publication_candidate_cmd.md) | 1 |
| `_write` | call | [publication_cmd](../modules/publication_cmd.md) | 1 |
| `run` | call | [reference_cmd](../modules/reference_cmd.md) | 1 |
| `inspect_targets` | call | [analysis_targets](../modules/analysis_targets.md) | 1 |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_History.__init__` | call | [drift_history](../modules/drift_history.md) | 1 |
| `_Capture.__init__` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `check_absent_authorities` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `_narratives` | call | [drift_ownership](../modules/drift_ownership.md) | 1 |
| `SectionBudget.__init__` | call | [drift_section_budget](../modules/drift_section_budget.md) | 1 |
| `_bound` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_join` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

> References: showing 12 of 58 logical references; 46 omitted by the 12-row generated summary limit.
