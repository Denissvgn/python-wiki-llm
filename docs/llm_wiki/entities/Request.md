# Request

**Location:** `integrations/wiki-integrity/drift/bind.py:96`
**Kind:** Class
**Bases:** —
**Module:** [bind](../modules/bind.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Request` in `integrations/wiki-integrity/drift/bind.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `repository` | `str` | *required* | — |
| `policy_ref` | `str` | *required* | — |
| `policy_sha` | `str` | *required* | — |
| `head_ref` | `str` | *required* | — |
| `head_sha` | `str` | *required* | — |
| `kind` | `str` | *required* | — |
| `head_repository` | `str` | *required* | — |
| `source_ref` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Request (integrations/wiki-integrity/drift/bind.py)"]
    n1["_analyze (integrations/wiki-integrity/drift/bind.py)"]
    n2["_request (integrations/wiki-integrity/drift/bind.py)"]
    n3["_resolve (integrations/wiki-integrity/drift/bind.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/bind.md"
    click n1 "../modules/bind.md"
    click n2 "../modules/bind.md"
    click n3 "../modules/bind.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [bind](../modules/bind.md) | 0 | `head_ref`, `head_repository`, `head_sha`, `kind`, `policy_ref`, `policy_sha`, `repository`, `source_ref` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_analyze` | type_reference | [bind](../modules/bind.md) | — |
| `_request` | call | [bind](../modules/bind.md) | 2 |
| `_request` | type_reference | [bind](../modules/bind.md) | — |
| `_resolve` | type_reference | [bind](../modules/bind.md) | — |
