"""Read-only evidence shared by workflow planning and historical comparison."""

from __future__ import annotations

import posixpath
import re
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from html import unescape
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urlsplit

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest
from llm_wiki_engine.markdown_sections import exact_section_body, section_body
from llm_wiki_engine.sync_retained_links import _new_destination
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_media import iter_mermaid_click_targets
from llm_wiki_engine.wiki_surface import PageKind, canonical_path

from .extraction_service import _legacy_workflow_name, _module_name, _qualified_workflow_name
from .publication_links import _line_offsets, _parsed_resources, _record_span


_LEGACY_NEUTRAL_FLOW_BEHAVIOR = (
    "_Describe what this flow does, when it is triggered, and its key side "
    "effects or outputs. Replace this placeholder._"
)
_NEUTRAL_FLOW_BEHAVIOR_RE = re.compile(
    r"This flow starts at `[^`]+` and is classified as `[^`]+`\. "
    r"The generated call and data-flow sections are bounded static projections; "
    r"runtime conditions and side effects require source-level confirmation\."
)
_NEUTRAL_WORKFLOW_BEHAVIOR_RE = re.compile(
    r"This workflow starts at `[^`]+`\. The generated sequence is a bounded "
    r"static projection; runtime ordering, branching, and side effects require "
    r"source-level confirmation\."
)


def has_neutral_generated_behavior(kind: PageKind, markdown: str) -> bool:
    """Whether nobody has written about the behavior on a flow or workflow page."""
    body = exact_section_body(markdown, "Behavior")
    if not body:
        return True
    normalized = " ".join(body.split())
    if normalized == _LEGACY_NEUTRAL_FLOW_BEHAVIOR:
        return True
    pattern = (
        _NEUTRAL_FLOW_BEHAVIOR_RE
        if kind is PageKind.FLOWS
        else _NEUTRAL_WORKFLOW_BEHAVIOR_RE
    )
    return pattern.fullmatch(normalized) is not None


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

    def allocates(self, name: str) -> bool:
        """Whether this function can have had a page with this name."""
        qualified = _qualified_workflow_name(self.legacy, self.source, self.symbol)
        return name == self.legacy or re.fullmatch(re.escape(qualified) + r"(?:_[1-9]\d*)?", name) is not None

    def accepts(self, name: str, source: str, text: str) -> bool:
        """Check committed source, generated identity and original allocation family."""
        return (
            self.source == source
            and text.startswith(f"# {name}\n\n{self.header}\n")
            and has_generated_surface_shape(PageKind.WORKFLOWS, text)
            and len(re.findall(r"^## Behavior\s*$", text, re.MULTILINE)) == 1
            and self.allocates(name)
        )


def recorded_workflow(name: str, source: str, text: str) -> WorkflowDestination | None:
    """Return the function of this file that the unchanged header of a page names."""
    module = _module_name(source)
    header = re.match(rf"# [^\n]*\n\n\*\*Entry point:\*\* `{re.escape(module)}\.([^`\n]+)`\n", text)
    owner = WorkflowDestination(name, source, header[1]) if header else None
    return owner if owner is not None and owner.accepts(name, source, text) else None


def continues_workflow(text: str, workflow: Mapping) -> bool:
    """Whether a page describes this function, whose name it has but not its file.

    Many functions share a name such as ``main``, and often begin with the same
    calls. One that has only moved still makes most of its calls.
    """
    return _most_calls_stay(
        _steps(text), [str(site["symbol"]) for site in workflow.get("call_sites") or ()] or workflow.get("chain") or ())


def continues_page(earlier: str, page: str) -> bool:
    """Whether a page describes the function of an earlier one, which can have had another name or file."""
    return _most_calls_stay(_steps(earlier), _steps(page))


def _steps(text: str) -> list[str]:
    return re.findall(r"^[0-9]+\. `([^`]+)`$", section_body(text, "Sequence") or "", re.MULTILINE)


def _most_calls_stay(*versions: Iterable[object]) -> bool:
    before, after = ({str(step).rsplit(".", 1)[-1] for step in steps} for steps in versions)
    return len(before & after) >= 2 and 3 * len(before & after) >= 2 * len(before | after)


