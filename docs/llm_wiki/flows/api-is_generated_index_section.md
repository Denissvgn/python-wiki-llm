# is_generated_index_section

**Entry point:** `is_generated_index_section` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as is_generated_index_section
    participant p1 as line.strip
    participant p2 as title.casefold
    participant p3 as all
    participant p4 as line.startswith
    participant p5 as _INDEX_LINKS.get
    participant p6 as _INDEX_LINK_RE.match
    participant p7 as link[…].startswith
    participant p8 as _INDEX_OTHER_LINE_RE.match
    p0-->>p1: line.strip
    p0-->>p2: title.casefold
    p0-->>p3: all(...)
    p0-->>p4: line.startswith('|')
    p0-->>p5: _INDEX_LINKS.get(title.casefold(...), (...))
    p0-->>p2: title.casefold
    p0-->>p6: _INDEX_LINK_RE.match(line)
    p0-->>p7: link[…].startswith(targets)
    p0-->>p8: _INDEX_OTHER_LINE_RE.match(line)
```

> Call sequence diagram shows 9 of 9 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 8 of 8 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 5, emitted: 5, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. is_generated_index_section"]
    s2["2. line.strip"]
    s3["3. title.casefold"]
    s4["4. all"]
    s5["5. line.startswith"]
    s6["6. _INDEX_LINKS.get"]
    s7["7. title.casefold"]
    s8["8. _INDEX_LINK_RE.match"]
    s9["9. link[…].startswith"]
    s10["10. _INDEX_OTHER_LINE_RE.match"]
    s1 -. "line.strip(data not statically known)" .-> s2
    s1 -. "title.casefold(data not statically known)" .-> s3
    s1 -. "all(...)" .-> s4
    s1 -. "line.startswith('|')" .-> s5
    s1 -. "_INDEX_LINKS.get(title.casefold(...), (...))" .-> s6
    s1 -. "title.casefold(data not statically known)" .-> s7
    s1 -. "_INDEX_LINK_RE.match(line)" .-> s8
    s1 -. "link[…].startswith(targets)" .-> s9
    s1 -. "_INDEX_OTHER_LINE_RE.match(line)" .-> s10
    click s1 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `is_generated_index_section` | `title: str`, `body: Iterable[str]` | - | - | `all(...)`, `False`, `...` |
| `line.strip` | - | - | - | - |
| `title.casefold` | - | - | - | - |
| `all` | - | - | - | - |
| `line.startswith` | - | - | - | - |
| `_INDEX_LINKS.get` | - | - | - | - |
| `title.casefold` | - | - | - | - |
| `_INDEX_LINK_RE.match` | - | - | - | - |
| `link[…].startswith` | - | - | - | - |
| `_INDEX_OTHER_LINE_RE.match` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| is_generated_index_section | line.strip | 1354 | `line.strip(data not statically known)` |
| is_generated_index_section | title.casefold | 1355 | `title.casefold(data not statically known)` |
| is_generated_index_section | all | 1356 | `all(...)` |
| is_generated_index_section | line.startswith | 1356 | `line.startswith('\|')` |
| is_generated_index_section | _INDEX_LINKS.get | 1357 | `_INDEX_LINKS.get(title.casefold(...), (...))` |
| is_generated_index_section | title.casefold | 1357 | `title.casefold(data not statically known)` |
| is_generated_index_section | _INDEX_LINK_RE.match | 1360 | `_INDEX_LINK_RE.match(line)` |
| is_generated_index_section | link[…].startswith | 1361 | `link[1].startswith(targets)` |
| is_generated_index_section | _INDEX_OTHER_LINE_RE.match | 1363 | `_INDEX_OTHER_LINE_RE.match(line)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `is_generated_index_section` | `line.strip` | 1354 |
| unresolved_call | `is_generated_index_section` | `title.casefold` | 1355 |
| external_call | `is_generated_index_section` | `all` | 1356 |
| unresolved_call | `is_generated_index_section` | `line.startswith` | 1356 |
| unresolved_call | `is_generated_index_section` | `_INDEX_LINKS.get` | 1357 |
| unresolved_call | `is_generated_index_section` | `title.casefold` | 1357 |
| unresolved_call | `is_generated_index_section` | `_INDEX_LINK_RE.match` | 1360 |
| unresolved_call | `is_generated_index_section` | `link[1].startswith` | 1361 |
| unresolved_call | `is_generated_index_section` | `_INDEX_OTHER_LINE_RE.match` | 1363 |

## Behavior

This flow starts at `is_generated_index_section` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
