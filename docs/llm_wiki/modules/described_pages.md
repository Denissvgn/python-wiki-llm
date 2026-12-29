# described_pages Module

**Path:** `src/llm_wiki_cli/services/described_pages.py`

## Description

What the page of a class or module says about itself, and what a sync generates for it.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `_generate_entity_md`, `_generate_module_md` |
| `__future__` | `annotations` |
| `collections.abc` | `Mapping` |
| `llm_wiki_engine.historical_sources` | `STALE_HEADER` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.markdown_sections` | `normalize_markdown` |
| `llm_wiki_engine.source_retirement` | `SOURCE_MEMBER_REMOVED_HEADER`, `historical_entity_semantics` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest`, `generated_semantics_for_file` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/bootstrap_runtime.py"]
    n1["src/llm_wiki_cli/services/described_pages.py"]
    n2["src/llm_wiki_cli/services/merged_pages.py"]
    n3["src/llm_wiki_cli/services/sync_runtime.py"]
    n4["src/llm_wiki_cli/services/unrecorded_pages.py"]
    n5["src/llm_wiki_cli/services/wiki_commits.py"]
    n6["src/llm_wiki_cli/services/wiki_merge.py"]
    n7["src/llm_wiki_engine/historical_sources.py"]
    n8["src/llm_wiki_engine/io.py"]
    n9["src/llm_wiki_engine/markdown_sections.py"]
    n10["src/llm_wiki_engine/source_retirement.py"]
    n11["src/llm_wiki_engine/sync_manifest.py"]
    n0 --> n8
    n0 --> n9
    n0 --> n11
    n1 --> n0
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n1 --> n11
    n2 --> n0
    n2 --> n1
    n2 --> n5
    n2 --> n11
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n3 --> n11
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n4 --> n11
    n5 --> n1
    n5 --> n11
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n5
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n7 --> n11
    n10 --> n11
    n11 --> n8
    n11 --> n10
    click n0 "../modules/bootstrap_runtime.md"
    click n1 "../modules/described_pages.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/unrecorded_pages.md"
    click n5 "../modules/wiki_commits.md"
    click n6 "../modules/wiki_merge.md"
    click n7 "../modules/historical_sources.md"
    click n8 "../modules/io.md"
    click n9 "../modules/markdown_sections.md"
    click n10 "../modules/source_retirement.md"
    click n11 "../modules/sync_manifest.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [merged_pages](../modules/merged_pages.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [unrecorded_pages](../modules/unrecorded_pages.md) |
| Inbound | [wiki_commits](../modules/wiki_commits.md) |
| Inbound | [wiki_merge](../modules/wiki_merge.md) |
| Outbound | [bootstrap_runtime](../modules/bootstrap_runtime.md) |
| Outbound | [historical_sources](../modules/historical_sources.md) |
| Outbound | [io](../modules/io.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [source_retirement](../modules/source_retirement.md) |
| Outbound | [sync_manifest](../modules/sync_manifest.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `page_text` | `(data: bytes) -> str` | — | Return the text of a page, even if some of its bytes mean nothing. |
| `without_notice` | `(text: str) -> str` | — | — |
| `described_declaration` | `(text: str, scope: str) -> Declaration \| None` | — | Return the declaration that a sync has named above the first section of a page. |
| `page_declaration` | `(path: str, data: bytes) -> Declaration \| None` | — | — |
| `declaration` | `(owner: ManifestPageSource) -> Declaration` | — | — |
| `page_scope` | `(path: str) -> str` | — | — |
| `recorded_texts` | `(manifest: SyncManifest, owner: ManifestPageSource, retired: Mapping[ManifestPageSource, Mapping] \| None = None) -> Mapping \| None` | — | Return what the last sync has generated for a class or module. |
| `current_texts` | `(inventory: Mapping[str, Mapping], owner: ManifestPageSource) -> Mapping \| None` | — | Return what a sync generates for a class or module now. |
| `generated_page` | `(owner: ManifestPageSource, *, inventory: Mapping[str, dict], modules: Mapping[str, str], entities: Mapping[tuple[str, str, int], str]) -> str \| None` | — | Return the page that the current source generates for a class or module, but without the relationships of a class. |
