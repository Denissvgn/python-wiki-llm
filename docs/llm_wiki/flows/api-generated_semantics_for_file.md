# generated_semantics_for_file

**Entry point:** `generated_semantics_for_file` (`api`)
**Source:** [sync_manifest](../modules/sync_manifest.md)
**Modules touched:** [sync_manifest](../modules/sync_manifest.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as generated_semantics_for_file
    participant p1 as _descriptions
    participant p2 as _repeated_rows
    participant p3 as _first_doc_line
    participant p4 as Counter
    participant p5 as file_data.get
    participant p6 as cls.get
    participant p7 as attr.get
    participant p8 as duplicate_semantics.setdefault(…).append
    participant p9 as duplicate_semantics.setdefault
    participant p10 as tables.items
    participant p11 as texts.setdefault(…).append
    participant p12 as texts.setdefault
    participant p13 as record.get
    participant p14 as texts.items
    participant p15 as len
    participant p16 as info.get
    participant p17 as docstring.split
    p0->>p1: _descriptions
    p0->>p2: _repeated_rows
    p0->>p0: generated_semantics_for_file
    p1->>p3: _first_doc_line
    p0-->>p4: Counter(...)
    p0-->>p5: file_data.get('module_docstring', '')
    p0-->>p5: file_data.get('classes', [...])
    p0-->>p5: file_data.get('functions', [...])
    p0-->>p6: cls.get('docstring', '')
    p0-->>p7: attr.get('description')
    p0-->>p6: cls.get('attributes', [...])
    p0-->>p6: cls.get('methods', [...])
    p0-->>p5: file_data.get('classes', [...])
    p0-->>p5: file_data.get('classes', [...])
    p0-->>p5: file_data.get(table, [...])
    p0-->>p4: Counter
    p0-->>p5: file_data.get('classes', [...])
    p0-->>p6: cls.get(table, [...])
    p0-->>p8: duplicate_semantics.setdefault(…).append(...)
    p0-->>p9: duplicate_semantics.setdefault(name, [...])
    p2-->>p10: tables.items
    p2-->>p11: texts.setdefault(…).append(...)
    p2-->>p12: texts.setdefault(record[...], [...])
    p2-->>p13: record.get('description')
    p2-->>p14: texts.items
    p2-->>p15: len(rows)
    p3-->>p16: info.get('docstring', '')
    p3-->>p17: docstring.split('\n')
    p0->>p1: _descriptions
    p0->>p1: _descriptions
```

> Call sequence diagram shows 30 of 32 interactions; 2 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 3 (0 omitted); unresolved 21 of 21 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/sync_manifest.py:_repeated_rows` | 18 | [src/llm_wiki_engine/sync_manifest.py](../modules/sync_manifest.md) | internal | 1 |
| `src/llm_wiki_engine/sync_manifest.py:generated_semantics_for_file` | 1 | [src/llm_wiki_engine/sync_manifest.py](../modules/sync_manifest.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 9, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 9 source steps with known totals: observed: 28, emitted: 28, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. generated_semantics_for_file"]
    s2["2. file_data.get"]
    s3["3. _descriptions"]
    s4["4. _first_doc_line"]
    s5["5. info.get"]
    s6["6. docstring.split"]
    s7["7. file_data.get"]
    s8["8. _descriptions"]
    s9["9. file_data.get"]
    s10["10. cls.get"]
    s11["11. attr.get"]
    s12["12. cls.get"]
    s1 -. "file_data.get('module_docstring', '')" .-> s2
    s1 -->|"_descriptions(file_data.get(...))"| s3
    s3 -->|"_first_doc_line(record)"| s4
    s4 -. "info.get('docstring', '')" .-> s5
    s4 -. "docstring.split('\n')" .-> s6
    s1 -. "file_data.get('classes', [...])" .-> s7
    s1 -->|"_descriptions(file_data.get(...))"| s8
    s1 -. "file_data.get('functions', [...])" .-> s9
    s1 -. "cls.get('docstring', '')" .-> s10
    s1 -. "attr.get('description')" .-> s11
    s1 -. "cls.get('attributes', [...])" .-> s12
    click s1 "../modules/sync_manifest.md"
    click s3 "../modules/sync_manifest.md"
    click s4 "../modules/sync_manifest.md"
    click s8 "../modules/sync_manifest.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `generated_semantics_for_file` | `filepath: str`, `file_data: Mapping[str, Any]` | - | `seen[...]`, `result[...]`, `result[...]` | `result` |
| `file_data.get` | - | - | - | - |
| `_descriptions` | `records: Iterable[Mapping[str, Any]]` | - | - | `result` |
| `_first_doc_line` | `info: Mapping[str, Any]` | - | - | `...` |
| `info.get` | - | - | - | - |
| `docstring.split` | - | - | - | - |
| `file_data.get` | - | - | - | - |
| `_descriptions` | `records: Iterable[Mapping[str, Any]]` | - | - | `result` |
| `file_data.get` | - | - | - | - |
| `cls.get` | - | - | - | - |
| `attr.get` | - | - | - | - |
| `cls.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| generated_semantics_for_file | file_data.get | 586 | `file_data.get('module_docstring', '')` |
| generated_semantics_for_file | _descriptions | 591 | `_descriptions(file_data.get(...))` |
| _descriptions | _first_doc_line | 542 | `_first_doc_line(record)` |
| _first_doc_line | info.get | 530 | `info.get('docstring', '')` |
| _first_doc_line | docstring.split | 531 | `docstring.split('\n')` |
| generated_semantics_for_file | file_data.get | 591 | `file_data.get('classes', [...])` |
| generated_semantics_for_file | _descriptions | 592 | `_descriptions(file_data.get(...))` |
| generated_semantics_for_file | file_data.get | 592 | `file_data.get('functions', [...])` |
| generated_semantics_for_file | cls.get | 596 | `cls.get('docstring', '')` |
| generated_semantics_for_file | attr.get | 599 | `attr.get('description')` |
| generated_semantics_for_file | cls.get | 600 | `cls.get('attributes', [...])` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 586 |
| unresolved_call | `_first_doc_line` | `info.get` | 530 |
| unresolved_call | `_first_doc_line` | `docstring.split` | 531 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 591 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 592 |
| unresolved_call | `generated_semantics_for_file` | `cls.get` | 596 |
| unresolved_call | `generated_semantics_for_file` | `attr.get` | 599 |
| unresolved_call | `generated_semantics_for_file` | `cls.get` | 600 |
| step_limit | `generated_semantics_for_file` | `first 12 steps` | 0 |

## Behavior

This flow starts at `generated_semantics_for_file` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
