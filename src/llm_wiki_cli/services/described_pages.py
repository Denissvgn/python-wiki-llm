"""What the page of a class or module says about itself, and what a sync generates for it."""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from functools import cache
import re

from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.markdown_sections import WrittenTexts, normalize_markdown, semantic_table_key
from llm_wiki_engine.source_retirement import SOURCE_MEMBER_REMOVED_HEADER, historical_entity_semantics
from llm_wiki_engine.sync_manifest import ManifestPageSource, SyncManifest, generated_semantics_for_file

from .bootstrap_runtime import _generate_entity_md, _generate_module_md, shown_semantics

_LOCATION = re.compile(r"\*\*Location:\*\* `(.+):[0-9]+`")
_PATH = re.compile(r"\*\*Path:\*\* `(.+)`")
FORMER = (STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER)
TABLES = {"entity": ("Attributes", "Methods"), "module": ("Classes", "Functions")}

Declaration = tuple[str, str | None]  # source path, and the class unless it is the module


def page_text(data: bytes) -> str:
    """Return the text of a page, even if some of its bytes mean nothing."""
    try:
        return normalize_markdown(decode_markdown_bytes(data))
    except UnicodeDecodeError:
        return normalize_markdown(data.decode("utf-8", "replace"))


def without_notice(text: str) -> str:
    for mark in FORMER:
        text = text.removeprefix(mark)
    return text


def described_declaration(text: str, scope: str) -> Declaration | None:
    """Return the declaration that a sync has named above the first section of a page."""
    text = without_notice(text)
    head = [line.strip() for line in text.partition("\n## ")[0].split("\n") if line.strip()]
    titles = [line[2:].strip() for line in head if line.startswith("# ")]
    pattern = _LOCATION if scope == "entity" else _PATH
    paths = [match[1] for line in head if (match := pattern.fullmatch(line))]
    if not titles or len(paths) != 1:
        return None
    if scope == "module":
        return (paths[0], None) if titles[0].endswith(" Module") else None
    return paths[0], titles[0]


def page_declaration(path: str, data: bytes) -> Declaration | None:
    return described_declaration(page_text(data), page_scope(path))


def declaration(owner: ManifestPageSource) -> Declaration:
    return owner.source_path, owner.entity_name


def page_scope(path: str) -> str:
    return "entity" if path.startswith("entities/") else "module"


def recorded_texts(
    manifest: SyncManifest, owner: ManifestPageSource, retired: Mapping[ManifestPageSource, Mapping] | None = None,
) -> Mapping | None:
    """Return what the last sync has generated for a class or module.

    Pass the ``retired`` texts of this manifest to look up many owners.
    """
    if owner.scope == "entity":
        return historical_entity_semantics(manifest, owner, retired=retired)
    return (manifest.sources.get(owner.source_path, {}).get("generated_semantics") or {}).get("module")


def repeated_rows(
    semantics: Mapping, entity: str | None, occurrence: int | None,
) -> Iterator[tuple[str, str, list[tuple[str, ...]]]]:
    """Yield the table, the name and the texts of all rows that share a name on the page of a class or module."""
    for row in semantics.get("repeated_rows", ()):
        if (row.get("entity"), row.get("occurrence")) == (entity, occurrence):
            table, name = row["table"], row["name"]
            yield table, name, [(shown_semantics({table: {name: text}}) or {})[table][name] for text in row["texts"]]


def recorded_rows(
    manifest: SyncManifest, owner: ManifestPageSource, retired: Mapping[ManifestPageSource, Mapping] | None = None,
) -> WrittenTexts:
    """Return what the last sync has written into the tables of a class or module."""
    @cache
    def rows() -> dict[tuple[str, str], list[tuple[str, ...]]]:
        result: dict[tuple[str, str], list[tuple[str, ...]]] = {}
        for table, texts in (shown_semantics(recorded_texts(manifest, owner, retired)) or {}).items():
            for name, forms in texts.items() if isinstance(texts, Mapping) else ():
                result.setdefault((table, semantic_table_key(name)), []).append(forms)
        semantics = manifest.sources.get(owner.source_path, {}).get("generated_semantics") or {}
        for table, name, forms in repeated_rows(semantics, owner.entity_name, owner.occurrence):
            result[table, semantic_table_key(name)] = forms
        return result

    return lambda table, name, count: rows().get((table, name), ())


def rows_of_all_sides(*records: WrittenTexts) -> WrittenTexts:
    """Combine what several syncs have written into a page that a merge has put together."""
    def texts(table: str, name: str, count: int) -> Sequence[tuple[str, ...]]:
        fitting = [rows for record in records if len(rows := record(table, name, count)) == count]
        return [tuple(form for forms in row for form in forms) for row in zip(*fitting)]
    return texts


def rows_of_former_page(table: str, name: str, count: int) -> Sequence[tuple[str, ...]]:
    """Take all rows for those of a sync. When a file goes away, its texts are forgotten."""
    return [()] * count


def current_texts(inventory: Mapping[str, Mapping], owner: ManifestPageSource) -> Mapping | None:
    """Return what a sync generates for a class or module now."""
    data = inventory.get(owner.source_path)
    if data is None:
        return None
    if owner.scope == "module":
        return generated_semantics_for_file(owner.source_path, data)["module"]
    records = [record for record in data.get("classes", ()) if str(record["name"]) == owner.entity_name]
    number = int(owner.occurrence or 1)
    return generated_semantics_for_file(
        owner.source_path, {"classes": [records[number - 1]]})["entities"][owner.entity_name] if number <= len(records) else None


def generated_page(
    owner: ManifestPageSource, *, inventory: Mapping[str, dict], modules: Mapping[str, str], entities: Mapping[tuple[str, str, int], str],
) -> str | None:
    """Return the page that the current source generates for a class or module, but without the relationships of a class."""
    source, data = owner.source_path, inventory.get(owner.source_path)
    if data is None:
        return None
    if owner.scope == "module":
        pages: dict[str, str] = {}
        for (name, file, _), page in entities.items():
            if file == source:
                pages.setdefault(name, page)
        return _generate_module_md(source, data, pages, module_page_map=modules, entity_occurrence_page_map=entities)
    records = [record for record in data.get("classes", ()) if record["name"] == owner.entity_name]
    number = int(owner.occurrence or 1)
    return _generate_entity_md(records[number - 1], source, {}, modules[source], module_page_map=modules) if number <= len(records) else None


__all__ = [
    "Declaration", "FORMER", "TABLES", "current_texts", "declaration", "described_declaration", "generated_page",
    "page_declaration", "page_scope", "page_text", "recorded_rows", "recorded_texts", "repeated_rows", "rows_of_all_sides",
    "rows_of_former_page", "without_notice",
]
