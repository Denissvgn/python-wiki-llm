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
| `changed_modes` | `frozenset[str]` | `frozenset()` | — |
| `base_blob_ids` | `Mapping[str, str]` | `field(default_factory=dict, repr=False)` | — |
| `base_executables` | `frozenset[str] \| None` | `None` | — |
| `queued_on_target` | `Callable[[], bool] \| None` | `field(default=None, repr=False, compare=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftSnapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_current_wiki_evidence (src/llm_wiki_cli/services/drift_check.py)"]
    n2["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["compare_dependencies (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n4["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n5["prove_history (src/llm_wiki_cli/services/drift_history.py)"]
    n6["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n7["compare_openapi (src/llm_wiki_cli/services/drift_openapi.py)"]
    n8["build_page_ownership (src/llm_wiki_cli/services/drift_owners.py)"]
    n9["_authority (src/llm_wiki_cli/services/drift_ownership.py)"]
    n10["_manifest_changed (src/llm_wiki_cli/services/drift_ownership.py)"]
    n11["_narratives (src/llm_wiki_cli/services/drift_ownership.py)"]
    n12["_source_root (src/llm_wiki_cli/services/drift_ownership.py)"]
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
    click n1 "../modules/drift_check.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_dependencies.md"
    click n4 "../modules/drift_dependents.md"
    click n5 "../modules/drift_history.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/drift_openapi.md"
    click n8 "../modules/drift_owners.md"
    click n9 "../modules/drift_ownership.md"
    click n10 "../modules/drift_ownership.md"
    click n11 "../modules/drift_ownership.md"
    click n12 "../modules/drift_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `base`, `base_blob_ids`, `base_executables`, `changed_modes`, `changed_paths`, `head`, `head_paths`, `helpers`, `new_executables`, `policy`, `policy_digest`, `policy_sha` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_current_wiki_evidence` | call | [drift_check](../modules/drift_check.md) | 1 |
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

> References: showing 12 of 24 logical references; 12 omitted by the 12-row generated summary limit.
