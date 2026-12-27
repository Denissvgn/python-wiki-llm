"""Expected code-docs pages from the captured source inventory.

A staged sync may preserve prose or skip a page on the strength of a manifest.
Project the inputs to that simulation, before merging or skipping any pages.
The range checker supplies the same inputs from independent cold captures.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import MappingProxyType

from llm_wiki_engine.io import read_md
from llm_wiki_engine.knowledge_evidence import UNKNOWN_INSUFFICIENT_INVENTORY
from llm_wiki_engine.markdown_sections import normalize_markdown
from llm_wiki_engine.sync_manifest import SyncManifest
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, collect_wiki_pages, mcp_uri

from . import bootstrap_runtime as generator
from .domain_pack import CODE_DOCS_PACK, using_pack
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_mapping import EndpointMapping
from .drift_owners import OwnedPage, _generator_inventory, _sections
from .drift_snapshots import DriftEndpoint, DriftSource
from .knowledge_orchestration import runtime_generation_options
from .source_snapshot import SourceSnapshot
from .sync_analysis import compute_sync_diff
from .sync_transitions import PageTransition, plan_page_transitions


@dataclass(frozen=True)
class SourceProjection:
    pages: Mapping[str, str]
    evidence: RuleFacts
    # The docstring of each page as its Description shows it.
    docstrings: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class SyncProjection:
    """Keep actual preview decisions separate from independent expectations."""

    expected: SourceProjection
    staged: Mapping[str, str]
    regenerated: frozenset[str]
    retired_modules: frozenset[str]


@dataclass(frozen=True)
class SyncBasis:
    """Where a sync of one commit takes the text of its source pages from.

    It writes the pages of a source anew if the committed manifest records
    another content or another page name for it. An origin names the earlier
    page or the earlier source of a rendering whose text it carries over. A
    fresh page takes over nothing. The text that has its name now belongs to
    another declaration, whose page makes room.
    """

    rewritten: frozenset[str] = frozenset()
    origins: Mapping[str, PageTransition] = field(default_factory=dict)
    fresh: frozenset[str] = frozenset()
    pages: frozenset[str] | None = None  # The current page of every source and class, if known.


def sync_basis(
    source: DriftSource, manifest: SyncManifest | None, wiki: Path | None, retained: frozenset[str],
) -> SyncBasis:
    """Ask the plan of a sync, which reads the committed manifest and page names only."""
    if manifest is None or wiki is None:
        return SyncBasis()
    with using_pack(CODE_DOCS_PACK):
        inventory = _generator_inventory(source, retained)
    current = source.snapshot.captured_content_hashes
    rewritten = {path for path in inventory if manifest.sources.get(path, {}).get("hash") != current.get(path)}
    pages = None
    try:
        with using_pack(CODE_DOCS_PACK):
            maps = generator._prepare_bootstrap_page_maps(inventory)
        pages = frozenset(
            canonical_path(kind, stem) for kind, stems in (
                (PageKind.MODULES, maps.module_page_map), (PageKind.ENTITIES, maps.entity_occurrence_page_name_cache),
            ) for stem in stems.values()
        )
        compute_sync_diff(  # A sync refuses contradictory records here.
            manifest, inventory, str(source.snapshot.root), module_page_map=maps.module_page_map,
            entity_page_cache=maps.entity_page_name_cache, source_content_hashes=current,
        )
        plan = plan_page_transitions(
            wiki, manifest, inventory, module_page_map=maps.module_page_map,
            entity_occurrence_page_map=maps.entity_occurrence_page_name_cache, source_content_hashes=current,
        ).transitions
    except (KeyError, TypeError, ValueError, OSError):
        # A sync refuses this commit. The content still shows what it would write.
        return SyncBasis(frozenset(rewritten), fresh=frozenset(manifest.tombstones), pages=pages)
    rewritten.update(item.owner.source_path for item in plan
                     if item.action == "rename" or item.old_path not in (None, item.final_path))
    return SyncBasis(frozenset(rewritten), MappingProxyType({
        item.final_path: item for item in plan if item.source_path is not None
        and (item.source_path, item.previous_owner) != (item.final_path, item.owner)
    }), frozenset(item.final_path for item in plan if item.source_path is None), pages=pages)


def staged_source_pages(wiki: Path) -> Mapping[str, str]:
    """Include skipped and retained source pages before the private copy disappears."""
    return MappingProxyType({
        page.relative_path: read_md(page.path) for page in collect_wiki_pages(wiki)
        if page.kind in {PageKind.MODULES, PageKind.ENTITIES}
    })


def accepted_source_depth(manifest: SyncManifest | None) -> str:
    """Only the committed base can establish a shallow generation profile."""
    if manifest is None:
        return "full"
    # A shallow bootstrap marks every active page's observation basis. A later
    # sync may have regenerated only some pages with full inventory detail.
    active = manifest.evidence_baselines.values()
    if not any(row.unknown_reason == UNKNOWN_INSUFFICIENT_INVENTORY for row in active):
        return "full"
    if any(row.basis is None or row.basis.unknown_reason != UNKNOWN_INSUFFICIENT_INVENTORY for row in active):
        return "unknown"
    options = runtime_generation_options(
        surfaces=manifest.surfaces, generation_inputs=manifest.generation_inputs,
        include_tests=(), preserve_semantic=True,
    )
    return "unknown" if any(v for k, v in options.items() if k.endswith("_enabled")) else "shallow"


def _shallow_python_inventory(inventory: dict) -> dict | None:
    """Recover the Python extractor's slim records without re-reading source."""
    slim = {}
    for path, data in inventory.items():
        if data.get("language") != "python":
            return None
        # Model kinds can propagate through imports only in a deep capture.
        # A linked classification cannot reliably identify its original owner.
        if any(cls.get("model_kind") for cls in data.get("classes", ())):
            return None
        classes = [{key: cls[key] for key in ("name", "bases", "line", "kind", "inferred") if key in cls}
                   for cls in data.get("classes", ())]
        functions = [{"name": fn["name"], "line": fn["line"]} for fn in data.get("functions", ())
                     if not fn.get("private")]
        # Import-only, private-only and side-effect-only modules may disappear
        # entirely. That would change page names and links across the wiki.
        if not (classes or functions or data.get("constants") or data.get("has_all")):
            return None
        slim[path] = {"language": "python", "classes": classes, "functions": functions}
    return slim


