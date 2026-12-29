# governed_names Module

**Path:** `src/llm_wiki_cli/services/governed_names.py`

## Description

Which page each stable identity of a governance ledger has after a sync.

The ledger keeps every name for one identity, also after the identity has
another one, because reviews and links can refer to it. Page names come from
the source alone, though, so something else can need such a name later.

## Imports

| Source | Symbols |
|--------|---------|
| `.sync_transitions` | `PageTransitionPlan` |
| `__future__` | `annotations` |
| `dataclasses` | `dataclass` |
| `llm_wiki_engine.knowledge_governance` | `ALIAS_LOCATOR`, `GovernanceLedger` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource` |
| `llm_wiki_engine.sync_ownership` | `PageTransitionError` |
| `llm_wiki_engine.validation` | `portable_page_component`, `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `mcp_uri` |
| `pathlib` | `Path` |
| `typing` | `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_sections.py"]
    n1["src/llm_wiki_cli/services/governed_names.py"]
    n2["src/llm_wiki_cli/services/page_custody.py"]
    n3["src/llm_wiki_cli/services/sync_runtime.py"]
    n4["src/llm_wiki_cli/services/sync_transitions.py"]
    n5["src/llm_wiki_engine/knowledge_governance.py"]
    n6["src/llm_wiki_engine/sync_manifest.py"]
    n7["src/llm_wiki_engine/sync_ownership.py"]
    n8["src/llm_wiki_engine/validation.py"]
    n9["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n1
    n0 --> n5
    n0 --> n6
    n0 --> n8
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n2 --> n1
    n2 --> n4
    n2 --> n6
    n2 --> n8
    n2 --> n9
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n8
    n3 --> n9
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n5 --> n8
    n6 --> n5
    n6 --> n8
    n9 --> n8
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/governed_names.md"
    click n2 "../modules/page_custody.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_transitions.md"
    click n5 "../modules/knowledge_governance.md"
    click n6 "../modules/sync_manifest.md"
    click n7 "../modules/sync_ownership.md"
    click n8 "../modules/validation.md"
    click n9 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_sections](../modules/drift_sections.md) |
| Inbound | [page_custody](../modules/page_custody.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [sync_transitions](../modules/sync_transitions.md) |
| Outbound | [sync_transitions](../modules/sync_transitions.md) |
| Outbound | [knowledge_governance](../modules/knowledge_governance.md) |
| Outbound | [sync_manifest](../modules/sync_manifest.md) |
| Outbound | [sync_ownership](../modules/sync_ownership.md) |
| Outbound | [validation](../modules/validation.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Page](../entities/governed_names_Page.md) | 46 | — | A page after the sync, with what it describes now and before. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `page_uri` | `(path: str) -> str` | — | — |
| `names_by_identity` | `(ledger: GovernanceLedger) -> dict[str, set[str]]` | — | Return the present name of each identity and all earlier ones. Case makes no difference. |
| `governed_names` | `(ledger: GovernanceLedger \| None) -> dict[str, str]` | — | Map every name in the ledger to its identity. |
| `_place` | `(owner: ManifestPageSource) -> _Place` | — | Name a file, or all definitions in a file that share a page name, such as ``Shop`` and ``_Shop``. |
| `_pages` | `(plan: PageTransitionPlan) -> list[_Page]` | — | — |
| `identity_moves` | `(plan: PageTransitionPlan, ledger: GovernanceLedger \| None) -> dict[str, str]` | — | Return the identities that get another name, or raise if two pages need the same one. |
| `_taken` | `(page: _Page, holder: _Page) -> PageTransitionError` | — | Say who keeps the name of a page, and how it can become free. |
