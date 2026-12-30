# pair_table_rows

**Entry point:** `pair_table_rows` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as pair_table_rows
    participant p1 as beside
    participant p2 as is_placeholder_description
    participant p3 as list
    participant p4 as next
    participant p5 as defaultdict
    participant p6 as groups[…][…].append (src/llm_wiki_engine/markd…ions.py:pair_table_rows, 1)
    participant p7 as identity
    participant p8 as groups[…][…].append (src/llm_wiki_engine/markd…ections.py:pair_table_rows)
    participant p9 as groups.pop
    participant p10 as groups.values
    participant p11 as len
    participant p12 as any
    participant p13 as zip
    participant p14 as rows.sort
    participant p15 as places.sort
    participant p16 as value.strip
    participant p17 as _AUTO_GENERATED_RE.match
    p0-->>p1: beside(cell)
    p0->>p2: is_placeholder_description
    p0-->>p1: beside(cell)
    p0-->>p3: list(old)
    p0-->>p3: list(new)
    p0-->>p4: next(..., None)
    p0-->>p5: defaultdict(...)
    p0-->>p6: groups[…][…].append (src/llm_wiki_engine/markd…ions.py:pair_table_rows, 1)(row)
    p0-->>p7: identity(row.cell, texts[...])
    p0-->>p8: groups[…][…].append (src/llm_wiki_engine/markd…ections.py:pair_table_rows)(cell)
    p0-->>p7: identity(cell, cell.description)
    p0-->>p9: groups.pop(None, (...))
    p0-->>p10: groups.values
    p0-->>p11: len(before)
    p0-->>p11: len(after)
    p0-->>p12: any(...)
    p0-->>p13: zip(before, after)
    p0-->>p11: len(after)
    p0-->>p11: len(before)
    p0-->>p14: rows.sort(key=...)
    p0-->>p15: places.sort(key=...)
    p2-->>p16: value.strip
    p2-->>p17: _AUTO_GENERATED_RE.match(stripped)
```

> Call sequence diagram shows 23 of 23 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 10 (0 omitted); unresolved 12 of 12 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 11, emitted: 11, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. pair_table_rows"]
    s2["2. beside"]
    s3["3. is_placeholder_description"]
    s4["4. value.strip"]
    s5["5. _AUTO_GENERATED_RE.match"]
    s6["6. beside"]
    s7["7. list"]
    s8["8. list"]
    s9["9. next"]
    s10["10. defaultdict"]
    s11["11. groups[…][…].append (src/llm_wiki_engine/markd…ions.py:pair_table_rows, 1)"]
    s12["12. identity"]
    s1 -. "beside(cell)" .-> s2
    s1 -->|"is_placeholder_description(text)"| s3
    s3 -. "value.strip(data not statically known)" .-> s4
    s3 -. "_AUTO_GENERATED_RE.match(stripped)" .-> s5
    s1 -. "beside(cell)" .-> s6
    s1 -. "list(old)" .-> s7
    s1 -. "list(new)" .-> s8
    s1 -. "next(..., None)" .-> s9
    s1 -. "defaultdict(...)" .-> s10
    s1 -. "groups[…][…].append (src/llm_wiki_engine/markd…ions.py:pair_table_rows, 1)(row)" .-> s11
    s1 -. "identity(row.cell, texts[...])" .-> s12
    b0["mutation groups.pop"]
    s1 -. "mutation groups.pop" .-> b0
    b1["mutation rows.sort"]
    s1 -. "mutation rows.sort" .-> b1
    b2["mutation places.sort"]
    s1 -. "mutation places.sort" .-> b2
    click s1 "../modules/markdown_sections.md"
    click s3 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `pair_table_rows` | `old: Iterable[WrittenRow]`, `new: Iterable[TableDescriptionCell]` | - | - | `None`, `pairs` |
| `beside` | - | - | - | - |
| `is_placeholder_description` | `value: str \| None` | - | - | `True`, `True`, `...` |
| `value.strip` | - | - | - | - |
| `_AUTO_GENERATED_RE.match` | - | - | - | - |
| `beside` | - | - | - | - |
| `list` | - | - | - | - |
| `list` | - | - | - | - |
| `next` | - | - | - | - |
| `defaultdict` | - | - | - | - |
| `groups[…][…].append (src/llm_wiki_engine/markd…ions.py:pair_table_rows, 1)` | - | - | - | - |
| `identity` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| pair_table_rows | beside | 721 | `beside(cell)` |
| pair_table_rows | is_placeholder_description | 723 | `is_placeholder_description(text)` |
| is_placeholder_description | value.strip | 606 | `value.strip(data not statically known)` |
| is_placeholder_description | _AUTO_GENERATED_RE.match | 609 | `_AUTO_GENERATED_RE.match(stripped)` |
| pair_table_rows | beside | 724 | `beside(cell)` |
| pair_table_rows | list | 728 | `list(old)` |
| pair_table_rows | list | 728 | `list(new)` |
| pair_table_rows | next | 730 | `next(..., None)` |
| pair_table_rows | defaultdict | 732 | `defaultdict(...)` |
| pair_table_rows | groups[…][…].append (src/llm_wiki_engine/markd…ions.py:pair_table_rows, 1) | 734 | `groups[identity(row.cell, texts[row])][0].append(row)` |
| pair_table_rows | identity | 734 | `identity(row.cell, texts[...])` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `groups.pop` | `pair_table_rows` | 737 |
| mutation | `rows.sort` | `pair_table_rows` | 746 |
| mutation | `places.sort` | `pair_table_rows` | 747 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `pair_table_rows` | `beside` | 721 |
| unresolved_call | `is_placeholder_description` | `value.strip` | 606 |
| unresolved_call | `is_placeholder_description` | `_AUTO_GENERATED_RE.match` | 609 |
| unresolved_call | `pair_table_rows` | `beside` | 724 |
| external_call | `pair_table_rows` | `next` | 730 |
| external_call | `pair_table_rows` | `defaultdict` | 732 |
| unresolved_call | `pair_table_rows` | `groups[identity(row.cell, texts[row])][0].append` | 734 |
| unresolved_call | `pair_table_rows` | `identity` | 734 |
| step_limit | `pair_table_rows` | `first 12 steps` | 0 |

## Behavior

This flow starts at `pair_table_rows` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
