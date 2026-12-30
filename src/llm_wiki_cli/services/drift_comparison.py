"""Read-only comparison of trusted renderings with observed Markdown."""

from __future__ import annotations

import posixpath
import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass, replace
from urllib.parse import unquote

from llm_wiki_engine.knowledge_evidence import hash_json
from llm_wiki_engine.markdown_sections import (
    GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING,
    GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING,
    DescribedPage,
    MarkdownSection,
    MarkdownSectionDocument,
    TableDescriptionCell,
    WrittenTexts,
    close_open_block,
    describe_new_page,
    describe_page,
    description_parts,
    format_table_row,
    is_generated_index_section,
    is_generated_section,
    is_placeholder_description,
    is_table_separator,
    mixed_table_projection,
    pair_table_rows,
    parse_markdown_document,
    rows_by_name,
    semantic_table_key,
    split_table_row,
    written_rows,
)
from llm_wiki_engine.section_ownership import (
    SectionOwnership, classify_section_ownership, merge_entity_semantics, merge_module_semantics,
    source_page_header,
)
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_media import mask_markdown_code
from llm_wiki_engine.wiki_surface import PageKind


@dataclass(frozen=True)
class _RowDelta:
    missing: frozenset[str]
    extra: frozenset[str]
    observed: tuple[str, ...]

    def reduces(self, old: _RowDelta) -> bool:
        """Only additions of missing rows and removals of extra rows qualify."""
        if not (self.missing <= old.missing and self.extra <= old.extra):
            return False
        if (self.missing, self.extra) == (old.missing, old.extra):
            return False
        shared = set(self.observed).intersection(old.observed)
        return ([row for row in self.observed if row in shared]
                == [row for row in old.observed if row in shared])


@dataclass(frozen=True)
class SectionDifference:
    locator: str
    heading_path: tuple[str, ...]
    reason: str
    expected_hash: str | None
    actual_hash: str | None
    # A partial repair can leave just one of a section's obsolete entries.
    # Keep only structural commitments, never authored cell contents.
    obsolete_rows: tuple[str, ...] = ()
    row_delta: _RowDelta | None = None
    row_key: str | None = None


@dataclass(frozen=True)
class PageComparison:
    differences: tuple[SectionDifference, ...]
    limitations: tuple[str, ...]


@dataclass(frozen=True)
class _ComparedSection:
    section: MarkdownSection
    digest: str
    cells: tuple[TableDescriptionCell, ...] = ()
    links: tuple[_RetiredEntry, ...] = ()
    unclear: frozenset[str] = frozenset()  # Formats that hide a Description cell.


@dataclass(frozen=True)
class _CustomBlock:
    body: str
    links: tuple[_RetiredEntry, ...]
    intro: bool = False


@dataclass(frozen=True)
class Docstrings:
    """What the Description of a source page can show, apart from hand-written text."""
    expected: str | None = None
    previous: str | None = None
    recorded: tuple[str, ...] = ()  # By earlier syncs, the latest one first.
    semantics: Mapping[str, object] | None = None  # All texts in the record that a sync of the page uses.
    rows: WrittenTexts | None = None  # The texts of each table row in this record.

    def divide(self, markdown: str, starts: Mapping[str, str]) -> _Description | None:
        """Divide a committed page at its Description, as a sync does."""
        texts = [text for text in (*self.recorded, self.expected, self.previous) if text]
        page = describe_page(markdown, next(iter(texts), None), starts)
        return page and _Description.of(page, texts)


@dataclass(frozen=True)
class _Description:
    """Where a page shows its docstring or an edited version of it."""
    page: DescribedPage
    headings: frozenset[int]  # That come from the docstring, by position.

    @classmethod
    def of(cls, page: DescribedPage, docstrings: Iterable[str]) -> _Description:
        names = {name for text in docstrings for name in description_parts(text)}
        return cls(page, frozenset(start for start, name in page.headings.items() if name in names))

    @classmethod
    def generated(cls, markdown: str, docstring: str | None) -> _Description | None:
        page = describe_new_page(markdown, docstring)
        return page and cls.of(page, [docstring] if docstring else [])


@dataclass(frozen=True)
class _ComparedPage:
    header: str
    # Insertion order is the order of owned sections. Keep every occurrence.
    sections: dict[str, list[_ComparedSection]]
    custom: tuple[_CustomBlock, ...]


