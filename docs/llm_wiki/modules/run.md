# run Module

**Path:** `integrations/wiki-candidate/run.py`

## Description

Verify consumer inputs and retain the exact public wiki candidate checked by CI.

## Imports

| Source | Symbols |
|--------|---------|
| `checkout` | `accepted_inputs`, `verified_checkout`, `verified_target` |
| `difflib` | `difflib` |
| `json` | `json` |
| `llm_wiki_cli.services.publication_candidate` | `_read_tree`, `validate_publication_receipt` |
| `llm_wiki_cli.services.publication_impact` | `read_publication_document` |
| `llm_wiki_engine.knowledge_evidence` | `sha256_bytes` |
| `os` | `os` |
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `zipfile` | `ZIP_DEFLATED`, `ZipFile`, `ZipInfo` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["integrations/wiki-candidate/checkout.py"]
    n1["integrations/wiki-candidate/run.py"]
    n2["src/llm_wiki_cli/services/publication_candidate.py"]
    n3["src/llm_wiki_cli/services/publication_impact.py"]
    n4["src/llm_wiki_engine/knowledge_evidence.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n2 --> n3
    n2 --> n4
    n3 --> n4
    click n0 "../modules/checkout.md"
    click n1 "../modules/run.md"
    click n2 "../modules/publication_candidate.md"
    click n3 "../modules/publication_impact.md"
    click n4 "../modules/knowledge_evidence.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [checkout](../modules/checkout.md) |
| Outbound | [publication_candidate](../modules/publication_candidate.md) |
| Outbound | [publication_impact](../modules/publication_impact.md) |
| Outbound | [knowledge_evidence](../modules/knowledge_evidence.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `action_input` | `(name: str, default: str = '') -> str` | — | — |
| `run_cli` | `(action, options, consumer, evidence)` | — | — |
| `write_diff` | `(stream, path: str, before: bytes \| None, after: bytes \| None, operation: dict)` | — | — |
| `retain` | `(receipt, candidate, target, evidence)` | — | Build the upload from the same validated bytes used in the diff. |
| `run` | `(mode: str) -> None` | — | — |