@dataclass(frozen=True)
class RenderedReference:
    syntax: str
    target: str
    context: str
    section: str = ""
    line: str = ""
    raw_tag: str = ""


class _Anchors(HTMLParser):
    """Parse only raw HTML emitted by CommonMark, never the source document."""

    def __init__(self, source: str):
        super().__init__()
        self.source = source
        self.starts = [0, *(m.end() for m in re.finditer("\n", source))]
        self.cursor = 0
        self.open_anchors = 0
        self.context: list[object] = []
        self.targets: list[tuple[str, str]] = []
        try:
            self.feed(source)
            self.close()
        except AssertionError as exc:
            raise ValueError("Malformed HTML") from exc
        self.context.append(source[self.cursor:])

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in {"a", "area"}:
            return
        self.open_anchors += int(tag == "a")
        hrefs = [value for name, value in attrs if name == "href"]
        if not hrefs:
            return
        if len(hrefs) != 1:
            raise ValueError("Ambiguous HTML anchor destination")
        # HTMLParser decodes character references in attribute values. Browsers
        # strip leading/trailing C0 spaces and embedded ASCII tabs/newlines.
        href = (hrefs[0] or "").strip("".join(map(chr, range(33))))
        raw = self.get_starttag_text() or ""
        self.targets.append((re.sub(r"[\t\r\n]", "", href), raw))
        line, column = self.getpos()
        offset = self.starts[line - 1] + column
        self.context.extend((self.source[self.cursor:offset], [tag, [
            [key, value] for key, value in attrs if key != "href"
        ]]))
        self.cursor = offset + len(raw)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.open_anchors:
            self.open_anchors -= 1


def _inline_anchors(children):
    return {i: _Anchors(item.content) for i, item in enumerate(children)
            if item.type == "html_inline" and "href" in item.content.casefold()}


def _inline_context(children, html):
    return [[item.type, html[k].context if k in html else item.content,
             item.meta.get("label"), item.attrGet("title")] for k, item in enumerate(children)]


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
            title = tokens[i + 1].children or ()
            title_links = _inline_anchors(title)
            # A repaired URL must not change the heading or the context of
            # every link below it. Compare each destination separately.
            identity = raw
            if title_links or any(item.type == "link_open" for item in title):
                identity = sha256_digest(compact_bytes(_inline_context(title, title_links)))
            heading_counts[identity] += 1
            heading = sha256_digest(compact_bytes([token.tag, identity, heading_counts[identity]]))
            section = raw if token.tag == "h2" and heading_counts[identity] == 1 else ""
        # Multiple cells in one table row can share (or omit) line maps.
        position = i - section_token, token.map[0] - begin if token.map else None
        if token.type == "html_block" and "href" in token.content.casefold():
            anchors = _Anchors(token.content)
            block = sha256_digest(compact_bytes([heading, position, anchors.context])) if locate else ""
            for index, (target, tag) in enumerate(anchors.targets):
                context = "" if anchors.open_anchors else f"{block}/{index}"
                yield RenderedReference("html_block", target, context, raw_tag=tag)
        if token.type == "fence" and token.info.strip().casefold() == "mermaid":
            diagram = f"{token.markup}mermaid\n{token.content}{token.markup}\n"
            for index, click in enumerate(iter_mermaid_click_targets(diagram)):
                context = sha256_digest(compact_bytes([heading, position, index, click.label])) if locate else ""
                yield RenderedReference("mermaid", click.target, context)
        children = token.children or ()
        html = _inline_anchors(children)
        # A blank line can split an anchor and its label across parser
        # blocks. Keep the destination for planning, but never attest a label
        # outside the block whose contents are committed to the context.
        unclosed = []
        if locate and html:
            for index, child in enumerate(children):
                if index in html and html[index].open_anchors:
                    unclosed.append(index)
                elif unclosed and child.type == "html_inline" and re.fullmatch(r"</a\s*>", child.content, re.I):
                    unclosed.pop()
        unknown = set(unclosed)
        block = ""
        for index, child in enumerate(children):
            if index in html:
                targets = html[index].targets
            elif child.type in {"link_open", "image"}:
                target = child.attrGet("href" if child.type == "link_open" else "src")
                if not isinstance(target, str):
                    raise ValueError("Invalid rendered destination")
                targets = [(target, "")]
            else:
                continue
            if locate and not block:
                # The destination may change. The visible label, reference ID,
                # text around the link and order of all inline uses must agree.
                block = sha256_digest(compact_bytes([heading, position, _inline_context(children, html)]))
            line = lines[token.map[0]] if locate and token.map and token.map[1] == token.map[0] + 1 else ""
            for target, tag in targets:
                context = "" if index in unknown else f"{block}/{index}"
                yield RenderedReference(child.type, target, context, section, line, tag)
    for label, record in environment.get("references", {}).items():
        yield RenderedReference("definition", record["href"], label)