_SOURCES = (PageKind.MODULES, PageKind.ENTITIES)
_OWNED = {SectionOwnership.GENERATED, SectionOwnership.MIXED}
# A sync writes these pages anew and keeps the text of a single section.
_KEPT_SECTION = {
    PageKind.FLOWS: "behavior", PageKind.WORKFLOWS: "behavior", PageKind.INFRASTRUCTURE: "notes",
    PageKind.DEPENDENCIES: "notes", PageKind.LOAD_ORDER: "notes", PageKind.API_CONTRACTS: "notes",
}
_DROPPED = "A sync would drop the edited Description cell of a row"
_INDEX_ANCHORS = {
    GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING: '<a id="entry-point-flows"></a>\n<a id="user-flows"></a>\n',
    GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING: '<a id="http-api-contracts"></a>\n<a id="api-contracts"></a>\n',
}


def _comparison_header(document: MarkdownSectionDocument, kind: PageKind) -> str:
    end = next((s.start for s in document.sections if s.level == 2), None)
    header = document.normalized_markdown[:end].rstrip()
    if kind is PageKind.INDEX:
        # The index intro can contain authored prose.
        header = header.partition("\n")[0]
    elif kind is PageKind.WORKFLOWS:
        # The optional quoted docstring follows the entry and module links.
        header = header.partition("\n\n> ")[0]
    elif kind in _SOURCES:
        header = source_page_header(header)
    elif kind is PageKind.API_CONTRACTS:
        # A spec digest also binds non-rendered facts and incidental formatting.
        header = re.sub(r"^\*\*Source hash:\*\* `(?:sha256:)?[0-9a-f]{64}`\n?", "", header, flags=re.M)
    return hash_json(header.rstrip())


def _comparison_row(
    kind: PageKind, title: str, headers: list[str], row: list[str],
) -> str:
    """Mask only source coordinates in their rendered fields, never literals."""
    if "Line" in headers:
        column = headers.index("Line")
        if re.fullmatch("[0-9]+", row[column]):
            row[column] = "0"
    if kind is PageKind.API_CONTRACTS and title == "Applications" and "Source" in headers:
        column = headers.index("Source")
        row[column] = re.sub(r"^(`[^`]+:)[0-9]+`$", r"\g<1>0`", row[column])
    if (kind is PageKind.MODULES and title == "Imports" and len(row) >= 2
            and row[0].startswith("Unresolved `")):
        row[1] = re.sub(r"^— \(line [0-9]+((?:; deferred)?\))$", r"— (line 0\1", row[1])
    return format_table_row(row)


def _comparison_section(section: MarkdownSection, text: str, kind: PageKind, mixed: bool) -> _ComparedSection:
    unclear: set[str] = set()
    lines = text.rstrip().split("\n")
    if kind is PageKind.INDEX and section.title == "Modules":
        # A first paragraph may replace the source-path hint at any time.
        # The module page owns the path. Keep the entire reference and its target.
        lines = [re.sub(r"^(- \[[^]]+\]\(modules/[^)]+\.md\)) - .+$", r"\1", line)
                 for line in lines]
    headers: list[str] = []
    rows = 0
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            if mixed and line.lstrip().startswith("|"):
                unclear.add("Unsupported mixed table indentation")
            headers = []
            continue
        cells = split_table_row(line)
        if not headers:
            headers = cells
            if mixed and (headers.count("Description") != 1
                          or i + 1 == len(lines) or not is_table_separator(split_table_row(lines[i + 1]))):
                unclear.add("Unsupported mixed table header")
        elif len(cells) != len(headers):
            if mixed:
                unclear.add("Malformed mixed table row")
        elif not is_table_separator(cells):
            rows += 1
            lines[i] = _comparison_row(kind, section.title, headers, cells)

    if not mixed:
        return _ComparedSection(section, hash_json(lines))
    projection = mixed_table_projection("\n".join(lines) + "\n")
    cells = projection.description_cells
    if len(cells) != rows:
        unclear.add("Ambiguous mixed table row ownership")
    return _ComparedSection(section, projection.structural_hash, cells, unclear=frozenset(unclear))


def described_row(name: str, description: str) -> tuple[str, str]:
    """Identify a Description cell by its row and text, as rendered or as recorded.

    An edit that only changes spaces does not count.
    """
    return semantic_table_key(name), " ".join(description.replace("\\|", "|").split())


