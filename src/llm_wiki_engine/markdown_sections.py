"""Deterministic Markdown section parsing and legacy sync splice helpers.

The hierarchy parser in this module is deliberately small.  It recognizes ATX
headings and the code/frontmatter constructs that can make heading-looking
lines non-structural, but it is not intended to be a complete CommonMark
parser.  All parsing and hashing is pure over the supplied strings.

The helpers at the end of the module serve the sync command.  They keep its
historical first-match and duplicate-table-row behavior.
"""

from __future__ import annotations

import re
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Callable, Iterable
from urllib.parse import quote

from .knowledge_evidence import hash_json, sha256_bytes
from .wiki_media import mask_fenced_code_blocks

SECTION_ORDER_DOMAIN = "llm-wiki-markdown-section-order/v1"
MIXED_TABLE_DOMAIN = "llm-wiki-mixed-table-projection/v1"
LEGACY_GENERATED_INDEX_INTRO = (
    "Use this landing page to choose the right wiki surface."
)
GENERATED_INDEX_INTRO_WITH_GUIDES = (
    "Guides lead supported tasks. The generated indexes are exhaustive reference "
    "inventories of the selected source."
)
GENERATED_INDEX_INTRO_WITHOUT_GUIDES = (
    "This page is an exhaustive reference inventory of the selected source. "
    "Task-oriented guides are not yet available."
)
GENERATED_INDEX_INTROS = frozenset(
    {
        LEGACY_GENERATED_INDEX_INTRO,
        GENERATED_INDEX_INTRO_WITH_GUIDES,
        GENERATED_INDEX_INTRO_WITHOUT_GUIDES,
    }
)
GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING = (
    "Entry-point flows <!-- llm-wiki-generated:index:entry-point-flows -->"
)
GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING = (
    "HTTP API contracts <!-- llm-wiki-generated:index:http-api-contracts -->"
)
GENERATED_OVERLOADS_HEADING = "Overloads <!-- llm-wiki-generated:overloads -->"

_ATX_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*)|[ \t]*)$")
_FENCE_OPEN_RE = re.compile(r"^ {0,3}((?:`{3,})|(?:~{3,}))(.*)$")
_COMMENT_OPEN_RE = re.compile(r"^ {0,3}<!--(?!.*-->)")
# How the sections of a module or entity page start, in all versions.
_GENERATED_STARTS: dict[str, tuple[str, ...]] = {
    "attributes": (
        "*No annotated attributes found.*",
        "*See the alias definition for its member types.*",
        "| Name | Type | Default | Description |",
        "| Name | Type | Presence | Description |",
        "| Name | Type | Required | Default | Description |",
        "| Name | Declared value | Description |",
    ),
    "methods": (
        "*No declared methods.*",
        "*No public methods. Inherits from base classes.*",
        "*See the alias definition for callable and member types.*",
        "| Method | Signature | Decorators | Description |",
        "| Method | Line | Signature | Decorators | Description |",
    ),
    "classes": (
        "| Class | Line | Bases | Description |",
        "| Class | Kind | Line | Bases / Target | Description |",
    ),
    "functions": (
        "| Function | Signature | Decorators | Description |",
        "| Function | Line | Signature | Decorators | Description |",
        "| Function | Kind | Signature | Line | Description |",
    ),
    "imports": (
        "| Source | Symbols |",
        "| Source | Symbols | Type-only | Runtime emission |",
        "| Module | Qualified | Alias | Line |",
    ),
    "declarations": ("| Declaration | Kind | Line | Description |",),
    "declaration": ("| Kind | Line | Module |",),
    "model configuration": ("| Setting | Value | Source |",),
    "validators": ("| Method | Scope | Fields | Mode | Options |",),
    "module signals": ("| Signal | Values |",),
    "relationships": (
        "*No cross-module references detected.*",
        "<!-- Auto-generated relationship summary. Do not edit by hand. -->",
    ),
    "local dependency map": (
        "<!-- Auto-generated local dependency summary. Do not edit by hand. -->",
    ),
    GENERATED_OVERLOADS_HEADING.casefold(): (
        "| Method | Line | Signature |",
        "| Function | Line | Signature |",
    ),
}
_NOTE_RE = re.compile(r"^_([^_].*[^_])_$")
_RELATIONSHIP_RE = re.compile(r"- \*\*(?:used_by|imported_by)\*\*: ")
_AUTO_GENERATED_RE = re.compile(r"^_Auto-generated from `.+`(?: in `.+`)?\._$")
_INDEX_GENERATED_HEADINGS = frozenset(
    heading.casefold()
    for heading in (
        "Surface Overview",
        "Entities",
        "Modules",
        "Workflows",
        "Guides",
        "User Flows",
        GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING,
        "Infrastructure",
        "Architecture",
        "Dependency Architecture",
        "API Contracts",
        GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING,
        "Log",
    )
)
_INDEX_INTROS = GENERATED_INDEX_INTROS | {"Catalog of project modules and entities."}
# The pages that generated index sections have listed, in all versions.
_INDEX_LINKS = {
    "entities": "entities/",
    "modules": "modules/",
    "workflows": "workflows/",
    "guides": "guides/",
    "user flows": "flows/",
    GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING.casefold(): "flows/",
    "infrastructure": "infrastructure/",
    "architecture": ("dependencies.md", "load-order.md"),
    "dependency architecture": ("dependencies.md", "load-order.md"),
    "api contracts": "api-contracts.md",
    GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING.casefold(): "api-contracts.md",
    "log": "log.md",
}
_INDEX_LINK_RE = re.compile(r"- \[.*?\]\(([^)\s]+)")
_INDEX_OTHER_LINE_RE = re.compile(
    r"\*\*.*\*\*$|<a id=|### Retired source members$|Retained history; "
)


def normalize_markdown(text: str) -> str:
    """Return *text* with CRLF and lone CR normalized to LF."""

    return text.replace("\r\n", "\n").replace("\r", "\n")


