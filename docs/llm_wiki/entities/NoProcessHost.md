# NoProcessHost

**Location:** `src/llm_wiki_engine/host.py:143`
**Kind:** Class
**Bases:** `Host`
**Module:** [host](../modules/host.md)

## Description

A host that grants no subprocesses; everything else is local.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `run` | `(args: Any, **options: Any) -> subprocess.CompletedProcess` | — | — |
| `popen` | `(args: Any, **options: Any) -> subprocess.Popen` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NoProcessHost (src/llm_wiki_engine/host.py)"]
    n1["Host (src/llm_wiki_engine/host.py)"]
    n2["_PrivateHost (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n3["src/llm_wiki_cli/engine/__init__.py"]
    n4["src/llm_wiki_cli/services/drift_snapshots.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/host.md"
    click n1 "../modules/host.md"
    click n2 "../modules/drift_snapshots.md"
    click n3 "../modules/engine___init__.md"
    click n4 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [host](../modules/host.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Host` | [host](../modules/host.md) |
| Subclass | `_PrivateHost` | [drift_snapshots](../modules/drift_snapshots.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [engine___init__](../modules/engine___init__.md) | — |
| `drift_snapshots` | import | [drift_snapshots](../modules/drift_snapshots.md) | — |
