"""Source-grounded repairs of retained entity/module generated sections."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from typing import Mapping

from .bootstrap_runtime import _generate_entity_md, _generate_module_md, shown_docstring
from llm_wiki_engine.knowledge_storage import MAX_EXPANDED_BYTES, KnowledgeStorageError
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.markdown_sections import (
    MarkdownSection,
    close_open_block,
    describe_new_page,
    describe_page,
    description_table_cells,
    format_table_row,
    is_generated_section,
    is_placeholder_description,
    mixed_table_projection,
    normalize_markdown,
    parse_markdown_document,
    uncover_sections,
)
from llm_wiki_engine.section_ownership import (
    SectionOwnership,
    classify_section_ownership,
    repair_source_page_header,
)
from llm_wiki_engine.sync_manifest import ManifestPageSource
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


def _preserve_cells(current, generated, path):
    """Reject ambiguous attribution instead of using last-duplicate-wins."""
    existing = description_table_cells(current.exact_text)
    expected = description_table_cells(generated.exact_text)
    existing_counts = Counter(c.key for c in existing)
    expected_counts = Counter(c.key for c in expected)
    descriptions = {}
    for cell in existing:
        if is_placeholder_description(cell.description):
            continue
        # Several rows can have one name. Then their order tells them apart.
        if existing_counts[cell.key] != expected_counts[cell.key]:
            raise PageTransitionError(
                f"Generated section drift at {path!r}/{current.title}: "
                f"ambiguous Description cell for {cell.key!r}; preserve it before repairing identity"
            )
        descriptions[cell.key, cell.occurrence] = cell.description
    if not existing and "|" in current.body and expected:
        raise PageTransitionError(
            f"Generated section drift at {path!r}/{current.title}: unsupported Description table structure"
        )
    # With unchanged source, each uniquely attributed non-placeholder cell is
    # retained verbatim, including values equal to the generated default.
    lines = generated.exact_text.split("\n")
    for cell in expected:
        description = descriptions.get((cell.key, cell.occurrence))
        if description is not None:
            row = list(cell.cells)
            row[cell.description_index] = description
            lines[cell.row_index] = format_table_row(row)
    return "\n".join(lines)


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
    existing: str, generated: str, kind: PageKind, path: str, docstring: str | None = None
) -> str:
    """Replace only source-derived generated projections, retaining other text."""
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
        if any(_structural(copy, found) == _structural(target, ownership) for copy in copies):
            continue
        if len(copies) > 1:
            raise PageTransitionError(
                f"Generated section drift at {path!r}: ambiguous repeated heading {target.title!r}"
            )
        replacement = (
            _preserve_cells(section, target, path)
            if ownership is SectionOwnership.MIXED
            else target.exact_text
        )
        padding = section.exact_text[len(section.exact_text.rstrip()) :]
        replacements.append(
            (section.start, section.end, replacement.rstrip() + padding)
        )
    for title, (section, ownership, copies) in current.items():
        if title in expected or not is_generated_section(title, section.body):
            continue
        if len(copies) > 1 or (
            ownership is SectionOwnership.MIXED
            and any(
                not is_placeholder_description(cell.description)
                for cell in description_table_cells(section.exact_text)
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
                repaired = repair_source_sections(
                    text, generated, kind, item.final_path, docstring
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
