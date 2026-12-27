# module_retirement Module

**Path:** `src/llm_wiki_cli/services/module_retirement.py`

## Description

Retire missing-source modules only when their complete renderer output is known.

## Imports

| Source | Symbols |
|--------|---------|
| `.source_snapshot` | `confirmed_missing_source_paths` |
| `collections` | `Counter`, `defaultdict`, `deque` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.filesystem_guard` | `unlink_guarded_bytes` |
| `llm_wiki_engine.historical_sources` | `STALE_HEADER`, `read_records`, `latest_released_pages` |
| `llm_wiki_engine.host` | `emit` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_evidence` | `is_valid_sha256`, `sha256_bytes` |
| `llm_wiki_engine.knowledge_links` | `iter_retained_page_links` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.markdown_sections` | `normalize_markdown` |
| `llm_wiki_engine.source_retirement` | `SourceRetirementError` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `markdown_it` | `MarkdownIt` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/module_retirement.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/module_retirement.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DeselectedPageEvidence](../entities/DeselectedPageEvidence.md) | 68 | — | Whole-body evidence for concept pages leaving the selected scope. |
| [ModuleRetirementPlan](../entities/ModuleRetirementPlan.md) | 102 | — | Potential removals and retained pages, independent of write permission. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `rendered_hash` | `(text)` | — | — |
| `_basis` | `(manifest, path)` | — | — |
| `body_records` | `(manifest, rendered, prior, moved = ())` | — | Carry commitments only across an identical source coordinate and source hash. |
| `_matches_generated_body` | `(manifest, path, raw, row)` | — | — |
| `inspect_deselections` | `(wiki_dir, manifest, committed, paths) -> DeselectedPageEvidence` | — | Inspect prior mappings before pruning. This does not select pages for deletion. |
| `plan` | `(options, manifest, committed, snapshot, inventory, transitions, generation_inputs) -> ModuleRetirementPlan` | — | Select exact preimages before sync can change either pages or source mappings. |
| `confirm_absence` | `(snapshot, sources)` | — | — |
| `retained_documents` | `(content_by_path, reader)` | — | Include nested and root Markdown outside the generated page registry. |
| `local_alias_resolver` | `(live_wiki_dir, candidates)` | — | Require an actual filesystem alias before treating a spelling as a retained link. |
| `retire` | `(wiki_dir, candidates, snapshot, surface, live_wiki_dir)` | — | Check links in the final projected pages, then unlink against the planned bytes. |
