# wiki_git_policy Module

**Path:** `src/llm_wiki_cli/services/wiki_git_policy.py`

## Description

Read-only Git policy for handing generated wiki files to version control.

Git itself is the authority for this decision.  The source-inventory ignore
matcher intentionally implements only the subset of ignore semantics needed by
repository scans; it cannot account for repository-local excludes, configured
global excludes, linked worktrees, or paths which are already in the index.

The classifier is deliberately fail-closed.  Only an explicit ``included``
result permits callers to consider Git handoff guidance, and that result is not
itself authorization to stage or commit anything.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `dataclasses` | `dataclass` |
| `enum` | `Enum` |
| `llm_wiki_engine.host` | `HostCapabilityError`, `current_host` |
| `os` | `os` |
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/commands/generate_prompt_cmd.py"]
    n1["src/llm_wiki_cli/services/wiki_commits.py"]
    n2["src/llm_wiki_cli/services/wiki_git_delivery.py"]
    n3["src/llm_wiki_cli/services/wiki_git_policy.py"]
    n4["src/llm_wiki_engine/host.py"]
    n0 --> n3
    n1 --> n3
    n2 --> n3
    n2 --> n4
    n3 --> n4
    click n0 "../modules/generate_prompt_cmd.md"
    click n1 "../modules/wiki_commits.md"
    click n2 "../modules/wiki_git_delivery.md"
    click n3 "../modules/wiki_git_policy.md"
    click n4 "../modules/host.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [generate_prompt_cmd](../modules/generate_prompt_cmd.md) |
| Inbound | [wiki_commits](../modules/wiki_commits.md) |
| Inbound | [wiki_git_delivery](../modules/wiki_git_delivery.md) |
| Outbound | [host](../modules/host.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [WikiGitDisposition](../entities/WikiGitDisposition.md) | Enum | 44 | `str`, `Enum` | Whether Git permits wiki handoff instructions for a path. |
| [WikiGitPolicy](../entities/WikiGitPolicy.md) | Class | 53 | — | A bounded, non-sensitive result from local Git policy evaluation. |
| [_GitResult](../entities/GitResult.md) | Class | 69 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `classify_wiki_git_policy` | `(wiki_dir: str \| Path, *, cwd: Path \| None = None, timeout: float = _DEFAULT_TIMEOUT_SECONDS) -> WikiGitPolicy` | — | Classify the configured wiki path using the effective Git ignore rules. |
| `_indeterminate` | `(reason: str, *, repository_root: Path \| None = None, wiki_path: str \| None = None) -> WikiGitPolicy` | — | — |
| `_git_environment` | `(*, preserve_index: bool = False) -> dict[str, str]` | — | Keep exclude policy and, for staged reads, Git's active index only. |
| `_run_git` | `(root: Path, *arguments: str, timeout: float) -> _GitResult` | — | — |