def _described_rows(page: _ComparedPage) -> set[tuple[str, str]]:
    return {described_row(cell.key, cell.description)
            for group in page.sections.values() for section in group for cell in section.cells}


def described_rows(kind: PageKind, markdown: str, docstring: str | None = None) -> set[tuple[str, str]]:
    """Return the Description cells of one generated source page."""
    return _described_rows(_comparison_page(
        markdown, kind, kind.value, frozenset(), set(), _Description.generated(markdown, docstring),
    ))


def _set_own_sections_apart(
    kind: PageKind, page: _ComparedPage, needed: Mapping[str, list[_ComparedSection]], damaged: bool,
) -> _ComparedPage:
    """Treat a section as custom if a person has given it the title of a generated one.

    If it is the only one with this title and the page needs the section, the
    person has changed the generated one. An open code block has damaged some
    pages. On these, a second table is an outdated copy.
    """
    sections: dict[str, list[_ComparedSection]] = {}
    custom = list(page.custom)
    for key, group in page.sections.items():
        if kind is PageKind.INDEX:
            written = [item for item in group if is_generated_index_section(key, item.section.body.split("\n"))]
        elif kind in _SOURCES:
            written = [item for item in group if is_generated_section(key, item.section.body)]
        else:
            written = group
        if len(written) > 1 and key in needed and not damaged:
            # A person can also have written a table with the same columns.
            intact = [item for item in written if _structure(item) == _structure(needed[key][0])]
            written = intact if len(intact) == 1 else written
        if rest := written or (group if key in needed else []):
            sections[key] = rest
        custom.extend(_CustomBlock(item.section.body, item.links) for item in group if item not in rest)
    order = sorted(sections, key=lambda key: sections[key][0].section.start)
    return replace(page, sections={key: sections[key] for key in order}, custom=tuple(custom))


def _structure(section: _ComparedSection) -> str:
    """Identify the text of a section without its title and the descriptions in its table."""
    return mixed_table_projection(section.section.body.strip()).structural_hash


def _edited(name: str, description: str, generated: Set[tuple[str, str]]) -> bool:
    """Decide whether a person may have written a Description cell.

    A sync takes a description from a docstring, keeps one that a person has
    edited, and drops both with their row. Only the loss of an edited one needs
    a person. A text of unknown origin counts as edited.
    """
    return not is_placeholder_description(description) and described_row(name, description) not in generated


def _rows_that_go(observed: _ComparedPage, target: _ComparedPage, written: WrittenTexts | None) -> Iterable[TableDescriptionCell]:
    """Yield the rows of a page that do not continue when a sync repairs it."""
    for title, sections in observed.sections.items():
        places = rows_by_name(cell for section in target.sections.get(title, ()) for cell in section.cells)
        for name, cells in (group for section in sections for group in rows_by_name(section.cells).items()):
            rows = written_rows(cells, written(title, name, len(cells))) if written is not None else None
            if rows is not None:
                kept = [row.cell for row, _ in pair_table_rows(rows, places.get(name, ())) or ()]
                yield from (cell for cell in cells if cell not in kept)
            elif name not in places:
                yield from cells


def _dropped_descriptions(
    kind: PageKind, text: str, expected: str, observed: _ComparedPage, target: _ComparedPage,
    generated: Set[tuple[str, str]], rewritten: bool, docstrings: Docstrings, starts: Mapping[str, str],
) -> set[str]:
    """Name the rows whose edited description a sync of this page loses.

    A sync repairs a page section by section, and an edited cell stays with its
    row. If it writes the page anew, ask its own merge instead of modelling it.
    """
    edited = {described_row(cell.key, cell.description): cell.key
              for group in observed.sections.values() for section in group for cell in section.cells
              if _edited(cell.key, cell.description, generated)}
    if not edited:
        return set()
    if not rewritten:
        return {cell.key for cell in _rows_that_go(observed, target, docstrings.rows)
                if described_row(cell.key, cell.description) in edited}
    merge = merge_entity_semantics if kind is PageKind.ENTITIES else merge_module_semantics
    record = docstrings.semantics or {"description": docstrings.recorded}
    merged = merge(text, expected, record, description=docstrings.expected).text
    kept = _described_rows(_comparison_page(
        merged, kind, kind.value, frozenset(), set(), docstrings.divide(merged, starts),
    ))
    return {name for row, name in edited.items() if row not in kept}


