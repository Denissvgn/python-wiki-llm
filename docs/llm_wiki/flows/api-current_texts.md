# current_texts

**Entry point:** `current_texts` (`api`)
**Source:** [described_pages](../modules/described_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [sync_manifest](../modules/sync_manifest.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as current_texts
    participant p1 as inventory.get
    participant p2 as generated_semantics_for_file
    participant p3 as data.get
    participant p4 as str
    participant p5 as int
    participant p6 as len
    participant p7 as file_data.get
    participant p8 as _descriptions
    participant p9 as cls.get
    participant p10 as attr.get
    participant p11 as Counter
    participant p12 as duplicate_semantics.setdefault(…).append
    participant p13 as duplicate_semantics.setdefault
    participant p14 as _first_doc_line
    participant p15 as info.get
    participant p16 as docstring.split
    p0-->>p1: inventory.get(owner.source_path)
    p0->>p2: generated_semantics_for_file
    p0-->>p3: data.get('classes', (...))
    p0-->>p4: str(record[...])
    p0-->>p5: int(...)
    p0-->>p6: len(records)
    p0->>p2: generated_semantics_for_file
    p2-->>p7: file_data.get('module_docstring', '')
    p2->>p8: _descriptions
    p2-->>p7: file_data.get('classes', [...])
    p2->>p8: _descriptions
    p2-->>p7: file_data.get('functions', [...])
    p2-->>p9: cls.get('docstring', '')
    p2-->>p10: attr.get('description')
    p2-->>p9: cls.get('attributes', [...])
    p2->>p8: _descriptions
    p2-->>p9: cls.get('methods', [...])
    p2-->>p7: file_data.get('classes', [...])
    p2-->>p11: Counter(...)
    p2-->>p7: file_data.get('classes', [...])
    p2-->>p7: file_data.get('classes', [...])
    p2->>p2: generated_semantics_for_file
    p2-->>p12: duplicate_semantics.setdefault(…).append(...)
    p2-->>p13: duplicate_semantics.setdefault(name, [...])
    p8->>p14: _first_doc_line
    p14-->>p15: info.get('docstring', '')
    p14-->>p16: docstring.split('\n')
```

> Call sequence diagram shows 27 of 27 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 16 of 16 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 8, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 25, emitted: 25, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. current_texts"]
    s2["2. inventory.get"]
    s3["3. generated_semantics_for_file"]
    s4["4. file_data.get"]
    s5["5. _descriptions"]
    s6["6. _first_doc_line"]
    s7["7. info.get"]
    s8["8. docstring.split"]
    s9["9. file_data.get"]
    s10["10. _descriptions"]
    s11["11. file_data.get"]
    s12["12. cls.get"]
    s1 -. "inventory.get(owner.source_path)" .-> s2
    s1 -->|"generated_semantics_for_file(owner.source_path, data)"| s3
    s3 -. "file_data.get('module_docstring', '')" .-> s4
    s3 -->|"_descriptions(file_data.get(...))"| s5
    s5 -->|"_first_doc_line(record)"| s6
    s6 -. "info.get('docstring', '')" .-> s7
    s6 -. "docstring.split('\n')" .-> s8
    s3 -. "file_data.get('classes', [...])" .-> s9
    s3 -->|"_descriptions(file_data.get(...))"| s10
    s3 -. "file_data.get('functions', [...])" .-> s11
    s3 -. "cls.get('docstring', '')" .-> s12
    click s1 "../modules/described_pages.md"
    click s3 "../modules/sync_manifest.md"
    click s5 "../modules/sync_manifest.md"
    click s6 "../modules/sync_manifest.md"
    click s10 "../modules/sync_manifest.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `current_texts` | `inventory: Mapping[str, Mapping]`, `owner: ManifestPageSource` | - | - | `None`, `...`, `...` |
| `inventory.get` | - | - | - | - |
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

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| current_texts | inventory.get | 78 | `inventory.get(owner.source_path)` |
| current_texts | generated_semantics_for_file | 82 | `generated_semantics_for_file(owner.source_path, data)` |
| generated_semantics_for_file | file_data.get | 570 | `file_data.get('module_docstring', '')` |
| generated_semantics_for_file | _descriptions | 575 | `_descriptions(file_data.get(...))` |
| _descriptions | _first_doc_line | 542 | `_first_doc_line(record)` |
| _first_doc_line | info.get | 530 | `info.get('docstring', '')` |
| _first_doc_line | docstring.split | 531 | `docstring.split('\n')` |
| generated_semantics_for_file | file_data.get | 575 | `file_data.get('classes', [...])` |
| generated_semantics_for_file | _descriptions | 576 | `_descriptions(file_data.get(...))` |
| generated_semantics_for_file | file_data.get | 576 | `file_data.get('functions', [...])` |
| generated_semantics_for_file | cls.get | 580 | `cls.get('docstring', '')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `current_texts` | `inventory.get` | 78 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 570 |
| unresolved_call | `_first_doc_line` | `info.get` | 530 |
| unresolved_call | `_first_doc_line` | `docstring.split` | 531 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 575 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 576 |
| unresolved_call | `generated_semantics_for_file` | `cls.get` | 580 |
| step_limit | `current_texts` | `first 12 steps` | 0 |

## Behavior

This flow starts at `current_texts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