def rendered_workflow_targets(text: str) -> Iterator[str]:
    for reference in rendered_workflow_references(text, locate=False):
        yield reference.target


_HREF = re.compile(r"""\s+href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", re.I)
_SUFFIX = re.compile(r"&#(?:x[\da-f]+|\d+);?|([?#])", re.I)


def _rendered_destinations(text: str) -> Iterator[tuple[int, int, str]]:
    """Return original URL spans only for actual links and Mermaid clicks."""
    from markdown_it import MarkdownIt
    from markdown_it.rules_inline import link

    parser = MarkdownIt("commonmark", {"maxNesting": 64}).enable("table")
    # Record only the Markdown link rule. Images, definitions and unparsed
    # Markdown-shaped text are not permission to change authored bytes.
    parser.inline.ruler.at("link", _record_span(link, "link"))
    tokens = parser.parse(text)
    if "](" in text:
        for start, end, target, _ in _parsed_resources(text, tokens):
            yield start, end, target
    offsets = _line_offsets(text)
    for token in tokens:
        if token.type != "fence" or token.info.strip().casefold() != "mermaid" or not token.map:
            continue
        begin, end = (offsets[line] for line in token.map)
        diagram = text[begin:end]
        for click in iter_mermaid_click_targets(diagram):
            start = diagram.index('"', click.start, click.end) + 1
            start = diagram.index(click.target, start, click.end)
            yield begin + start, begin + start + len(click.target), click.target


def rewrite_workflow_links(text: str, relative: str, moves: Mapping[str, str]) -> str:
    """Repair only rendered destinations. The planner checks leftovers."""
    folded = text.casefold()
    edits = []
    if "](" in text or "mermaid" in folded:
        for start, end, target in _rendered_destinations(text):
            try:
                destination = _new_destination(target, relative, moves)
            except ValueError:
                continue
            if destination and destination != target:
                edits.append((start, end, destination))
    for start, end, destination in sorted(edits, reverse=True):
        text = text[:start] + destination + text[end:]
    if "href" not in folded:
        return text
    uses = Counter((ref.raw_tag, ref.target) for ref in rendered_workflow_references(text, locate=False)
                   if ref.raw_tag)
    edits = []
    directory = posixpath.dirname(relative)
    for (tag, target), count in uses.items():
        try:
            url = urlsplit(target)
        except ValueError:
            continue
        if url.scheme or url.netloc or not url.path or url.path.startswith("/") or "\\" in url.path:
            continue
        old = posixpath.normpath(posixpath.join(directory, unquote(url.path)))
        new = moves.get(portable_path_key(old))
        if not new:
            continue
        # A duplicate in a code sample, comment or another attribute is
        # ambiguous. Do not edit any occurrence when offsets cannot be proven.
        matches = list(_HREF.finditer(tag))
        if len(matches) != 1 or text.count(tag) != count:
            continue
        match = matches[0]
        group = match.lastindex
        if not group or unescape(match[group]) != target:
            continue
        raw = match[group]
        # Keep the query and fragment byte-for-byte, including HTML entities.
        suffix = target[len(url.path):]
        end = next((m.start() for m in _SUFFIX.finditer(raw) if m[1]), len(raw))
        if unescape(raw[:end]) != url.path or unescape(raw[end:]) != suffix:
            continue
        destination = quote(posixpath.relpath(new, directory or "."), safe="/._-~")
        for occurrence in re.finditer(re.escape(tag), text):
            start = occurrence.start() + match.start(group)
            edits.append((start, start + end, destination))
    for start, end, destination in sorted(edits, reverse=True):
        text = text[:start] + destination + text[end:]
    return text