def _comparison_page(
    markdown: str, kind: PageKind, locator: str, excluded: frozenset[str], gaps: set[str],
    described: _Description | None = None,
) -> _ComparedPage:
    document = parse_markdown_document(markdown, locator)
    sections: dict[str, list[_ComparedSection]] = defaultdict(list)
    custom: list[_CustomBlock] = []
    links = _comparison_links(document)
    # The shared parser masks fences but does not model HTML comments. A
    # generated heading hidden inside one cannot establish visible ownership.
    prose = mask_markdown_code(document.normalized_markdown)
    comments = iter(re.finditer(r"<!--.*?(?:-->|\Z)", prose, re.S))
    comment = next(comments, None)
    # Index aliases immediately precede the heading they name. Bind them to
    # that heading even if its predecessor is an excluded or custom section.
    headings = [s for s in document.sections if s.level == 2]
    starts = [s.start for s in headings]
    if kind is PageKind.INDEX:
        for i, heading in enumerate(headings):
            aliases = _INDEX_ANCHORS.get(heading.title)
            if aliases and document.normalized_markdown.endswith(aliases, 0, heading.start):
                starts[i] -= len(aliases)
    starts.append(len(document.normalized_markdown))
    # The headings of a docstring belong to the Description. A sync keeps an
    # edited one, whatever it contains, so leave it out.
    written = described.headings if described else frozenset()
    for title in document.sections:
        if title.level == 1 and headings and title.start > headings[0].start and title.start not in written:
            custom.append(_CustomBlock(_title_body(document, title), tuple(links.get(title.body_start, ()))))
    # A list or table can precede every H2, including beneath an H3. Scan
    # that interval once, independently of the generated header commitment.
    intro = document.normalized_markdown[:starts[0]]
    if 0 in links or ("|" in intro and "-" in intro):
        custom.append(_CustomBlock(intro, tuple(links.get(0, ())), intro=True))
    for i, section in enumerate(headings):
        key = section.title.casefold()
        if (described and section.body_start == described.page.start or section.start in written
                or kind is PageKind.INDEX and key in excluded):
            continue
        # What a person has written into the Description is no generated section.
        inside = described is not None and described.page.start < section.start < described.page.end
        # Classify the policy name once per occurrence. Ordinarily the
        # classifier deliberately marks later duplicates UNKNOWN.
        ownership = classify_section_ownership(kind, section, canonical_occurrence=1)
        kept = _KEPT_SECTION.get(kind)
        if kept:
            ownership = SectionOwnership.GENERATED
        if inside or ownership not in _OWNED:
            custom.append(_CustomBlock(section.body, tuple(links.get(section.body_start, ()))))
            bare = re.sub(r"<!--.*?(?:-->|\Z)", "", section.title).strip()
            if "llm-wiki-generated:" in key or (
                bare != section.title and classify_section_ownership(
                    kind, replace(section, title=bare), canonical_occurrence=1,
                ) in _OWNED
            ):
                gaps.add("Unrecognized generated heading marker")
            continue
        while comment and comment.end() <= section.start:
            comment = next(comments, None)
        if comment and comment.start() < section.start:
            gaps.add("Generated heading inside an HTML comment")
        text = document.normalized_markdown[starts[i]:min(starts[i + 1], section.end)]
        if key == kept:
            text = section.heading_text
        row = _comparison_section(section, text, kind, ownership is SectionOwnership.MIXED)
        sections[key].append(replace(row, links=tuple(links.get(section.body_start, ()))))
    return _ComparedPage(_comparison_header(document, kind), dict(sections), tuple(custom))


@dataclass(frozen=True)
class _RetiredEntry:
    digest: str
    edited: str | None = None  # Name of a row whose description a person may have edited.
    table: int = 0
    line: int = -1
    destination: str | None = None


def _title_body(document: MarkdownSectionDocument, title: MarkdownSection) -> str:
    """Return the text of a level-one section without the level-two sections in it."""
    end = min((s.start for s in document.sections if s.level == 2 and s.start > title.start), default=title.end)
    return document.normalized_markdown[title.body_start:min(end, title.end)]


