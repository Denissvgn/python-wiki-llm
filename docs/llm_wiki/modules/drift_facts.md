# drift_facts Module

**Path:** `src/llm_wiki_cli/services/drift_facts.py`

## Description

Source changes awaiting comparison with their owned wiki sections.

A change qualifies a section for inspection. Only a separate comparison with
the actual wiki can establish that a generated section is missing or stale.

## Imports

| Source | Symbols |
|--------|---------|
| `.drift_evidence` | `Collector` |
| `.drift_report` | `_coverage`, `_rules` |
| `__future__` | `annotations` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass` |
| `llm_wiki_engine.validation` | `require_portable_relative_path` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_facts.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_facts.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (13) |
| Outbound | `src` (3) |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SourceFact](../entities/SourceFact.md) | 25 | — | A normalized value and its location on one side of the Git range. |
| [FactChange](../entities/FactChange.md) | 38 | — | Both locations survive moves. An absent side means proven absence. |
| [RuleFacts](../entities/RuleFacts.md) | 63 | — | Keep the expected collector roster independent of the returned rows. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_require_source` | `(path: str) -> None` | — | — |