@dataclass(frozen=True)
class MarkdownSection:
    """One ATX heading and its exact normalized section extent.

    ``exact_text`` begins at the opening heading and ends immediately before
    the next heading of the same or shallower level (or at EOF).  It therefore
    includes nested sections and every blank line in that extent.
    """

    page_locator: str
    locator: str
    ordinal: int
    level: int
    title: str
    heading_path: tuple[str, ...]
    occurrence_path: tuple[int, ...]
    sibling_occurrence: int
    parent_locator: str | None
    child_locators: tuple[str, ...]
    start: int
    body_start: int
    end: int
    start_byte: int
    body_start_byte: int
    end_byte: int
    heading_text: str
    body: str
    exact_text: str
    exact_bytes: bytes
    exact_hash: str

    @property
    def section_hash(self) -> str:
        """Compatibility alias for the exact normalized section hash."""

        return self.exact_hash

    @property
    def occurrence(self) -> int:
        """Compatibility alias for :attr:`sibling_occurrence`."""

        return self.sibling_occurrence

    @property
    def path(self) -> tuple[str, ...]:
        """Compatibility alias for :attr:`heading_path`."""

        return self.heading_path

    def to_payload(self) -> dict[str, object]:
        """Return a deterministic, JSON-friendly section commitment."""

        return {
            "locator": self.locator,
            "page_locator": self.page_locator,
            "ordinal": self.ordinal,
            "level": self.level,
            "title": self.title,
            "heading_path": list(self.heading_path),
            "occurrence_path": list(self.occurrence_path),
            "sibling_occurrence": self.sibling_occurrence,
            "parent_locator": self.parent_locator,
            "child_locators": list(self.child_locators),
            "start": self.start_byte,
            "body_start": self.body_start_byte,
            "end": self.end_byte,
            "exact_hash": self.exact_hash,
        }


@dataclass(frozen=True)
class MarkdownSectionDocument:
    """Normalized Markdown plus its ordered hierarchy commitment."""

    page_locator: str
    normalized_markdown: str
    normalized_bytes: bytes
    exact_hash: str
    sections: tuple[MarkdownSection, ...]
    ordering_hash: str

    def __iter__(self):
        return iter(self.sections)

    def __len__(self) -> int:
        return len(self.sections)

    def __getitem__(self, index):
        return self.sections[index]


@dataclass(frozen=True)
class TableDescriptionCell:
    """One table Description cell without lossy duplicate-key collapse."""

    key: str
    occurrence: int
    description: str
    row_index: int
    cells: tuple[str, ...]
    description_index: int


@dataclass(frozen=True)
class MixedTableProjection:
    """Separate structural and semantic commitments for one mixed section."""

    structural_projection: dict[str, object]
    semantic_projection: dict[str, object]
    structural_hash: str
    semantic_hash: str
    description_cells: tuple[TableDescriptionCell, ...]


@dataclass(frozen=True)
class _HeadingCandidate:
    level: int
    title: str
    start: int
    body_start: int
    parent_index: int | None
    heading_path: tuple[str, ...]
    occurrence_path: tuple[int, ...]
    occurrence: int


def _line_content(line: str) -> str:
    return line[:-1] if line.endswith("\n") else line


def _markdown_lines(markdown: str, *, keepends: bool = False) -> list[str]:
    """Split CommonMark lines without treating Unicode content as line breaks."""

    lines = re.findall(r"[^\n]*\n|[^\n]+$", normalize_markdown(markdown))
    return lines if keepends else [_line_content(line) for line in lines]


def _frontmatter_extent(lines: list[str]) -> int:
    """Return the number of leading frontmatter lines to mask.

    An unclosed leading frontmatter block conservatively masks the complete
    document.  A UTF-8 BOM before the first delimiter is tolerated.
    """

    if not lines:
        return 0
    first = _line_content(lines[0]).removeprefix("\ufeff").strip(" \t")
    if first != "---":
        return 0
    for index, line in enumerate(lines[1:], start=1):
        if _line_content(line).strip(" \t") in {"---", "..."}:
            return index + 1
    return len(lines)


def _atx_heading(line: str) -> tuple[int, str] | None:
    match = _ATX_HEADING_RE.fullmatch(line)
    if match is None:
        return None
    marks, raw_title = match.groups()
    title = raw_title or ""
    # A trailing run is a closing sequence only when separated from content.
    # When the whole title is hashes, the separator after the opening run is
    # sufficient and the resulting ATX title is empty.
    if title and set(title) == {"#"}:
        title = ""
    else:
        title = re.sub(r"[ \t]+#+[ \t]*$", "", title)
    return len(marks), title.strip(" \t")


def _iter_structural_headings(markdown: str) -> Iterable[tuple[int, str, int, int]]:
    """Yield ``(level, title, start, body_start)`` outside masked constructs."""

    lines = _markdown_lines(markdown, keepends=True)
    frontmatter_lines = _frontmatter_extent(lines)
    offset = 0
    fence_character: str | None = None
    fence_length = 0

    for line_index, line_with_ending in enumerate(lines):
        line = _line_content(line_with_ending)
        body_start = offset + len(line_with_ending)
        if line_index < frontmatter_lines:
            offset = body_start
            continue

        if fence_character is not None:
            closing = re.fullmatch(
                rf" {{0,3}}{re.escape(fence_character)}{{{fence_length},}}[ \t]*",
                line,
            )
            if closing is not None:
                fence_character = None
                fence_length = 0
            offset = body_start
            continue

        opening = _FENCE_OPEN_RE.fullmatch(line)
        if opening is not None:
            run, info = opening.groups()
            # CommonMark does not allow a backtick in a backtick-fence info
            # string.  Treating that line as ordinary text is conservative.
            if not (run[0] == "`" and "`" in info):
                fence_character = run[0]
                fence_length = len(run)
                offset = body_start
                continue

        heading = _atx_heading(line)
        if heading is not None:
            level, title = heading
            yield level, title, offset, body_start
        offset = body_start


def section_locator(
    page_locator: str,
    heading_path: Iterable[str],
    occurrence_path: Iterable[int],
) -> str:
    """Build a deterministic locator from a page and full sibling path."""

    if not isinstance(page_locator, str) or not page_locator:
        raise ValueError("page_locator must be a non-empty string")
    if "#" in page_locator:
        raise ValueError("page_locator must not already contain a fragment")
    headings = tuple(heading_path)
    occurrences = tuple(occurrence_path)
    if not headings or len(headings) != len(occurrences):
        raise ValueError("heading_path and occurrence_path must be non-empty peers")
    if any(not isinstance(value, str) for value in headings):
        raise ValueError("heading_path entries must be strings")
    if any(not isinstance(value, int) or value < 1 for value in occurrences):
        raise ValueError("occurrence_path entries must be positive integers")
    components = [
        f"{quote(title, safe='-._~')}~{occurrence}"
        for title, occurrence in zip(headings, occurrences)
    ]
    return f"{page_locator}#section/" + "/".join(components)


