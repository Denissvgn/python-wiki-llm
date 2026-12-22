# __init__ Module

**Path:** `src/llm_wiki_engine/__init__.py`

## Description

Standard-library-only core of the LLM Wiki engine.

The modules in this package hold the parts of the engine that need nothing
beyond the Python standard library: canonical JSON encodings and digests,
the host boundary (processes, environment, working directory, clock), path
and request validation, the knowledge graph and evidence vocabularies, wiki
surface and media rules, search ranking, and validators for the published
JSON formats. They import only the standard library and each other.

``agent-wiki-cli`` builds the code-documentation product on top of this
package. Import these modules from ``llm_wiki_engine``; the few
``llm_wiki_cli.services.<module>`` paths that still resolve to them are
deprecated aliases.

## Imports

| Source | Symbols |
|--------|---------|
| `.engine` | `Engine` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["integrations/wiki-candidate/provider.py"]
    n1["integrations/wiki-integrity/drift/deliver.py"]
    n2["src/llm_wiki_cli/services/analysis_capture.py"]
    n3["src/llm_wiki_cli/services/drift_snapshots.py"]
    n4["src/llm_wiki_cli/services/knowledge_maintenance.py"]
    n5["src/llm_wiki_cli/services/knowledge_reuse.py"]
    n6["src/llm_wiki_engine/__init__.py"]
    n7["src/llm_wiki_engine/engine.py"]
    n0 --> n6
    n1 --> n6
    n2 --> n6
    n3 --> n2
    n3 --> n6
    n4 --> n2
    n4 --> n6
    n5 --> n6
    n6 --> n7
    click n0 "../modules/provider.md"
    click n1 "../modules/deliver.md"
    click n2 "../modules/analysis_capture.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/knowledge_maintenance.md"
    click n5 "../modules/knowledge_reuse.md"
    click n6 "../modules/llm_wiki_engine___init__.md"
    click n7 "../modules/engine.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [provider](../modules/provider.md) |
| Inbound | [deliver](../modules/deliver.md) |
| Inbound | [analysis_capture](../modules/analysis_capture.md) |
| Inbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Inbound | [knowledge_maintenance](../modules/knowledge_maintenance.md) |
| Inbound | [knowledge_reuse](../modules/knowledge_reuse.md) |
| Outbound | [engine](../modules/engine.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `__getattr__` | `(name: str)` | — | — |
