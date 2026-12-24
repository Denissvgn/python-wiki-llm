# LLM Wiki CLI

[![CI](https://github.com/Denissvgn/python-wiki-llm/actions/workflows/ci.yml/badge.svg)](https://github.com/Denissvgn/python-wiki-llm/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

Build and maintain an architectural wiki for your codebase. LLM Wiki scans
source into Markdown pages, keeps generated structure in sync, and supplies
coding agents with searchable, bounded context. Agents add the explanations
and guides that static analysis cannot provide.

The PyPI package is `agent-wiki-cli`, the command is `llm-wiki`, and the Python
import package is `llm_wiki_cli`.

[Coverage](#supported-inputs) · [Quick start](#quick-start) · [Examples](examples/README.md) · [Command reference](docs/cli-reference.md) ·
[Standalone documentation](docs/standalone-documentation.md)

## Supported Inputs

| Area | Coverage | Runtime requirement |
|---|---|---|
| Python | stdlib `ast` | Python 3.11+ |
| TypeScript / JavaScript / TSX / JSX | `ts-morph` syntax and supported static bindings | Node.js and npm |
| Go | `go/ast` packages, declarations and supported HTTP registrations | Go |
| Rust | `syn` syntax and declaration inventory | Cargo |
| Haskell | GHC parser, syntax-only module and declaration inventory | Supported GHC |
| Docker / Compose | Dockerfile and bounded YAML summaries | Included |
| Infrastructure / runtime YAML | Supported structured summaries | Included |
| OpenAPI 3.0/3.1 JSON / YAML | Exported HTTP contracts | Included |

Python extraction inventories modules and declarations and follows bounded static
calls where ownership can be established. Dynamic or ambiguous calls may remain
unresolved.

Discovery honors `.gitignore`. Use a
[source-selection profile](docs/wiki-guide.md#source-selection) to restrict the
source boundary. See [input details](docs/wiki-guide.md#supported-inputs) for
helper requirements and language-specific behavior. Static evidence has
language-specific limits and does not establish runtime execution.
Use `llm-wiki prepare-extractors --plan` to see which helpers are needed.
Preparation builds or downloads dependencies into a managed cache and requires
the corresponding toolchains. See [helper setup](docs/cli-reference.md#prepare-extractors).

## Installation

Requires Python 3.11 or later.

The optional `agent-wiki-cli[tokens]` backend counts tokens exactly with a
caller-supplied local tokenizer JSON. The core CLI, MCP, and optional backends
all use the Python 3.11+ package baseline.

```bash
pip install agent-wiki-cli
```

Pin the distribution to run a specific release with uv.

```bash
uvx --from agent-wiki-cli==6.5.0 llm-wiki --version
```

Use the same pinned provider for subsequent commands. The source checkout can
be installed separately with the [source setup](docs/wiki-guide.md#working-from-source).
Checkout-only interfaces may be newer than the published package.
The [drift workflow](docs/automation.md#preview-the-read-only-drift-workflow)
is advisory. Use the integrity gate for blocking validation.

For MCP support, install `pip install "agent-wiki-cli[mcp]"`.
[Installation options](docs/wiki-guide.md#installation) cover source checkouts
and optional dependencies. The CLI depends on `llm-wiki-engine`, the
standard-library-only engine core, which pip installs with it. To remove both,
run `pip uninstall agent-wiki-cli llm-wiki-engine`.

## Quick Start

Run these commands from your project root. Choose `generic` for an `AGENTS.md`
instruction file, or select one of the [supported agents](#agent-support).

```bash
llm-wiki init --agent generic
```

Ordinary source analysis prepares missing or stale bundled helpers automatically
when the selected files need them. Valid helpers are reused across projects in
a managed user cache; project dependencies and source files are unchanged.
Install the relevant toolchain first: Node.js with npm, Go, Cargo, or supported
GHC. Python needs no helper. The library does not install system toolchains.

[Helper setup](docs/cli-reference.md#prepare-extractors) may download locked
dependencies or compile a bundled helper on first use. Explicit `--read-only`,
preview modes, and `--helper-preparation never` reuse existing helpers without
setup. `init --prepare-extractors` and `llm-wiki prepare-extractors` remain
available for explicit prewarming and troubleshooting.

```bash
llm-wiki bootstrap --src-dir . --wiki-dir docs/llm_wiki
```

Bootstrap selects current compressed native storage and indexed maintenance
ownership automatically. Task and compact-view requests can omit version fields;
the library selects current contracts. Existing projects receive these defaults
by updating the package and running `llm-wiki upgrade` from their project root.
Upgrade retains recovery copies and reports their locations.

Open `docs/llm_wiki/index.md` to browse the wiki. Use your coding agent to enrich
semantic descriptions, guides, and behavior notes; generated diagrams, tables,
and machine-readable artifacts are maintained by the CLI.

After source changes, update and validate the wiki:

```bash
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki --jobs 1
llm-wiki lint --strict --src-dir . --wiki-dir docs/llm_wiki --jobs 1
```

For an isolated documentation workspace from source or an existing enriched
wiki, follow the [standalone documentation guide](docs/standalone-documentation.md).

For a small project you can copy and change, try the
[Python, FastAPI, Go, and plugin tutorials](examples/README.md). They show the
generated pages, a source edit, and the next sync without requiring a model service.

## What It Creates

The default `docs/llm_wiki/` contains an index, module and entity pages,
workflows, user flows, guides, and a change log. Depending on the source and
options, it also includes infrastructure, API contracts, dependency, and
load-order pages. Generated structure and agent-authored prose share one
canonical wiki.

See the [wiki guide](docs/wiki-guide.md#what-it-creates) for the page taxonomy,
content ownership, generated artifacts, and Python API. Export the same wiki
for [Obsidian](docs/cli-reference.md#obsidian) or a
[static site](docs/cli-reference.md#site).

## Agent Support

Choose `claude`, `aider`, `opencode`, `copilot`, `cursor`, or `generic` during
initialization. Every agent can use explicit sync, lint, and reviewed prompts;
LLM Wiki does not install Git hooks.

[Agent setup](docs/wiki-guide.md#agent-support) explains instruction files and
skill export. [Workflow installation and upgrades](docs/native-agent-workflow.md#install-the-workflow-in-another-project)
cover setup in another project, all agent targets, and the `--no-skills` inline fallback.
The [MCP server](docs/cli-reference.md#mcp) provides read-only wiki
access, and [bundled skills](docs/cli-reference.md#skills) guide documentation
and analysis workflows.

## Common Workflows

| Task | Example |
|---|---|
| [Search the wiki](docs/cli-reference.md#search) | `llm-wiki search "authentication" --limit 5` |
| [Build agent context](docs/cli-reference.md#context) | `llm-wiki context --budget 8000 --format markdown` |
| [Review changed code](docs/cli-reference.md#review) | `llm-wiki review --base main --head HEAD` |
| [Compare OpenAPI exports](docs/cli-reference.md#api-diff) | `llm-wiki api-diff --baseline api/before.json --candidate api/after.json` |
| [Find documentation work](docs/cli-reference.md#queue) | `llm-wiki queue --limit 30` |
| [Diagnose helper setup and wiki health](docs/cli-reference.md#doctor) | `llm-wiki doctor --capabilities` |

## Automation

Install a read-only GitHub Actions integrity gate after creating your wiki.
The [automation guide](docs/automation.md#install-the-full-integrity-gate)
covers the immutable release reference, permissions, helper preparation, and
advisory PR impact reports. It also covers optional health dashboards and
manual agent triggers.

## Command Reference

The [command reference](docs/cli-reference.md) contains complete workflows,
output formats, exit codes, migration guidance, and resource controls.
Use `llm-wiki <command> --help` for available options.

| Guide | Use it for |
|---|---|
| [Wiki guide](docs/wiki-guide.md) | Page structure, ownership, source selection, and agent setup |
| [Standalone documentation](docs/standalone-documentation.md) | An isolated documentation workspace, agent handoffs, and export |
| [Native knowledge](docs/native-knowledge.md) | Evidence, freshness, durable identity, and read APIs |
| [Native coding workflow](docs/native-agent-workflow.md) | Explicit task evidence, bounded context, sessions, and resumable handoffs |
| [Knowledge storage](docs/knowledge-storage.md) | Current compressed snapshots, recoverable upgrades, bounded reads, and Git size checks |
| [Qualified context packets](docs/qualified-context-packets.md) | Validated context handoffs and packet contracts |
| [Automation](docs/automation.md) | CI integrity, diagnostics, and explicit triggers |
| [Changelog](CHANGELOG.md) | Release history and compatibility changes |

## Security Model

Built-in extraction reads source without importing the target application.
Project plugins are trusted Python code, and manual agent triggers use the
agent's own permissions. Review generated prompts before sharing sensitive
source. See the [security model](docs/security-model.md) and
[vulnerability reporting policy](SECURITY.md).

## Support

If LLM Wiki helps you maintain your codebase, consider
[sponsoring its development](https://github.com/sponsors/Denissvgn).
Your support helps maintain language extractors, improve agent workflows,
and keep the documentation useful.

## Contribution Policy

This project does not maintain a formal contribution process. You are welcome to
freely fork it, adapt it to your workflow, and publish your own changes under
the [MIT license](LICENSE). Community interactions follow the
[code of conduct](CODE_OF_CONDUCT.md).
