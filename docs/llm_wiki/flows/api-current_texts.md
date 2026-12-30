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
    participant p1 as generated_semantics_for_file
    participant p2 as _descriptions
    participant p3 as _repeated_rows
    participant p4 as _first_doc_line
    participant p5 as str
    participant p6 as inventory.get
    participant p7 as data.get
    participant p8 as int
    participant p9 as len (src/llm_wiki_cli/services…bed_pages.py:current_texts)
    participant p10 as file_data.get
    participant p11 as cls.get
    participant p12 as attr.get
    participant p13 as Counter
    participant p14 as duplicate_semantics.setdefault(…).append
    participant p15 as duplicate_semantics.setdefault
    participant p16 as tables.items
    participant p17 as texts.setdefault(…).append
    participant p18 as texts.setdefault
    participant p19 as record.get
    participant p20 as texts.items
    p0->>p1: generated_semantics_for_file
    p1->>p2: _descriptions
    p1->>p3: _repeated_rows
    p2->>p4: _first_doc_line
    p0-->>p5: str(record[...])
    p0-->>p6: inventory.get(owner.source_path)
    p0-->>p7: data.get('classes', (...))
    p0-->>p8: int(...)
    p0-->>p9: len (src/llm_wiki_cli/services…bed_pages.py:current_texts)(records)
    p1-->>p10: file_data.get('module_docstring', '')
    p1-->>p10: file_data.get('classes', [...])
    p1-->>p10: file_data.get('functions', [...])
    p1-->>p11: cls.get('docstring', '')
    p1-->>p12: attr.get('description')
    p1-->>p11: cls.get('attributes', [...])
    p1-->>p11: cls.get('methods', [...])
    p1-->>p10: file_data.get('classes', [...])
    p1-->>p13: Counter(...)
    p1-->>p10: file_data.get('classes', [...])
    p1-->>p10: file_data.get(table, [...])
    p1-->>p13: Counter
    p1-->>p10: file_data.get('classes', [...])
    p1-->>p11: cls.get(table, [...])
    p1-->>p14: duplicate_semantics.setdefault(…).append(...)
    p1-->>p15: duplicate_semantics.setdefault(name, [...])
    p3-->>p16: tables.items
    p3-->>p17: texts.setdefault(…).append(...)
    p3-->>p18: texts.setdefault(record[...], [...])
    p3-->>p19: record.get('description')
    p3-->>p20: texts.items
```

> Call sequence diagram shows 30 of 39 interactions; 9 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 6 (1 omitted); unresolved 21 of 23 (2 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/sync_manifest.py:_first_doc_line` | 6 | - | unresolved | 2 |
| `src/llm_wiki_engine/sync_manifest.py:generated_semantics_for_file` | 3 | [src/llm_wiki_engine/sync_manifest.py](../modules/sync_manifest.md) | internal | 4 |
| `src/llm_wiki_engine/sync_manifest.py:_repeated_rows` | 20 | [src/llm_wiki_engine/sync_manifest.py](../modules/sync_manifest.md) | internal | 1 |
| `src/llm_wiki_engine/sync_manifest.py:_repeated_rows` | 20 | - | external | 1 |
| `src/llm_wiki_cli/services/described_pages.py:current_texts` | 1 | [src/llm_wiki_engine/sync_manifest.py](../modules/sync_manifest.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 11; effect analysis evaluated: 11, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 11 source steps with known totals: observed: 39, emitted: 39, omitted: 0. Unavailable totals are excluded.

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

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| current_texts | inventory.get | 120 | `inventory.get(owner.source_path)` |
| current_texts | generated_semantics_for_file | 124 | `generated_semantics_for_file(owner.source_path, data)` |
| generated_semantics_for_file | file_data.get | 586 | `file_data.get('module_docstring', '')` |
| generated_semantics_for_file | _descriptions | 591 | `_descriptions(file_data.get(...))` |
| _descriptions | _first_doc_line | 542 | `_first_doc_line(record)` |
| _first_doc_line | info.get | 530 | `info.get('docstring', '')` |
| _first_doc_line | docstring.split | 531 | `docstring.split('\n')` |
| generated_semantics_for_file | file_data.get | 591 | `file_data.get('classes', [...])` |
| generated_semantics_for_file | _descriptions | 592 | `_descriptions(file_data.get(...))` |
| generated_semantics_for_file | file_data.get | 592 | `file_data.get('functions', [...])` |
| generated_semantics_for_file | cls.get | 596 | `cls.get('docstring', '')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `current_texts` | `inventory.get` | 120 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 586 |
| unresolved_call | `_first_doc_line` | `info.get` | 530 |
| unresolved_call | `_first_doc_line` | `docstring.split` | 531 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 591 |
| unresolved_call | `generated_semantics_for_file` | `file_data.get` | 592 |
| unresolved_call | `generated_semantics_for_file` | `cls.get` | 596 |
| step_limit | `current_texts` | `first 12 steps` | 0 |

## Behavior

This flow starts at `current_texts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