def parse_markdown_document(
    markdown: str,
    page_locator: str,
) -> MarkdownSectionDocument:
    """Parse and commit one normalized Markdown document."""

    if not isinstance(markdown, str):
        raise TypeError("markdown must be a string")
    if not isinstance(page_locator, str) or not page_locator:
        raise ValueError("page_locator must be a non-empty string")

    normalized = normalize_markdown(markdown)
    headings = list(_iter_structural_headings(normalized))
    candidates: list[_HeadingCandidate] = []
    stack: list[int] = []
    occurrences: defaultdict[tuple[int | None, str], int] = defaultdict(int)

    for level, title, start, body_start in headings:
        while stack and candidates[stack[-1]].level >= level:
            stack.pop()
        parent_index = stack[-1] if stack else None
        key = (parent_index, title)
        occurrences[key] += 1
        occurrence = occurrences[key]
        if parent_index is None:
            heading_path = (title,)
            occurrence_path = (occurrence,)
        else:
            parent = candidates[parent_index]
            heading_path = parent.heading_path + (title,)
            occurrence_path = parent.occurrence_path + (occurrence,)
        candidates.append(
            _HeadingCandidate(
                level=level,
                title=title,
                start=start,
                body_start=body_start,
                parent_index=parent_index,
                heading_path=heading_path,
                occurrence_path=occurrence_path,
                occurrence=occurrence,
            )
        )
        stack.append(len(candidates) - 1)

    utf8_prefix_lengths = [0]
    for character in normalized:
        utf8_prefix_lengths.append(
            utf8_prefix_lengths[-1] + len(character.encode("utf-8"))
        )

    sections: list[MarkdownSection] = []
    for index, candidate in enumerate(candidates):
        end = len(normalized)
        for following in candidates[index + 1 :]:
            if following.level <= candidate.level:
                end = following.start
                break
        parent_locator = (
            section_locator(
                page_locator,
                candidates[candidate.parent_index].heading_path,
                candidates[candidate.parent_index].occurrence_path,
            )
            if candidate.parent_index is not None
            else None
        )
        locator = section_locator(
            page_locator,
            candidate.heading_path,
            candidate.occurrence_path,
        )
        exact_text = normalized[candidate.start : end]
        exact_bytes = exact_text.encode("utf-8")
        sections.append(
            MarkdownSection(
                page_locator=page_locator,
                locator=locator,
                ordinal=index,
                level=candidate.level,
                title=candidate.title,
                heading_path=candidate.heading_path,
                occurrence_path=candidate.occurrence_path,
                sibling_occurrence=candidate.occurrence,
                parent_locator=parent_locator,
                child_locators=(),
                start=candidate.start,
                body_start=candidate.body_start,
                end=end,
                start_byte=utf8_prefix_lengths[candidate.start],
                body_start_byte=utf8_prefix_lengths[candidate.body_start],
                end_byte=utf8_prefix_lengths[end],
                heading_text=normalized[candidate.start : candidate.body_start],
                body=normalized[candidate.body_start : end],
                exact_text=exact_text,
                exact_bytes=exact_bytes,
                exact_hash=sha256_bytes(exact_bytes),
            )
        )

    children: defaultdict[str, list[str]] = defaultdict(list)
    for section in sections:
        if section.parent_locator is not None:
            children[section.parent_locator].append(section.locator)
    sections = [
        replace(section, child_locators=tuple(children[section.locator]))
        for section in sections
    ]
    ordering_payload = {
        "domain": SECTION_ORDER_DOMAIN,
        "page_locator": page_locator,
        "sections": [
            {
                "locator": section.locator,
                "ordinal": section.ordinal,
                "parent_locator": section.parent_locator,
                "child_locators": list(section.child_locators),
            }
            for section in sections
        ],
    }
    normalized_bytes = normalized.encode("utf-8")
    return MarkdownSectionDocument(
        page_locator=page_locator,
        normalized_markdown=normalized,
        normalized_bytes=normalized_bytes,
        exact_hash=sha256_bytes(normalized_bytes),
        sections=tuple(sections),
        ordering_hash=hash_json(ordering_payload),
    )


def parse_markdown_sections(
    markdown: str,
    page_locator: str,
) -> tuple[MarkdownSection, ...]:
    """Return parsed sections in exact document order."""

    return parse_markdown_document(markdown, page_locator).sections


# A discoverable verb used by the knowledge builder.
collect_markdown_sections = parse_markdown_sections


def split_table_row(line: str) -> list[str]:
    """Split a pipe table row, respecting escapes and inline-code pipe runs."""

    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return []
    body = stripped[1:-1]
    cells: list[str] = []
    current: list[str] = []
    code_fence = 0
    index = 0
    while index < len(body):
        character = body[index]
        if character == "\\" and index + 1 < len(body):
            current.extend((character, body[index + 1]))
            index += 2
            continue
        if character == "`":
            end = index + 1
            while end < len(body) and body[end] == "`":
                end += 1
            run = end - index
            current.append(body[index:end])
            if code_fence == 0:
                code_fence = run
            elif run == code_fence:
                code_fence = 0
            index = end
            continue
        if character == "|" and code_fence == 0:
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(character)
        index += 1
    cells.append("".join(current).strip())
    return cells


def format_table_row(cells: Iterable[str]) -> str:
    """Render already escaped Markdown table cells canonically."""

    return "| " + " | ".join(cells) + " |"


def is_table_separator(cells: list[str]) -> bool:
    """Return whether every supplied cell is a Markdown separator cell."""

    if not cells:
        return False
    return all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)


def semantic_table_key(cell: str) -> str:
    """Normalize the first cell exactly as the historical sync merger does."""

    key = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cell)
    key = key.replace("`", "").replace("*", "").replace("\\|", "|")
    return key.strip()


def is_placeholder_description(value: str | None) -> bool:
    """Return whether a Description cell/body is not human semantic content."""

    if value is None:
        return True
    stripped = value.strip()
    if not stripped or stripped in {"—", "-"}:
        return True
    return _AUTO_GENERATED_RE.match(stripped) is not None


def should_preserve_semantic_value(
    existing: str | None,
    generated: str | None,
    old_generated: str | tuple[str, ...] | None,
) -> bool:
    """Decide whether a person has written ``existing``.

    ``old_generated`` is what an earlier sync has written. A tuple lists several
    forms of that text.
    """

    if is_placeholder_description(existing):
        return False
    known = (old_generated,) if isinstance(old_generated, str) else old_generated or ()
    return (existing or "").strip() not in {
        (text or "").strip() for text in (generated, *known)
    }


def description_table_cells(markdown: str) -> tuple[TableDescriptionCell, ...]:
    """Return first-table Description cells with duplicate occurrences intact."""

    lines = _markdown_lines(markdown)
    for index, line in enumerate(lines):
        headers = split_table_row(line)
        if not headers or "Description" not in headers:
            continue
        description_index = headers.index("Description")
        row_start = index + 1
        if row_start < len(lines) and is_table_separator(
            split_table_row(lines[row_start])
        ):
            row_start += 1
        occurrences: defaultdict[str, int] = defaultdict(int)
        cells: list[TableDescriptionCell] = []
        for row_index in range(row_start, len(lines)):
            row = split_table_row(lines[row_index])
            if not row:
                break
            if len(row) <= description_index:
                continue
            key = semantic_table_key(row[0])
            if not key:
                continue
            occurrences[key] += 1
            cells.append(
                TableDescriptionCell(
                    key=key,
                    occurrence=occurrences[key],
                    description=row[description_index].strip(),
                    row_index=row_index,
                    cells=tuple(row),
                    description_index=description_index,
                )
            )
        return tuple(cells)
    return ()


