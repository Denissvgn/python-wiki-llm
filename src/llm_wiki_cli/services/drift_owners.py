"""Source-side destinations for the deep code-docs generator.

Keep the two inventories separate. A destination can change for a byte-identical
owner, and a reused destination does not establish continuity of ownership.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from llm_wiki_engine.canonical_json import compact_text
from llm_wiki_engine.section_ownership import SectionOwnership, observe_page_sections
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, mcp_uri

from . import bootstrap_runtime as generator
from .domain_pack import CODE_DOCS_PACK, using_pack
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_snapshots import DriftSnapshots, DriftSource
from .extraction_service import _unreferenced_python_modules


@dataclass(frozen=True)
class OwnedSection:
    locator: str
    heading_path: tuple[str, ...]
    ownership: SectionOwnership

    @property
    def title(self) -> str:
        return self.heading_path[-1]


@dataclass(frozen=True)
class OwnedPage:
    source: str
    path: str
    kind: PageKind
    locator: str
    sections: tuple[OwnedSection, ...]
    symbol: str | None = None
    occurrence: int | None = None


@dataclass(frozen=True)
class EndpointOwnership:
    pages: Mapping[str, tuple[OwnedPage, ...]]


@dataclass(frozen=True)
class PageOwnership:
    """Candidate destinations only. Missing rows cannot prove absence with gaps."""

    base: EndpointOwnership
    head: EndpointOwnership
    changed_paths: frozenset[str]
    evidence: RuleFacts
    # Sources that the committed wiki describes and this capture cannot read.
    unread: frozenset[str] = frozenset()


def _generator_inventory(source: DriftSource, retained: frozenset[str]) -> dict:
    # Capture requests empty modules so subject rules can distinguish omissions
    # from removals. Restore bootstrap's sparse policy, then sync's retention of
    # surviving prior owners, before resolving *any* naming collisions.
    inventory = source.inventory.inventory
    python = {p: d for p, d in inventory.items() if d.get("language") == "python"}
    omitted = _unreferenced_python_modules(python, ())
    omitted.update(p for p, d in inventory.items()
                   if p not in python and d.get("empty_module") is True)
    return {p: d for p, d in inventory.items() if p in retained or p not in omitted}


def _sections(markdown: str, locator: str, kind: PageKind, gaps: set[str]) -> tuple[OwnedSection, ...]:
    observed = observe_page_sections(markdown, locator, kind).sections
    sections = tuple(
        OwnedSection(section.locator, section.heading_path, section.ownership)
        for section in observed
        if section.level == 2 and section.ownership in {
            SectionOwnership.GENERATED, SectionOwnership.MIXED,
        }
    )
    # The ownership classifier leaves later occurrences unknown. Count all
    # occurrences so the first cannot silently claim a generated heading.
    counts = Counter(s.title.casefold() for s in observed if s.level == 2 and s.title)
    if any(counts[s.title.casefold()] != 1 for s in sections):
        gaps.add("Ambiguous repeated generated heading")
    return sections


def _pages(
    path: str, data: dict, modules: dict, entities: dict, gaps: set[str],
) -> tuple[OwnedPage, ...]:
    # Only the heading structure matters here. Empty graph inputs select the
    # same deep headings without consulting a bounded graph summary or plugins.
    def render_module(record: dict) -> str:
        names = generator._file_entity_page_map_from_occurrences(path, record, entities)
        return generator._generate_module_md(
            path, record, names, module_page_map=modules,
            entity_occurrence_page_map=entities, module_dependency_map={},
        )

    def render_entity(record: dict) -> str:
        return generator._generate_entity_md(record, path, {}, modules[path], module_page_map=modules)

    pages = []

    def add(kind, stem, record, render, doc, symbol=None, occurrence=None):
        try:
            target = canonical_path(kind, stem)
            locator = mcp_uri(kind, stem)
        except ValueError:
            gaps.add("Missing or invalid generated page coordinate")
            return
        try:
            # Description is authored prose. A docstring can itself contain a
            # canonical heading. Never derive an obligation from such text.
            sections = _sections(render({**record, doc: ""}), locator, kind, gaps)
            if record.get(doc) and _sections(render(record), locator, kind, gaps) != sections:
                gaps.add("Source prose changes generated section ownership")
            if not sections:
                gaps.add("Missing generated sections")
        except (KeyError, TypeError, ValueError):
            gaps.add("Incomplete generated section inputs")
            sections = ()
        pages.append(OwnedPage(path, target, kind, locator, sections, symbol, occurrence))

    add(PageKind.MODULES, modules.get(path), data, render_module, "module_docstring")
    counts: Counter[str] = Counter()
    for entity in data.get("classes", []):
        name = entity["name"]
        counts[name] += 1
        occurrence = counts[name]
        if occurrence > 1:
            # The renderer distinguishes occurrences, but a bare declaration
            # name or a relationship lookup cannot distinguish their owners.
            gaps.add("Ambiguous repeated entity in one source")
        add(PageKind.ENTITIES, entities.get((name, path, occurrence)), entity,
            render_entity, "docstring", name, occurrence)
    return tuple(pages)


def _capture_page_owners(
    source: DriftSource, scope: str, retained: frozenset[str], unread: frozenset[str], rule: str,
    collectors: list[Collector], rows: list[dict],
) -> EndpointOwnership:
    collectors.extend(source.admission.collectors(scope=scope))
    rows.extend(source.admission.evidence(rule, scope=scope))
    request = Collector("page-inventory", scope)
    collectors.append(request)
    expected = {p for p, outcome in source.admission.paths.items() if outcome.state == "extracted"}
    complete = (source.admission.complete and expected == source.inventory.inventory.keys()
                and set(source.snapshot.all_source_paths) <= source.admission.paths.keys())
    reason = None if complete else "Incomplete source inventory, collision names are provisional"
    recovery = None if complete else "Restore the complete selection and repeat page discovery"
    if unread:
        named = ", ".join(sorted(unread)[:5]) + (f" and {len(unread) - 5} more" if len(unread) > 5 else "")
        reason = f"Committed pages describe unsupported sources: {named}"
        recovery = "Check these pages with the tools that generated them"
    rows.append(request.row(
        rule, observed=len(expected) if complete else None, emitted=len(source.inventory.inventory),
        reason=reason, recovery=recovery,
    ))

    inventory = _generator_inventory(source, retained)
    modules = generator.build_module_page_map(inventory)
    # Entity qualification needs the entire module map. Never synthesize
    # names using just the sources for which a response happened to arrive.
    entities = (generator.build_entity_occurrence_page_map(inventory, modules)
                if modules.keys() == inventory.keys() else {})
    pages = {}
    seen = {}
    gaps: dict[str, set[str]] = {path: set() for path in inventory}
    for path in sorted(inventory):
        pages[path] = _pages(path, inventory[path], modules, entities, gaps[path])
        for page in pages[path]:
            key = portable_path_key(page.path)
            if key in seen:
                for owner in (seen[key], path):
                    gaps[owner].add("Ambiguous generated page destination")
            seen[key] = path

    for path, owned in pages.items():
        request = Collector("page-owners", compact_text([scope, path]))
        collectors.append(request)
        rows.append(request.row(
            rule, observed=1 + len(inventory[path].get("classes", [])), emitted=len(owned),
            reason=", ".join(sorted(gaps[path])) or None,
            recovery="Resolve the source and verify unique generated destinations" if gaps[path] else None,
        ))
    return EndpointOwnership(MappingProxyType(pages))


def _destinations(pages: tuple[OwnedPage, ...]) -> set[tuple]:
    return {(page.kind, page.symbol, page.occurrence, page.path) for page in pages}


def build_page_ownership(
    snapshots: DriftSnapshots, *, rule: str = "section-owners",
    retained_paths: frozenset[str] = frozenset(),
) -> PageOwnership:
    """Project accepted captures, using only trusted base paths for prior retention."""
    # An extractor plugin can describe a language that this capture does not
    # read. Its pages, and every index that lists them, cannot be projected.
    before, after = snapshots.base.accepted.admission, snapshots.head.accepted.admission
    unread = retained_paths & (before.unsupported | (after.unsupported - before.paths.keys()))
    collectors: list[Collector] = []
    rows: list[dict] = []
    with using_pack(CODE_DOCS_PACK):
        base = _capture_page_owners(snapshots.base.accepted, "base", retained_paths, unread, rule, collectors, rows)
        head = _capture_page_owners(
            snapshots.head.accepted, "head", retained_paths.union(base.pages), unread, rule, collectors, rows,
        )
    changed = frozenset(
        source for source in base.pages.keys() | head.pages.keys()
        if _destinations(base.pages.get(source, ())) != _destinations(head.pages.get(source, ()))
    )
    return PageOwnership(base, head, changed, RuleFacts(rule, "1", tuple(collectors), tuple(rows)), unread)
