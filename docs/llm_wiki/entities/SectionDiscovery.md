# SectionDiscovery

**Location:** `src/llm_wiki_cli/services/drift_sections.py:79`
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
| `completion` | `str \| None` | `None` | — |
| `continuation` | `SectionContinuation \| None` | `None` | — |
| `names` | `Mapping[str, Set[str]]` | `field(default_factory=dict)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionDiscovery (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["_join (src/llm_wiki_cli/services/drift_mapping.py)"]
    n2["_SectionRun.finish (src/llm_wiki_cli/services/drift_sections.py)"]
    n3["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_sections.md"
    click n3 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 0 | `completion`, `continuation`, `evidence`, `exhausted`, `fallback`, `missing`, `names`, `sections`, `snapshot`, `work` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_join` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_SectionRun.finish` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `_SectionRun.finish` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `discover_sections` | call | [drift_sections](../modules/drift_sections.md) | 3 |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
