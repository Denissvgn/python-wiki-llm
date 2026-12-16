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
    n0["src/llm_wiki_cli/services/drift_dependencies.py"]
    n1["src/llm_wiki_cli/services/drift_evidence.py"]
    n2["src/llm_wiki_cli/services/drift_facts.py"]
    n3["src/llm_wiki_cli/services/drift_openapi.py"]
    n4["src/llm_wiki_cli/services/drift_python.py"]
    n5["src/llm_wiki_cli/services/drift_reachability.py"]
    n6["src/llm_wiki_cli/services/drift_report.py"]
    n7["src/llm_wiki_engine/validation.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n7
    n2 --> n1
    n2 --> n6
    n2 --> n7
    n3 --> n1
    n3 --> n2
    n4 --> n1
    n4 --> n2
    n4 --> n7
    n5 --> n1
    n5 --> n2
    n6 --> n7
    click n0 "../modules/drift_dependencies.md"
    click n1 "../modules/drift_evidence.md"
    click n2 "../modules/drift_facts.md"
    click n3 "../modules/drift_openapi.md"
    click n4 "../modules/drift_python.md"
    click n5 "../modules/drift_reachability.md"
    click n6 "../modules/drift_report.md"
    click n7 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_dependencies](../modules/drift_dependencies.md) |
| Inbound | [drift_openapi](../modules/drift_openapi.md) |
| Inbound | [drift_python](../modules/drift_python.md) |
| Inbound | [drift_reachability](../modules/drift_reachability.md) |
| Outbound | [drift_evidence](../modules/drift_evidence.md) |
| Outbound | [drift_report](../modules/drift_report.md) |
| Outbound | [validation](../modules/validation.md) |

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
