# Wiki guide

[Back to README](../README.md) · [Command reference](cli-reference.md)

Use this guide to understand the generated wiki, choose source inputs, and
configure an agent. For the shortest setup, start with the
[README quick start](../README.md#quick-start).
The [examples](../examples/README.md) provide complete Python, FastAPI, Go HTTP,
and plugin projects with commands and expected output.

- [Wiki pages and content ownership](#what-it-creates)
- [Supported inputs](#supported-inputs), [source selection](#source-selection), and [Haskell details](#haskell-inputs)
- [Agent support](#agent-support), including [autonomous agents](#for-autonomous-agents)
- [Installation options](#installation) and [setup details](#quick-start)
- [Working from source](#working-from-source)
- [Interpreting validation](#interpreting-validation)

## What It Creates

The default wiki lives at `docs/llm_wiki/`. Its page taxonomy is defined by the
canonical wiki surface registry:

| Surface | Role | What belongs there |
|---|---|---|
| `index.md` | mixed | Registry-backed landing page with page-kind counts and navigation for generated pages. |
| `log.md` | generated / agent-appended | Append-only architectural change log. |
| `entities/` | semantic | Class, struct, interface, and type pages with generated structure and relationship summaries. |
| `modules/` | semantic | Source-file pages with generated imports, symbols, and local dependency maps. |
| `workflows/` | mixed | Detected or manually maintained cross-module flow pages. |
| `guides/` | semantic | Agent-authored navigation, operator, and contributor guides. |
| `flows/` | mixed | User-flow pages, one per detected entry point, with bounded generated Mermaid call and data-flow diagrams. |
| `infrastructure/` | mixed | Dockerfile, Compose, CI, Kubernetes, deployment and targeted runtime/config YAML pages. |
| `api-contracts.md` | mixed | Optional production HTTP contract inventory generated from static FastAPI declarations or an exported OpenAPI document; `## Notes` is semantic. |
| `dependencies.md` | mixed | Optional internal and external dependency architecture page. |
| `load-order.md` | mixed | Optional load-order, cycle, and startup-caveat architecture page. |

### Generated state and content ownership

When a declaration disappears from a source module that remains in the selected
inventory, ordinary sync retains its entity page as source history. The index
lists it under **Retired source members**, and native reads carry the explicit
`llm-wiki/source-retirement` qualification. Historical evidence stays historical;
unknown provenance stays unknown. This source observation does not author a
concept lifecycle change or a human review.

Retained manifest ownership lets ordinary sync recover a previously unqualified
removed-member page. A declaration that reappears in its source gets its page
and authored context back. After its whole file was gone, this needs the same
file content. An unrelated declaration with the same page name gets a page of
its own, and the retained page makes room under a longer name. See
[When code moves](automation.md#when-code-moves). After a merge of two branches
that have both run sync, the pages of both continue with their classes and
files. See [When you merge branches](automation.md#when-you-merge-branches).

Previously documented sources with no documentable inventory receive a narrow
parser qualification: a valid empty module retains its module page and source
commitment while its removed members become history. A source the built-in
Python parser classifies as a static self-module alias
(`sys.modules[__name__] = impl`) no longer owns pages: sync treats it like a
removed source, so declarations that moved to another module keep their pages
and the module page is marked stale for audit. When the moved module keeps the
same page name, it continues that page with its authored text instead, and
so do its classes, including those whose pages carry the module's name.
Parse failures, unreported outcomes and unavailable coverage stop that
transition. A stale Markdown header alone does not establish retirement
authority.

Retained empty modules remain explicit in the owning manifest. Lint and live
native reads request those exact parser records, preserving the distinction
between an empty module and a missing source. Analysis caches retain attributable
outcomes; missing qualifications are rebuilt through the same scoped parser
route. This does not add every otherwise-undocumented empty file to the wiki.

Discovery-policy impact queries report Go, Rust and Haskell parse and read
failures at the selected file boundary. Successful parsed records remain
available alongside failed files; missing helpers, invalid helper responses,
and process failures retain their separate coverage or batch qualifications.
An omitted outcome remains unavailable and cannot establish an empty module or
authorize source-member retirement. Ordinary extraction keeps its inventory
format; these diagnostics are an opt-in analysis contract.

The wiki also contains `.llm-wiki-manifest.json`, the operational source,
evidence, and artifact-commit state used by incremental sync and strict
linting; `.llm-wiki-surface.json`, the deterministic machine-readable index of
canonical pages, source mappings, surface counts, flow metadata,
dependency-page presence, and internal wiki links; and the experimental
`.llm-wiki-knowledge.json`, a deterministic evidence-aware projection of those
canonical pages. The manifest commits both projections as one CLI-owned
snapshot. Update these generated files through the CLI. Current setup selects
indexed-v8 manifest storage and packed-v4-deflate knowledge when the native
wiki is created. Older unadopted wikis can have a v5 manifest.
[Ordinary review adoption](maintenance.md)
adds durable pending and acknowledged section records and an immutable marker
using flat v7 or indexed v8 storage. Use `llm-wiki reference behavior` for
the [installed provider's defaults](cli-reference-data.md#export-installed-behavior-facts).
The experimental knowledge projection records evidence. Its
observation-versus-freshness model,
availability states, strict-lint policy, context filters, API/MCP envelopes,
bounds, and no-execution rules are documented in
[Native knowledge reads][native-knowledge]. Projects that opt into durable
identity also version `.llm-wiki-governance.json`, the narrow authority for
stable UIDs, aliases, lifecycle events, and scoped human reviews. Generated
knowledge and manifest data only commit and project that ledger. Disposable
machine-check results live separately in `.llm-wiki-verification.json`.
Generated Mermaid diagrams, including bounded call-sequence, data-flow,
dependency, and relationship diagrams when present, plus generated tables,
links, headings, canonical filenames, and machine-readable artifacts are
CLI-owned and may be regenerated by `sync`. Agents should edit semantic prose
instead:
descriptions, workflow notes, guide prose, `flows/*` `## Behavior` sections,
architecture-page `## Notes` sections, custom `index.md` notes, and concise
`log.md` summaries.
The renderer normalizes and bounds labels while preserving printable Unicode,
grammar-escapes source-derived text, and emits only validated relative diagram
links with URL characters percent-encoded. When a visualization cannot show
every analyzed item within its node, line, and character budgets, its omission
note identifies the bounded projection. Generated tables must also be read
according to their stated limits: entity relationship reference tables show at
most 12 logical rows and report exact coverage and omission counts when
truncated. That table is a presentation summary, not an exhaustive line-level
call-site record.
Full bootstrap renders entity `## Relationships` sections with bounded Mermaid
diagrams and compact reference tables when relationship metadata exists. When
dependency analysis is enabled, module pages also get a generated
`## Local dependency map` section with a bounded Mermaid mini-map, neighbor
tables, cycle highlighting, external package counts, and concise empty-state
notes instead of blank diagram fences. Haskell declaration entity relationship
summaries use `Module | Declaration kind` instead of Python-oriented methods
and attributes columns.

### Query and export interfaces

Registry-backed surfaces are distributed through the available query and mirror
interfaces. The MCP server exposes read-only resources, search, and status
counts for the same surface kinds. The supported Python API exposes source
inventory, context payloads, registry-backed page metadata, and graph queries
through `extract_source(...)`, `build_context(...)`, `list_wiki_pages(...)`, and
`query_documentation(...)` plus the dedicated query wrappers. It also exposes
canonical packets through `build_qualified_context(...)` and complete rendered
context budgets through `build_budgeted_context(...)`; see [context](cli-reference.md#context).

`build_context(...)` returns a `ContextPayload` by default or with `format="json"`,
and a `MarkdownContextResult` with `format="markdown"`. Type hints expose the
corresponding fields when the format is a literal; a runtime-selected format
retains the union of both result types.

`llm-wiki obsidian export` mirrors the canonical Markdown wiki for Obsidian,
and `llm-wiki site export|check` mirrors and validates plain, MkDocs-compatible,
or Docusaurus-compatible Markdown output without invoking external builders.
Static-site output is a derived artifact; it must not become a second editable
source of truth.

### Python API errors

After normal Python signature binding succeeds, all functions exported by
`llm_wiki_cli.api` report operational and validation failures through
`LlmWikiApiError` and one of three stable subclasses:

| Exception | Failure mapping |
|---|---|
| `InvalidRequestError` | Invalid arguments, path policy, query/model policy, authentication input, or submitted schema |
| `WorkspaceStateError` | Extraction/bootstrap failure, missing or inaccessible ordinary source/input/documentation workspace storage, invalid lifecycle transition, or other unusable operational state |
| `ArtifactIntegrityError` | Missing or corrupt protected calibration/controller state, corrupt persisted documentation state, or adopted-input integrity failure, including invalid stored schemas, hash/metadata/native-artifact mismatch, and ambiguous protected-state recovery |

The original `PathPolicyError` name remains an alias for
`InvalidRequestError`; `ExtractionError` and `BootstrapError` remain aliases
for `WorkspaceStateError`. The original internal exception is available
through `__cause__`.
Native query operations also supply safe machine-readable codes and field
details; see [native query failures](native-knowledge.md#native-query-failures).
The [native knowledge tutorial](../examples/native-knowledge/README.md) shows
a library consumer using shared inspection, coverage and qualified packets.

The package requires Python 3.11 or later. It reads TOML with the standard
library’s `tomllib` and parses OpenAPI and infrastructure YAML with
`PyYAML>=6`. Contract extraction reads FastAPI and Pydantic declarations
directly from source. Optional language features use external tools on `PATH`.

## Supported Inputs

| Area | Implementation | Runtime requirement |
|---|---|---|
| Python | stdlib `ast` | Python 3.11+ |
| TypeScript / JavaScript / TSX / JSX | bundled Node script using `ts-morph` | prepared Node.js dependencies |
| Go | bundled Go extractor using `go/ast` | prepared helper binary |
| Rust | bundled Rust extractor using `syn` | prepared helper binary |
| Haskell | bundled GHC parser helper for syntax-only inventory | prepared helper binary |
| Docker / Compose | Dockerfile parser / bounded YAML parser | included with the package |
| Infrastructure / runtime YAML | structured format summaries | included with the package |
| OpenAPI 3.0/3.1 JSON / YAML | stdlib `json` / PyYAML safe loader | `PyYAML>=6` (installed with the package) |
| MCP server | official Python MCP SDK | `agent-wiki-cli[mcp]`, Python 3.11+ |

### YAML inputs

Infrastructure discovery recognizes GitHub Actions workflows and action metadata
(composite, JavaScript and Docker actions), GitLab CI, CircleCI, Azure Pipelines,
Kubernetes manifests, Kustomize configurations, Helm `Chart.yaml` metadata and
Ansible playbooks. Runtime summaries cover Prometheus configuration and rules,
Grafana provisioning, Promtail, Loki, Envoy, Buf and service-local model settings.
Kubernetes resources can live outside `k8s/`; multi-document streams and `List`
resources are summarized, including CronJob container settings.

Named format detection requires a matching path and recognizable structure:

| Format | Discovery path |
|---|---|
| Action metadata | `action.yml` or `action.yaml` |
| GitLab CI | `.gitlab-ci.yml`/`.yaml` or YAML below `.gitlab/ci/` |
| CircleCI | `.circleci/config.yml` or `.circleci/config.yaml` |
| Azure Pipelines | `azure-pipelines*.yml` or `azure-pipelines*.yaml` |
| Kustomize | `kustomization.yml`, `kustomization.yaml` or `Kustomization` |
| Helm chart metadata | `Chart.yaml` or `Chart.yml` |
| Ansible playbooks | `playbook.yml`/`.yaml`, `site.yml`/`.yaml` or YAML below `playbooks/` |

Compose and infrastructure YAML accept block and flow collections, quoted keys,
comments, alternate indentation, multiline scalars, anchors, aliases and merge
keys. Scalar text is preserved, including GitHub's `on` key. Parsing is bounded;
malformed YAML, duplicate keys, recursive aliases and unsupported tags produce
diagnostics instead of guessed summaries. Arbitrary YAML, Helm templates and
unrecognized schemas remain unsupported. Named summaries describe structure,
not schema validity, evaluated expressions or deployment behavior. Action input
and output names are summarized without copying their defaults or values.

TypeScript/JavaScript, Go, Rust, and Haskell helper setup is explicit; prepare
helper dependencies and binaries with `llm-wiki prepare-extractors`. Lint, CI,
and extract never run `npm install`, `go build`, `go run`, `cargo build`,
`cargo run`, or `ghc` automatically.

Source discovery honors `.gitignore` before extractors run. Unescaped trailing
ASCII spaces in ignore entries are ignored, while `\ ` preserves a literal
final space. A root, unanchored `lib/` rule is treated as a generic build-output
pattern for TypeScript projects, so `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, and `.cjs` files under
`src/lib/` remain first-party source; top-level `lib/`, excluded
dependency/build directories, and explicit nested `.gitignore` rules still stay
excluded. Generated agent
worktree copies such as `.claude/worktrees/**` are excluded from default
snapshots; pass an exact `--paths` entry if you intentionally want to inspect
one file there.

### Source selection

Repositories that need a narrower public source boundary can commit
`.llm-wiki/source-selection.json`. The file uses the strict, versioned
`llm-wiki-source-selection/v1` contract:

```json
{
  "schema_version": "llm-wiki-source-selection/v1",
  "include": ["pyproject.toml", "src", "integrations/public"],
  "exclude": ["src/internal"]
}
```

Entries are canonical POSIX paths relative to `--src-dir`; they are literal
files or directory roots, not globs. Excludes must be strict descendants of an
included root and always win. Traversal, absolute or backslash paths, case
collisions, overlapping roots, selected symlinks/reparse points, and an
effectively empty selection fail closed. `.gitignore` still composes with this
boundary and cannot be used to re-admit a path.

The default file is discovered automatically by source-reading commands. A
non-default profile is selected explicitly and its path remains relative to
the chosen source root, including for an authorized external source:

```bash
llm-wiki bootstrap --src-dir . --wiki-dir docs/llm_wiki \
  --source-selection config/public-sources.json
llm-wiki lint --src-dir /path/to/repo --wiki-dir docs/llm_wiki \
  --allow-external-src --source-selection config/public-sources.json
```

When using a non-default profile, carry the same `--source-selection` argument
through helper preparation, bootstrap, sync, lint, CI, context, review, MCP,
and other source-reading wiki operations. Explicit command recipes and agent
instructions preserve the resolved path.
A managed wiki records the profile and its applicable selection-control inputs;
if either changes, read consumers fail with sync guidance until an authorized
`llm-wiki sync` converges the wiki. When no profile exists, the legacy broad
source-discovery behavior is preserved.

### Haskell inputs

Haskell `.hs` and `.lhs` files are discovered as supported built-in source
files. Normal CLI extraction invokes the prepared Haskell helper to emit
syntax-only inventory for matching files. The helper does not typecheck the
target project or start Haskell Language Server. Haskell dependency
reconciliation is static: Cabal manifests are parsed without running Cabal,
Stack `extra-deps` and Nix package hints are advisory optional metadata, and
unknown imports are ignored rather than guessed. Haskell internal dependency
edges resolve through declared module names, so nested package roots can link
imports such as `HLSAnalysis.API` to the matching source entry.
Generated Haskell module pages display declared module names, import
qualification and aliases, top-level signatures and values, and type-oriented
declarations such as data, newtype, type alias, type class, and instance
entries.
GHC 9.6.x is the supported Haskell helper toolchain for this release. Newer GHC
9.x releases are best-effort, and helper preparation fails clearly when GHC
version output is malformed or older than 9.6.
The syntax parser starts with Haskell2010 and applies declared `LANGUAGE`
options, including multiline pragmas, implied extensions and `No...` overrides.
Only syntax options are read from `OPTIONS_GHC`; preprocessors, compiler
plugins and target build actions are never executed. CPP-conditioned source
requires an explicitly preprocessed input snapshot from the consumer's trusted
build configuration. The reader does not guess dependency versions or choose
CPP branches. Source coordinates then refer to the supplied snapshot.

## Agent Support

| Agent | Schema file | Sync mode |
|---|---|---|
| `claude` | `CLAUDE.md` | explicit sync; optional manual CLI trigger |
| `aider` | `.aider.conf.yml` | explicit sync; optional manual CLI trigger |
| `opencode` | `.opencode/instructions.md` | explicit sync; optional manual CLI trigger |
| `copilot` | `.github/copilot-instructions.md` | explicit sync or reviewed IDE prompt |
| `cursor` | `.cursorrules` | explicit sync or reviewed IDE prompt |
| `generic` | `AGENTS.md` | explicit sync or reviewed IDE prompt |

For package installation, project initialization, managed instruction upgrades,
and the `--no-skills` inline fallback, follow
[workflow installation in another project](native-agent-workflow.md#install-the-workflow-in-another-project).

Use explicit `sync` and `lint` commands with any agent. `generate-prompt`
creates a prompt for review when needed. LLM Wiki does not install Git hooks. The explicit
`trigger-agent` command can still delegate to a CLI agent; for Claude, this uses
`claude -p` and leaves permission decisions to Claude's normal permission model.
Run manual CLI triggers only in repositories and execution environments you
trust.

The package also bundles agent skills — reusable `SKILL.md` workflow
directories (Claude Code-compatible) that encode the documentation and
analysis loops this tool is designed around. See [`skills`](cli-reference.md#skills) in the
command reference.

### For autonomous agents

Agents that do not have a dedicated schema target can use the generic
instruction surface:

```bash
llm-wiki init --agent generic
llm-wiki skills export --dest exported-skills
```

`init --agent generic` writes `AGENTS.md` with the docs workflow order and
hard rules. `skills export --dest` writes the bundled skill directories into a
location any shell-capable autonomous agent can read, including
`usage-examples` for attaching validated screenshots or recordings.

## Installation

From PyPI:

```bash
pip install agent-wiki-cli
```

With MCP server support:

```bash
pip install "agent-wiki-cli[mcp]"
```

From source:

```bash
git clone https://github.com/Denissvgn/python-wiki-llm.git
cd python-wiki-llm
python3 -m venv .venv
.venv/bin/pip install -e ./src -e ".[dev]"
```

The checkout holds two distributions: `agent-wiki-cli` at the repository root
and the standard-library-only `llm-wiki-engine` it depends on, under `src/`.
Install both from the checkout, because the CLI pins the exact engine version
from the same commit.

The following extras are accepted for compatibility with documented workflows,
but they do not install external TypeScript/JavaScript, Go, Rust, or Haskell
toolchains:

```bash
pip install "agent-wiki-cli[typescript,go,rust]"
```

Uninstall the Python packages with:

```bash
pip uninstall agent-wiki-cli llm-wiki-engine
```

## Quick Start

Initialize the wiki structure and the agent instruction file:

```bash
llm-wiki init --agent claude
```

Generate the initial wiki from an existing codebase:

```bash
llm-wiki bootstrap --src-dir . --wiki-dir docs/llm_wiki
```

After relevant source changes, update and validate the wiki explicitly:

```bash
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki --jobs 1
llm-wiki lint --strict --src-dir . --wiki-dir docs/llm_wiki --jobs 1
```

Git commits do not trigger library-managed maintenance. An optional read-only
GitHub Actions gate is described under [Automation](automation.md).

`init` writes the selected agent and instruction preferences to
`.git/.llm-wiki-agent` when the project is a Git repo. Outside Git, it falls
back to `<wiki-dir>/.llm-wiki-agent`. Tool-issue reporting guidance is omitted
by default; opt in when you want agents to create local bug-report files:

```bash
llm-wiki init --agent claude --issue-reporting
```

This only adds guidance to the generated agent instruction block. It does not
upload reports, submit issues, or enable telemetry.

### Standalone human documentation

Create a separate documentation workspace without changing the source
project's agent configuration:

```bash
llm-wiki docs prepare \
  --workspace ./project-docs \
  --baseline bootstrap-source \
  --src-dir /path/to/project \
  --allow-external-src \
  --site-name "Project" \
  --audience user,operator

llm-wiki docs packet \
  --workspace ./project-docs \
  --stage wiki-enrichment \
  --format markdown
```

The deterministic core builds evidence and provider-neutral packets; the host
invokes an agent and returns its versioned result. The core calls no model,
installs no target instructions, and performs no deployment. It can instead
adopt a wiki already enriched by `llm-wiki` agent workflows. The complete
source/adoption, agent-result, low-cost model-routing, verification, and resume
workflow is in the
[standalone documentation guide](standalone-documentation.md).

The workspace and any helper-cache or capture root must not overlap the source
project or adopted input wiki. The example assumes `./project-docs` is a
parent/sibling workspace, not a directory inside `/path/to/project`.

For the separate protected lifecycle, see
[documentation calibration](standalone-documentation.md#protected-calibration-admission-and-intake).

## Working from source

Install an editable development checkout, engine included, from the
repository root:

```bash
.venv/bin/pip install -e ./src -e ".[dev]"
```

Include the optional MCP dependency when working on that integration:

```bash
.venv/bin/pip install -e ./src -e ".[dev,mcp]"
```

Build distribution artifacts locally with:

```bash
.venv/bin/python -m build
.venv/bin/python -m build --outdir dist/engine src
```

The first command builds `agent-wiki-cli`; the second builds
`llm-wiki-engine` into `dist/engine`.

Release notes and package metadata record the surface, distribution,
compatibility, and release behavior for documentation-surface work. Use
`llm-wiki release` separately when stamping a real version.

[native-knowledge]: native-knowledge.md

## Interpreting validation

A successful lint result means its blocking checks passed. Advisory diagnostics
remain separate; success does not establish complete static analysis, correct
prose or runtime behavior.

Default text shows at most five examples for data-flow and unfamiliar advisory
categories, with the emitted record count and the number omitted from that text
preview. Excerpts escape control characters and are limited to 400 characters.
These counts describe reported diagnostics, not all possible source observations;
upstream analysis may also be bounded or incomplete.

Read every retained diagnostic through `llm-wiki lint --profile` JSON or the CI
JSON/Markdown report, using the same source/wiki roots, selection and helper
options. Their records keep the original severity and content. For a data-flow
gap, inspect the affected flow and source when the current task depends on the
missing observation. A warning alone does not prove a source defect or authorize
an automatic fix.
