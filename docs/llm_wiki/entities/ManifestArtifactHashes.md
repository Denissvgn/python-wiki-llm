# ManifestArtifactHashes

**Location:** `src/llm_wiki_engine/sync_manifest.py:453`
**Kind:** Class
**Bases:** —
**Module:** [sync_manifest](../modules/sync_manifest.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

All-or-none exact-byte commitment to the generated artifact set.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `surface_index_hash` | `str` | *required* | — |
| `knowledge_index_hash` | `str` | *required* | — |
| `evaluated_envelope_hash` | `str` | *required* | — |
| `governance_hash` | `str \| None` | `None` | — |
| `maintenance_adoption_hash` | `str \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |
| `to_payload` | `() -> dict[str, str]` | — | — |
| `from_payload` | `(value: object, field_name: str = 'artifact_hashes') -> ManifestArtifactHashes` | `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ManifestArtifactHashes (src/llm_wiki_engine/sync_manifest.py)"]
    n1["_validate_native_marker (src/llm_wiki_cli/services/documentation_wiki_input.py)"]
    n2["verify_bundle_commitments (src/llm_wiki_engine/knowledge_storage_access.py)"]
    n3["src/llm_wiki_engine/manifest_storage.py"]
    n4["ManifestArtifactHashes.from_payload (src/llm_wiki_engine/sync_manifest.py)"]
    n5["SyncManifest.with_artifact_hashes (src/llm_wiki_engine/sync_manifest.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/sync_manifest.md"
    click n1 "../modules/documentation_wiki_input.md"
    click n2 "../modules/knowledge_storage_access.md"
    click n3 "../modules/manifest_storage.md"
    click n4 "../modules/sync_manifest.md"
    click n5 "../modules/sync_manifest.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_manifest](../modules/sync_manifest.md) | 3 | `evaluated_envelope_hash`, `governance_hash`, `knowledge_index_hash`, `maintenance_adoption_hash`, `surface_index_hash` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_validate_native_marker` | type_reference | [documentation_wiki_input](../modules/documentation_wiki_input.md) | — |
| `verify_bundle_commitments` | type_reference | [knowledge_storage_access](../modules/knowledge_storage_access.md) | — |
| `manifest_storage` | import | [manifest_storage](../modules/manifest_storage.md) | — |
| `ManifestArtifactHashes.from_payload` | call | [sync_manifest](../modules/sync_manifest.md) | 1 |
| `ManifestArtifactHashes.from_payload` | type_reference | [sync_manifest](../modules/sync_manifest.md) | — |
| `SyncManifest.with_artifact_hashes` | call | [sync_manifest](../modules/sync_manifest.md) | 1 |