def rows_by_name(cells: Iterable[TableDescriptionCell]) -> dict[str, list[TableDescriptionCell]]:
    """Group the rows of a table by their name."""

    groups: defaultdict[str, list[TableDescriptionCell]] = defaultdict(list)
    for cell in cells:
        groups[cell.key].append(cell)
    return groups


# Returns what a sync has written into each row of a table with this name, in one or more forms. Pass the number of rows
# that the page has. The result has another length if somebody has added or removed one, or if nobody knows the texts.
WrittenTexts = Callable[[str, str, int], Sequence[tuple[str, ...]]]


@dataclass(frozen=True)
class WrittenRow:
    """A table row together with the forms of the text that a sync has written into it.

    Without any form, nobody knows the text. Then the row can show an edited one.
    """

    cell: TableDescriptionCell
    forms: tuple[str, ...] = ()

    @property
    def is_edited(self) -> bool:
        return should_preserve_semantic_value(self.cell.description, None, self.forms)


def written_rows(cells: Sequence[TableDescriptionCell], texts: Sequence[tuple[str, ...]]) -> list[WrittenRow] | None:
    """Return the rows with one name, or ``None`` if a sync has not written exactly these."""

    return [WrittenRow(*row) for row in zip(cells, texts)] if len(cells) == len(texts) else None


def pair_table_rows(
    old: Iterable[WrittenRow], new: Iterable[TableDescriptionCell]
) -> list[tuple[WrittenRow, TableDescriptionCell]] | None:
    """Return the rows with one name together with those that continue them in a new table.

    Several rows can have one name, such as two ``from`` methods in Rust. The
    text of the sync and the other cells tell them apart, or else their order. A
    row without a continuation has gone. Return ``None`` if it is not certain
    which row continues an edited one.
    """

    def beside(cell: TableDescriptionCell) -> tuple[str, ...]:
        return cell.cells[: cell.description_index] + cell.cells[cell.description_index + 1 :]

    identities: tuple[Callable[[TableDescriptionCell, str | None], object], ...] = (
        lambda cell, text: (text, beside(cell)),
        # A missing text alone is no sign that two rows are the same.
        lambda cell, text: None if is_placeholder_description(text) else text,
        lambda cell, text: beside(cell),
        lambda cell, text: cell.key,
    )
    pairs: list[tuple[WrittenRow, TableDescriptionCell]] = []
    rows, places = list(old), list(new)
    shown = {cell.description for cell in places}
    texts = {row: next((form for form in row.forms or (row.cell.description,) if form in shown), None) for row in rows}
    for identity in identities:
        groups: defaultdict[object, tuple[list[WrittenRow], list[TableDescriptionCell]]] = defaultdict(lambda: ([], []))
        for row in rows:
            groups[identity(row.cell, texts[row])][0].append(row)
        for cell in places:
            groups[identity(cell, cell.description)][1].append(cell)
        rows, places = groups.pop(None, ([], []))
        for before, after in groups.values():
            if before and after and len(before) != len(after) and any(
                row.is_edited and row.cell.description != cell.description for row in before for cell in after
            ):
                return None
            pairs += zip(before, after)
            rows += before[len(after) :]
            places += after[len(before) :]
        rows.sort(key=lambda row: row.cell.row_index)
        places.sort(key=lambda cell: cell.row_index)
    return pairs


def mixed_table_projection(section_markdown: str) -> MixedTableProjection:
    """Build structural/semantic projections for the first Description table.

    The structural projection replaces each Description cell with a stable
    marker and retains row order/multiplicity.  The semantic projection keeps
    only the historical last-non-placeholder Description value for each
    semantic row key. This matches sync's preserved description mapping, so
    generated row reordering or duplicate multiplicity is not semantic.
    """

    normalized = normalize_markdown(section_markdown)
    lines = _markdown_lines(normalized)
    trailing_newline = normalized.endswith("\n")
    cells = description_table_cells(normalized)
    structural_lines = list(lines)
    if cells:
        for cell in cells:
            row = list(cell.cells)
            row[cell.description_index] = "<semantic-description>"
            structural_lines[cell.row_index] = format_table_row(row)
    structural_projection: dict[str, object] = {
        "domain": MIXED_TABLE_DOMAIN,
        "lines": structural_lines,
        "trailing_newline": trailing_newline,
    }
    semantic_by_key: dict[str, str] = {}
    for cell in cells:
        if not is_placeholder_description(cell.description):
            # Historical sync behavior is intentionally last-duplicate-wins.
            semantic_by_key[cell.key] = cell.description
    semantic_cells = [
        {"key": key, "description": description}
        for key, description in semantic_by_key.items()
    ]
    semantic_cells.sort(
        key=lambda item: (
            str(item["key"]).casefold(),
            str(item["key"]),
            str(item["description"]),
        )
    )
    semantic_projection: dict[str, object] = {
        "domain": MIXED_TABLE_DOMAIN,
        "description_cells": semantic_cells,
    }
    return MixedTableProjection(
        structural_projection=structural_projection,
        semantic_projection=semantic_projection,
        structural_hash=hash_json(structural_projection),
        semantic_hash=hash_json(semantic_projection),
        description_cells=cells,
    )


# ── Sync/bootstrap helpers ──────────────────────────────────────────────────


def _plain_line(line: str) -> str:
    """Return a line without the changes of a formatter.

    It can align the columns of a table and write ``_note_`` for ``*note*``.
    """

    cells = split_table_row(line)
    return format_table_row(cells) if cells else _NOTE_RE.sub(r"*\1*", line.strip())


def _is_generated(title: str, lines: Iterable[str], start: str = "") -> bool:
    """Return whether a sync has written a section of a module or entity page.

    It then contains one of the lines with which a sync starts such a section.
    Any line counts, because a person can have added some above it. ``start`` is
    another line that starts it. A person can also use the title for a section
    of their own.
    """

    title = title.casefold()
    starts = {start, *_GENERATED_STARTS.get(title, ())} - {""}
    return any(
        line in starts
        or title == "relationships"
        and _RELATIONSHIP_RE.match(line) is not None
        for line in map(_plain_line, lines)
    )


def is_generated_section(title: str, body: str) -> bool:
    """Return whether a sync has written a section of a module or entity page."""

    return _is_generated(title, _markdown_lines(body))


def _first_line(lines: Iterable[str]) -> str:
    return next(filter(str.strip, lines), "").strip()