def _source_projection(
    scope: str, pages: dict[str, str], gaps: set[str], count: int | None, docstrings: dict[str, str] | None = None,
) -> SourceProjection:
    rule = "source-projection-" + scope
    request = Collector("source-pages", scope)
    row = request.row(
        rule, observed=count, emitted=len(pages), reason=", ".join(sorted(gaps)) or None,
        recovery="Verify source coverage and unique generated page owners" if gaps else None,
    )
    facts = RuleFacts(rule, "1", (request,), (row,), limitations=tuple(gaps))
    return SourceProjection(MappingProxyType(pages), facts, MappingProxyType(docstrings or {}))


def _render_sources(
    inventory: dict, snapshot: SourceSnapshot, selected: set[str],
    expected: Mapping[str, OwnedPage] | None, pages: dict[str, str], gaps: set[str],
    *, dependencies_enabled: bool, deep: bool, docstrings: dict[str, str],
) -> None:
    maps = generator._prepare_bootstrap_page_maps(inventory)
    modules = maps.module_page_map
    entities = maps.entity_occurrence_page_name_cache
    # Naming, inbound links, inheritance and relationships all depend on the
    # entire inventory, including sources outside the projected destinations.
    if modules.keys() != inventory.keys() or len(entities) != sum(
        len(record.get("classes", ())) for record in inventory.values()
    ):
        gaps.add("Incomplete generated page names")
        return
    for kind, names in ((PageKind.MODULES, modules), (PageKind.ENTITIES, entities)):
        if len({portable_path_key(canonical_path(kind, stem)) for stem in names.values()}) != len(names):
            gaps.add("Ambiguous generated page destination")
            return
    dependencies = None
    if dependencies_enabled:
        analysis = generator.analyze_dependencies(inventory, str(snapshot.root), source_snapshot=snapshot)
        dependencies = generator.build_module_dependency_maps(analysis)
    relationships = generator._build_relationships(inventory, modules) if deep else {}
    summaries = (generator._build_entity_relationship_summary_map(inventory, generator.resolve_call_edges(inventory))
                 if deep else None)

    def add(source: str, kind: PageKind, stem: str, text: str, doc: object, symbol=None, occurrence=None) -> None:
        path = canonical_path(kind, stem)
        locator = mcp_uri(kind, stem)
        markdown = normalize_markdown(text)
        # Repeated headings come from docstrings here, and the comparison
        # handles them. Only the source ownership has to be unambiguous.
        page = OwnedPage(source, path, kind, locator, _sections(markdown, locator, kind, set()), symbol, occurrence)
        projected = expected.get(path) if expected is not None else page
        if projected is None or not projected.rendered_as(page):
            gaps.add("Generated sections disagree with source ownership")
            return
        pages[path] = markdown
        if shown := generator.shown_docstring(doc):
            docstrings[path] = shown

    # Explicit empty styles suppress the generators' ambient plugin fallback.
    for source in sorted(selected):
        record = inventory[source]
        names = generator._file_entity_page_map_from_occurrences(source, record, entities)
        add(source, PageKind.MODULES, modules[source], generator._generate_module_md(
            source, record, names, module_page_map=modules,
            entity_occurrence_page_map=entities, diagram_style={},
            module_dependency_map=dependencies[source] if dependencies is not None else None,
        ), record.get("module_docstring"))
        seen: Counter[str] = Counter()
        for cls in record.get("classes", ()):
            name = cls["name"]
            seen[name] += 1
            stem = entities[name, source, seen[name]]
            add(source, PageKind.ENTITIES, stem, generator._generate_entity_md(
                cls, source, relationships, modules[source], module_page_map=modules,
                relationship_summary=summaries[name, source] if summaries is not None else None, diagram_style={},
            ), cls.get("docstring"), name, seen[name])


