# page_uri

**Entry point:** `page_uri` (`api`)
**Source:** [governed_names](../modules/governed_names.md)
**Modules touched:** [governed_names](../modules/governed_names.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as page_uri
    participant p1 as mcp_uri
    participant p2 as _entry_for
    participant p3 as _validate_page_id
    participant p4 as is_safe_page_id
    participant p5 as is_portable_path_component
    participant p6 as require_portable_path_component
    participant p7 as WikiSurfaceError
    participant p8 as PageKind
    participant p9 as SharedValidationError
    participant p10 as Path
    participant p11 as page_id.startswith
    participant p12 as quote
    participant p13 as isinstance (src/llm_wiki_engine/wiki_surface.py:_entry_for)
    participant p14 as isinstance (src/llm_wiki_engine/wiki_surface.py:is_safe_page_id)
    participant p15 as bool
    participant p16 as _PAGE_ID_RE.fullmatch
    participant p17 as component.encode
    participant p18 as unicodedata.normalize
    participant p19 as any
    participant p20 as ord
    participant p21 as component.endswith
    participant p22 as component.split(…)[…].casefold
    participant p23 as component.split
    p0->>p1: mcp_uri
    p1->>p2: _entry_for
    p1->>p3: _validate_page_id
    p3->>p4: is_safe_page_id
    p4->>p5: is_portable_path_component
    p5->>p6: require_portable_path_component
    p1->>p7: WikiSurfaceError
    p2->>p8: PageKind
    p6->>p9: SharedValidationError
    p0-->>p10: Path(path)
    p4-->>p11: page_id.startswith('.')
    p0-->>p10: Path(path)
    p1-->>p12: quote(page_id, safe='._-')
    p2-->>p13: isinstance (src/llm_wiki_engine/wiki_surface.py:_entry_for)(kind, PageKind)
    p4-->>p14: isinstance (src/llm_wiki_engine/wiki_surface.py:is_safe_page_id)(page_id, str)
    p4-->>p15: bool(page_id)
    p4-->>p15: bool(_PAGE_ID_RE.fullmatch(...))
    p4-->>p16: _PAGE_ID_RE.fullmatch(page_id)
    p6-->>p17: component.encode('utf-8')
    p6-->>p18: unicodedata.normalize('NFC', component)
    p6-->>p19: any(...)
    p6-->>p20: ord(character)
    p6-->>p20: ord(character)
    p6-->>p21: component.endswith((...))
    p6-->>p19: any(...)
    p6-->>p22: component.split(…)[…].casefold
    p6-->>p23: component.split('.', 1)
    p3->>p7: WikiSurfaceError
    p3->>p7: WikiSurfaceError
    p2->>p7: WikiSurfaceError
```

> Call sequence diagram shows 30 of 35 interactions; 5 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 12 (0 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/validation.py:require_portable_path_component` | 17 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 4 |
| `src/llm_wiki_engine/wiki_surface.py:_validate_page_id` | 7 | [src/llm_wiki_engine/wiki_surface.py](../modules/wiki_surface.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 18; effect analysis evaluated: 6, partial: 1, unavailable: 11. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 33, emitted: 32, omitted: 1. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `page_uri` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `mcp_uri` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `_entry_for` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `isinstance (src/llm_wiki_engine/wiki_surface.py:_entry_for)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `PageKind` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `WikiSurfaceError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_validate_page_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `WikiSurfaceError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `WikiSurfaceError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `is_safe_page_id` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `isinstance (src/llm_wiki_engine/wiki_surface.py:is_safe_page_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `bool` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. page_uri"]
    s2["2. mcp_uri"]
    s3["3. _entry_for"]
    s4["4. isinstance (src/llm_wiki_engine/wiki_surface.py:_entry_for)"]
    s5["5. PageKind"]
    s6["6. WikiSurfaceError"]
    s7["7. _validate_page_id"]
    s8["8. WikiSurfaceError"]
    s9["9. WikiSurfaceError"]
    s10["10. is_safe_page_id"]
    s11["11. isinstance (src/llm_wiki_engine/wiki_surface.py:is_safe_page_id)"]
    s12["12. bool"]
    s1 -->|"mcp_uri(..., ...)"| s2
    s2 -->|"_entry_for(kind)"| s3
    s3 -. "isinstance (src/llm_wiki_engine/wiki_surface.py:_entry_for)(kind, PageKind)" .-> s4
    s3 -->|"PageKind(kind)"| s5
    s3 -->|"WikiSurfaceError(...)"| s6
    s2 -->|"_validate_page_id(page_id, required=True)"| s7
    s7 -->|"WikiSurfaceError('page id is required for directory-backed pages.')"| s8
    s7 -->|"WikiSurfaceError('page id is not supported for this page kind.')"| s9
    s7 -->|"is_safe_page_id(page_id)"| s10
    s10 -. "isinstance (src/llm_wiki_engine/wiki_surface.py:is_safe_page_id)(page_id, str)" .-> s11
    s10 -. "bool(page_id)" .-> s12
    click s1 "../modules/governed_names.md"
    click s2 "../modules/wiki_surface.md"
    click s3 "../modules/wiki_surface.md"
    click s5 "../modules/wiki_surface.md"
    click s6 "../modules/wiki_surface.md"
    click s7 "../modules/wiki_surface.md"
    click s8 "../modules/wiki_surface.md"
    click s9 "../modules/wiki_surface.md"
    click s10 "../modules/wiki_surface.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `page_uri` | `path: str` | - | - | `mcp_uri(...)` |
| `mcp_uri` | `kind: Union[PageKind, str]`, `page_id: Optional[str]` | `RESOURCE_SCHEME`, `RESOURCE_SCHEME` | - | `...`, `...` |
| `_entry_for` | `kind: Union[PageKind, str]` | `PageKind`, `_KINDS_BY_KIND` | - | `_KINDS_BY_KIND[...]` |
| `isinstance (src/llm_wiki_engine/wiki_surface.py:_entry_for)` | - | - | - | - |
| `PageKind` | - | - | - | - |
| `WikiSurfaceError` | - | - | - | - |
| `_validate_page_id` | `page_id: Optional[str]`, `required: bool` | - | - | `page_id` |
| `WikiSurfaceError` | - | - | - | - |
| `WikiSurfaceError` | - | - | - | - |
| `is_safe_page_id` | `page_id: str` | - | - | `...` |
| `isinstance (src/llm_wiki_engine/wiki_surface.py:is_safe_page_id)` | - | - | - | - |
| `bool` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| page_uri | mcp_uri | 28 | `mcp_uri(..., ...)` |
| mcp_uri | _entry_for | 252 | `_entry_for(kind)` |
| _entry_for | isinstance (src/llm_wiki_engine/wiki_surface.py:_entry_for) | 401 | `isinstance(kind, PageKind)` |
| _entry_for | PageKind | 401 | `PageKind(kind)` |
| _entry_for | WikiSurfaceError | 403 | `WikiSurfaceError(...)` |
| mcp_uri | _validate_page_id | 254 | `_validate_page_id(page_id, required=True)` |
| _validate_page_id | WikiSurfaceError | 410 | `WikiSurfaceError('page id is required for directory-backed pages.')` |
| _validate_page_id | WikiSurfaceError | 411 | `WikiSurfaceError('page id is not supported for this page kind.')` |
| _validate_page_id | is_safe_page_id | 412 | `is_safe_page_id(page_id)` |
| is_safe_page_id | isinstance (src/llm_wiki_engine/wiki_surface.py:is_safe_page_id) | 230 | `isinstance(page_id, str)` |
| is_safe_page_id | bool | 231 | `bool(page_id)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_entry_for` | `isinstance` | 401 |
| external_call | `is_safe_page_id` | `isinstance` | 230 |
| step_limit | `page_uri` | `first 12 steps` | 0 |

## Behavior

This flow starts at `page_uri` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
