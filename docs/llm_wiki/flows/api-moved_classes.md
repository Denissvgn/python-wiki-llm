# moved_classes

**Entry point:** `moved_classes` (`api`)
**Source:** [page_custody](../modules/page_custody.md)
**Modules touched:** [page_custody](../modules/page_custody.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as moved_classes
    participant p1 as _moved_groups
    participant p2 as _moved_files
    participant p3 as _language
    participant p4 as _exclusive
    participant p5 as _moved_files.<locals>.traits
    participant p6 as Counter (src/llm_wiki_cli/services…e_custody.py:moved_classes)
    participant p7 as moves.items
    participant p8 as sorted
    participant p9 as defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)
    participant p10 as manifest.sources.items
    participant p11 as info.get
    participant p12 as before[…].add
    participant p13 as str (src/llm_wiki_cli/services…e_custody.py:_moved_groups)
    participant p14 as inventory.items
    participant p15 as data.get
    participant p16 as after[…].add
    participant p17 as before.keys
    participant p18 as after.keys
    participant p19 as len (src/llm_wiki_cli/services…e_custody.py:_moved_groups)
    participant p20 as earlier_traits(…).unrelated
    participant p21 as earlier_traits
    participant p22 as current_traits
    p0->>p1: _moved_groups
    p1->>p2: _moved_files
    p1->>p3: _language
    p2->>p4: _exclusive
    p2->>p5: _moved_files.<locals>.traits
    p0-->>p6: Counter (src/llm_wiki_cli/services…e_custody.py:moved_classes)(...)
    p0-->>p7: moves.items
    p0-->>p8: sorted(moves.items(...), key=...)
    p1-->>p9: defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(set)
    p1-->>p9: defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(set)
    p1-->>p10: manifest.sources.items
    p1-->>p11: info.get('entities', (...))
    p1-->>p12: before[…].add(path)
    p1-->>p11: info.get('language')
    p1-->>p13: str (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(name)
    p1-->>p14: inventory.items
    p1-->>p15: data.get('classes', (...))
    p1-->>p16: after[…].add(path)
    p1-->>p15: data.get('language')
    p1-->>p13: str (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(record[...])
    p1-->>p17: before.keys
    p1-->>p18: after.keys
    p1-->>p19: len (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(earlier)
    p1-->>p19: len (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(current)
    p1-->>p20: earlier_traits(…).unrelated(current_traits(...))
    p1-->>p21: earlier_traits(old, name)
    p1-->>p22: current_traits(new, name)
    p1-->>p21: earlier_traits(path, name)
    p1-->>p22: current_traits(path, name)
    p1-->>p13: str (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(...)
```

> Call sequence diagram shows 30 of 62 interactions; 32 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 9 of 17 (8 omitted); unresolved 16 of 34 (18 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/page_custody.py:_language` | 8 | - | unresolved | 1 |
| `src/llm_wiki_cli/services/page_custody.py:_language` | 8 | - | external | 1 |
| `src/llm_wiki_cli/services/page_custody.py:_moved_groups` | 2 | [src/llm_wiki_cli/services/page_custody.py](../modules/page_custody.md) | internal | 1 |
| `src/llm_wiki_cli/services/page_custody.py:_moved_files` | 26 | - | unresolved | 8 |
| `src/llm_wiki_cli/services/page_custody.py:_exclusive` | 28 | - | external | 4 |
| `src/llm_wiki_cli/services/page_custody.py:_exclusive` | 28 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/page_custody.py:_moved_files` | 26 | [src/llm_wiki_cli/services/page_custody.py](../modules/page_custody.md) | internal | 5 |
| `src/llm_wiki_cli/services/page_custody.py:_moved_files.<locals>.traits` | 40 | - | external | 1 |
> Omission summary shows 8 of 11 groups; 3 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 12; effect analysis evaluated: 12, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 12 source steps with known totals: observed: 36, emitted: 36, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. moved_classes"]
    s2["2. _moved_groups"]
    s3["3. defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)"]
    s4["4. defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)"]
    s5["5. manifest.sources.items"]
    s6["6. info.get"]
    s7["7. before[…].add"]
    s8["8. _language"]
    s9["9. _SAME_LANGUAGE.get"]
    s10["10. str (src/llm_wiki_cli/services/page_custody.py:_language)"]
    s11["11. info.get"]
    s12["12. str (src/llm_wiki_cli/services…e_custody.py:_moved_groups)"]
    s1 -->|"_moved_groups(manifest, inventory, source_content_hashes)"| s2
    s2 -. "defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(set)" .-> s3
    s2 -. "defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(set)" .-> s4
    s2 -. "manifest.sources.items(data not statically known)" .-> s5
    s2 -. "info.get('entities', (...))" .-> s6
    s2 -. "before[…].add(path)" .-> s7
    s2 -->|"_language(info.get(...))"| s8
    s8 -. "_SAME_LANGUAGE.get(str(...), value)" .-> s9
    s8 -. "str (src/llm_wiki_cli/services/page_custody.py:_language)(value)" .-> s10
    s2 -. "info.get('language')" .-> s11
    s2 -. "str (src/llm_wiki_cli/services…e_custody.py:_moved_groups)(name)" .-> s12
    b0["mutation moves.update"]
    s2 -. "mutation moves.update" .-> b0
    click s1 "../modules/page_custody.md"
    click s2 "../modules/page_custody.md"
    click s8 "../modules/page_custody.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `moved_classes` | `manifest: SyncManifest`, `inventory: Mapping[str, Mapping]`, `source_content_hashes: Mapping[str, str] \| None` | - | - | `...` |
| `_moved_groups` | `manifest: SyncManifest`, `inventory: Mapping[str, Mapping]`, `hashes: Mapping[str, str] \| None` | - | - | `moves` |
| `defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)` | - | - | - | - |
| `defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups)` | - | - | - | - |
| `manifest.sources.items` | - | - | - | - |
| `info.get` | - | - | - | - |
| `before[…].add` | - | - | - | - |
| `_language` | `value: object` | - | - | `_SAME_LANGUAGE.get(...)` |
| `_SAME_LANGUAGE.get` | - | - | - | - |
| `str (src/llm_wiki_cli/services/page_custody.py:_language)` | - | - | - | - |
| `info.get` | - | - | - | - |
| `str (src/llm_wiki_cli/services…e_custody.py:_moved_groups)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| moved_classes | _moved_groups | 400 | `_moved_groups(manifest, inventory, source_content_hashes)` |
| _moved_groups | defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups) | 309 | `defaultdict(set)` |
| _moved_groups | defaultdict (src/llm_wiki_cli/services…e_custody.py:_moved_groups) | 310 | `defaultdict(set)` |
| _moved_groups | manifest.sources.items | 311 | `manifest.sources.items(data not statically known)` |
| _moved_groups | info.get | 312 | `info.get('entities', (...))` |
| _moved_groups | before[…].add | 313 | `before[_language(info.get('language')), str(name)].add(path)` |
| _moved_groups | _language | 313 | `_language(info.get(...))` |
| _language | _SAME_LANGUAGE.get | 103 | `_SAME_LANGUAGE.get(str(...), value)` |
| _language | str (src/llm_wiki_cli/services/page_custody.py:_language) | 103 | `str(value)` |
| _moved_groups | info.get | 313 | `info.get('language')` |
| _moved_groups | str (src/llm_wiki_cli/services…e_custody.py:_moved_groups) | 313 | `str(name)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `moves.update` | `_moved_groups` | 333 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_moved_groups` | `defaultdict` | 309 |
| external_call | `_moved_groups` | `defaultdict` | 310 |
| unresolved_call | `_moved_groups` | `manifest.sources.items` | 311 |
| unresolved_call | `_moved_groups` | `info.get` | 312 |
| unresolved_call | `_moved_groups` | `before[_language(info.get('language')), str(name)].add` | 313 |
| unresolved_call | `_language` | `_SAME_LANGUAGE.get` | 103 |
| unresolved_call | `_moved_groups` | `info.get` | 313 |
| step_limit | `moved_classes` | `first 12 steps` | 0 |

## Behavior

This flow starts at `moved_classes` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
