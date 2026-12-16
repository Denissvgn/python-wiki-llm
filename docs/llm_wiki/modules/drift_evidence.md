# drift_evidence Module

**Path:** `src/llm_wiki_cli/services/drift_evidence.py`

## Description

Translate static observations into per-rule drift evidence.

Plan the collectors from the trusted selection and effective profile, before
reading their responses. Each observation has one owner. In particular a
callable's effect counts are independent of how often its callers visit it.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `data_flow` |
| `.entrypoints` | `FLOW_OBSERVATIONS_SCHEMA` |
| `.flow_overview` | `FlowOverview` |
| `.python_observations` | `DATA_EFFECT_OBSERVATIONS_SCHEMA` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass` |
| `llm_wiki_engine.canonical_json` | `compact_bytes` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_evidence.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_evidence.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (12) |
| Outbound | `src` (5) |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Collector](../entities/Collector.md) | 23 | — | One expected stage and stable input within a rule, including its bounds. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `discovery_evidence` | `(rule: str, request: Collector, detailed: Mapping, *, scope: str) -> dict` | — | Use detector observations before deduplication or extract display limits. |
| `_source` | `(scope: str, *parts: str \| None) -> str` | — | — |
| `call_collector` | `(entry: Mapping, *, scope: str, requested: int, effective: int) -> Collector` | — | Bind the plan to a selected entry before collecting its call trace. |
| `call_evidence` | `(rule: str, request: Collector, flow: Mapping, *, scope: str) -> dict` | — | Check the producer's snapshot scope, entry and trace against the planned root. |
| `effect_collectors` | `(flows: Iterable[Mapping], *, scope: str, kinds: Iterable[str], requested: int, effective: int) -> dict[tuple[str, str, str], Collector]` | — | Plan a rule's effect reads from all captured trace rows, before summary clipping. |
| `effect_evidence` | `(rule: str, requests: Mapping[tuple[str, str, str], Collector], inventory: dict, observations: Mapping \| None, *, scope: str) -> list[dict]` | — | Join original effect values and totals. Never infer zero from an absent sidecar. |
| `lookup_evidence` | `(rule: str, request: Collector, records: list, bound: Mapping, *, source: str, continuation: str \| None = None) -> dict` | — | Describe one bounded impact collection. A later page alone is still partial. |
| `display_counts` | `(*, observed: int, emitted: int, requested: int, effective: int) -> dict` | — | Presentation counts, excluded from the canonical decision. |
| `flow_display` | `(flow: Mapping, summary: Mapping, overview: FlowOverview, *, requested_steps: int, requested_interactions: int) -> dict` | — | Count only rows available to each view, excluding upstream omissions. |