def _comparison_links(document: MarkdownSectionDocument) -> dict[int, list[_RetiredEntry]]:
    """Resolve references globally and group by body offset, zero for the intro."""
    markdown = document.normalized_markdown
    if "[" not in markdown or not re.search(r"(?m)^[ \t>]*(?:[-*+]|\d+[.)])[ \t]", markdown):
        return {}
    from markdown_it import MarkdownIt

    entries: dict[int, list[_RetiredEntry]] = defaultdict(list)
    first = next((section.start for section in document.sections if section.level == 2), len(markdown))
    sections = [section for section in document.sections
                if section.level == 2 or (section.level == 1 and section.start > first)]
    starts = [section.body_start for section in sections]
    offsets = [0, *(match.end() for match in re.finditer("\n", markdown))]
    items: list[int] = []
    for token in MarkdownIt("commonmark").enable("table").parse(markdown):
        if token.type == "list_item_open" and token.map:
            items.append(token.map[0])
        elif token.type == "list_item_close":
            items.pop()
        elif items and token.type == "inline":
            for child in token.children or ():
                if child.type != "link_open":
                    continue
                href = str(child.attrGet("href") or "")
                path = unquote(href.split("#", 1)[0].split("?", 1)[0])
                if path.endswith(".md") and not path.startswith("/") and ":" not in path:
                    destination = posixpath.normpath(path)
                    offset = offsets[items[-1]]
                    index = bisect_right(starts, offset) - 1
                    if index >= 0 and offset >= sections[index].end:
                        continue
                    start = starts[index] if index >= 0 else 0
                    line = items[-1] - bisect_left(offsets, start)
                    entries[start].append(_RetiredEntry(
                        hash_json(["link", destination]), line=line, destination=portable_path_key(destination),
                    ))
    return entries


def _comparison_tables(markdown: str) -> dict[int, list[tuple[int, list[str]]]]:
    """Read GFM table rows and their source positions without rendering inline markup."""
    if "|" not in markdown or "-" not in markdown:
        return {}
    from markdown_it import MarkdownIt

    parser = MarkdownIt("commonmark").enable("table").disable("inline")
    tables: dict[int, list[tuple[int, list[str]]]] = {}
    rows: list[tuple[int, list[str]]] = []
    cells: list[str] | None = None
    for token in parser.parse(markdown):
        if token.type == "table_open" and token.map:
            rows = []
            tables[token.map[0]] = rows
        elif token.type == "tr_open" and token.map:
            cells = []
            rows.append((token.map[0], cells))
        elif token.type == "inline" and cells is not None:
            # The table parser unescapes pipes. Restore the generator's cell
            # encoding before hashing so literal pipes cannot become columns.
            cells.append(token.content.replace("|", "\\|"))
        elif token.type == "tr_close":
            cells = None
    return tables


def _comparison_entries(
    kind: PageKind, compared: _ComparedSection | _CustomBlock, schemas: dict[str, tuple[str, bool] | None],
    *, custom_gaps: set[str] | None = None, generated: Set[tuple[str, str]] | None = None,
) -> list[_RetiredEntry]:
    """Bind each row to its column names and the source heading's cell policy."""
    body = compared.section.body if isinstance(compared, _ComparedSection) else compared.body
    tables = _comparison_tables(body)
    entries = list(compared.links)
    table = 0
    for rows in tables.values():
        headers = rows[0][1]
        schema = hash_json(headers)
        if isinstance(compared, _ComparedSection):
            # Unknown headings must not decide which columns can be ignored.
            section = compared.section
            policy = classify_section_ownership(kind, section, canonical_occurrence=1)
            title = section.title if section.title in {"Imports", "Applications"} else ""
            mixed = policy is SectionOwnership.MIXED
            if schemas.setdefault(schema, (title, mixed)) != (title, mixed):
                schemas[schema] = None
        else:
            assert custom_gaps is not None
            rule = schemas.get(schema, ("", False))
            if rule is None:
                custom_gaps.add("Ambiguous column ownership in renamed table")
                continue
            title, mixed = rule
        description = headers.index("Description") if mixed and "Description" in headers else None
        table += 1
        for line_number, row in rows[1:]:
            edited = None
            if description is not None:
                if generated is not None and _edited(row[0], row[description], generated):
                    edited = semantic_table_key(row[0])
                row[description] = ""
            normalized = _comparison_row(kind, title, headers, row)
            entries.append(_RetiredEntry(hash_json([schema, normalized]), edited, table, line_number))
    # Only complete sections can carry body-only evidence such as graphs.
    if entries or (isinstance(compared, _CustomBlock) and compared.intro):
        return sorted(entries, key=lambda e: e.line)
    return [_RetiredEntry(hash_json(["body", body.rstrip()]))]


