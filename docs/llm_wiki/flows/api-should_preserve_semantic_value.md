# should_preserve_semantic_value

**Entry point:** `should_preserve_semantic_value` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as should_preserve_semantic_value
    participant p1 as is_placeholder_description
    participant p2 as isinstance
    participant p3 as (…).strip (src/llm_wiki_engine/markd…ld_preserve_semantic_value)
    participant p4 as (…).strip (src/llm_wiki_engine/markd…preserve_semantic_value, 1)
    participant p5 as value.strip
    participant p6 as _AUTO_GENERATED_RE.match
    p0->>p1: is_placeholder_description
    p0-->>p2: isinstance(old_generated, str)
    p0-->>p3: (…).strip (src/llm_wiki_engine/markd…ld_preserve_semantic_value)
    p0-->>p4: (…).strip (src/llm_wiki_engine/markd…preserve_semantic_value, 1)
    p1-->>p5: value.strip
    p1-->>p6: _AUTO_GENERATED_RE.match(stripped)
```

> Call sequence diagram shows 6 of 6 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 4 of 4 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 9, emitted: 9, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. should_preserve_semantic_value"]
    s2["2. is_placeholder_description"]
    s3["3. value.strip"]
    s4["4. _AUTO_GENERATED_RE.match"]
    s5["5. isinstance"]
    s6["6. (…).strip (src/llm_wiki_engine/markd…ld_preserve_semantic_value)"]
    s7["7. (…).strip (src/llm_wiki_engine/markd…preserve_semantic_value, 1)"]
    s1 -->|"is_placeholder_description(existing)"| s2
    s2 -. "value.strip(data not statically known)" .-> s3
    s2 -. "_AUTO_GENERATED_RE.match(stripped)" .-> s4
    s1 -. "isinstance(old_generated, str)" .-> s5
    s1 -. "(…).strip (src/llm_wiki_engine/markd…ld_preserve_semantic_value)(data not statically known)" .-> s6
    s1 -. "(…).strip (src/llm_wiki_engine/markd…preserve_semantic_value, 1)(data not statically known)" .-> s7
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `should_preserve_semantic_value` | `existing: str \| None`, `generated: str \| None`, `old_generated: str \| tuple[str, ...] \| None` | - | - | `False`, `...` |
| `is_placeholder_description` | `value: str \| None` | - | - | `True`, `True`, `...` |
| `value.strip` | - | - | - | - |
| `_AUTO_GENERATED_RE.match` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `(…).strip (src/llm_wiki_engine/markd…ld_preserve_semantic_value)` | - | - | - | - |
| `(…).strip (src/llm_wiki_engine/markd…preserve_semantic_value, 1)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| should_preserve_semantic_value | is_placeholder_description | 624 | `is_placeholder_description(existing)` |
| is_placeholder_description | value.strip | 607 | `value.strip(data not statically known)` |
| is_placeholder_description | _AUTO_GENERATED_RE.match | 610 | `_AUTO_GENERATED_RE.match(stripped)` |
| should_preserve_semantic_value | isinstance | 626 | `isinstance(old_generated, str)` |
| should_preserve_semantic_value | (…).strip (src/llm_wiki_engine/markd…ld_preserve_semantic_value) | 627 | `(existing or '').strip(data not statically known)` |
| should_preserve_semantic_value | (…).strip (src/llm_wiki_engine/markd…preserve_semantic_value, 1) | 628 | `(text or '').strip(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `is_placeholder_description` | `value.strip` | 607 |
| unresolved_call | `is_placeholder_description` | `_AUTO_GENERATED_RE.match` | 610 |
| external_call | `should_preserve_semantic_value` | `isinstance` | 626 |
| unresolved_call | `should_preserve_semantic_value` | `(existing or '').strip` | 627 |
| unresolved_call | `should_preserve_semantic_value` | `(text or '').strip` | 628 |

## Behavior

This flow starts at `should_preserve_semantic_value` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
