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
    participant p1 as file_data.get
    participant p2 as _descriptions
    participant p3 as cls.get
    participant p4 as attr.get
    participant p5 as Counter
    participant p6 as duplicate_semantics.setdefault(…).append
    participant p7 as duplicate_semantics.setdefault
    participant p8 as _first_doc_line
    participant p9 as info.get
    participant p10 as docstring.split
    p0-->>p1: file_data.get('module_docstring', '')
    p0->>p2: _descriptions
    p0-->>p1: file_data.get('classes', [...])
    p0->>p2: _descriptions
    p0-->>p1: file_data.get('functions', [...])
    p0-->>p3: cls.get('docstring', '')
    p0-->>p4: attr.get('description')
    p0-->>p3: cls.get('attributes', [...])
    p0->>p2: _descriptions
    p0-->>p3: cls.get('methods', [...])
    p0-->>p1: file_data.get('classes', [...])
    p0-->>p5: Counter(...)
    p0-->>p1: file_data.get('classes', [...])
    p0-->>p1: file_data.get('classes', [...])
    p0->>p0: generated_semantics_for_file
    p0-->>p6: duplicate_semantics.setdefault(…).append(...)
    p0-->>p7: duplicate_semantics.setdefault(name, [...])
    p2->>p8: _first_doc_line
    p8-->>p9: info.get('docstring', '')
    p8-->>p10: docstring.split('\n')
```

> Call sequence diagram shows 20 of 20 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 14 of 14 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 6, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 16, emitted: 16, omitted: 0. Unavailable totals are excluded.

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
| `generated_semantics_for_file` | `filepath: str`, `file_data: Mapping[str, Any]` | - | `result[...]` | `result` |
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
| generated_semantics_for_file | file_data.get | 570 | `file_data.get('module_docstring', '')` |
| generated_semantics_for_file | _descriptions | 575 | `_descriptions(file_data.get(...))` |
| _descriptions | _first_doc_line | 542 | `_first_doc_line(record)` |
| _first_doc_line | info.get | 530 | `info.get('docstring', '')` |
| _first_doc_line | docstring.split | 531 | `docstring.split('\n')` |
| generated_semantics_for_file | file_data.get | 575 | `file_data.get('classes', [...])` |
| generated_semantics_for_file | _descriptions | 576 | `_descriptions(file_data.get(...))` |
| generated_semantics_for_file | file_data.get | 576 | `file_data.get('functions', [...])` |
| generated_semantics_for_file | cls.get | 580 | `cls.get('docstring', '')` |
| generated_semantics_for_file | attr.get | 583 | `attr.get('description')` |
| generated_semantics_for_file | cls.get | 584 | `cls.get('attributes', [...])` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 570 |
| unresolved_call | `_first_doc_line` | `info.get` | 530 |
| unresolved_call | `_first_doc_line` | `docstring.split` | 531 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 575 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 576 |
| unresolved_call | `generated_semantics_for_file` | `cls.get` | 580 |
| unresolved_call | `generated_semantics_for_file` | `attr.get` | 583 |
| unresolved_call | `generated_semantics_for_file` | `cls.get` | 584 |
| step_limit | `generated_semantics_for_file` | `first 12 steps` | 0 |

## Behavior

This flow starts at `generated_semantics_for_file` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