def _row_delta(
    kind: PageKind, expected: _ComparedSection, actual: _ComparedSection | None,
) -> _RowDelta | None:
    """Prove that only the rows differ, retaining the table and list positions."""
    def sequence(compared: _ComparedSection) -> tuple[str, tuple[str, ...]] | None:
        section = compared.section
        entries = _comparison_entries(kind, compared, {})
        if any(e.line < 0 for e in entries):
            return None
        positions = {e.line for e in entries}
        if len(positions) != len(entries):
            return None
        lines = section.body.rstrip().split("\n")
        frame = [line for i, line in enumerate(lines) if i not in positions]
        # A row's position among the non-row lines identifies its containing
        # table or list even when the previous table has gained or lost rows.
        # Retirement follows the destination. A partial repair also needs
        # the surviving list labels and entry fields to be unchanged.
        rows = tuple(hash_json([e.line - i, e.digest if e.table else lines[e.line]])
                     for i, e in enumerate(entries))
        if len(set(rows)) != len(rows):
            return None
        return hash_json([section.heading_text, frame]), rows

    target = sequence(expected)
    if target is None:
        return None
    observed = sequence(actual) if actual else (target[0], ())
    if observed is None or target[0] != observed[0]:
        return None
    required, present = target[1], observed[1]
    wanted, found = frozenset(required), frozenset(present)
    if [r for r in required if r in found] != [r for r in present if r in wanted]:
        return None
    return _RowDelta(wanted - found, found - wanted, present)


def _comparison_retired(
    kind: PageKind, prior: _ComparedPage, baseline: _ComparedPage | None,
    target: _ComparedPage, observed: _ComparedPage, generated: Set[tuple[str, str]], gaps: set[str],
) -> list[SectionDifference]:
    """Match retired entries, including debt from the verified base wiki."""
    schemas: dict[str, tuple[str, bool] | None] = {}
    live = {
        row.digest for group in target.sections.values() for current in group
        for row in _comparison_entries(kind, current, schemas)
    }
    owners: dict[str, set[str]] = defaultdict(set)
    sections: dict[str, MarkdownSection] = {}
    whole: dict[tuple[str, str], _ComparedSection] = {}
    multiple_tables: set[str] = set()
    repeated: set[str] = set()
    for page in (prior, baseline):
        if page is None or page is target:
            continue
        for key, group in page.sections.items():
            for former in group:
                section = former.section
                if not section.body.strip():
                    continue
                entries = _comparison_entries(kind, former, schemas)
                sections[key] = section
                digests = [e.digest for e in entries]
                repeated.update(d for d, n in Counter(digests).items() if n > 1)
                if key not in target.sections:
                    whole[key, hash_json(digests)] = former
                for entry in entries:
                    if entry.table > 1:
                        multiple_tables.add(key)
                    if entry.digest not in live:
                        owners[entry.digest].add(key)
    if not owners:
        return []

    # Count accepted examples by structural content, independent of changes
    # to their human headings, surrounding prose, or Description cells.
    examples = Counter(
        row.digest for section in (baseline.custom if baseline else ())
        for row in _comparison_entries(kind, section, schemas, custom_gaps=set())
    )
    matches: dict[str, list[str]] = defaultdict(list)
    for custom in observed.custom:
        for entry in _comparison_entries(kind, custom, schemas, custom_gaps=gaps, generated=generated):
            candidates = owners.get(entry.digest)
            if not candidates:
                continue
            if examples[entry.digest]:
                examples[entry.digest] -= 1
                continue
            if len(candidates) != 1:
                gaps.add("Ambiguous ownership of a renamed retired section")
                continue
            if entry.edited is not None:
                gaps.add(f"{_DROPPED}: {entry.edited}")
            matches[next(iter(candidates))].append(entry.digest)

    differences: list[SectionDifference] = []
    for key, digests in matches.items():
        if key in target.sections and key not in observed.sections:
            # The missing required section already covers the renamed table.
            # A separate obsolete row matters when the canonical table survives.
            continue
        former = whole.get((key, hash_json(digests)))
        if former:
            # Reuse the canonical locator and section digest for existing debt.
            # Description attribution was checked against the observed rows.
            group = observed.sections.setdefault(key, [])
            if group:
                gaps.add("Ambiguous repeated generated heading")
            group.append(replace(former, cells=()))
            continue
        if key in multiple_tables:
            gaps.add("Ambiguous partial or repeated retired table")
            continue
        section = sections[key]
        for digest, count in Counter(digests).items():
            if count > 1 or digest in repeated:
                gaps.add("Ambiguous repeated retired row")
                continue
            differences.append(SectionDifference(
                section.locator, section.heading_path, "obsolete-row", None, digest,
            ))
    return differences


