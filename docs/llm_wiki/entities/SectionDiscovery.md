# SectionDiscovery

**Location:** `src/llm_wiki_cli/services/drift_sections.py:61`
**Kind:** Class
**Bases:** —
**Module:** [drift_sections](../modules/drift_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Only verified negative lookups appear in missing. Failed reads stay unknown.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `sections` | `tuple[ObservedSection, ...]` | *required* | — |
| `missing` | `tuple[str, ...]` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |
| `snapshot` | `LookupSnapshot \| None` | *required* | — |
| `fallback` | `str \| None` | *required* | — |
| `work` | `Mapping[str, int]` | *required* | — |
| `exhausted` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionDiscovery (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["_join (src/llm_wiki_cli/services/drift_mapping.py)"]
    n2["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 0 | `evidence`, `exhausted`, `fallback`, `missing`, `sections`, `snapshot`, `work` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_join` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `discover_sections` | call | [drift_sections](../modules/drift_sections.md) | 3 |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
