"""Read-only evidence shared by workflow planning and historical comparison."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest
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


@dataclass(frozen=True)
class RenderedReference:
    syntax: str
    target: str
    context: str
    section: str = ""
    line: str = ""


def rendered_workflow_references(text: str, *, locate: bool = True) -> Iterator[RenderedReference]:
    """Preserve each use, including repeated labels and reference definitions.

    A retained link must keep its role within the section and inline block.
    Include unrelated and external links when assigning positions, even though
    they won't be checked as migration targets. The writer only needs URLs.
    """
    from markdown_it import MarkdownIt

    parser = MarkdownIt("commonmark", {"maxNesting": 64, "store_labels": locate}).enable("table")
    environment = {}
    tokens = parser.parse(text, environment)
    lines = text.split("\n") if locate else []
    heading_counts: Counter[str] = Counter()
    section = heading = ""
    begin = section_token = 0
    for i, token in enumerate(tokens):
        if locate and token.type == "heading_open" and token.level == 0 and token.map:
            section_token = i
            begin = token.map[0]
            raw = tokens[i + 1].content
            heading_counts[raw] += 1
            heading = sha256_digest(compact_bytes([token.tag, raw, heading_counts[raw]]))
            section = raw if token.tag == "h2" and heading_counts[raw] == 1 else ""
        # Multiple cells in one table row can share (or omit) line maps.
        position = i - section_token, token.map[0] - begin if token.map else None
        if token.type == "fence" and token.info.strip().casefold() == "mermaid":
            diagram = f"{token.markup}mermaid\n{token.content}{token.markup}\n"
            for index, click in enumerate(iter_mermaid_click_targets(diagram)):
                context = sha256_digest(compact_bytes([heading, position, index, click.label])) if locate else ""
                yield RenderedReference("mermaid", click.target, context)
        children = token.children or ()
        block = ""
        for index, child in enumerate(children):
            if child.type not in {"link_open", "image"}:
                continue
            target = child.attrGet("href" if child.type == "link_open" else "src")
            if not isinstance(target, str):
                raise ValueError("Invalid rendered destination")
            if locate and not block:
                # The destination may change. The visible label, reference ID,
                # text around the link and order of all inline uses must agree.
                block = sha256_digest(compact_bytes([heading, position, [
                    [item.type, item.content, item.meta.get("label"), item.attrGet("title")] for item in children
                ]]))
            line = lines[token.map[0]] if locate and token.map and token.map[1] == token.map[0] + 1 else ""
            yield RenderedReference(child.type, target, f"{block}/{index}", section, line)
    for label, record in environment.get("references", {}).items():
        yield RenderedReference("definition", record["href"], label)


def rendered_workflow_targets(text: str) -> Iterator[str]:
    for reference in rendered_workflow_references(text, locate=False):
        yield reference.target