def project_inventory(
    inventory: dict, snapshot: SourceSnapshot, *, scope: str, mapping: EndpointMapping | None = None,
    dependencies_enabled: bool = True, depth: str = "full",
) -> SourceProjection:
    """Render a prepared full inventory, optionally restricted to mapped pages."""
    pages: dict[str, str] = {}
    docstrings: dict[str, str] = {}
    gaps: set[str] = set()
    if depth == "shallow":
        slim = _shallow_python_inventory(inventory)
        if slim is None:
            return _source_projection(scope, {}, {"Unsupported shallow inventory or changed page roster"}, None)
        inventory = slim
        dependencies_enabled = False
    elif depth != "full":
        return _source_projection(scope, {}, {"Mixed or unknown accepted generation depth"}, None)
    selected = set(inventory)
    expected = None
    if mapping is not None:
        expected = {}
        selected.intersection_update(mapping.paths)
        for target in mapping.targets:
            if target.expected is None:
                continue  # Retired and stale observations are never source inputs.
            if (target.path in expected or target.path != target.expected.path
                    or target.source != target.expected.source):
                gaps.add("Ambiguous source mapping")
            page = target.expected
            if depth == "shallow":
                titles = {"Attributes", "Methods", "Relationships", "Classes"}
                if inventory.get(page.source, {}).get("functions"):
                    titles.add("Functions")
                page = replace(page, sections=tuple(s for s in page.sections if s.title in titles))
            elif not dependencies_enabled and page.kind is PageKind.MODULES:
                # Discovery assumes the full deep profile. Only this heading is
                # conditional on the accepted dependency generation policy.
                page = replace(page, sections=tuple(s for s in page.sections if s.title != "Local dependency map"))
            expected[target.path] = page
            selected.add(target.source)
    count = sum(1 + len(inventory[source].get("classes", ())) for source in selected if source in inventory)
    if expected is not None and count != len(expected):
        gaps.add("Incomplete source mapping")
    if selected and not gaps:
        try:
            with using_pack(CODE_DOCS_PACK):
                _render_sources(inventory, snapshot, selected, expected, pages, gaps,
                                dependencies_enabled=dependencies_enabled, deep=depth == "full", docstrings=docstrings)
        except (KeyError, TypeError, ValueError, IndexError, AttributeError, OSError, RecursionError, OverflowError):
            gaps.add("Incomplete source generation inputs")
    if depth == "shallow" and gaps:
        pages.clear()
    return _source_projection(scope, pages, gaps, count, docstrings)


def project_sources(
    endpoint: DriftEndpoint, mapping: EndpointMapping, *, retained_paths: frozenset[str], scope: str,
    dependencies_enabled: bool = True, depth: str = "full",
) -> SourceProjection:
    """Project only accepted sources, with retention supplied by the prior basis."""
    source = endpoint.accepted
    extracted = {path for path, outcome in source.admission.paths.items() if outcome.state == "extracted"}
    if (endpoint.sha != mapping.sha or mapping.unread or not source.admission.complete
            or source.inventory.inventory.keys() != extracted
            or not set(source.snapshot.all_source_paths) <= source.admission.paths.keys()):
        return _source_projection(scope, {}, {"Incomplete or mismatched source capture"}, None)
    with using_pack(CODE_DOCS_PACK):
        inventory = _generator_inventory(source, retained_paths)
    return project_inventory(inventory, source.snapshot, scope=scope, mapping=mapping,
                             dependencies_enabled=dependencies_enabled, depth=depth)