def _block_lines(
    lines: list[str],
    is_section: Callable[[str, list[str]], bool] | None = None,
    lacking: Mapping[tuple[int, str], Collection[str]] | None = None,
) -> set[int]:
    """Return the lines of all code blocks and HTML comments with several lines.

    If nobody has closed a code block, it seems to reach to the end of the text,
    or to the fence that ends a later block of the same kind. So a block is open
    if it contains one of the headings below, and if another block starts after
    this heading or a block is still open at the end of the text. It then ends
    before the heading. These headings count:

    - level two, if ``is_section`` finds a section that a sync has written by
      the title in lower case and the lines
    - those in ``lacking`` by level and title in lower case, if one of the given
      lines follows, or any line if none is given
    """

    titles = [
        (index, heading[0], heading[1].casefold())
        for index, line in enumerate(lines)
        if (is_section or lacking)
        and "#" in line[:4]
        and (heading := _atx_heading(line)) is not None
        and heading[0] <= 2
    ]
    ends = [index for index, _, _ in titles[1:]] + [len(lines)]
    # Each with whether a sync has written a section there. An open comment
    # seems to end in such a section, which can contain a comment itself. So do
    # not take it for one.
    marks: list[tuple[int, bool]] = []
    for (index, level, title), end in zip(titles, ends):
        if is_section and level == 2 and is_section(title, lines[index + 1 : end]):
            marks.append((index, True))
        elif (following := (lacking or {}).get((level, title))) is not None:
            if not following or _first_line(lines[index + 1 :]) in following:
                marks.append((index, False))
    hidden = {
        index
        for start, end in _scan_blocks(lines)[1]
        if not any(written and start < mark < end for mark, written in marks)
        for index in range(start, end + 1)
    }
    fences = [
        (index, match[1], match[2].strip())
        for index, line in enumerate(lines)
        if index not in hidden
        and (match := _FENCE_OPEN_RE.fullmatch(line)) is not None
        and not (match[1][0] == "`" and "`" in match[2])
    ]
    places = [index for index, _, _ in fences]
    closing: dict[str, int] = {}
    position = 0
    while position < len(fences):
        start, opening, _ = fences[position]
        # Remember the next closing fence of this length for the blocks below.
        if closing.get(opening, 0) <= position:
            closing[opening] = next(
                (
                    later
                    for later in range(position + 1, len(fences))
                    if fences[later][1].startswith(opening) and not fences[later][2]
                ),
                len(fences),
            )
        last = closing[opening]
        end = places[last] if last < len(fences) else len(lines) - 1
        position = last + 1
        for mark, _ in marks[bisect_right(marks, (start, True)) :]:
            if mark > end:
                break
            below = bisect_right(places, mark)
            if (
                any(info and run.startswith(opening) for _, run, info in fences[below:last])
                or _scan_blocks(lines[start:])[0]
            ):
                end, position = mark - 1, below
                break
        hidden.update(range(start, end + 1))
    return hidden


def _scan_blocks(lines: Iterable[str]) -> tuple[str, list[tuple[int, int]]]:
    """Return what would close the last block, and the extent of each comment.

    The first value is empty unless a code block or an HTML comment is still
    open at the end. Only comments with several lines count.
    """

    opened = ""
    start = 0
    comments: list[tuple[int, int]] = []
    for index, line in enumerate(lines):
        if opened == "-->":
            if "-->" in line:
                comments.append((start, index))
                opened = ""
            continue
        match = _FENCE_OPEN_RE.fullmatch(line)
        if match is not None:
            run, info = match.groups()
            if not opened:
                if run[0] != "`" or "`" not in info:
                    opened = run
            elif run[0] == opened[0] and len(run) >= len(opened) and not info.strip():
                opened = ""
        elif not opened and _COMMENT_OPEN_RE.match(line) is not None:
            start, opened = index, "-->"
    return opened, comments


def close_open_block(text: str) -> str:
    """Close a code block or an HTML comment that the text leaves open.

    Otherwise it hides everything that follows the text on a page. The tildes
    below a reStructuredText title can open a code block, too.
    """

    opened = _scan_blocks(_markdown_lines(text))[0]
    return text.rstrip("\n") + "\n" + opened if opened else text


def uncover_sections(markdown: str, starts: Mapping[str, str]) -> str:
    """Close each open code block or comment above a generated section.

    See :func:`describe_page` for ``starts``.
    """

    def is_section(title: str, body: list[str]) -> bool:
        return _is_generated(title, body, starts.get(title, ""))

    lines = _markdown_lines(markdown)
    places = [index for index, level, _ in _headings(lines, is_section) if level == 2]
    parts = [
        "".join(f"{line}\n" for line in lines[start:end])
        for start, end in zip([0, *places], [*places, len(lines)])
    ]
    closed = [
        part if close_open_block(part) == part else close_open_block(part) + "\n\n"
        for part in parts[:-1]
    ]
    return markdown if closed == parts[:-1] else "".join([*closed, parts[-1]])


def _headings(
    lines: list[str],
    is_section: Callable[[str, list[str]], bool] | None = None,
    lacking: Mapping[tuple[int, str], Collection[str]] | None = None,
) -> list[tuple[int, int, str]]:
    """Return ``(line, level, title)`` of each heading outside code and comments.

    See :func:`_block_lines` for the other arguments.
    """

    plain = [line.rstrip("\r\n") for line in lines]
    hidden = _block_lines(plain, is_section, lacking)
    return [
        (index, *heading)
        for index, line in enumerate(plain)
        if "#" in line[:4]
        and index not in hidden
        and (heading := _atx_heading(line)) is not None
    ]


def _level_two_bounds(
    lines: list[str], heading: str, sections: Collection[str] = ()
) -> list[tuple[int, int, int]]:
    """Return ``(heading, body_start, body_end)`` of each section with a title."""

    target = heading.casefold()
    found: list[tuple[int, int, int]] = []
    start: int | None = None
    for index, level, title in _headings(
        lines, lacking={(2, title): () for title in (target, *sections)}
    ):
        if level > 2:
            continue
        if start is not None:
            found.append((start, start + 1, index))
        start = index if level == 2 and title.casefold() == target else None
    if start is not None:
        found.append((start, start + 1, len(lines)))
    return found


def _generated_bounds(lines: list[str], heading: str) -> list[tuple[int, int, int]]:
    """Return the bounds of sections that a sync has written with this title.

    If none of them looks like that, return all sections with the title.
    """

    found = _level_two_bounds(lines, heading)
    return [row for row in found if _is_generated(heading, lines[row[1] : row[2]])] or found


def section_bounds(
    lines: list[str], heading: str, sections: Collection[str] = ()
) -> tuple[int, int, int] | None:
    """Return ``(heading, body_start, body_end)`` of the first such section.

    It ends at the next heading of level one or two. A line in a code block is
    no heading. An open block ends before a section with one of the titles in
    ``sections``, in lower case.
    """

    return next(iter(_level_two_bounds(lines, heading, sections)), None)


