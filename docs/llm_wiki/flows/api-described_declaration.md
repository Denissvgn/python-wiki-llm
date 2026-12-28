# described_declaration

**Entry point:** `described_declaration` (`api`)
**Source:** [described_pages](../modules/described_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as described_declaration
    participant p1 as without_notice
    participant p2 as line.strip
    participant p3 as text.partition(…)[…].split
    participant p4 as text.partition
    participant p5 as line[…].strip
    participant p6 as line.startswith
    participant p7 as pattern.fullmatch
    participant p8 as len
    participant p9 as titles[…].endswith
    participant p10 as text.removeprefix
    p0->>p1: without_notice
    p0-->>p2: line.strip
    p0-->>p3: text.partition(…)[…].split('\n')
    p0-->>p4: text.partition('\n ')
    p0-->>p2: line.strip
    p0-->>p5: line[…].strip
    p0-->>p6: line.startswith(' ')
    p0-->>p7: pattern.fullmatch(line)
    p0-->>p8: len(paths)
    p0-->>p9: titles[…].endswith(' Module')
    p1-->>p10: text.removeprefix(mark)
```

> Call sequence diagram shows 11 of 11 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 9 of 9 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 10, emitted: 10, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. described_declaration"]
    s2["2. without_notice"]
    s3["3. text.removeprefix"]
    s4["4. line.strip"]
    s5["5. text.partition(…)[…].split"]
    s6["6. text.partition"]
    s7["7. line.strip"]
    s8["8. line[…].strip"]
    s9["9. line.startswith"]
    s10["10. pattern.fullmatch"]
    s11["11. len"]
    s12["12. titles[…].endswith"]
    s1 -->|"without_notice(text)"| s2
    s2 -. "text.removeprefix(mark)" .-> s3
    s1 -. "line.strip(data not statically known)" .-> s4
    s1 -. "text.partition(…)[…].split('\n')" .-> s5
    s1 -. "text.partition('\n#35;#35; ')" .-> s6
    s1 -. "line.strip(data not statically known)" .-> s7
    s1 -. "line[…].strip(data not statically known)" .-> s8
    s1 -. "line.startswith('#35; ')" .-> s9
    s1 -. "pattern.fullmatch(line)" .-> s10
    s1 -. "len(paths)" .-> s11
    s1 -. "titles[…].endswith(' Module')" .-> s12
    click s1 "../modules/described_pages.md"
    click s2 "../modules/described_pages.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `described_declaration` | `text: str`, `scope: str` | `_LOCATION`, `_PATH` | - | `None`, `...`, `(...)` |
| `without_notice` | `text: str` | `FORMER` | - | `text` |
| `text.removeprefix` | - | - | - | - |
| `line.strip` | - | - | - | - |
| `text.partition(…)[…].split` | - | - | - | - |
| `text.partition` | - | - | - | - |
| `line.strip` | - | - | - | - |
| `line[…].strip` | - | - | - | - |
| `line.startswith` | - | - | - | - |
| `pattern.fullmatch` | - | - | - | - |
| `len` | - | - | - | - |
| `titles[…].endswith` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| described_declaration | without_notice | 40 | `without_notice(text)` |
| without_notice | text.removeprefix | 34 | `text.removeprefix(mark)` |
| described_declaration | line.strip | 41 | `line.strip(data not statically known)` |
| described_declaration | text.partition(…)[…].split | 41 | `text.partition('\n## ')[0].split('\n')` |
| described_declaration | text.partition | 41 | `text.partition('\n## ')` |
| described_declaration | line.strip | 41 | `line.strip(data not statically known)` |
| described_declaration | line[…].strip | 42 | `line[2:].strip(data not statically known)` |
| described_declaration | line.startswith | 42 | `line.startswith('# ')` |
| described_declaration | pattern.fullmatch | 44 | `pattern.fullmatch(line)` |
| described_declaration | len | 45 | `len(paths)` |
| described_declaration | titles[…].endswith | 48 | `titles[0].endswith(' Module')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `without_notice` | `text.removeprefix` | 34 |
| unresolved_call | `described_declaration` | `line.strip` | 41 |
| unresolved_call | `described_declaration` | `text.partition('\n## ')[0].split` | 41 |
| unresolved_call | `described_declaration` | `text.partition` | 41 |
| unresolved_call | `described_declaration` | `line[2:].strip` | 42 |
| unresolved_call | `described_declaration` | `line.startswith` | 42 |
| unresolved_call | `described_declaration` | `pattern.fullmatch` | 44 |
| unresolved_call | `described_declaration` | `titles[0].endswith` | 48 |

## Behavior

This flow starts at `described_declaration` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
