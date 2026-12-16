# DriftEndpoint

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:64`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DriftEndpoint` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `sha` | `str` | *required* | — |
| `root` | `Path` | *required* | — |
| `source_present` | `bool` | *required* | — |
| `accepted` | `DriftSource` | *required* | — |
| `proposed` | `DriftSource` | *required* | — |
| `changed_controls` | `tuple[str, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `accepted`, `changed_controls`, `proposed`, `root`, `sha`, `source_present` |
