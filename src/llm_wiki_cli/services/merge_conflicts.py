"""Combine the two versions of a wiki page that a merge leaves in one file.

A sync writes the generated parts again anyway. What a person has written must
not get lost. It wins over a generated text, and the changed one stays if only
one branch has changed it. If both have, only a person can decide. The conflict
marks then stay around this text, unless the wiki already shows the decision.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
import re
from typing import Any

from llm_wiki_engine.markdown_sections import (
    DescribedPage, describe_page, description_parts, exact_section_body, format_table_row, index_custom_sections, is_generated_section,
    is_placeholder_description, is_table_separator, normalize_markdown, parse_markdown_document, preserve_level_two_section_exact,
    section_body, section_bounds, semantic_table_key, split_table_row, table_description_cells, with_index_custom_sections,
)
from llm_wiki_engine.section_ownership import replace_generated_section
from llm_wiki_engine.wiki_media import mask_fenced_code_blocks

_OURS, _BASE, _THEIRS, _END = "<<<<<<<", "|||||||", "=======", ">>>>>>>"
_DAY = re.compile(r"## (\d{4}-\d{2}-\d{2})\b")
WHOLE_PAGE = "the whole page"  # The name of a text that has no other parts.
# Which part of a conflict begins with a mark, depending on the part before.
_NEXT = {("", _OURS): _OURS, (_OURS, _BASE): _BASE, (_OURS, _THEIRS): _THEIRS, (_BASE, _THEIRS): _THEIRS, (_THEIRS, _END): ""}


@dataclass(frozen=True)
class Versions:
    """A file as each branch has it, and as it was before if that is known."""

    ours: str
    theirs: str
    base: str | None = None


Key = tuple[str, object]  # The name of a text for people, and which part of this text it is.
OURS, THEIRS = 0, 1


@dataclass(frozen=True)
class Combined:
    text: str
    undecided: tuple[str, ...] = ()  # The texts that both branches have changed, while nobody has chosen one.
    lost: tuple[tuple[Key, int], ...] = ()  # The texts that have given way to a chosen one, with the version that has them.
    writers: Mapping[Key, int | None] = field(default_factory=dict)  # Who has written what is not from the first version: the other one, or none of both.


class Losses:
    """Follow each text to the branch that has written it, while one version after the other comes together."""

    def __init__(self, first: int | None):
        self.start(first)
        self._lost: dict[int, dict[str, None]] = {}

    def start(self, first: int | None) -> None:
        """Begin with all texts of one branch."""
        self._first = first
        self._writers: dict[Key, int | None] = {}

    def follow(self, combined: Combined, other: int) -> None:
        """Remember what has become of the texts when the version of another branch has come."""
        for key, version in combined.lost:
            writer = other if version == THEIRS else self._writers.get(key, self._first)
            if writer is not None:
                self._lost.setdefault(writer, {})[key[0]] = None
        self._writers |= {key: other if version == THEIRS else None for key, version in combined.writers.items()}

    def rows(self) -> list[tuple[int, tuple[str, ...]]]:
        """Return the names of the lost texts for each branch."""
        return [(writer, tuple(names)) for writer, names in sorted(self._lost.items())]


def _divided(text: str) -> Iterator[tuple[str | None, str]]:
    """Yield each line with the part of a conflict that it belongs to. A mark belongs to none."""
    part, length = "", 0
    for line in text.splitlines(keepends=True):
        mark, _, _ = line.rstrip("\r\n").partition(" ")
        # A merge of renamed files can leave a conflict with longer marks in one of its sides.
        if (part, mark[:7]) in _NEXT and len(set(mark)) == 1 and (not part or len(mark) == length):
            part, length = _NEXT[part, mark[:7]], len(mark)
            yield None, mark[:7]
        else:
            yield part, line


def has_open_conflict(text: str, everywhere: bool = False) -> bool:
    """Whether a text contains a conflict. A page can show one as an example in a code block."""
    return _OURS in text and any(
        part is None and line == _THEIRS for part, line in _divided(text if everywhere else mask_fenced_code_blocks(text)))


def has_stray_mark(text: str) -> bool:
    """Whether somebody has forgotten some marks of a conflict."""
    return versions(text) is None or any(
        re.fullmatch(r"<{7} .+|\|{7} .+|>{7} .+", line.rstrip()) for part, line in _divided(mask_fenced_code_blocks(text)) if part is not None)


def versions(text: str, base: str | None = None) -> Versions | None:
    """Take a file with conflicts apart, if every one of them is complete."""
    rows = [*_divided(text)]
    marks = [line for part, line in rows if part is None]
    if marks.count(_OURS) != marks.count(_END):
        return None
    ours, theirs = ("".join(line for part, line in rows if part in ("", side)) for side in (_OURS, _THEIRS))
    return Versions(ours, theirs, base)


def is_choice(text: str, conflicts: str) -> bool:
    """Whether a text is what is left of a file with conflicts after somebody has taken one version of each of them, or both."""
    lines, places, waiting = text.splitlines(), {0}, {_OURS: [], _THEIRS: []}
    for part, line in _divided(conflicts):
        row = line.rstrip("\r\n")
        if part in waiting:
            waiting[part].append(row)
        elif part == "":
            places = {place + 1 for place in places if lines[place:place + 1] == [row]}
        elif line == _END:
            ours, theirs = waiting.values()
            places = {place + len(taken) for place in places for taken in (ours, theirs, ours + theirs, theirs + ours)
                      if lines[place:place + len(taken)] == taken}
            waiting = {_OURS: [], _THEIRS: []}
    return len(lines) in places


def _marked(ours: str, theirs: str) -> str:
    return "\n".join(line for line in (f"{_OURS} ours", ours, _THEIRS, theirs, f"{_END} theirs") if line)


def _same(left: str | None, right: str | None) -> bool:
    lines = ([line.rstrip() for line in (text or "").strip().split("\n")] for text in (left, right))
    return next(lines) == next(lines)


def _decide(ours: str, theirs: str, base: str | None, is_generated: Callable[[str], bool]) -> str | None:
    """Return what a person has written. It is empty if nobody has, and None if each branch has another text."""
    if base is not None and _same(ours, base):
        text = theirs
    elif _same(ours, theirs) or base is not None and _same(theirs, base) or is_generated(theirs):
        text = ours
    elif is_generated(ours):
        text = theirs
    else:
        return None
    return "" if is_generated(text) else text


def _changed_lines(version: str, base: str | None) -> set[str]:
    return {line.strip() for line in version.split("\n")} - {line.strip() for line in (base or "").split("\n")} - {""}


def _found_on(page: str) -> set[str]:
    """Return the lines of a page, and what the cells of its tables say."""
    lines = {line.strip() for line in page.split("\n")}
    return lines | {cell for line in lines if line.startswith("|") for cell in split_table_row(line)}


def has_own_line(page: str, version: str, base: str | None, others: Iterable[str]) -> bool:
    """Whether a page has something that only this version of a text has changed. None of the ``others`` has it, unlike the end of a code block."""
    return not (_changed_lines(version, base) - set().union(*map(_found_on, others))).isdisjoint(_found_on(page))


def has_text(page: str, version: str, base: str | None = None) -> bool:
    """Whether a page has everything that one version of a text says. Git can have merged both versions line by line."""
    if " ".join(version.split()) in " ".join(page.split()):
        return True
    found, changed = _found_on(page), _changed_lines(version, base)
    # Somebody can also have only removed some lines, or given them another order.
    return changed <= found if changed else bool(removed := _changed_lines(base or "", version)) and removed.isdisjoint(found)


class _Choice:
    """Decide about one text after the other. What somebody has ``chosen`` comes from the pages after the merges, the latest one first."""

    def __init__(self) -> None:
        self.undecided: dict[str, None] = {}
        self.lost: list[tuple[Key, int]] = []
        self.writers: dict[Key, int | None] = {}

    def __call__(self, key: Key, ours: str, theirs: str, base: str | None, is_generated: Callable[[str], bool], chosen: Iterable[str | None]) -> str:
        text = _decide(ours, theirs, base, is_generated)
        if text is None:
            # A text from before both versions is no decision between them.
            text = next((other for other in chosen if other is not None and not is_generated(other) and not (base is not None and _same(other, base))), None)
            if text is None:
                self.undecided[key[0]] = None
                return _marked(ours, theirs)
            self.lost += [(key, version) for version, other in ((OURS, ours), (THEIRS, theirs)) if not has_text(text, other, base)]
        if not _same(text, ours):
            self.writers[key] = THEIRS if _same(text, theirs) or not text else None
        return text

    def result(self, text: str) -> Combined:
        return Combined(text, tuple(self.undecided), tuple(self.lost), self.writers)


def combine_whole(files: Versions, chosen: Iterable[str] = ()) -> Combined:
    """Decide between two versions of a page that only people write."""
    choose = _Choice()
    return choose.result(choose((WHOLE_PAGE, ""), files.ours, files.theirs, files.base, lambda text: not text.strip(), chosen))


def combine_section(
    files: Versions, page: str, heading: str, is_generated: Callable[[str], bool], chosen: Iterable[str] = (),
) -> Combined:
    """Put the one section that people write on a page with all others."""
    choose = _Choice()
    ours, theirs, base = (exact_section_body(text, heading) if text is not None else None
                          for text in (files.ours, files.theirs, files.base))
    body = choose((heading, ""), ours or "", theirs or "", base, lambda text: not text or is_generated(text),
                  (exact_section_body(text, heading) for text in chosen))
    if not body:
        return Combined(page)  # It has the generated text, if there is one.
    section = f"## {heading}\n\n{body}\n"
    if exact_section_body(page, heading) is None:
        page = f"{page.rstrip()}\n\n{section}"
    return choose.result(preserve_level_two_section_exact(section, page, heading))


def _combine_parts(
    ours: Mapping[str, str], theirs: Mapping[str, str], base: Mapping[str, str] | None, choose: _Choice, chosen: Sequence[Mapping[str, str]],
) -> dict[str, str]:
    """Combine texts by their names. A part that only one branch has removed goes, unless the other one has changed it."""
    merged = {}
    for name in dict.fromkeys((*ours, *theirs)):
        text = choose((name.lstrip("# "), ""), ours.get(name, ""), theirs.get(name, ""), base.get(name, "") if base is not None else None,
                      lambda body: not body.strip(), (texts.get(name) for texts in chosen))
        if text or name in ours and name in theirs:
            merged[name] = text
    return merged


def combine_index(files: Versions, page: str, chosen: Iterable[str] = (), generated: str | None = None) -> Combined:
    """Keep what people of both branches have added to the index.

    A renderer can add sections to a ``generated`` index. Without one, only the
    usual sections come from a sync, and it sorts out the others later.
    """
    known, choose = generated if generated is not None else page.partition("\n")[0], _Choice()
    ours, theirs, *others = (index_custom_sections(text, known) for text in (files.ours, files.theirs, *chosen))
    base = index_custom_sections(files.base, known) if files.base is not None else None
    return choose.result(with_index_custom_sections(page, _combine_parts(ours, theirs, base, choose, others)))


def _log_entries(text: str) -> list[str]:
    """Divide a log. The first part is what comes before the heading of the first day."""
    entries = [""]
    for line, visible in zip(text.splitlines(), mask_fenced_code_blocks(text).splitlines()):
        if visible.startswith("## "):
            entries.append(line)
        else:
            entries[-1] += f"\n{line}"
    return [entry.strip("\n") for entry in entries]


def combine_log(files: Versions) -> str:
    """Keep the entries of both logs in the order of their days."""
    (top, *ours), (other_top, *theirs) = _log_entries(files.ours), _log_entries(files.theirs)
    base = _log_entries(files.base)[1:] if files.base is not None else []

    def day(entry: str) -> str | None:
        found = _DAY.match(entry)
        return found[1] if found is not None else None

    entries = [entry for entry in ours if entry in theirs or entry not in base]
    for entry in theirs:
        if entry in base or entry in ours:
            continue
        date = day(entry)
        later = [index for index, known in enumerate(entries) if date is not None and (other := day(known)) is not None and other > date]
        entries.insert(later[0] if later else len(entries), entry)
    lines = [line for line in other_top.splitlines() if line.strip() and line not in top.splitlines()]
    return "\n\n".join(part for part in ("\n".join((top, *lines)).strip("\n"), *entries) if part) + "\n"


def known_texts(recorded: Iterable[Mapping | None]) -> dict[str, Any]:
    """Collect all forms in which a sync has written the texts of a class or module."""
    result: dict[str, Any] = {}
    for semantics in recorded:
        for group, texts in (semantics or {}).items():
            if isinstance(texts, Mapping):
                rows = result.setdefault(group, {})
                for name, forms in texts.items():
                    rows[name] = (*rows.get(name, ()), *((forms,) if isinstance(forms, str) else forms))
            else:
                result[group] = (*result.get(group, ()), *((texts,) if isinstance(texts, str) else texts))
    return result


class _Page:
    """The texts of people on the page of a class or module."""

    def __init__(self, markdown: str, headings: tuple[str, ...], known: Mapping[str, Any], starts: Mapping[str, str] | None):
        self.text = normalize_markdown(markdown)
        self.described: DescribedPage | None = describe_page(self.text, next(iter(known.get("description", ())), None), starts)
        self.parts = dict(self.described.parts) if self.described is not None else {}
        # A description can contain the headings of the tables, so leave it out.
        rest = self.text if self.described is None else self.described.text[:self.described.start] + self.described.after
        self.cells = {(heading, row): text for heading in headings
                      for row, text in table_description_cells(rest, heading, known.get(heading.casefold())).items()}
        self.own = _own_sections(self.described.after if self.described is not None else self.text)


def _own_sections(text: str) -> dict[str, str]:
    """Return the sections of a page that no sync has written, by their titles."""
    document = parse_markdown_document(text, "page")
    return {section.title: part.rstrip() for section in document.sections if section.level == 2 and not is_generated_section(
        section.title, part := document.normalized_markdown[section.start:section.end])}


def texts_on_page(markdown: str, headings: tuple[str, ...]) -> dict[str, Any]:
    """Return the texts that a page of a class or module has, in the form in which a sync records its own ones."""
    page = _Page(markdown, headings, {}, None)
    result: dict[str, Any] = {heading.casefold(): {} for heading in headings}
    for (heading, row), text in page.cells.items():
        result[heading.casefold()][row] = text
    return {**result, "description": page.described.description} if page.described is not None else result


def own_texts(markdown: str, headings: tuple[str, ...], known: Mapping[str, Any]) -> dict[Key, str]:
    """Return what a person has written on the page of a class or module, also in sections that no sync writes."""
    page = _Page(markdown, headings, known, None)
    written = [*known.get("description", ())]
    parts = ((("Description", name), text, [description_parts(form).get(name, "") for form in written]) for name, text in page.parts.items())
    cells = (((f"{heading}: {row}", ""), text, known.get(heading.casefold(), {}).get(row, ())) for (heading, row), text in page.cells.items())
    texts: dict[Key, str] = {key: text for key, text, forms in (*parts, *cells) if not is_placeholder_description(text) and not any(_same(text, form) for form in forms)}
    return texts | {(title.lstrip("# "), ""): text for title, text in page.own.items()}


def has_own_text(markdown: str, headings: tuple[str, ...], known: Mapping[str, Any]) -> bool:
    """Whether a person has written on the page of a class or module."""
    return bool(own_texts(markdown, headings, known))


def _with_cells(page: str, heading: str, texts: Mapping[str, str]) -> tuple[str, set[str]]:
    """Return the page with other descriptions in a table, and the names of the rows that it has."""
    lines = page.split("\n")
    bounds = section_bounds(lines, heading)
    column, found = None, set()
    for index in range(bounds[1], bounds[2]) if bounds is not None else ():
        cells = split_table_row(lines[index])
        if not cells and column is not None:
            break
        if column is None:
            column = cells.index("Description") if "Description" in cells else None
        elif not is_table_separator(cells) and len(cells) > column:
            name = semantic_table_key(cells[0])
            found.add(name)
            if name in texts:
                lines[index] = "\n".join(
                    line if line in (f"{_OURS} ours", _THEIRS, f"{_END} theirs") else format_table_row([*cells[:column], line, *cells[column + 1:]])
                    for line in texts[name].split("\n"))
    return "\n".join(lines), found


def combine_described(
    files: Versions, page: str, generated: str | None, headings: tuple[str, ...], known: Mapping[str, Any], chosen: Iterable[str] = (),
) -> Combined | None:
    """Put the texts of both versions on a page: the description, those in the tables and own sections.

    ``page`` is one of the two. The table of the current source comes from
    ``generated`` if a text needs a row that the page does not have. ``known``
    contains all texts that a sync has written. Return nothing if a text has no
    place. The marks of a conflict stay around a text that both have changed,
    unless one of the ``chosen`` pages shows what somebody has decided.
    """
    new = describe_page(generated) if generated is not None else None
    starts = new.following_sections() if new is not None else None
    ours, theirs, *others = (_Page(text, headings, known, starts) for text in (files.ours, files.theirs, *chosen))
    base = _Page(files.base, headings, known, starts) if files.base is not None else None
    decide = _Choice()

    def choose(name: str, part: object, before: str | None, forms: Iterable[str], text_of: Callable[[_Page], str | None]) -> str:
        return decide((name, part), text_of(ours) or "", text_of(theirs) or "", before, lambda value: is_placeholder_description(value) or any(
            _same(value, form) for form in forms), map(text_of, others))

    written = [*known.get("description", ())]
    target = _Page(page, headings, known, starts)
    if [*ours.parts] == [*theirs.parts]:
        before = base.parts if base is not None and [*base.parts] == [*ours.parts] else {}
        parts = {name: choose("Description", name, before.get(name), [description_parts(form).get(name, "") for form in written],
                              lambda item, name=name: item.parts.get(name)) for name in ours.parts}
        description = "\n\n".join(
            text for name in parts if (text := parts[name] or target.parts.get(name, ""))) if any(parts.values()) else ""
    else:
        def whole(item: _Page | None) -> str | None:
            return item.described.description if item is not None and item.described is not None else None

        description = choose("Description", "", whole(base), written, whole)
    result = target.text
    if target.described is not None and description:
        result = target.described.front(description) + target.described.after
    elif description:
        return None
    for heading in headings:
        forms = known.get(heading.casefold(), {})
        rows = {row for name, row in (ours.cells | theirs.cells) if name == heading}
        texts = {row: text for row in sorted(rows) if (text := choose(
            f"{heading}: {row}", "", base.cells.get((heading, row), "") if base is not None else None, forms.get(row, ()),
            lambda item, place=(heading, row): item.cells.get(place)))}
        changed, found = _with_cells(result, heading, texts)
        if texts.keys() - found:
            if generated is None or section_body(generated, heading) is None:
                return None
            # A method without a row is gone, and its text goes with it as after every sync.
            changed, _ = _with_cells(replace_generated_section(result, generated, heading), heading, texts)
        result = changed
    own = _combine_parts(ours.own, theirs.own, base.own if base is not None else None, decide, [item.own for item in others])
    for title in dict.fromkeys((*own, *target.own)):
        old, new = target.own.get(title), own.get(title, "")
        if old is None:
            result = f"{result.rstrip()}\n\n{new}\n"
        elif new != old:
            result = result.replace(old, new, 1)
    return decide.result(result)


__all__ = [
    "Combined", "Key", "Losses", "Versions", "WHOLE_PAGE", "combine_described", "combine_index", "combine_log", "combine_section", "combine_whole",
    "has_open_conflict", "has_own_line", "has_own_text", "has_stray_mark", "has_text", "is_choice", "known_texts", "own_texts",
    "texts_on_page", "versions",
]