def _index_row_differences(
    reference: _ComparedSection | None, present: _ComparedSection | None,
    omitted: frozenset[str], gaps: set[str],
) -> list[SectionDifference]:
    """Compare the known portion of one index section on a stable row identity."""
    section = (reference or present)
    assert section is not None
    anchor = section.section

    def rows(item: _ComparedSection | None) -> tuple[dict[str, list[str]], list[str], list[str]]:
        values: dict[str, list[str]] = defaultdict(list)
        order: list[str] = []
        if item is None:
            return {}, [], []
        body = item.section.body
        lines = body.rstrip().split("\n")
        keys: dict[int, str] = {}
        if anchor.title.casefold() == "surface overview":
            for table in _comparison_tables(body).values():
                for number, cells in table[1:]:
                    keys[number] = cells[0].casefold()
        else:
            for entry in item.links:
                if entry.line in keys:
                    gaps.add("Ambiguous index list item with multiple destinations")
                if entry.destination:
                    keys[entry.line] = entry.destination
        for line, key in keys.items():
            if key not in omitted:
                values[key].append(lines[line])
                order.append(key)
        frame = [line for n, line in enumerate(lines) if n not in keys and line.strip()]
        return values, order, frame

    required, expected_order, expected_frame = rows(reference)
    found, actual_order, actual_frame = rows(present)
    differences = []
    for key in sorted(required.keys() | found.keys()):
        wanted, actual = required.get(key), found.get(key)
        if wanted == actual:
            continue
        reason = "obsolete-row" if not wanted else "missing-row" if not actual else "stale-row"
        differences.append(SectionDifference(
            anchor.locator, anchor.heading_path, reason,
            hash_json(wanted) if wanted else None, hash_json(actual) if actual else None, row_key=key,
        ))
    shared = required.keys() & found.keys()
    if reference and present and (
        expected_frame != actual_frame
        or [k for k in expected_order if k in shared] != [k for k in actual_order if k in shared]
    ):
        differences.append(SectionDifference(
            anchor.locator, anchor.heading_path, "stale-section",
            hash_json([expected_frame, expected_order]), hash_json([actual_frame, actual_order]),
        ))
    return differences


