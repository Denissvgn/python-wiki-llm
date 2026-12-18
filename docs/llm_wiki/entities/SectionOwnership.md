# SectionOwnership

**Location:** `src/llm_wiki_engine/section_ownership.py:51`
**Kind:** Enum
**Bases:** `str`, `Enum`
**Module:** [section_ownership](../modules/section_ownership.md)

## Description

The authority boundary of one parsed Markdown section.

## Attributes

| Name | Declared value | Description |
|------|-------|-------------|
| `GENERATED` | `'generated'` | — |
| `SEMANTIC` | `'semantic'` | — |
| `MIXED` | `'mixed'` | — |
| `UNKNOWN` | `'unknown'` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionOwnership (src/llm_wiki_engine/section_ownership.py)"]
    n1["Enum"]
    n2["str"]
    n3["src/llm_wiki_cli/services/drift_comparison.py"]
    n4["src/llm_wiki_cli/services/drift_owners.py"]
    n5["src/llm_wiki_cli/services/drift_view_projection.py"]
    n6["src/llm_wiki_cli/services/drift_views.py"]
    n7["src/llm_wiki_cli/services/sync_generated_sections.py"]
    n8["src/llm_wiki_engine/maintenance_evidence.py"]
    n9["_expected_persisted_ownership (src/llm_wiki_engine/section_ownership.py)"]
    n10["_normalise_section_record (src/llm_wiki_engine/section_ownership.py)"]
    n11["_scoped_hashes (src/llm_wiki_engine/section_ownership.py)"]
    n12["_top_level_policy (src/llm_wiki_engine/section_ownership.py)"]
    n13["classify_section_ownership (src/llm_wiki_engine/section_ownership.py)"]
    n14["src/llm_wiki_engine/sync_retained_links.py"]
    n0 --> n1
    n0 --> n2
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
    n13 --> n0
    n14 --> n0
    click n0 "../modules/section_ownership.md"
    click n3 "../modules/drift_comparison.md"
    click n4 "../modules/drift_owners.md"
    click n5 "../modules/drift_view_projection.md"
    click n6 "../modules/drift_views.md"
    click n7 "../modules/sync_generated_sections.md"
    click n8 "../modules/maintenance_evidence.md"
    click n9 "../modules/section_ownership.md"
    click n10 "../modules/section_ownership.md"
    click n11 "../modules/section_ownership.md"
    click n12 "../modules/section_ownership.md"
    click n13 "../modules/section_ownership.md"
    click n14 "../modules/sync_retained_links.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [section_ownership](../modules/section_ownership.md) | 0 | `GENERATED`, `MIXED`, `SEMANTIC`, `UNKNOWN` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Enum` | — |
| Base | `str` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_comparison` | import | [drift_comparison](../modules/drift_comparison.md) | — |
| `drift_owners` | import | [drift_owners](../modules/drift_owners.md) | — |
| `drift_view_projection` | import | [drift_view_projection](../modules/drift_view_projection.md) | — |
| `drift_views` | import | [drift_views](../modules/drift_views.md) | — |
| `sync_generated_sections` | import | [sync_generated_sections](../modules/sync_generated_sections.md) | — |
| `maintenance_evidence` | import | [maintenance_evidence](../modules/maintenance_evidence.md) | — |
| `_expected_persisted_ownership` | type_reference | [section_ownership](../modules/section_ownership.md) | — |
| `_normalise_section_record` | call | [section_ownership](../modules/section_ownership.md) | 1 |
| `_scoped_hashes` | type_reference | [section_ownership](../modules/section_ownership.md) | — |
| `_top_level_policy` | type_reference | [section_ownership](../modules/section_ownership.md) | — |
| `classify_section_ownership` | type_reference | [section_ownership](../modules/section_ownership.md) | — |
| `sync_retained_links` | import | [sync_retained_links](../modules/sync_retained_links.md) | — |
