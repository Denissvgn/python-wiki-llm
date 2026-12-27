# page_custody Module

**Path:** `src/llm_wiki_cli/services/page_custody.py`

## Description

Which earlier page each class and module continues.

The source alone decides the name of a page, so a name can pass to another
declaration when code moves. The text that somebody wrote belongs to the
declaration. A page therefore follows its class or module, and the page of one
that is gone makes room as soon as a current one needs its name.

## Imports

| Source | Symbols |
|--------|---------|
| `.governed_names` | `page_uri` |
| `.sync_transitions` | `_Ownership` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Iterable`, `Iterator`, `Mapping`, `Set` |
| `dataclasses` | `dataclass`, `field` |
| `functools` | `cached_property` |
| `itertools` | `count`, `product` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json`, `normalize_entity_observation` |
| `llm_wiki_engine.pack_interfaces` | `_page_name_from_source_path`, `_page_name_with_extension` |
| `llm_wiki_engine.source_retirement` | `SourceRetirementError`, `historical_entity_semantics`, `retired_entity_semantics` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest`, `generated_semantics_for_file` |
| `llm_wiki_engine.validation` | `portable_page_component`, `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path` |
| `math` | `inf` |
| `pathlib` | `Path` |
| `re` | `re` |
| `typing` | `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/governed_names.py"]
    n1["src/llm_wiki_cli/services/page_custody.py"]
    n2["src/llm_wiki_cli/services/sync_analysis.py"]
    n3["src/llm_wiki_cli/services/sync_transitions.py"]
    n4["src/llm_wiki_engine/knowledge_evidence.py"]
    n5["src/llm_wiki_engine/pack_interfaces.py"]
    n6["src/llm_wiki_engine/source_retirement.py"]
    n7["src/llm_wiki_engine/sync_manifest.py"]
    n8["src/llm_wiki_engine/validation.py"]
    n9["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n3
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n2 --> n1
    n2 --> n4
    n2 --> n7
    n2 --> n8
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n4 --> n8
    n5 --> n8
    n5 --> n9
    n6 --> n4
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n7 --> n4
    n7 --> n6
    n7 --> n8
    n9 --> n8
    click n0 "../modules/governed_names.md"
    click n1 "../modules/page_custody.md"
    click n2 "../modules/sync_analysis.md"
    click n3 "../modules/sync_transitions.md"
    click n4 "../modules/knowledge_evidence.md"
    click n5 "../modules/pack_interfaces.md"
    click n6 "../modules/source_retirement.md"
    click n7 "../modules/sync_manifest.md"
    click n8 "../modules/validation.md"
    click n9 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [sync_analysis](../modules/sync_analysis.md) |
| Inbound | [sync_transitions](../modules/sync_transitions.md) |
| Outbound | [governed_names](../modules/governed_names.md) |
| Outbound | [sync_transitions](../modules/sync_transitions.md) |
| Outbound | [knowledge_evidence](../modules/knowledge_evidence.md) |
| Outbound | [pack_interfaces](../modules/pack_interfaces.md) |
| Outbound | [source_retirement](../modules/source_retirement.md) |
| Outbound | [sync_manifest](../modules/sync_manifest.md) |
| Outbound | [validation](../modules/validation.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [RetainedPage](../entities/RetainedPage.md) | 47 | — | The page of a declaration that is gone, under the name it has from now on. |
| [PageCustody](../entities/PageCustody.md) | 67 | — | Current owners with the recorded owners they continue, and all other pages. |
| [_Definition](../entities/Definition.md) | 95 | — | What is known about one class, from the source or from the last sync. |
| [_Traits](../entities/Traits.md) | 215 | — | What tells the classes with one name in a file, or the file itself, from others. |
| [_Recorded](../entities/Recorded.md) | 493 | — | The definitions and pages that the previous sync left behind. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_page_component` | `(name: str) -> str` | — | — |
| `_language` | `(value: object) -> object` | — | — |
| `_members` | `(semantics: Mapping) -> frozenset[str]` | — | Names that can tell two classes apart. Nearly every class has a constructor. |
| `_texts` | `(semantics: Mapping) -> dict[str, str]` | — | Return what a class says about each member. A dash stands for nothing. |
| `_described` | `(semantics: Mapping) -> str` | — | — |
| `_current_definitions` | `(source: str, data: Mapping, records: list[Mapping]) -> list[_Definition]` | — | Describe all classes of a file that share one name. |
| `_recorded_definition` | `(manifest: SyncManifest, owner: ManifestPageSource, path: str \| None, retired: Mapping[ManifestPageSource, Mapping], content: str \| None) -> _Definition` | — | — |
| `_records_by_name` | `(data: Mapping) -> dict[str, list[Mapping]]` | — | — |
| `_summaries` | `(descriptions: Iterable[str]) -> frozenset[str]` | — | Return the first line and the first paragraph of each description. |
| `_moved_groups` | `(manifest: SyncManifest, inventory: Mapping[str, Mapping], hashes: Mapping[str, str] \| None = None) -> dict[_Group, _Group]` | — | Map each class name that is new in a file to the file that had it before. |
| `_moved_files` | `(before: Mapping[str, _Traits], after: Mapping[str, _Traits], lost: Mapping[str, str], gained: Mapping[str, str]) -> dict[str, str]` | — | Map files that gained a class to files that lost one, if it is surely the same class. |
| `_exclusive` | `(before: Mapping[str, Set[str]], after: Mapping[str, Set[str]]) -> Iterator[tuple[tuple[str, str], str]]` | — | Yield every value that exactly one file had and exactly one has, after these two files. |
| `moved_classes` | `(manifest: SyncManifest, inventory: Mapping[str, Mapping], source_content_hashes: Mapping[str, str] \| None = None) -> dict[str, tuple[str, str]]` | — | Return the class names that moved from one file to another one, as reports name them. |
| `_cheapest` | `(costs: list[list[int]]) -> list[int]` | — | Give each row a column of its own, so that the sum is as small as possible (Hungarian method). |
| `_match` | `(current: list[_Definition], recorded: list[_Definition], revivable: list[_Definition], *, moved: bool = False) -> dict[ManifestPageSource, ManifestPageSource]` | — | Give each current definition the recorded one that it continues. All of a file are decided at once. |
| `_as_numbers` | `(costs: list[list[tuple[float, int, int] \| None]]) -> list[list[int]]` | — | Let a sum of numbers say the same as the sums of the tuples. ``None`` costs more than a new page. |
| `_same_page_claimant` | `(prior: _Ownership, target: str, source: str, inventory: Mapping[str, Mapping], recorded: _Recorded) -> ManifestPageSource \| None` | — | Return the owner of a page if ``source`` can be its file under another path. |
| `_entity_origins` | `(recorded: _Recorded, prior: _Ownership, inventory: Mapping[str, Mapping], pages: Mapping[ManifestPageSource, str], moves: Mapping[_Group, _Group]) -> dict[ManifestPageSource, ManifestPageSource]` | — | — |
| `_other_names` | `(owner: ManifestPageSource, module_page: str) -> Iterator[str]` | — | Names for a page that cannot keep its own, the most telling one first. |
| `_retained_pages` | `(recorded: _Recorded, prior: _Ownership, inventory: Mapping[str, Mapping], pages: Mapping[ManifestPageSource, str], origins: Mapping[ManifestPageSource, ManifestPageSource], existing: Mapping[str, tuple[str, bool]], marked: Set[str], governed: Set[str]) -> tuple[RetainedPage, ...]` | — | — |
| `trace_page_custody` | `(manifest: SyncManifest, inventory: Mapping[str, Mapping], *, prior: _Ownership, pages: Mapping[ManifestPageSource, str], existing: Mapping[str, tuple[str, bool]], source_content_hashes: Mapping[str, str] \| None = None, reserved: Set[str] = frozenset(), marked: Set[str] = frozenset(), governed: Set[str] = frozenset()) -> PageCustody` | — | Follow every recorded page into the current source without writing anything. |