def compare_page(
    *, kind: PageKind, locator: str, expected: str, actual: str | None,
    excluded_headings: frozenset[str] = frozenset(), previous: str | None = None,
    previous_actual: str | None = None,
    index_rows: Mapping[str, frozenset[str]] | None = None,
    recorded: Set[tuple[str, str]] = frozenset(), rewritten: bool = False, carried: str | None = None,
    docstrings: Docstrings = Docstrings(),
) -> PageComparison:
    """Compare two renderings without consulting the filesystem or manifests.

    Top-level owned sections include all their descendants. Only the index
    may abstain from a whole heading, with coverage reported by the caller.
    The optional previous rendering comes from trusted prior source. The
    optional previous_actual is a verified observation of the accepted wiki.
    Recorded rows name descriptions that an earlier sync generated. A sync
    writes some pages anew and repairs the others. Its new text can also start
    from a page with another name, which `carried` contains.
    """
    gaps: set[str] = set()
    excluded = frozenset(heading.casefold() for heading in excluded_headings)
    source = kind in _SOURCES
    described = _Description.generated(expected, docstrings.expected) if source else None
    starts = described.page.following_sections() if described else {}

    def committed(markdown: str, gaps: set[str]) -> tuple[_ComparedPage, _ComparedPage]:
        """Return a page as its readers see it, and as a sync does, which ends an open code block."""
        divided = docstrings.divide(markdown, starts) if source else None
        closed = close_open_block(divided.page.description) if divided else ""
        damaged = divided is not None and closed != divided.page.description
        seen = _set_own_sections_apart(
            kind, _comparison_page(markdown, kind, locator, excluded, gaps, divided), target.sections, damaged,
        )
        if divided is None or not damaged:
            return seen, seen
        text = divided.page.front(closed) + divided.page.after
        return seen, _set_own_sections_apart(kind, _comparison_page(
            text, kind, locator, excluded, set(), docstrings.divide(text, starts),
        ), target.sections, damaged)

    target = _comparison_page(expected, kind, locator, excluded, gaps, described)
    # A module can expose only its header when dependency maps are disabled.
    # So can an infrastructure file without settings, or one that was removed.
    if not target.sections and not (kind in (PageKind.MODULES, PageKind.INFRASTRUCTURE) and "**Path:** " in expected):
        gaps.add("Missing source-derived generated sections")
    prior = (_comparison_page(previous, kind, locator, excluded, set(),
                              _Description.generated(previous, docstrings.previous) if source else None)
             if previous is not None and previous != expected else target)
    generated = _described_rows(target) | _described_rows(prior) | recorded
    observed, uncovered = committed(actual, gaps) if actual is not None else (None, None)
    text = actual if carried is None else carried
    origin = uncovered if carried is None else committed(carried, set())[1]
    if text is not None and origin is not None:
        gaps.update(f"{_DROPPED}: {name}" for name in _dropped_descriptions(
            kind, text, expected, origin, target, generated, rewritten, docstrings, starts,
        ))
    if observed is None or uncovered is None:
        digest = hash_json([target.header, [s.digest for group in target.sections.values() for s in group]])
        missing = SectionDifference(locator, (), "missing-page", digest, None)
        return PageComparison((missing,), tuple(sorted(gaps)))

    differences: list[SectionDifference] = []
    if observed.custom and previous_actual != actual and (
        previous_actual is not None or previous is not None and previous != expected
    ):
        baseline = committed(previous_actual, set())[0] if previous_actual is not None else None
        differences.extend(_comparison_retired(kind, prior, baseline, target, observed, generated, gaps))
    if target.header != observed.header:
        differences.append(SectionDifference(locator, (), "stale-header", target.header, observed.header))

    required = target.sections
    # A sync also removes a section that a code block hides.
    found = {key: group for key, group in uncovered.sections.items() if key not in required} | observed.sections
    common = required.keys() & found.keys()
    before = [key for key in required if key in common]
    after = [key for key in found if key in common]
    if before != after:
        differences.append(SectionDifference(locator, (), "reordered-sections", hash_json(before), hash_json(after)))

    for key in sorted(required.keys() | found.keys()):
        wanted = required.get(key, [])
        present = found.get(key, [])
        if len(present) > 1:
            gaps.add("Ambiguous repeated generated heading")
        rendered = {section.digest for section in (*wanted, *prior.sections.get(key, ()))}
        for section in present:
            # A docstring can contain a pipe. Only edits leave a cell unclear.
            if section.digest not in rendered:
                gaps.update(section.unclear)
        reference = wanted[0] if wanted else None
        if kind is PageKind.INDEX and index_rows and key in index_rows and len(present) <= 1:
            differences.extend(_index_row_differences(
                reference, present[0] if present else None, index_rows[key], gaps,
            ))
            continue
        section = (reference or present[0]).section
        expected_hash = reference.digest if reference else None
        actual_hash = present[0].digest if present else None
        obsolete_rows: tuple[str, ...] = ()
        if len(present) > 1:
            reason = "duplicate-section"
            actual_hash = hash_json([s.digest for s in present])
        elif not present:
            reason = "missing-section"
        else:
            if expected_hash == actual_hash:
                continue
            reason = "stale-section" if reference else "obsolete-section"
            live = {entry.digest for entry in _comparison_entries(kind, reference, {})} if reference else set()
            obsolete_rows = tuple(
                entry.digest for entry in _comparison_entries(kind, present[0], {})
                if entry.digest not in live
            )
        delta = (_row_delta(kind, reference, present[0] if present else None)
                 if reference and reason in {"stale-section", "missing-section"} else None)
        differences.append(SectionDifference(
            section.locator, section.heading_path, reason, expected_hash, actual_hash, obsolete_rows, delta,
        ))
    return PageComparison(tuple(differences), tuple(sorted(gaps)))
