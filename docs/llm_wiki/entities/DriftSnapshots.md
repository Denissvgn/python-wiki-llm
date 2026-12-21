# DriftSnapshots

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:80`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DriftSnapshots` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base` | `DriftEndpoint` | *required* | — |
| `head` | `DriftEndpoint` | *required* | — |
| `policy_sha` | `str` | *required* | — |
| `policy` | `Mapping[str, bytes]` | *required* | — |
| `policy_digest` | `str` | *required* | — |
| `provider` | `str` | *required* | — |
| `helpers` | `Mapping[str, str]` | *required* | — |
| `changed_paths` | `frozenset[str]` | `frozenset()` | — |
| `new_executables` | `frozenset[str]` | `frozenset()` | — |
| `head_paths` | `frozenset[str]` | `frozenset()` | — |
| `pr_merge_base` | `Callable[[], str \| None] \| None` | `field(default=None, repr=False, compare=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftSnapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n2["compare_dependencies (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n3["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n4["prove_history (src/llm_wiki_cli/services/drift_history.py)"]
    n5["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n6["compare_openapi (src/llm_wiki_cli/services/drift_openapi.py)"]
    n7["build_page_ownership (src/llm_wiki_cli/services/drift_owners.py)"]
    n8["_authority (src/llm_wiki_cli/services/drift_ownership.py)"]
    n9["_manifest_changed (src/llm_wiki_cli/services/drift_ownership.py)"]
    n10["_narratives (src/llm_wiki_cli/services/drift_ownership.py)"]
    n11["_source_root (src/llm_wiki_cli/services/drift_ownership.py)"]
    n12["_wiki_changes (src/llm_wiki_cli/services/drift_ownership.py)"]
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
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_dependencies.md"
    click n3 "../modules/drift_dependents.md"
    click n4 "../modules/drift_history.md"
    click n5 "../modules/drift_mapping.md"
    click n6 "../modules/drift_openapi.md"
    click n7 "../modules/drift_owners.md"
    click n8 "../modules/drift_ownership.md"
    click n9 "../modules/drift_ownership.md"
    click n10 "../modules/drift_ownership.md"
    click n11 "../modules/drift_ownership.md"
    click n12 "../modules/drift_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `base`, `changed_paths`, `head`, `head_paths`, `helpers`, `new_executables`, `policy`, `policy_digest`, `policy_sha`, `pr_merge_base`, `provider` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `verify_generated_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `compare_dependencies` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `discover_dependents` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `prove_history` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `compare_openapi` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `build_page_ownership` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `_authority` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `_manifest_changed` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `_narratives` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `_source_root` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `_wiki_changes` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |

> References: showing 12 of 19 logical references; 7 omitted by the 12-row generated summary limit.
