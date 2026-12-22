# Incomplete

**Location:** `integrations/wiki-integrity/drift/bind.py:29`
**Kind:** Class
**Bases:** `Exception`
**Module:** [bind](../modules/bind.md)

## Description

Only fixed diagnostics are safe to send to the Actions log.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str, code: str = 'invalid-input')` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Incomplete (integrations/wiki-integrity/drift/bind.py)"]
    n1["Exception"]
    n2["_analyze (integrations/wiki-integrity/drift/bind.py)"]
    n3["_require (integrations/wiki-integrity/drift/bind.py)"]
    n4["cancelled (integrations/wiki-integrity/drift/bind.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/bind.md"
    click n2 "../modules/bind.md"
    click n3 "../modules/bind.md"
    click n4 "../modules/bind.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [bind](../modules/bind.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_analyze` | call | [bind](../modules/bind.md) | 2 |
| `_require` | call | [bind](../modules/bind.md) | 1 |
| `cancelled` | call | [bind](../modules/bind.md) | 1 |