@dataclass(frozen=True)
class DescribedPage:
    """A module or entity page, divided at its Description."""

    text: str
    start: int
    """Where the line after the heading starts."""
    end: int
    """Where the first generated section starts."""
    description: str
    parts: Mapping[tuple[int, str, int], str]
    """The description, divided as in :func:`description_parts`."""
    headings: Mapping[int, tuple[int, str, int]]
    """The names of these parts by the position of their heading."""

    @property
    def after(self) -> str:
        """The page from the first generated section on."""

        return self.text[self.end :]

    def front(self, description: str) -> str:
        """Return the page up to that section with another description."""

        gap = "\n" if self.end < len(self.text) else ""
        return f"{self.text[: self.start]}\n{description}\n{gap}"

    def following_sections(self) -> dict[str, str]:
        """Return the first line of each section after it by its title in lower case."""

        lines = _markdown_lines(self.after)
        return {
            title.casefold(): _plain_line(_first_line(lines[index + 1 :]))
            for index, level, title in _headings(lines)
            if level == 2
        }


def _part_names(
    headings: Iterable[tuple[int, int, str]],
) -> dict[int, tuple[int, str, int]]:
    """Name the headings of level one and two by level, title and occurrence.

    The titles are in lower case.
    """

    names: dict[int, tuple[int, str, int]] = {}
    seen: Counter[tuple[int, str]] = Counter()
    for index, level, title in headings:
        if level <= 2:
            key = level, title.casefold()
            seen[key] += 1
            names[index] = (*key, seen[key])
    return names


def _part_texts(
    lines: list[str], names: Mapping[int, tuple[int, str, int]]
) -> dict[tuple[int, str, int], str]:
    starts = [(0, (0, "", 1)), *names.items()]
    return {
        name: close_open_block("\n".join(trim_blank_lines(lines[start:end])))
        for (start, name), end in zip(starts, [*names, len(lines)])
    }


def description_parts(text: str) -> dict[tuple[int, str, int], str]:
    """Divide a docstring at its headings of level one and two.

    The keys are the level, title in lower case and occurrence of a heading. The
    text above the first one comes first and has the level zero. It can be
    empty. An open code block gets its end.
    """

    lines = _markdown_lines(text)
    return _part_texts(lines, _part_names(_headings(lines)))


def _describe(
    text: str, lines: list[str], first: int, end: int, headings: Iterable[tuple[int, int, str]]
) -> DescribedPage:
    """Divide a page whose description has these lines and headings."""

    if end == len(lines) and not text.endswith("\n"):
        text += "\n"
    offsets = [0]
    for line in lines[:end]:
        offsets.append(offsets[-1] + len(line) + 1)
    names = _part_names(headings)
    return DescribedPage(
        text=text,
        start=offsets[first],
        end=offsets[end],
        # The first line can be indented code, so keep its spaces.
        description="\n".join(trim_blank_lines(lines[first:end])),
        parts=_part_texts(
            lines[first:end], {index - first: name for index, name in names.items()}
        ),
        headings={offsets[index]: name for index, name in names.items()},
    )


def _description_line(headings: Iterable[tuple[int, int, str]]) -> int | None:
    return next(
        (
            index
            for index, level, title in headings
            if level == 2 and title.casefold() == "description"
        ),
        None,
    )


def _shown_docstring(
    lines: list[str], heading: int, docstring: str | None
) -> tuple[int, list[tuple[int, int, str]]]:
    """Return the line below the docstring and its headings, or the line below
    the heading if the description does not start with it.
    """

    written = [line.rstrip() for line in trim_blank_lines(_markdown_lines(docstring or ""))]
    top = heading + 1
    while top < len(lines) and not lines[top].strip():
        top += 1
    shown = [line.rstrip() for line in lines[top : top + len(written)]]
    if not written or shown != written:
        return heading + 1, []
    own = [(top + index, level, title) for index, level, title in _headings(written)]
    return top + len(written), own


def describe_new_page(markdown: str, docstring: str | None = None) -> DescribedPage | None:
    """Divide a newly generated page, or return ``None`` without a Description.

    The Description contains the docstring, whatever headings it has. The next
    heading of level two ends it.
    """

    text = normalize_markdown(markdown)
    lines = _markdown_lines(text)
    heading = _description_line(_headings(lines))
    if heading is None:
        return None
    below, own = _shown_docstring(lines, heading, docstring)
    rest = [(below + index, level, title) for index, level, title in _headings(lines[below:])]
    end = next((index for index, level, _ in rest if level == 2), len(lines))
    return _describe(text, lines, heading + 1, end, [*own, *(row for row in rest if row[0] < end)])


def describe_page(
    markdown: str, docstring: str | None = None, starts: Mapping[str, str] | None = None
) -> DescribedPage | None:
    """Divide an existing page, or return ``None`` if it has no Description.

    A person can have changed everything, and can have added headings. The first
    section that a sync has written ends the Description. ``starts`` has the
    first line of each section on the new page by its title in lower case.

    ``docstring`` is what an earlier sync has put there. If the page still shows
    it, the sections can only start below it. Otherwise its headings show where
    a person has left a code block open.
    """

    text = normalize_markdown(markdown)
    lines = _markdown_lines(text)

    def is_section(title: str, body: list[str]) -> bool:
        return _is_generated(title, body, (starts or {}).get(title, ""))

    heading = _description_line(_headings(lines, is_section, {(2, "description"): ()}))
    if heading is None:
        return None
    below, own = _shown_docstring(lines, heading, docstring)
    if own and own[-1][0] == below - 1:
        # This heading can also be the one of a generated section.
        below, own = heading + 1, []
    written = _markdown_lines(docstring or "")
    names: defaultdict[tuple[int, str], list[str]] = defaultdict(list)
    for index, level, title in _headings(written):
        if level <= 2:
            names[level, title.casefold()].append(_first_line(written[index + 1 :]))
    found = _headings(lines[below:], is_section)
    if not own:
        shown = Counter((level, title.casefold()) for _, level, title in found)
        lacking = {
            # Below a heading without a text, anything can follow.
            name: () if "" in following else following
            for name, following in names.items()
            if len(following) > shown[name]
        }
        if lacking:
            found = _headings(lines[below:], is_section, lacking)
    rows = [(below + index, level, title) for index, level, title in found if level <= 2]
    ends = [index for index, _, _ in rows[1:]] + [len(lines)]
    titles = [title.casefold() for _, level, title in rows if level == 2]
    parts = set(description_parts(docstring or "").values())

    def is_generated(index: int, title: str, following: int) -> bool:
        body = lines[index + 1 : following]
        if is_section(title, body):
            # The docstring can contain such a section, too.
            return "\n".join(trim_blank_lines([lines[index], *body])) not in parts
        if (2, title) in names:
            return False
        # Guidance about overloads is hand-written. A merge keeps it separately.
        # Otherwise, the only section with a title can have a changed table.
        first = _plain_line(_first_line(body))
        start = (starts or {}).get(title, "")
        return title == "overloads" or (
            titles.count(title) == 1 and first[:1] == start[:1] in {"|", "*"}
        )

    end = next(
        (
            index
            for (index, level, title), following in zip(rows, ends)
            if level == 2 and is_generated(index, title.casefold(), following)
        ),
        len(lines),
    )
    return _describe(text, lines, heading + 1, end, [*own, *(row for row in rows if row[0] < end)])


