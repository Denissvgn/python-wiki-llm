"""Read-only evidence shared by workflow planning and historical comparison."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

from llm_wiki_engine.markdown_sections import section_body
from llm_wiki_engine.wiki_media import iter_mermaid_click_targets
from llm_wiki_engine.wiki_surface import PageKind, canonical_path

from .extraction_service import _legacy_workflow_name, _module_name, _qualified_workflow_name


def has_generated_surface_shape(kind: PageKind, markdown: str) -> bool:
    if "**Entry point:** `" not in markdown:
        return False
    if kind is PageKind.FLOWS:
        return (
            "<!-- Auto-generated from static call edges." in markdown
            and section_body(markdown, "Call sequence") is not None
        )
    if kind is PageKind.WORKFLOWS:
        return (
            "<!-- Auto-generated static call-chain projection." in markdown
            or "<!-- Auto-detected call chain." in markdown
        ) and section_body(markdown, "Sequence") is not None
    return False


@dataclass(frozen=True)
class WorkflowDestination:
    """An allocated name is never enough to prove the previous file owner."""

    name: str
    source: str
    symbol: str

    @property
    def legacy(self) -> str:
        return _legacy_workflow_name(self.source, self.symbol)

    @property
    def header(self) -> str:
        return f"**Entry point:** `{_module_name(self.source)}.{self.symbol}`"

    @property
    def path(self) -> str:
        return canonical_path(PageKind.WORKFLOWS, self.name)

    def accepts(self, name: str, source: str, text: str) -> bool:
        """Check committed source, generated identity and original allocation family."""
        qualified = _qualified_workflow_name(self.legacy, self.source, self.symbol)
        return (
            self.source == source
            and text.startswith(f"# {name}\n\n{self.header}\n")
            and has_generated_surface_shape(PageKind.WORKFLOWS, text)
            and len(re.findall(r"^## Behavior\s*$", text, re.MULTILINE)) == 1
            and (name == self.legacy or re.fullmatch(re.escape(qualified) + r"(?:_[1-9]\d*)?", name) is not None)
        )


def rendered_workflow_references(text: str) -> Iterator[tuple[str, str]]:
    """Resolve list items, references and diagrams while excluding code samples."""
    from markdown_it import MarkdownIt

    parser = MarkdownIt("commonmark", {"maxNesting": 64}).enable("table")
    environment = {}
    for token in parser.parse(text, environment):
        if token.type == "fence" and token.info.strip().casefold() == "mermaid":
            diagram = f"{token.markup}mermaid\n{token.content}{token.markup}\n"
            for click in iter_mermaid_click_targets(diagram):
                yield "mermaid", click.target
        for child in token.children or ():
            if child.type in {"link_open", "image"}:
                target = child.attrGet("href" if child.type == "link_open" else "src")
                if not isinstance(target, str):
                    raise ValueError("Invalid rendered destination")
                yield child.type, target
    for record in environment.get("references", {}).values():
        yield "definition", record["href"]


def rendered_workflow_targets(text: str) -> Iterator[str]:
    for _, target in rendered_workflow_references(text):
        yield target
