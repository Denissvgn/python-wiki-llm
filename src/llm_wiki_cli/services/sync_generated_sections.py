"""Source-grounded repairs of retained entity/module generated sections."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
from pathlib import Path
from typing import Mapping

from .bootstrap_runtime import _generate_entity_md, _generate_module_md, shown_docstring
from .described_pages import recorded_rows, rows_of_all_sides
from llm_wiki_engine.knowledge_evidence import semantic_hash_for_file
from llm_wiki_engine.knowledge_storage import MAX_EXPANDED_BYTES, KnowledgeStorageError
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.markdown_sections import (
    MarkdownSection,
    WrittenRow,
    WrittenTexts,
    close_open_block,
    describe_new_page,
    describe_page,
    description_table_cells,
    format_table_row,
    is_generated_section,
    is_placeholder_description,
    mixed_table_projection,
    normalize_markdown,
    pair_table_rows,
    parse_markdown_document,
    rows_by_name,
    uncover_sections,
    written_rows,
)
from llm_wiki_engine.section_ownership import (
    SectionOwnership,
    classify_section_ownership,
    repair_source_page_header,
)
from llm_wiki_engine.source_retirement import retired_entity_semantics
from llm_wiki_engine.sync_manifest import ManifestPageSource, SyncManifest
from .sync_transitions import (
    PageTransitionError,
    PageTransitionPlan,
    RetainedPageRepair,
)
from llm_wiki_engine.wiki_surface import PageKind


# These projections require live graph context, not merely source declarations.
_GRAPH_HEADINGS = {"relationships", "local dependency map"}


def _sections(markdown, kind):
    """Return each generated section with its ownership and all of its copies.

    A person can use the same title. Such a section only counts if no other one
    with the title looks generated.
    """
    groups: defaultdict[str, list[MarkdownSection]] = defaultdict(list)
    for title, section in _level_two(markdown):
        groups[title].append(section)
    found = {}
    for title, group in groups.items():
        written = [section for section in group if is_generated_section(title, section.body)] or group
        ownership = classify_section_ownership(kind, written[0], canonical_occurrence=1)
        if title not in _GRAPH_HEADINGS and ownership in {
            SectionOwnership.GENERATED, SectionOwnership.MIXED,
        }:
            found[title] = written[0], ownership, written
    return found


def _structural(section, ownership):
    text = section.exact_text.rstrip() + "\n"
    return (
        mixed_table_projection(text).structural_hash
        if ownership is SectionOwnership.MIXED
        else text
    )


def _rows(text: str) -> dict[str, list]:
    return rows_by_name(description_table_cells(text))


def _says_nothing(cells) -> bool:
    return all(is_placeholder_description(cell.description) for cell in cells)


def _preserve_cells(title, current, generated, path, written: WrittenTexts | None):
    """Reject ambiguous attribution instead of using last-duplicate-wins."""
    existing, expected = _rows(current.exact_text), _rows(generated.exact_text)
    if not existing and "|" in current.body and expected:
        raise PageTransitionError(
            f"Generated section drift at {path!r}/{current.title}: unsupported Description table structure"
        )
    lines = generated.exact_text.split("\n")
    for name, cells in existing.items():
        places = expected.get(name, [])
        rows = written_rows(cells, written(title, name, len(cells))) if written is not None else None
        if rows is not None:
            pairs = pair_table_rows(rows, places)
        elif len(cells) == len(places) or _says_nothing(cells):
            # Only the order tells rows with one name apart. With unchanged facts,
            # each text is retained verbatim, also if it equals the generated one.
            pairs = [(WrittenRow(cell), place) for cell, place in zip(cells, places)]
        else:
            pairs = None
        if pairs is None:
            raise PageTransitionError(
                f"Generated section drift at {path!r}/{current.title}: "
                f"ambiguous Description cell for {name!r}; preserve it before repairing identity"
            )
        for old, new in pairs:
            if old.is_edited:
                row = list(new.cells)
                row[new.description_index] = old.cell.description
                lines[new.row_index] = format_table_row(row)
    return "\n".join(lines)


def _descriptions(text: str) -> list[str]:
    return [cell.description for cell in description_table_cells(text)]


def _level_two(markdown: str) -> list[tuple[str, MarkdownSection]]:
    """Return the level-two sections with their titles in lower case."""
    return [
        (section.title.casefold(), section)
        for section in parse_markdown_document(markdown, "llm-wiki://repair").sections
        if section.level == 2
    ]


def _divide(
    existing: str, generated: str, docstring: str | None
) -> tuple[str, str, str]:
    """Return a page up to its generated sections, and the rest of both pages.

    The Description can contain the headings of generated sections, so repair
    only what follows it, and the lines above it. A code block without an end
    hides these sections. An earlier version could cause that, and then added
    them again and again.
    """
    shown = shown_docstring(docstring)
    new = describe_new_page(generated, shown)
    if new is None:
        return "", normalize_markdown(existing), generated
    starts = new.following_sections()
    old = describe_page(existing, shown, starts)
    if old is None:
        return "", normalize_markdown(existing), new.after
    added = {title: section.exact_text.rstrip() for title, section in _level_two(new.after)}
    header = old.text[: old.start]
    if any(title in added for title, _ in _level_two(header)):
        # Somebody has moved a generated section above the Description.
        return "", old.text, new.after
    header = repair_source_page_header(header, new.text[: new.start])
    description, current = close_open_block(old.description), uncover_sections(old.after, starts)
    if description == old.description and current == old.after:
        return header + old.text[old.start : old.end], current, new.after
    found = [(title, section) for title, section in _level_two(current) if is_generated_section(title, section.body)]
    first = {title: section for title, section in reversed(found)}
    for title, section in reversed(found):
        if section is not first[title] and section.exact_text.rstrip() == added.get(title):
            current = current[: section.start] + current[section.end :]
    front = header + old.front(description)[old.start :]
    return front, current.rstrip("\n") + "\n", new.after


def repair_source_sections(
    existing: str, generated: str, kind: PageKind, path: str, docstring: str | None = None, written: WrittenTexts | None = None
) -> str:
    """Replace only source-derived generated projections, retaining other text.

    Other files can change the facts of a page, such as the methods of a type in
    Go. Then ``written`` tells which rows are from the last sync. These can go,
    and their descriptions follow the source until somebody edits them.
    """
    front, normalized, target_sections = _divide(existing, generated, docstring)
    current, expected = _sections(normalized, kind), _sections(target_sections, kind)
    replacements = []
    missing: defaultdict[int, str] = defaultdict(str)
    order = [title for title, _ in _level_two(target_sections)]
    places = {title: section.start for title, section in reversed(_level_two(normalized))}
    for title, (target, ownership, _) in expected.items():
        if title not in current:
            # Put it in front of the next section that is there.
            following = order[order.index(title) + 1 :]
            place = next((places[later] for later in following if later in places), len(normalized))
            missing[place] += target.exact_text.rstrip() + "\n\n"
            continue
        section, found, copies = current[title]
        # A person can have written another table with the same columns.
        same = next((copy for copy in copies if _structural(copy, found) == _structural(target, ownership)), None)
        if same is None and len(copies) > 1:
            raise PageTransitionError(
                f"Generated section drift at {path!r}: ambiguous repeated heading {target.title!r}"
            )
        section = same or section
        if same is not None and (written is None or ownership is not SectionOwnership.MIXED):
            continue
        replacement = (
            _preserve_cells(title, section, target, path, written)
            if ownership is SectionOwnership.MIXED
            else target.exact_text
        )
        if same is not None and _descriptions(replacement) == _descriptions(section.exact_text):
            continue
        padding = section.exact_text[len(section.exact_text.rstrip()) :]
        replacements.append(
            (section.start, section.end, replacement.rstrip() + padding)
        )
    for title, (section, ownership, copies) in current.items():
        if title in expected or not is_generated_section(title, section.body):
            continue
        if len(copies) > 1 or (
            ownership is SectionOwnership.MIXED
            and not all(
                _says_nothing(cells) or written is not None and len(written(title, name, len(cells))) == len(cells)
                for name, cells in _rows(section.exact_text).items()
            )
        ):
            raise PageTransitionError(
                f"Generated section drift at {path!r}: cannot attribute retained content in {section.title!r}"
            )
        replacements.append((section.start, section.end, ""))
    if last := missing.pop(len(normalized), ""):
        last = "\n\n" + last.rstrip() + "\n"
    replacements += [(start, start, text) for start, text in missing.items()]
    for start, end, text in sorted(replacements, reverse=True):
        normalized = normalized[:start] + text + normalized[end:]
    repaired = front + normalized
    if last:
        repaired = repaired.rstrip() + last
    return existing if repaired == normalize_markdown(existing) else repaired


def _source_markdown(
    owner, inventory, module_pages, entity_pages, module_renderer, entity_renderer
):
    """Return the generated page of one owner and its docstring."""
    data = inventory[owner.source_path]
    if owner.scope == "module":
        entity_names = {}
        for (name, source, _occurrence), page in sorted(entity_pages.items()):
            if source == owner.source_path:
                entity_names.setdefault(name, page)
        return module_renderer(
            owner.source_path,
            data,
            entity_names,
            module_page_map=module_pages,
            entity_occurrence_page_map=entity_pages,
        ), data.get("module_docstring")
    matches = [c for c in data.get("classes", []) if c["name"] == owner.entity_name]
    if not owner.occurrence or owner.occurrence > len(matches):
        raise PageTransitionError(f"Cannot attribute generated repair to {owner!r}")
    return entity_renderer(
        matches[owner.occurrence - 1],
        owner.source_path,
        {},
        module_pages[owner.source_path],
        module_page_map=module_pages,
    ), matches[owner.occurrence - 1].get("docstring")


def plan_generated_source_repairs(
    wiki_dir: Path,
    plan: PageTransitionPlan,
    manifest: SyncManifest,
    inventory: Mapping,
    module_pages: Mapping,
    entity_pages: Mapping,
    *,
    module_renderer=_generate_module_md,
    entity_renderer=_generate_entity_md,
) -> tuple[PageTransitionPlan, dict[str, ManifestPageSource]]:
    """Preflight all retained owners and semantic attribution before any write."""
    repairs = []
    owners = {}
    retired = retired_entity_semantics(manifest)
    has_other_facts: dict[str, bool] = {}
    reader = StorageReadSession(wiki_dir)
    try:
        with reader.phase():
            for item in plan.transitions:
                if item.action != "retain" or item.owner != item.previous_owner:
                    continue
                raw = reader.read(item.final_path, MAX_EXPANDED_BYTES)
                text = raw.decode("utf-8")
                generated, docstring = _source_markdown(
                    item.owner,
                    inventory,
                    module_pages,
                    entity_pages,
                    module_renderer,
                    entity_renderer,
                )
                kind = (
                    PageKind.MODULES
                    if item.owner.scope == "module"
                    else PageKind.ENTITIES
                )
                source = item.owner.source_path
                if source not in has_other_facts:
                    # The file itself has not changed, but others can have changed its facts.
                    before = manifest.sources.get(source, {}).get("semantic_hash")
                    has_other_facts[source] = before != semantic_hash_for_file(inventory[source])
                # A merge can have brought rows of another branch.
                others = manifest.merged.rows.get(item.old_path or "", ()) if manifest.merged is not None else ()
                written = rows_of_all_sides(recorded_rows(manifest, item.owner, retired), *others)
                repaired = repair_source_sections(
                    text, generated, kind, item.final_path, docstring, written if has_other_facts[source] or others else None,
                )
                if repaired == text:
                    continue
                owners[item.final_path] = item.owner
                repairs.append(
                    RetainedPageRepair(
                        item.final_path,
                        raw,
                        repaired,
                        f"generated-{len(repairs):06d}",
                        "generated sections",
                    )
                )
    except (OSError, UnicodeError, KnowledgeStorageError) as exc:
        raise PageTransitionError(
            f"Cannot inspect generated source sections: {exc}"
        ) from exc
    return replace(
        plan, retained_page_repairs=plan.retained_page_repairs + tuple(repairs)
    ), owners