def trim_blank_lines(lines: list[str]) -> list[str]:
    """Trim blank lines exactly as the historical sync helper does."""

    start = 0
    end = len(lines)
    while start < end and lines[start].strip() == "":
        start += 1
    while end > start and lines[end - 1].strip() == "":
        end -= 1
    return lines[start:end]


def section_body(
    markdown: str, heading: str, sections: Collection[str] = ()
) -> str | None:
    """Return the trimmed body of the first level-two section with a title.

    See :func:`section_bounds` for ``sections``.
    """

    lines = _markdown_lines(markdown)
    bounds = section_bounds(lines, heading, sections)
    if bounds is None:
        return None
    _, start, end = bounds
    return "\n".join(trim_blank_lines(lines[start:end])).strip()


def _replace_lines(
    lines: list[str], bounds: tuple[int, int, int], body: str
) -> str:
    heading, _, end = bounds
    return "\n".join(
        [*lines[: heading + 1], "", *_markdown_lines(body), "", *lines[end:]]
    )


def replace_section_body(markdown: str, heading: str, body: str) -> str:
    """Replace the body of the first level-two section with a title."""

    lines = _markdown_lines(markdown)
    bounds = section_bounds(lines, heading)
    return markdown if bounds is None else _replace_lines(lines, bounds, body)


def replace_generated_body(existing: str, generated: str, heading: str) -> str:
    """Copy one generated section to another page.

    A docstring can contain the same heading. The generated section comes after
    it, so it is the last one on the new page.
    """

    old, new = _markdown_lines(existing), _markdown_lines(generated)
    targets, sources = _generated_bounds(old, heading), _generated_bounds(new, heading)
    if not targets or not sources:
        return existing
    _, start, end = sources[-1]
    return _replace_lines(
        old,
        targets[min(len(targets), len(sources)) - 1],
        "\n".join(trim_blank_lines(new[start:end])).strip(),
    )


def _exact_section(text: str, heading: str) -> tuple[int, int] | None:
    """Locate the first level-two section with a title, up to the next one.

    A line in a code block can look like a heading. It does not end the section.
    """

    pattern = re.compile(
        rf"(?ms)^##[ \t]+{re.escape(heading)}[ \t]*\r?\n.*?"
        rf"(?=^##[ \t]+|\Z)"
    )
    match = pattern.search(mask_fenced_code_blocks(text)) or pattern.search(text)
    return None if match is None else match.span()


def exact_section_body(text: str, heading: str) -> str | None:
    """Return the text that :func:`preserve_level_two_section_exact` keeps."""

    span = _exact_section(text, heading)
    return None if span is None else text[slice(*span)].partition("\n")[2].strip()


def preserve_level_two_section_exact(
    existing: str, generated: str, heading: str
) -> str:
    """Splice the first matching human-owned level-two section verbatim."""

    old, new = _exact_section(existing, heading), _exact_section(generated, heading)
    if old is None or new is None:
        return generated
    old_section = existing[slice(*old)]
    if old_section == generated[slice(*new)]:
        return generated
    return generated[: new[0]] + old_section + generated[new[1] :]


@dataclass(frozen=True)
class _IndexSection:
    title: str
    """In lower case, or empty for a section with a heading of level one."""
    heading: str
    body: list[str]


def _index_sections(
    lines: list[str], generated: Collection[str] = ()
) -> tuple[list[str], list[_IndexSection]]:
    """Return the text above the first section of an index, and its sections.

    ``generated`` has the titles that generated sections can have. An open code
    block gets its end, because another section can follow.
    """

    def closed(start: int, end: int) -> list[str]:
        body = "\n".join(trim_blank_lines(lines[start:end]))
        return _markdown_lines(close_open_block(body))

    def is_section(title: str, body: list[str]) -> bool:
        # A heading without anything below it can belong to the code block.
        return (
            title in generated
            and any(line.strip() for line in body)
            and is_generated_index_section(title, body)
        )

    start = int(bool(lines) and lines[0].startswith("# "))
    headings = [
        heading
        for heading in _headings(lines, is_section)
        if heading[1] <= 2 and heading[0] >= start
    ]
    ends = [index for index, _, _ in headings[1:]] + [len(lines)]
    first = headings[0][0] if headings else len(lines)
    return closed(start, first), [
        _IndexSection(
            title.casefold() if level == 2 else "",
            lines[index].strip(),
            closed(index + 1, end),
        )
        for (index, level, title), end in zip(headings, ends)
    ]


def is_generated_index_section(title: str, body: Iterable[str]) -> bool:
    """Return whether a section only lists pages that a sync lists below a title.

    This matters for a title that the index does not have now, but could have
    or had in an earlier version. A person can use it for a section of their own.
    """

    rows = [line for line in body if line.strip()]
    if title.casefold() == "surface overview":
        return all(line.startswith("|") for line in rows)
    targets = _INDEX_LINKS.get(title.casefold(), ())
    links = 0
    for line in rows:
        link = _INDEX_LINK_RE.match(line)
        if link is not None and link[1].startswith(targets):
            links += 1
        elif _INDEX_OTHER_LINE_RE.match(line) is None:
            return False
    # The first version has also written headings without any page.
    return links > 0 or not rows


def _index_custom_sections(old_markdown: str, new_markdown: str) -> list[_IndexSection]:
    """Return the introduction and sections that people have added to the index."""

    # A heading the new index writes itself (built in or added by a page
    # renderer) is generated, not custom.
    lines = _markdown_lines(new_markdown)
    current = {section.title for section in _index_sections(lines)[1]}
    generated = _INDEX_GENERATED_HEADINGS | current
    intro, sections = _index_sections(_markdown_lines(old_markdown), generated)
    if sections and sections[0].heading == lines[0]:
        # Somebody has written something above the title of the page.
        intro = [*intro, "", *sections.pop(0).body]
    intro = trim_blank_lines([line for line in intro if line not in _INDEX_INTROS])
    preserved = [
        section
        for section in sections
        if section.title not in generated
        or section.title not in current
        and not is_generated_index_section(section.title, section.body)
    ]
    if intro:
        notes = next((s for s in preserved if s.title == "notes"), None)
        if notes is None:
            preserved.insert(0, _IndexSection("notes", "## Notes", intro))
        else:
            body = intro + ([""] if notes.body else []) + notes.body
            preserved[preserved.index(notes)] = replace(notes, body=body)
    return preserved


