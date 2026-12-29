# texts_on_page

**Entry point:** `texts_on_page` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as texts_on_page
    participant p1 as _Page
    participant p2 as heading.casefold
    participant p3 as page.cells.items
    p0->>p1: _Page
    p0-->>p2: heading.casefold
    p0-->>p3: page.cells.items
    p0-->>p2: heading.casefold
```

> Call sequence diagram shows 4 of 4 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 3 of 3 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 23, emitted: 20, omitted: 3. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `texts_on_page` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_Page` | `available` | `partial` | `available` | `20` | `17` | `3` |
| `heading.casefold` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `page.cells.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `heading.casefold` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. texts_on_page"]
    s2["2. _Page"]
    s3["3. heading.casefold"]
    s4["4. page.cells.items"]
    s5["5. heading.casefold"]
    s1 -->|"_Page(markdown, headings, {...}, None)"| s2
    s1 -. "heading.casefold(data not statically known)" .-> s3
    s1 -. "page.cells.items(data not statically known)" .-> s4
    s1 -. "heading.casefold(data not statically known)" .-> s5
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/merge_conflicts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `texts_on_page` | `markdown: str`, `headings: tuple[str, ...]` | - | - | `...` |
| `_Page` | `markdown: str`, `headings: tuple[str, ...]`, `known: Mapping[str, Any]`, `starts: Mapping[str, str] \| None` | `self.text`, `self.described`, `self.described.parts`, `self.described`, `self.text`, `self.described.text`, `self.described.start`, `self.described.after` | `self.text`, `self.described`, `self.parts`, `self.cells`, `self.own` | - |
| `heading.casefold` | - | - | - | - |
| `page.cells.items` | - | - | - | - |
| `heading.casefold` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| texts_on_page | _Page | 316 | `_Page(markdown, headings, {...}, None)` |
| texts_on_page | heading.casefold | 317 | `heading.casefold(data not statically known)` |
| texts_on_page | page.cells.items | 318 | `page.cells.items(data not statically known)` |
| texts_on_page | heading.casefold | 319 | `heading.casefold(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `texts_on_page` | `heading.casefold` | 317 |
| unresolved_call | `texts_on_page` | `page.cells.items` | 318 |
| unresolved_call | `texts_on_page` | `heading.casefold` | 319 |

## Behavior

This flow starts at `texts_on_page` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
