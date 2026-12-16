"""Read-only comparison of trusted renderings with observed Markdown."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, replace

from llm_wiki_engine.knowledge_evidence import hash_json
from llm_wiki_engine.markdown_sections import (
    GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING,
    GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING,
    MarkdownSection,
    MarkdownSectionDocument,
    TableDescriptionCell,
    format_table_row,
    is_placeholder_description,
    is_table_separator,
    mixed_table_projection,
    parse_markdown_document,
    split_table_row,
)
from llm_wiki_engine.section_ownership import SectionOwnership, classify_section_ownership
from llm_wiki_engine.wiki_media import mask_fenced_code_blocks, mask_markdown_code
from llm_wiki_engine.wiki_surface import PageKind


@dataclass(frozen=True)
class SectionDifference:
    locator: str
    heading_path: tuple[str, ...]
    reason: str
    expected_hash: str | None
    actual_hash: str | None


@dataclass(frozen=True)
class PageComparison:
    differences: tuple[SectionDifference, ...]
    limitations: tuple[str, ...]


@dataclass(frozen=True)
class _ComparedSection:
    section: MarkdownSection
    digest: str
    cells: tuple[TableDescriptionCell, ...] = ()


@dataclass(frozen=True)
class _ComparedPage:
    header: str
    # Insertion order is the order of owned sections. Keep every occurrence.
    sections: dict[str, list[_ComparedSection]]
    custom: tuple[MarkdownSection, ...]


_OWNED = {SectionOwnership.GENERATED, SectionOwnership.MIXED}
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
    elif kind is PageKind.ENTITIES:
        header = re.sub(r"^(\*\*Location:\*\* `[^`\n]+:)[0-9]+`$", r"\g<1>0`", header, count=1, flags=re.M)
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


def _comparison_section(
    section: MarkdownSection, text: str, kind: PageKind, mixed: bool, gaps: set[str],
) -> _ComparedSection:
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
                gaps.add("Unsupported mixed table indentation")
            headers = []
            continue
        cells = split_table_row(line)
        if not headers:
            headers = cells
            if mixed and (headers.count("Description") != 1
                          or i + 1 == len(lines) or not is_table_separator(split_table_row(lines[i + 1]))):
                gaps.add("Unsupported mixed table header")
        elif len(cells) != len(headers):
            if mixed:
                gaps.add("Malformed mixed table row")
        elif not is_table_separator(cells):
            rows += 1
            lines[i] = _comparison_row(kind, section.title, headers, cells)

    if not mixed:
        return _ComparedSection(section, hash_json(lines))
    projection = mixed_table_projection("\n".join(lines) + "\n")
    cells = projection.description_cells
    if len(cells) != rows:
        gaps.add("Ambiguous mixed table row ownership")
    return _ComparedSection(section, projection.structural_hash, cells)


def _comparison_attribution(
    reference: _ComparedSection | None, present: _ComparedSection, gaps: set[str],
) -> None:
    # Overloads and property setters may repeat a name in a verified rendering.
    # Keep every row in the structural hash. Never transfer an authored value
    # by name if its source or destination is ambiguous.
    expected = reference.cells if reference else ()
    if expected == present.cells:
        return
    required: dict[str, list[TableDescriptionCell]] = defaultdict(list)
    found: dict[str, list[TableDescriptionCell]] = defaultdict(list)
    for cell in expected:
        required[cell.key].append(cell)
    for cell in present.cells:
        found[cell.key].append(cell)
    for key, rows in found.items():
        sources = required[key]
        if len(rows) == len(sources) == 1:
            continue
        if len(rows) > 1 and len(rows) != len(sources):
            gaps.add("Ambiguous repeated mixed table row")
        if [c.cells for c in rows] == [c.cells for c in sources]:
            continue
        if any(not is_placeholder_description(c.description) for c in rows):
            gaps.add("Ambiguous Description cell ownership" if sources
                     else "Unattributed Description cell in a retired row")


def _comparison_page(
    markdown: str, kind: PageKind, locator: str, excluded: frozenset[str], gaps: set[str],
) -> _ComparedPage:
    document = parse_markdown_document(markdown, locator)
    sections: dict[str, list[_ComparedSection]] = defaultdict(list)
    custom: list[MarkdownSection] = []
    if sum(s.level == 1 for s in document.sections) > 1:
        gaps.add("Ambiguous repeated page title")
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
    for i, section in enumerate(headings):
        key = section.title.casefold()
        if kind is PageKind.INDEX and key in excluded:
            continue
        # Classify the policy name once per occurrence. Ordinarily the
        # classifier deliberately marks later duplicates UNKNOWN.
        ownership = classify_section_ownership(kind, section, canonical_occurrence=1)
        if ownership not in _OWNED:
            custom.append(section)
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
        if sections[key]:
            gaps.add("Ambiguous repeated generated heading")
        text = document.normalized_markdown[starts[i]:min(starts[i + 1], section.end)]
        sections[key].append(_comparison_section(section, text, kind, ownership is SectionOwnership.MIXED, gaps))
    return _ComparedPage(_comparison_header(document, kind), dict(sections), tuple(custom))


def _comparison_blocks(body: str) -> list[str]:
    """Isolate complete pipe tables from surrounding prose, outside fences."""
    tables: list[str] = []
    rows: list[str] = []
    for line in mask_fenced_code_blocks(body).split("\n") + [""]:
        if line.startswith("|"):
            rows.append(line)
            continue
        if len(rows) >= 3 and is_table_separator(split_table_row(rows[1])):
            tables.append("\n".join(rows))
        rows = []
    # Other projection types (graphs, lists, etc.) still require a body match.
    return tables or [body]


def _comparison_retired(
    kind: PageKind, prior: _ComparedPage, baseline: _ComparedPage | None,
    target: _ComparedPage, observed: _ComparedPage, gaps: set[str],
) -> None:
    """Match withdrawn source sections and outstanding canonical base debt."""
    # Index once per normalization policy, independent of the number of
    # withdrawn operations. An observed page can establish prior debt, but
    # never determines the obligations still required by the target.
    owners: dict[str, tuple[_ComparedSection, list[str]]] = {}
    index: dict[tuple[bool, str], dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for page in (prior, baseline):
        if page is None:
            continue
        for key in page.sections.keys() - target.sections.keys():
            for former in page.sections[key]:
                section = former.section
                if not section.body.strip():
                    continue
                mixed = classify_section_ownership(kind, section, canonical_occurrence=1) is SectionOwnership.MIXED
                title = section.title if section.title in {"Modules", "Imports", "Applications"} else ""
                digests = [_comparison_section(section, block, kind, mixed, set()).digest
                           for block in _comparison_blocks(section.body)]
                identity = hash_json([section.locator, digests])
                owners[identity] = former, digests
                for digest in digests:
                    index[mixed, title][digest].add(identity)

    if not owners:
        return
    examples = {s.locator: s for s in baseline.custom} if baseline else {}
    for custom in observed.custom:
        # A separate example present beside a live table in the accepted
        # wiki is not evidence that the retired section survived. Compare
        # occurrences so copying that example again cannot hide a new table.
        example = examples.get(custom.locator)
        if example and example.body == custom.body:
            continue
        existing: Counter[tuple[bool, str, str]] = Counter()
        if example:
            for block in _comparison_blocks(example.body):
                for mixed, title in index:
                    body = _comparison_section(replace(example, title=title), block, kind, mixed, set())
                    existing[mixed, title, body.digest] += 1

        matches: dict[str, list[_ComparedSection]] = defaultdict(list)
        for block in _comparison_blocks(custom.body):
            choices: list[tuple[str, _ComparedSection]] = []
            for (mixed, title), candidates in index.items():
                body = _comparison_section(replace(custom, title=title), block, kind, mixed, set())
                if existing[mixed, title, body.digest]:
                    existing[mixed, title, body.digest] -= 1
                    continue
                identities = candidates.get(body.digest)
                if identities:
                    if len(identities) > 1:
                        gaps.add("Ambiguous ownership of a renamed retired section")
                        choices.clear()
                        break
                    choices.append((next(iter(identities)), body))
            if len(choices) > 1:
                gaps.add("Ambiguous ownership of a renamed retired section")
            elif choices:
                identity, body = choices[0]
                matches[identity].append(body)

        for identity, parts in matches.items():
            former, digests = owners[identity]
            if [part.digest for part in parts] != digests:
                gaps.add("Ambiguous partial or repeated retired table")
                continue
            # Preserve the canonical locator and digest for debt comparison.
            # Only the observed rows can carry new human descriptions.
            item = replace(former, cells=tuple(c for part in parts for c in part.cells))
            entries = observed.sections.setdefault(former.section.title.casefold(), [])
            if entries:
                gaps.add("Ambiguous repeated generated heading")
            entries.append(item)


def compare_page(
    *, kind: PageKind, locator: str, expected: str, actual: str | None,
    excluded_headings: frozenset[str] = frozenset(), previous: str | None = None,
    previous_actual: str | None = None,
) -> PageComparison:
    """Compare two renderings without consulting the filesystem or manifests.

    Top-level owned sections include all their descendants. Only the index
    may abstain from a whole heading, with coverage reported by the caller.
    The optional previous rendering comes from trusted prior source. The
    optional previous_actual is a verified observation of the accepted wiki.
    """
    gaps: set[str] = set()
    excluded = frozenset(heading.casefold() for heading in excluded_headings)
    target = _comparison_page(expected, kind, locator, excluded, gaps)
    # A module can expose only its header when dependency maps are disabled.
    if not target.sections and not (kind is PageKind.MODULES and "**Path:** " in expected):
        gaps.add("Missing source-derived generated sections")
    if actual is None:
        digest = hash_json([target.header, [s.digest for group in target.sections.values() for s in group]])
        missing = SectionDifference(locator, (), "missing-page", digest, None)
        return PageComparison((missing,), tuple(sorted(gaps)))

    observed = _comparison_page(actual, kind, locator, excluded, gaps)
    if observed.custom and previous_actual != actual and (
        previous_actual is not None or previous is not None and previous != expected
    ):
        prior = (_comparison_page(previous, kind, locator, excluded, set())
                 if previous is not None and previous != expected else target)
        baseline = (_comparison_page(previous_actual, kind, locator, excluded, set())
                    if previous_actual is not None else None)
        _comparison_retired(kind, prior, baseline, target, observed, gaps)
    differences: list[SectionDifference] = []
    if target.header != observed.header:
        differences.append(SectionDifference(locator, (), "stale-header", target.header, observed.header))

    required = target.sections
    found = observed.sections
    common = required.keys() & found.keys()
    before = [key for key in required if key in common]
    after = [key for key in found if key in common]
    if before != after:
        differences.append(SectionDifference(locator, (), "reordered-sections", hash_json(before), hash_json(after)))

    for key in sorted(required.keys() | found.keys()):
        wanted = required.get(key, [])
        present = found.get(key, [])
        if len(wanted) > 1:
            # There is no unique reference for this heading.
            continue
        reference = wanted[0] if wanted else None
        section = (reference or present[0]).section
        expected_hash = reference.digest if reference else None
        actual_hash = present[0].digest if present else None
        if len(present) > 1:
            reason = "duplicate-section"
            actual_hash = hash_json([s.digest for s in present])
        elif not present:
            reason = "missing-section"
        else:
            _comparison_attribution(reference, present[0], gaps)
            if expected_hash == actual_hash:
                continue
            reason = "stale-section" if reference else "obsolete-section"
        differences.append(SectionDifference(
            section.locator, section.heading_path, reason, expected_hash, actual_hash,
        ))
    return PageComparison(tuple(differences), tuple(sorted(gaps)))
