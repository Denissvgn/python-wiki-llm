# drift_owners Module

**Path:** `src/llm_wiki_cli/services/drift_owners.py`

## Description

Source-side destinations for the deep code-docs generator.

Keep the two inventories separate. A destination can change for a byte-identical
owner, and a reused destination does not establish continuity of ownership.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `bootstrap_runtime` |
| `.domain_pack` | `CODE_DOCS_PACK`, `using_pack` |
| `.drift_admission` | `named_paths` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots`, `DriftSource` |
| `.extraction_service` | `_unreferenced_python_modules` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass`, `replace` |
| `llm_wiki_engine.canonical_json` | `compact_text` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `observe_page_sections` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path`, `mcp_uri` |
| `types` | `MappingProxyType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_owners.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_owners.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (8) |
| Outbound | `src` (11) |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [OwnedSection](../entities/OwnedSection.md) | 29 | — | — |
| [OwnedPage](../entities/OwnedPage.md) | 40 | — | — |
| [EndpointOwnership](../entities/EndpointOwnership.md) | 61 | — | — |
| [PageOwnership](../entities/PageOwnership.md) | 68 | — | Candidate destinations only. Missing rows cannot prove absence with gaps. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_generator_inventory` | `(source: DriftSource, retained: frozenset[str]) -> dict` | — | — |
| `_sections` | `(markdown: str, locator: str, kind: PageKind, gaps: set[str]) -> tuple[OwnedSection, ...]` | — | — |
| `_pages` | `(path: str, data: dict, modules: dict, entities: dict, gaps: set[str]) -> tuple[OwnedPage, ...]` | — | — |
| `_unread_sources` | `(endpoint: DriftEndpoint, paths: frozenset[str]) -> frozenset[str]` | — | Find recorded sources that this capture leaves out, or that lie below a submodule. |
| `_capture_page_owners` | `(source: DriftSource, scope: str, retained: frozenset[str], unread: frozenset[str], broken: frozenset[str], rule: str, collectors: list[Collector], rows: list[dict]) -> EndpointOwnership` | — | — |
| `_destinations` | `(pages: tuple[OwnedPage, ...]) -> set[tuple]` | — | — |
| `build_page_ownership` | `(snapshots: DriftSnapshots, *, rule: str = 'section-owners', retained_paths: frozenset[str] = frozenset(), recorded_paths: frozenset[str] \| None = None) -> PageOwnership` | — | Project accepted captures. A file without symbols has a page only if the last sync knew it before. |