def index_custom_sections(markdown: str, generated: str) -> dict[str, str]:
    """Return what people have added to an index, by heading. ``generated`` is an index that a sync has written."""

    found: dict[str, str] = {}
    for section in _index_custom_sections(markdown, generated):
        text = "\n".join(section.body)
        found[section.heading] = f"{found[section.heading]}\n\n{text}" if section.heading in found else text
    return found


def with_index_custom_sections(markdown: str, sections: Mapping[str, str]) -> str:
    """Return an index with exactly these additions of people, by heading."""

    lines = _markdown_lines(markdown)
    first = lines[:1] if lines and lines[0].startswith("# ") else []
    custom = {section.heading for section in _index_custom_sections(markdown, "\n".join(first))}
    found = [(section.heading, section.body) for section in _index_sections(lines, _INDEX_GENERATED_HEADINGS)[1] if section.heading not in custom]
    found += [(heading, text.split("\n")) for heading, text in sections.items()]
    return "\n".join([*first, "", *(line for heading, body in found for line in (heading, "", *body, ""))])


def preserve_index_custom_sections(old_markdown: str, new_markdown: str) -> str:
    """Preserve the introduction and sections that people add to the index."""

    lines = _markdown_lines(new_markdown)
    preserved = _index_custom_sections(old_markdown, new_markdown)
    if not preserved:
        return new_markdown

    while lines and lines[-1].strip() == "":
        lines.pop()
    lines.append("")
    for section in preserved:
        lines.extend([section.heading, "", *section.body, ""])
    return "\n".join(lines)


def _description_table(
    lines: list[str], start: int, end: int
) -> tuple[list[str], dict[str, str]] | None:
    """Return the columns and descriptions of the first table that has any."""

    for index in range(start, end):
        headers = split_table_row(lines[index])
        if not headers or "Description" not in headers:
            continue
        description_index = headers.index("Description")
        row_start = index + 1
        if row_start < end and is_table_separator(split_table_row(lines[row_start])):
            row_start += 1

        descriptions: dict[str, str] = {}
        for row_index in range(row_start, end):
            row = split_table_row(lines[row_index])
            if not row:
                break
            if len(row) <= description_index:
                continue
            key = semantic_table_key(row[0])
            description = row[description_index].strip()
            if key and not is_placeholder_description(description):
                # Historical behavior is intentionally last-duplicate-wins.
                descriptions[key] = description
        return headers, descriptions
    return None


def table_description_cells(
    markdown: str,
    heading: str,
    old_descriptions: Mapping[str, str | tuple[str, ...]] | None = None,
) -> dict[str, str]:
    """Return the descriptions in the first table below a heading.

    An earlier sync could repeat the whole section on a damaged page, and then
    somebody may have edited any of the copies. An edited text wins over the
    ones that a sync has written, which ``old_descriptions`` contains.
    """

    lines = _markdown_lines(markdown)
    tables = [
        table
        for _, start, end in _generated_bounds(lines, heading)
        if (table := _description_table(lines, start, end)) is not None
    ]
    if not tables:
        return {}
    columns, descriptions = tables[0]
    for headers, copy in tables[1:]:
        for key, text in copy.items() if headers == columns else ():
            known = (old_descriptions or {}).get(key, ())
            if text not in ((known,) if isinstance(known, str) else known):
                descriptions[key] = text
    return descriptions


def preserve_table_description_cells(
    markdown: str,
    heading: str,
    descriptions: dict[str, str],
    old_descriptions: Mapping[str, str | tuple[str, ...]] | None = None,
    *,
    should_preserve: Callable[
        [str | None, str | None, str | tuple[str, ...] | None], bool
    ]
    | None = None,
) -> tuple[str, int]:
    """Restore historical semantic cells without changing duplicate handling."""

    if not descriptions:
        return markdown, 0
    predicate = should_preserve or should_preserve_semantic_value
    lines = _markdown_lines(markdown)
    bounds = section_bounds(lines, heading)
    if bounds is None:
        return markdown, 0
    _, start, end = bounds

    preserved = 0
    for index in range(start, end):
        headers = split_table_row(lines[index])
        if not headers or "Description" not in headers:
            continue
        description_index = headers.index("Description")
        row_start = index + 1
        if row_start < end and is_table_separator(split_table_row(lines[row_start])):
            row_start += 1

        rows: list[tuple[int, list[str]]] = []
        for row_index in range(row_start, end):
            row = split_table_row(lines[row_index])
            if not row:
                break
            if len(row) > description_index:
                rows.append((row_index, row))
        # Several rows can have one name. A text that a sync writes into one of
        # them is not an edit, even if its record does not contain the text.
        generated = {
            (semantic_table_key(row[0]), row[description_index]) for _, row in rows
        }
        for row_index, row in rows:
            key = semantic_table_key(row[0])
            existing_description = descriptions.get(key)
            old_description = (old_descriptions or {}).get(key)
            if existing_description is None or (key, existing_description) in generated:
                continue
            if not predicate(
                existing_description,
                row[description_index],
                old_description,
            ):
                continue
            row[description_index] = existing_description
            lines[row_index] = format_table_row(row)
            preserved += 1
        break

    if preserved == 0:
        return markdown, 0
    updated = "\n".join(lines)
    if markdown.endswith("\n"):
        updated += "\n"
    return updated, preserved


__all__ = [
    "DescribedPage",
    "MarkdownSection",
    "MarkdownSectionDocument",
    "MixedTableProjection",
    "TableDescriptionCell",
    "WrittenRow",
    "WrittenTexts",
    "close_open_block",
    "collect_markdown_sections",
    "describe_page",
    "description_parts",
    "describe_new_page",
    "description_table_cells",
    "exact_section_body",
    "is_generated_index_section",
    "is_generated_section",
    "format_table_row",
    "is_placeholder_description",
    "is_table_separator",
    "mixed_table_projection",
    "normalize_markdown",
    "pair_table_rows",
    "parse_markdown_document",
    "parse_markdown_sections",
    "preserve_level_two_section_exact",
    "preserve_table_description_cells",
    "replace_generated_body",
    "replace_section_body",
    "rows_by_name",
    "section_body",
    "section_bounds",
    "section_locator",
    "semantic_table_key",
    "should_preserve_semantic_value",
    "split_table_row",
    "table_description_cells",
    "trim_blank_lines",
    "uncover_sections",
    "written_rows",
]
