# _Names

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:160`
**Kind:** Class
**Bases:** —
**Module:** [drift_reachability](../modules/drift_reachability.md)

**Decorators:** `@dataclass`

## Description

Spellings in Python source, by owner. An empty symbol stands for module code.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `reads` | `dict[Owner, set[str]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `writes` | `dict[Owner, set[str]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `uses` | `dict[Owner, set[tuple[str, str]]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `renames` | `set[tuple[str, str]]` | `field(default_factory=set)` | — |
| `makers` | `set[tuple[str, str]]` | `field(default_factory=set)` | — |
| `hidden` | `set[Owner]` | `field(default_factory=set)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Names (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1["_collect_names (src/llm_wiki_cli/services/drift_reachability.py)"]
    n2["_reflect (src/llm_wiki_cli/services/drift_reachability.py)"]
    n3["unverified_owners (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_reachability.md"
    click n2 "../modules/drift_reachability.md"
    click n3 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 0 | `hidden`, `makers`, `reads`, `renames`, `uses`, `writes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_collect_names` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_reflect` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `unverified_owners` | call | [drift_reachability](../modules/drift_reachability.md) | 1 |
