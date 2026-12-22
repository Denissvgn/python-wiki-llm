# PreparedHelperHandle

**Location:** `src/llm_wiki_cli/services/helper_runtime.py:57`
**Kind:** Class
**Bases:** —
**Module:** [helper_runtime](../modules/helper_runtime.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Detached artifact and receipt selected once by the preparation owner.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `language` | `str` | *required* | — |
| `cache_root` | `Path` | *required* | — |
| `key` | `str` | *required* | — |
| `root` | `Path` | *required* | — |
| `path` | `Path` | *required* | — |
| `receipt` | `Mapping[str, object]` | *required* | — |
| `runtime_executables` | `Mapping[str, str]` | `field(default_factory=dict)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PreparedHelperHandle (src/llm_wiki_cli/services/helper_runtime.py)"]
    n1["src/llm_wiki_cli/services/domain_pack.py"]
    n2["_validate_helper (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n3["open_drift_snapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n4["_handle (src/llm_wiki_cli/services/helper_cache.py)"]
    n5["src/llm_wiki_cli/services/helper_preparation.py"]
    n6["bind_helper (src/llm_wiki_cli/services/helper_runtime.py)"]
    n7["HelperOperation.bind (src/llm_wiki_cli/services/helper_runtime.py)"]
    n8["HelperOperation.handles (src/llm_wiki_cli/services/helper_runtime.py)"]
    n9["HelperOperation.record_build (src/llm_wiki_cli/services/helper_runtime.py)"]
    n10["HelperOperation.take_build (src/llm_wiki_cli/services/helper_runtime.py)"]
    n11["pinned_helper (src/llm_wiki_cli/services/helper_runtime.py)"]
    n12["prepared_helper_operation (src/llm_wiki_cli/services/helper_runtime.py)"]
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
    click n0 "../modules/helper_runtime.md"
    click n1 "../modules/domain_pack.md"
    click n2 "../modules/drift_snapshots.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/helper_cache.md"
    click n5 "../modules/helper_preparation.md"
    click n6 "../modules/helper_runtime.md"
    click n7 "../modules/helper_runtime.md"
    click n8 "../modules/helper_runtime.md"
    click n9 "../modules/helper_runtime.md"
    click n10 "../modules/helper_runtime.md"
    click n11 "../modules/helper_runtime.md"
    click n12 "../modules/helper_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [helper_runtime](../modules/helper_runtime.md) | 1 | `cache_root`, `key`, `language`, `path`, `receipt`, `root`, `runtime_executables` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `domain_pack` | import | [domain_pack](../modules/domain_pack.md) | — |
| `_validate_helper` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `open_drift_snapshots` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `_handle` | call | [helper_cache](../modules/helper_cache.md) | 1 |
| `helper_preparation` | import | [helper_preparation](../modules/helper_preparation.md) | — |
| `bind_helper` | type_reference | [helper_runtime](../modules/helper_runtime.md) | — |
| `HelperOperation.bind` | type_reference | [helper_runtime](../modules/helper_runtime.md) | — |
| `HelperOperation.handles` | type_reference | [helper_runtime](../modules/helper_runtime.md) | — |
| `HelperOperation.record_build` | type_reference | [helper_runtime](../modules/helper_runtime.md) | — |
| `HelperOperation.take_build` | type_reference | [helper_runtime](../modules/helper_runtime.md) | — |
| `pinned_helper` | type_reference | [helper_runtime](../modules/helper_runtime.md) | — |
| `prepared_helper_operation` | type_reference | [helper_runtime](../modules/helper_runtime.md) | — |

> References: showing 12 of 16 logical references; 4 omitted by the 12-row generated summary limit.
