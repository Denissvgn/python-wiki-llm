# are_unrelated

**Entry point:** `are_unrelated` (`api`)
**Source:** [page_custody](../modules/page_custody.md)
**Modules touched:** [page_custody](../modules/page_custody.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as are_unrelated
    participant p1 as _Traits
    participant p2 as _summaries
    participant p3 as _described
    participant p4 as _members
    participant p5 as frozenset (src/llm_wiki_cli/services…e_custody.py:are_unrelated)
    participant p6 as texts.get
    participant p7 as before.unrelated
    participant p8 as text.strip().partition
    participant p9 as str
    participant p10 as semantics.get (src/llm_wiki_cli/services/page_custody.py:_members)
    participant p11 as text.strip
    participant p12 as semantics.get (src/llm_wiki_cli/services/page_custody.py:_described)
    participant p13 as frozenset (src/llm_wiki_cli/services/page_custody.py:_members)
    participant p14 as text.startswith
    participant p15 as n.startswith
    participant p16 as frozenset (src/llm_wiki_cli/services/page_custody.py:_summaries)
    participant p17 as n.endswith
    participant p18 as text.partition(…)[…].strip
    participant p19 as text.partition
    participant p20 as ' '.join
    participant p21 as text.split
    p0->>p1: _Traits
    p0->>p2: _summaries
    p0->>p3: _described
    p0->>p4: _members
    p0-->>p5: frozenset (src/llm_wiki_cli/services…e_custody.py:are_unrelated)((...))
    p0-->>p6: texts.get('classes', (...))
    p0-->>p6: texts.get('functions', (...))
    p0-->>p7: before.unrelated(after)
    p2-->>p8: text.strip().partition('\n\n')
    p3-->>p9: str(...)
    p4-->>p10: semantics.get (src/llm_wiki_cli/services/page_custody.py:_members)(group)
    p2-->>p11: text.strip
    p3-->>p12: semantics.get (src/llm_wiki_cli/services/page_custody.py:_described)('description')
    p4-->>p13: frozenset (src/llm_wiki_cli/services/page_custody.py:_members)(...)
    p2-->>p11: text.strip
    p3-->>p14: text.startswith('_Auto-generated from `')
    p4-->>p15: n.startswith('__')
    p2-->>p16: frozenset (src/llm_wiki_cli/services/page_custody.py:_summaries)(...)
    p4-->>p17: n.endswith('__')
    p2-->>p18: text.partition(…)[…].strip
    p2-->>p19: text.partition('\n')
    p2-->>p20: ' '.join(text.split(...))
    p2-->>p21: text.split
```

> Call sequence diagram shows 23 of 23 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 15 of 15 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 4, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 9, emitted: 9, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `are_unrelated` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_Traits` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_summaries` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `text.strip().partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `frozenset (src/llm_wiki_cli/services/page_custody.py:_summaries)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.partition(…)[…].strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `' '.join` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.split` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_described` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. are_unrelated"]
    s2["2. _Traits"]
    s3["3. _summaries"]
    s4["4. text.strip().partition"]
    s5["5. text.strip"]
    s6["6. text.strip"]
    s7["7. frozenset (src/llm_wiki_cli/services/page_custody.py:_summaries)"]
    s8["8. text.partition(…)[…].strip"]
    s9["9. text.partition"]
    s10["10. ' '.join"]
    s11["11. text.split"]
    s12["12. _described"]
    s1 -->|"_Traits(_summaries(...), ...)"| s2
    s1 -->|"_summaries([...])"| s3
    s3 -. "text.strip().partition('\n\n')" .-> s4
    s3 -. "text.strip(data not statically known)" .-> s5
    s3 -. "text.strip(data not statically known)" .-> s6
    s3 -. "frozenset (src/llm_wiki_cli/services/page_custody.py:_summaries)(...)" .-> s7
    s3 -. "text.partition(…)[…].strip(data not statically known)" .-> s8
    s3 -. "text.partition('\n')" .-> s9
    s3 -. "' '.join(text.split(...))" .-> s10
    s3 -. "text.split(data not statically known)" .-> s11
    s1 -->|"_described(texts)"| s12
    click s1 "../modules/page_custody.md"
    click s2 "../modules/page_custody.md"
    click s3 "../modules/page_custody.md"
    click s12 "../modules/page_custody.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `are_unrelated` | `left: Mapping`, `right: Mapping` | - | - | `before.unrelated(...)` |
| `_Traits` | - | - | - | - |
| `_summaries` | `descriptions: Iterable[str]` | - | - | `frozenset(...)` |
| `text.strip().partition` | - | - | - | - |
| `text.strip` | - | - | - | - |
| `text.strip` | - | - | - | - |
| `frozenset (src/llm_wiki_cli/services/page_custody.py:_summaries)` | - | - | - | - |
| `text.partition(…)[…].strip` | - | - | - | - |
| `text.partition` | - | - | - | - |
| `' '.join` | - | - | - | - |
| `text.split` | - | - | - | - |
| `_described` | `semantics: Mapping` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| are_unrelated | _Traits | 284 | `_Traits(_summaries(...), ...)` |
| are_unrelated | _summaries | 284 | `_summaries([...])` |
| _summaries | text.strip().partition | 278 | `text.strip().partition('\n\n')` |
| _summaries | text.strip | 278 | `text.strip(data not statically known)` |
| _summaries | text.strip | 278 | `text.strip(data not statically known)` |
| _summaries | frozenset (src/llm_wiki_cli/services/page_custody.py:_summaries) | 279 | `frozenset(...)` |
| _summaries | text.partition(…)[…].strip | 279 | `text.partition('\n')[0].strip(data not statically known)` |
| _summaries | text.partition | 279 | `text.partition('\n')` |
| _summaries | ' '.join | 279 | `' '.join(text.split(...))` |
| _summaries | text.split | 279 | `text.split(data not statically known)` |
| are_unrelated | _described | 284 | `_described(texts)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_summaries` | `text.strip().partition` | 278 |
| unresolved_call | `_summaries` | `text.strip` | 278 |
| external_call | `_summaries` | `frozenset` | 279 |
| unresolved_call | `_summaries` | `text.partition('\n')[0].strip` | 279 |
| unresolved_call | `_summaries` | `text.partition` | 279 |
| unresolved_call | `_summaries` | `' '.join` | 279 |
| unresolved_call | `_summaries` | `text.split` | 279 |
| step_limit | `are_unrelated` | `first 12 steps` | 0 |

## Behavior

This flow starts at `are_unrelated` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
