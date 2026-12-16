"""Discover source-derived global, flow and workflow targets on one endpoint."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_storage import MAX_OBJECT_BYTES, KnowledgeStorageError
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.section_ownership import SectionOwnership, observe_page_sections
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, mcp_uri

from . import extraction_service as extraction
from .change_selection import _safe_diff_path
from .drift_dependents import EndpointDependents
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_lookups import LookupLimits
from .drift_owners import OwnedSection
from .drift_sections import RecordedOwnership
from .drift_snapshots import DriftEndpoint
from .imports import build_module_path_resolver


@dataclass(frozen=True)
class ViewPage:
    path: str
    kind: PageKind
    locator: str
    sections: tuple[OwnedSection, ...]
    source: str | None = None
    symbol: str | None = None
    category: str | None = None


@dataclass(frozen=True)
class ViewDiscovery:
    pages: tuple[ViewPage, ...]
    evidence: RuleFacts


_GLOBAL = (PageKind.INDEX, PageKind.DEPENDENCIES, PageKind.LOAD_ORDER, PageKind.API_CONTRACTS)


def _workflows(inventory: dict):
    # get_call_graph updates one dictionary for the entire inventory. Inspect
    # its per-file inputs first so two entry points cannot mask one another.
    symbols = extraction._build_symbol_file_index(inventory)
    resolver = build_module_path_resolver(inventory)
    for path, data in inventory.items():
        if extraction._is_test_file(path):
            continue
        entries = extraction._workflow_entries_for_file(path, data, inventory, symbols, resolver)
        if not entries:
            continue
        # Within a file, private prefixes and method separators can normalize
        # to the same workflow name before even the per-file dictionary returns.
        callers = defaultdict(list)
        go = data.get("language") == "go"
        for symbol, fn, cls in extraction._caller_components(data):
            if len(fn.get("calls", ())) < extraction._WORKFLOW_MODULE_THRESHOLD:
                continue
            source = fn.get("source_file", path) if go else path
            name = extraction._workflow_name(symbol, Path(source).stem)
            if go:
                name = Path(source).with_suffix("").as_posix().replace("/", "_") + "_" + name
            callers[name].append((source, symbol, fn, cls))
        imported = None
        for name, entry in entries.items():
            if len(callers[name]) < 2:
                symbol = entry["entry"].removeprefix(entry["entry_module"] + ".")
                yield name, entry["entry_module_path"], symbol, entry["modules_touched_paths"]
                continue
            # Only resolved chains meeting the generator threshold collide.
            if imported is None:
                imported = extraction._detailed_import_candidates(
                    path, data.get("imports", []), symbols, resolver,
                )
            for source, symbol, fn, cls in callers[name]:
                touched, _, _ = extraction._workflow_call_chain(
                    fn, source, data, cls, imported, inventory, resolver,
                )
                if len(touched) >= extraction._WORKFLOW_MODULE_THRESHOLD:
                    yield name, source, symbol, touched


def _candidates(
    endpoint: DriftEndpoint, affected: EndpointDependents, full: bool, gaps: set[str],
) -> tuple[ViewPage, ...]:
    if not full and not affected.paths and not affected.flows:
        return ()
    groups: dict[str, list[ViewPage]] = defaultdict(list)
    selected: set[str] = set()

    def add(kind, name=None, source=None, symbol=None, category=None, *, include=True):
        try:
            path = canonical_path(kind, name)
            locator = mcp_uri(kind, name)
        except ValueError:
            if include:
                gaps.add(f"Invalid generated {kind.value} destination")
            return
        key = portable_path_key(path)
        groups[key].append(ViewPage(path, kind, locator, (), source, symbol, category))
        if include:
            selected.add(key)

    for kind in _GLOBAL:
        add(kind)
    roots = set(affected.flows)
    missing = roots.difference(affected.entries)
    if missing:
        gaps.add("Affected flow absent from entry point roster")
    for entry in (*affected.entries, *missing):
        include = full or entry in roots
        if entry.owner is None and include:
            gaps.add("Missing flow source owner")
        source, symbol = entry.owner or (None, None)
        add(PageKind.FLOWS, entry.entry_id, source, symbol, entry.category, include=include)

    if not endpoint.accepted.admission.complete:
        gaps.add("Incomplete source capture for generated views")
    for name, source, symbol, touched in _workflows(endpoint.accepted.inventory.inventory):
        include = full or source in affected.paths or not affected.paths.isdisjoint(touched)
        add(PageKind.WORKFLOWS, name, source, symbol, include=include)

    pages = []
    for key in selected:
        owners = groups[key]
        if len(owners) > 1:
            gaps.add(f"Colliding generated destinations at {key}")
        pages.extend(set(owners))
    return tuple(sorted(pages, key=lambda p: (p.path, p.source or "", p.symbol or "", p.category or "")))


def _existing(wiki: Path, pages: tuple[ViewPage, ...]) -> set[str]:
    """Resolve each directory once, including exact spelling on insensitive hosts."""
    names: dict[str, set[str]] = defaultdict(set)
    for parent in {page.path.rpartition("/")[0] for page in pages}:
        directory = locate_exact_repository_path(wiki, parent) if parent else wiki
        if directory is not None:
            for file in directory.iterdir():
                path = file.relative_to(wiki).as_posix()
                names[portable_path_key(path)].add(path)
    existing = set()
    for page in pages:
        matches = names.get(portable_path_key(page.path))
        if matches:
            if matches != {page.path}:
                raise ValueError("Ambiguous view page spelling")
            existing.add(page.path)
    return existing


def _matches_entry(page: ViewPage, markdown: str, recorded: RecordedOwnership | None) -> bool:
    """A command or normalized workflow name can switch callables within one file."""
    if page.kind not in (PageKind.FLOWS, PageKind.WORKFLOWS):
        return True
    if not page.source or not page.symbol or not recorded or recorded.source_at(page.path) != page.source:
        return False
    if page.kind is PageKind.FLOWS:
        if recorded.flow_entries.get(page.path) != (page.source, page.symbol, page.category):
            return False
        label = f"`{page.symbol}` (`{page.category}`)"
    else:
        # Workflow surface records only identify a file. Read the generator's
        # entry field at its fixed position, never a lookalike in authored prose.
        label = f"`{extraction._module_name(page.source)}.{page.symbol}`"
    header = markdown.split("\n", 3)
    return len(header) >= 3 and header[2] == f"**Entry point:** {label}"


def _observe(
    endpoint: DriftEndpoint, wiki_dir: str, pages: tuple[ViewPage, ...],
    limits: LookupLimits, gaps: set[str], recorded: RecordedOwnership | None,
) -> dict[str, tuple[OwnedSection, ...]]:
    if not pages:
        return {}
    root = endpoint.root
    wiki = root if wiki_dir == "." else locate_exact_repository_path(root, _safe_diff_path(wiki_dir))
    if wiki is None or not wiki.is_dir():
        gaps.add("Missing endpoint wiki for generated views")
        return {}

    existing = _existing(wiki, pages)
    session = StorageReadSession(wiki, max_bytes=limits.bytes)
    observed: dict[str, tuple[OwnedSection, ...]] = {}
    records = 0
    with session.phase():
        for page in pages:
            if page.path in observed:
                continue
            if page.path not in existing:
                if page.kind is PageKind.INDEX:
                    gaps.add("Missing wiki index")
                    continue
                # Optional views need a whole-page candidate even before
                # their generator has emitted a page for the first time.
                observed[page.path] = ()
                continue
            # Reserve the second read up front. The full Markdown input,
            # including unowned headings, counts against the observation limit.
            remaining = min(limits.expanded_bytes, limits.bytes // 2) - session.bytes_read
            try:
                raw = session.read(page.path, min(MAX_OBJECT_BYTES, remaining))
                markdown = decode_markdown_bytes(raw)
                if not _matches_entry(page, markdown, recorded):
                    gaps.add(f"Unverified or different entry point for {page.path}")
                    continue
                items = observe_page_sections(markdown, page.locator, page.kind).sections
            except KnowledgeStorageError as exc:
                if exc.code in ("storage-limit", "storage-budget-exhausted"):
                    gaps.add(f"View byte budget exhausted at {page.path} "
                             f"({limits.bytes} read bytes, {limits.expanded_bytes} expanded bytes, "
                             f"{MAX_OBJECT_BYTES} bytes per object)")
                    break
                gaps.add(f"Unsafe view read at {page.path}")
                continue
            except (ValueError, RecursionError):
                gaps.add(f"Unreadable view Markdown at {page.path}")
                continue
            if records + len(items) > limits.records:
                gaps.add(f"View section budget exhausted at {page.path} "
                         f"({records + len(items)} records exceed {limits.records})")
                break
            records += len(items)
            titles = Counter(s.title.casefold() for s in items if s.level == 2 and s.title)
            observed[page.path] = tuple(
                OwnedSection(s.locator, s.heading_path, s.ownership) for s in items
                if s.level >= 2 and s.ownership in {SectionOwnership.GENERATED, SectionOwnership.MIXED}
            )
            if page.kind is PageKind.INDEX and not observed[page.path]:
                gaps.add("No generated wiki index sections")
            if any(s.level == 2 and s.title and titles[s.title.casefold()] > 1
                   and s.ownership is SectionOwnership.GENERATED for s in items):
                gaps.add(f"Ambiguous generated heading at {page.path}")
    session.recheck()
    return observed


def discover_views(
    endpoint: DriftEndpoint, affected: EndpointDependents, *, wiki_dir: str, scope: str,
    global_change: bool, recorded: RecordedOwnership | None, limits: LookupLimits = LookupLimits(),
) -> ViewDiscovery:
    """Keep whole-page candidates even when no committed section is available."""
    rule = "section-views-" + scope
    gaps: set[str] = set()
    pages = _candidates(endpoint, affected, global_change, gaps)
    bound = min(limits.pages, limits.selectors)
    request = Collector("view-pages", scope, bound, bound)
    if len(pages) > bound:
        gaps.add("View page or selector budget exhausted")
    counts = Counter(portable_path_key(page.path) for page in pages)
    unique = tuple(p for p in pages[:bound] if counts[portable_path_key(p.path)] == 1)
    try:
        sections = _observe(endpoint, wiki_dir, unique, limits, gaps, recorded)
    except (OSError, ValueError, RecursionError):
        gaps.add("Unsafe or changed wiki view inputs")
        sections = {}
    result = tuple(replace(page, sections=sections.get(page.path, ())) for page in pages)
    row = request.row(
        rule, observed=len(pages), emitted=sum(page.path in sections for page in pages[:bound]),
        reason=", ".join(sorted(gaps)) or None,
        recovery="Verify unique generated owners and repeat guarded discovery within budget" if gaps else None,
    )
    return ViewDiscovery(result, RuleFacts(rule, "1", (request,), (row,), limitations=tuple(gaps)))
