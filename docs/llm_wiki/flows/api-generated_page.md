# generated_page

**Entry point:** `generated_page` (`api`)
**Source:** [described_pages](../modules/described_pages.md)
**Modules touched:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [described_pages](../modules/described_pages.md), [domain_pack](../modules/domain_pack.md), [pack_interfaces](../modules/pack_interfaces.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as generated_page
    participant p1 as inventory.get
    participant p2 as entities.items
    participant p3 as pages.setdefault
    participant p4 as _generate_module_md
    participant p5 as data.get
    participant p6 as int
    participant p7 as len
    participant p8 as _generate_entity_md
    participant p9 as render_with_pack
    participant p10 as ModulePageRequest
    participant p11 as EntityPageRequest
    participant p12 as partial (src/llm_wiki_cli/services…ime.py:_generate_module_md)
    participant p13 as partial (src/llm_wiki_cli/services…ime.py:_generate_entity_md)
    participant p14 as current_pack
    participant p15 as isinstance
    participant p16 as renderer.render_module
    participant p17 as renderer.render_entity
    participant p18 as renderer.render_page
    participant p19 as TypeError
    participant p20 as _qualified_type_name
    participant p21 as active_pack
    participant p22 as type
    participant p23 as _ACTIVE_PACK.get
    p0-->>p1: inventory.get(owner.source_path)
    p0-->>p2: entities.items
    p0-->>p3: pages.setdefault(name, page)
    p0->>p4: _generate_module_md
    p0-->>p5: data.get('classes', (...))
    p0-->>p6: int(...)
    p0-->>p7: len(records)
    p0->>p8: _generate_entity_md
    p4->>p9: render_with_pack
    p8->>p9: render_with_pack
    p4->>p10: ModulePageRequest
    p8->>p11: EntityPageRequest
    p4-->>p12: partial (src/llm_wiki_cli/services…ime.py:_generate_module_md)(…)
    p8-->>p13: partial (src/llm_wiki_cli/services…ime.py:_generate_entity_md)(…)
    p9->>p14: current_pack
    p9-->>p15: isinstance(request, ModulePageRequest)
    p9-->>p16: renderer.render_module(request)
    p9-->>p15: isinstance(request, EntityPageRequest)
    p9-->>p17: renderer.render_entity(request)
    p9-->>p18: renderer.render_page(request)
    p9-->>p15: isinstance(markdown, str)
    p9-->>p19: TypeError(...)
    p9->>p20: _qualified_type_name
    p14->>p21: active_pack
    p20-->>p22: type(value)
    p21-->>p23: _ACTIVE_PACK.get
```

> Call sequence diagram shows 26 of 26 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 9 of 9 (0 omitted); unresolved 8 of 8 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 8, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 44, emitted: 44, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `generated_page` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `inventory.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `entities.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `pages.setdefault` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_generate_module_md` | `available` | `evaluated` | `available` | `12` | `12` | `0` |
| `render_with_pack` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `current_pack` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `active_pack` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `_ACTIVE_PACK.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `renderer.render_module` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. generated_page"]
    s2["2. inventory.get"]
    s3["3. entities.items"]
    s4["4. pages.setdefault"]
    s5["5. _generate_module_md"]
    s6["6. render_with_pack"]
    s7["7. current_pack"]
    s8["8. active_pack"]
    s9["9. _ACTIVE_PACK.get"]
    s10["10. isinstance"]
    s11["11. renderer.render_module"]
    s12["12. isinstance"]
    s1 -. "inventory.get(owner.source_path)" .-> s2
    s1 -. "entities.items(data not statically known)" .-> s3
    s1 -. "pages.setdefault(name, page)" .-> s4
    s1 -->|"_generate_module_md(source, data, pages, module_page_map=modules, entity_occurrence_page_map=entities)"| s5
    s5 -->|"render_with_pack(ModulePageRequest(...))"| s6
    s6 -->|"current_pack(data not statically known)"| s7
    s7 -->|"active_pack(data not statically known)"| s8
    s8 -. "_ACTIVE_PACK.get(data not statically known)" .-> s9
    s6 -. "isinstance(request, ModulePageRequest)" .-> s10
    s6 -. "renderer.render_module(request)" .-> s11
    s6 -. "isinstance(request, EntityPageRequest)" .-> s12
    click s1 "../modules/described_pages.md"
    click s5 "../modules/bootstrap_runtime.md"
    click s6 "../modules/domain_pack.md"
    click s7 "../modules/domain_pack.md"
    click s8 "../modules/pack_interfaces.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `generated_page` | `owner: ManifestPageSource`, `inventory: Mapping[str, dict]`, `modules: Mapping[str, str]`, `entities: Mapping[tuple[str, str, int], str]` | - | - | `None`, `_generate_module_md(...)`, `...` |
| `inventory.get` | - | - | - | - |
| `entities.items` | - | - | - | - |
| `pages.setdefault` | - | - | - | - |
| `_generate_module_md` | `filepath: str`, `file_data: dict`, `entity_page_map: dict \| None`, `module_dependency_map: Mapping \| None`, `module_page_map: Mapping[str, str] \| None`, `entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str] \| None`, `diagram_style: Mapping[str, Any] \| None` | `_EMPTY_MAPPING`, `_EMPTY_MAPPING`, `_EMPTY_MAPPING`, `_builtin_module_md` | - | `render_with_pack(...)` |
| `render_with_pack` | `request: ModulePageRequest \| EntityPageRequest \| PageRequest` | `ModulePageRequest`, `EntityPageRequest` | - | `markdown` |
| `current_pack` | - | `CODE_DOCS_PACK` | - | `...` |
| `active_pack` | - | - | - | `_ACTIVE_PACK.get(...)` |
| `_ACTIVE_PACK.get` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `renderer.render_module` | - | - | - | - |
| `isinstance` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| generated_page | inventory.get | 135 | `inventory.get(owner.source_path)` |
| generated_page | entities.items | 140 | `entities.items(data not statically known)` |
| generated_page | pages.setdefault | 142 | `pages.setdefault(name, page)` |
| generated_page | _generate_module_md | 143 | `_generate_module_md(source, data, pages, module_page_map=modules, entity_occurrence_page_map=entities)` |
| _generate_module_md | render_with_pack | 2234 | `render_with_pack(ModulePageRequest(...))` |
| render_with_pack | current_pack | 102 | `current_pack(data not statically known)` |
| current_pack | active_pack | 324 | `active_pack(data not statically known)` |
| active_pack | _ACTIVE_PACK.get | 643 | `_ACTIVE_PACK.get(data not statically known)` |
| render_with_pack | isinstance | 103 | `isinstance(request, ModulePageRequest)` |
| render_with_pack | renderer.render_module | 104 | `renderer.render_module(request)` |
| render_with_pack | isinstance | 105 | `isinstance(request, EntityPageRequest)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `generated_page` | `inventory.get` | 135 |
| unresolved_call | `generated_page` | `entities.items` | 140 |
| unresolved_call | `generated_page` | `pages.setdefault` | 142 |
| unresolved_call | `active_pack` | `_ACTIVE_PACK.get` | 643 |
| external_call | `render_with_pack` | `isinstance` | 103 |
| unresolved_call | `render_with_pack` | `renderer.render_module` | 104 |
| external_call | `render_with_pack` | `isinstance` | 105 |
| step_limit | `generated_page` | `first 12 steps` | 0 |

## Behavior

This flow starts at `generated_page` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
