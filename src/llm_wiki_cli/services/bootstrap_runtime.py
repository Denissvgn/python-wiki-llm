from __future__ import annotations

from ..extractors.common import TYPESCRIPT_FAMILY_EXTENSIONS

import ast
import io
import json
import re
import shlex
import sys
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path
from types import MappingProxyType
from typing import Any, TextIO

from .. import __version__
from ..config import DEFAULT_WIKI_DIR as _DEFAULT_WIKI_DIR
from ..config import (
    validate_path,
    validate_source_root,
)
from . import knowledge_reuse
from .api_contracts import (
    API_NOTES,
    ApiContractError,
    attach_routes_to_entry_points,
    build_api_contracts,
    link_entry_point_flows,
    render_api_contracts_markdown,
    render_flow_api_contract_section,
)
from .bootstrap_service import (
    BootstrapContractError,
    BootstrapExtractionError,
    BootstrapRequestError,
    BootstrapRequest,
    BootstrapResult,
)
from llm_wiki_engine.contracts import (
    BOOTSTRAP_SUMMARY_SCHEMA_VERSION,
    KNOWLEDGE_SCHEMA_VERSION,
)
from .data_flow import (
    _call_args,
    analyze_data_flow,
    analyze_data_flow_detailed,
    build_data_flow_context,
)
from .dependencies import (
    analyze_dependencies,
    build_dependency_observations,
    build_external_dependency_observations,
    package_dependency_graph,
    startup_cycle_groups,
    top_level_package,
)
from .diagrams import (
    GENERATED_DIAGRAM_CHAR_LIMIT,
    GENERATED_DIAGRAM_LINE_LIMIT,
    GENERATED_DIAGRAM_NODE_LIMIT,
    _DISPLAY_LABEL_LIMIT,
    _normalize_display_text,
    data_flow_diagram,
    flowchart,
    resolve_diagram_style,
    sequence_diagram,
)
from .entrypoints import (
    build_flow,
    build_flow_detailed,
    entry_points_from_detailed_observations,
    get_detailed_entry_points,
    read_console_scripts,
)
from .flow_overview import FlowOverview, select_flow_overview, trim_flow_overview
from .imports import ModulePathResolver, build_module_path_resolver
from .python_imports import is_python_source, module_binding_imports
from .infrastructure_inventory import (
    RUNTIME_CONFIG_TYPES,
    get_yaml_infrastructure_inventory,
    infrastructure_display_label,
)
from .infrastructure_sync import (
    INFRASTRUCTURE_GENERATION_INPUT_KEY,
    INFRASTRUCTURE_SYNC_SCHEMA_VERSION,
    InfrastructureSyncError,
    build_infrastructure_page_map,
    build_infrastructure_sync_plan,
    validate_infrastructure_generation_input,
    with_infrastructure_generation_input,
)
from llm_wiki_engine.io import read_md, write_bytes_atomic, write_md
from llm_wiki_engine.knowledge_artifacts import (
    ArtifactWriteState,
    KnowledgeCommitResult,
)
from llm_wiki_engine.knowledge_governance import (
    GOVERNANCE_FILENAME,
    GovernanceError,
    load_governance,
)
from .knowledge_orchestration import (
    RUNTIME_GENERATION_OPTION_DEFAULTS,
    RuntimeKnowledgeInputs,
    collect_runtime_repository_evidence,
    committed_governance_bundle_id,
    finalize_runtime_knowledge,
    persist_runtime_generation_policy,
    runtime_generation_options,
    runtime_graph_analyzer_limitations,
    runtime_source_snapshot_hash,
)
from llm_wiki_engine.markdown_sections import (
    GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING,
    GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING,
    GENERATED_INDEX_INTRO_WITH_GUIDES,
    GENERATED_INDEX_INTRO_WITHOUT_GUIDES,
    GENERATED_OVERLOADS_HEADING,
    close_open_block,
    normalize_markdown,
    preserve_level_two_section_exact as _service_preserve_level_two_section_exact,
)
from .module_maps import build_module_dependency_maps
from .dockerfile_parser import DOCKERFILE_STAGES_SCHEMA
from llm_wiki_engine.paths import normalize_source_path, portable_source_root_label
from .relationships import build_entity_page_relationship_summaries
from .schema import (
    ALL_SCHEMA_FILES as _AGENT_SCHEMA_FILES,
)
from .schema import (
    CONSTRAINT_END as _CONSTRAINT_END,
)
from .schema import (
    CONSTRAINT_START as _CONSTRAINT_START,
)
from .schema import (
    decode_managed_document_bytes,
    encode_managed_document_text,
    pin_source_selection_command_recipes,
)
from .source_snapshot import (
    SourceSnapshot,
    build_source_snapshot,
    format_unsupported_source_summary,
    unsupported_source_summary,
)
from llm_wiki_engine.source_selection import (
    SourceSelectionError,
    resolve_source_selection,
    validate_persisted_source_selection_identity,
)
from llm_wiki_engine.sync_manifest import SyncManifest, SyncManifestError
from llm_wiki_engine.validation import (
    portable_page_component,
    posix_path_text as shared_posix_path_text,
)
from .wiki_lifecycle import (
    WikiLifecycleState,
    classify_wiki_lifecycle,
    is_pristine_wiki_target,
    migration_guidance,
    sync_guidance,
)
from llm_wiki_engine.wiki_surface import (
    PageKind,
    WikiSurfaceError,
    canonical_path,
    iter_directory_kinds,
    iter_page_kinds,
    mcp_uri,
)
from llm_wiki_engine.wiki_surface_index import evaluate_surface_index
from .extraction_service import (
    InventoryResult,
    get_call_graph,
    get_docker_inventory,
    get_inventory_result,
    print_inventory_failures,
    resolve_call_observations,
    resolve_call_edges,
)
from llm_wiki_engine.host import current_host, emit
from .domain_pack import (
    EntityOccurrenceKey,
    EntityPageRequest,
    PageRequest,
    ModulePageRequest,
    current_pack,
    render_with_pack,
)

_SURFACE_LABELS = {entry.kind: entry.label for entry in iter_page_kinds()}
_INDEX_FLOW_LABEL = "Entry-point flows"
_INDEX_API_CONTRACTS_LABEL = "HTTP API contracts"
_SOURCE_DOC_LINK_RE = re.compile(r"(!)?\[([^\]]+)\]\(([^)]+)\)")
_OPEN_LINK_RE = re.compile(r"\[[^\]]*(?:\]\([^)]*)?$")
_FLOW_MODULE_HEADER_CHAR_LIMIT = 240
_FLOW_MODULE_PREVIEW_LIMIT = 4
_HASKELL_DECLARATION_LABELS = {
    "data": "Data",
    "newtype": "Newtype",
    "type": "Type alias",
    "class": "Type class",
    "instance": "Instance",
}
_HASKELL_FUNCTION_LABELS = {
    "signature": "Signature",
    "value": "Value",
    "function": "Function",
}


def _preserve_source_doc_link(target: str) -> bool:
    target = target.strip().lower()
    return (
        "://" in target
        or target.startswith("mailto:")
        or target.startswith("tel:")
        or target.startswith("#")
    )


def _sanitize_source_doc_markdown(value: object) -> str:
    """Keep extracted source prose readable without creating broken wiki links."""
    if value in (None, ""):
        return ""

    def repl(match: re.Match[str]) -> str:
        label = match.group(2).strip()
        target = match.group(3).strip()
        if _preserve_source_doc_link(target):
            return match.group(0)
        if match.group(1):
            return label
        target_text = target.strip("<>").strip("`")
        if not target_text or label.strip("`") == target_text:
            return label
        return f"{label} (`{target_text}`)"

    return close_open_block(_SOURCE_DOC_LINK_RE.sub(repl, str(value)))


def _source_doc_first_line(value: object) -> str:
    return _sanitize_source_doc_markdown(value).split("\n")[0] if value else ""


_DEPENDENCIES_NOTES = (
    "This page reflects statically observed imports and declared dependencies. "
    "Dynamic or conditional imports and runtime-loaded integrations may not "
    "appear in the generated sections."
)
_LOAD_ORDER_NOTES = (
    "This page presents a static dependency projection. Lazy imports, "
    "conditional initialization, and runtime side effects can change the "
    "effective order."
)
_INFRASTRUCTURE_NOTES = (
    "_Add reviewed operational context here; generated sections are replaced from source observations._"
)
# What a new page says where people can write notes.
GENERATED_NOTES = frozenset({_DEPENDENCIES_NOTES, _LOAD_ORDER_NOTES, _INFRASTRUCTURE_NOTES, API_NOTES})


def shown_docstring(value: object) -> str | None:
    """Return a docstring as the Description section of a page shows it."""
    return normalize_markdown(_sanitize_source_doc_markdown(value)) or None


def _shown_cells(line: str) -> tuple[str, ...]:
    """Return the forms in which a table can show the first line of a docstring.

    The manifest records only this line. A link can continue on the next one,
    so complete it with a mark that ends up behind the line break.
    """
    completed = f"{line}\n\0](\0)" if _OPEN_LINK_RE.search(line) else line
    return *(_table_text(_source_doc_first_line(text)) for text in (line, completed)), line


def shown_semantics(recorded: Mapping | None) -> dict[str, Any] | None:
    """Return each recorded text as a page shows it, and the text itself.

    The manifest records the texts as they stand in the source. A page resolves
    their links and escapes pipes in a table, for example.
    """
    if recorded is None:
        return None
    shown: dict[str, Any] = {}
    for group, texts in recorded.items():
        if isinstance(texts, str):
            shown[group] = (shown_docstring(texts) or "", texts)
        elif isinstance(texts, Mapping):
            shown[group] = {
                name: (_table_text(text), text) if group == "attributes" else _shown_cells(text)
                for name, text in texts.items()
            }
    return shown


def _source_doc_first_paragraph(value: object) -> str:
    """Return a whitespace-normalized first paragraph from extracted prose."""
    sanitized = _sanitize_source_doc_markdown(value).strip()
    if not sanitized:
        return ""
    paragraph = re.split(r"\n[ \t]*\n", sanitized, maxsplit=1)[0]
    return " ".join(paragraph.split())


def _generated_diagram_style(
    surface: str,
    *,
    root: str | Path = ".",
    fallback_root: str | Path | None = None,
    include_plugins: bool = True,
    **context: Any,
) -> dict[str, Any]:
    payload: dict[str, Any] = {"surface": surface}
    payload.update(context)
    return resolve_diagram_style(
        payload,
        root=root,
        fallback_root=fallback_root,
        include_plugins=include_plugins,
    )


def _module_name_from_path(filepath: str) -> str:
    """Derive a short module name from a file path."""
    return Path(filepath).stem


def _is_haskell_filepath(filepath: str) -> bool:
    return Path(filepath).suffix.lower() in {".hs", ".lhs"}


def _is_haskell_file_data(file_data: Mapping | None) -> bool:
    return isinstance(file_data, Mapping) and file_data.get("language") == "haskell"


def _haskell_module_name(file_data: Mapping | None) -> str:
    if not isinstance(file_data, Mapping):
        return ""
    module = file_data.get("module")
    return str(module).strip() if module not in (None, "") else ""


def _display_module_name(filepath: str, file_data: Mapping | None = None) -> str:
    if _is_haskell_file_data(file_data):
        return _haskell_module_name(file_data) or _module_name_from_path(filepath)
    return _module_name_from_path(filepath)


def _safe_page_component(value: object, *, fallback: str = "page") -> str:
    return portable_page_component(value, fallback=fallback)


def _page_name_for_module(filepath: str) -> str:
    """Return the wiki page stem for a module.

    For collision-aware naming use :func:`build_module_page_map` instead.
    """
    return Path(filepath).stem


def _page_name_for_entity(cls_name: str) -> str:
    """Return the wiki page stem for an entity.

    For collision-aware naming use :func:`build_entity_page_map` instead.
    """
    return _safe_page_component(cls_name, fallback="entity")


# ── Collision-aware page-name builders ────────────────────────────────


def build_module_page_map(inventory: dict) -> dict[str, str]:
    """Return ``{filepath: page_stem}`` named by the active domain pack.

    The default pack qualifies colliding stems: when two files share the same
    stem (e.g. ``pkg_a/cli.py`` and ``pkg_b/cli.py``) parent directory
    components are prepended to disambiguate, and a final global pass
    resolves collisions between already qualified names and unrelated raw
    stems. Non-colliding stems keep their short name.
    """
    return current_pack().page_namer.module_pages(inventory)


def _legacy_entity_page_map(
    occurrence_page_map: Mapping[EntityOccurrenceKey, str],
) -> dict[tuple[str, str], str]:
    page_map: dict[tuple[str, str], str] = {}
    for (name, filepath, _occurrence), page_name in occurrence_page_map.items():
        page_map.setdefault((name, filepath), page_name)
    return page_map


def build_entity_occurrence_page_map(
    inventory: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> dict[EntityOccurrenceKey, str]:
    """Return occurrence-aware ``{(class_name, filepath, occurrence): page_stem}``.

    The occurrence value is one-based per class name within a file. This keeps
    duplicate class declarations in one source file addressable without
    changing stable page names for non-colliding entities. The active domain
    pack names the pages.
    """
    mod_page_map = dict(module_page_map or build_module_page_map(inventory))
    return current_pack().page_namer.entity_pages(inventory, mod_page_map)


def build_entity_page_map(inventory: dict) -> dict[tuple[str, str], str]:
    """Return ``{(class_name, filepath): page_stem}`` qualifying collisions.

    Legacy projection of :func:`build_entity_occurrence_page_map`. If the same
    class name appears multiple times in one file, this returns the first
    occurrence for older consumers that cannot address occurrences directly.
    """
    return _legacy_entity_page_map(build_entity_occurrence_page_map(inventory))


def _build_relationships(
    inventory: dict,
    module_page_map: dict[str, str] | None = None,
    *,
    target_entities: set[tuple[str, str]] | None = None,
    resolver: ModulePathResolver | None = None,
) -> dict:
    """Cross-reference imports against known entity identities to build a usage graph.

    Returns a dict mapping ``(entity_name, defining_filepath)`` to a list of
    {module, module_page, function, relationship} records. Duplicate entity names
    are only linked when the import module resolves to exactly one defining file.

    *module_page_map*: optional mapping of filepath -> wiki page stem produced by
    ``_page_name_for_module``.  When provided every relationship record carries
    ``module_page`` so that generated links point to the correct page even when
    the module stem was qualified to resolve a collision.
    """
    entity_to_files: dict[str, set[str]] = defaultdict(set)
    for filepath, data in inventory.items():
        for cls in data.get("classes", []):
            entity_to_files[cls["name"]].add(filepath)

    # relationship map: (entity_name, defining_filepath) -> relationship records
    relationships = defaultdict(list)
    _mod_page_map = module_page_map or {}
    module_resolver = resolver or build_module_path_resolver(inventory)

    for filepath, data in inventory.items():
        mod_name = _module_name_from_path(filepath)
        mod_page = _mod_page_map.get(filepath, mod_name)
        imported_entities: dict[tuple[str, str], set[str]] = {}
        bound_imports = module_binding_imports(data)
        bound_visible: dict[tuple[str, str], set[str]] = {}
        for imp in data.get("imports", []):
            entity_name = imp.get("name")
            if not entity_name or entity_name not in entity_to_files:
                continue
            candidates = set(entity_to_files[entity_name])
            module_candidates = module_resolver.candidates(
                imp.get("module", ""), filepath
            )
            if is_python_source(filepath, data) and len(module_candidates) != 1:
                continue
            if module_candidates:
                candidates &= module_candidates
            candidates.discard(filepath)
            if len(candidates) != 1:
                continue
            defining_filepath = next(iter(candidates))
            entity_key = (entity_name, defining_filepath)
            if target_entities is not None and entity_key not in target_entities:
                continue
            visible_names = {entity_name}
            if imp.get("alias"):
                visible_names.add(imp["alias"])
            imported_entities[entity_key] = visible_names
            if imp in bound_imports:
                bound_visible.setdefault(entity_key, set()).update(visible_names)

        for entity_key, visible_names in imported_entities.items():
            type_names = bound_visible.get(entity_key, set())
            for fn in data.get("functions", []):
                mentions_entity = False
                for p in fn.get("params", []):
                    if any(name in p.get("type", "") for name in type_names):
                        mentions_entity = True
                if any(name in fn.get("return_type", "") for name in type_names):
                    mentions_entity = True
                for dec in fn.get("decorators", []):
                    if any(name in dec for name in type_names):
                        mentions_entity = True

                if mentions_entity:
                    relationships[entity_key].append(
                        {
                            "module": mod_name,
                            "module_page": mod_page,
                            "module_path": filepath,
                            "function": fn["name"],
                            "rel": "used_by",
                        }
                    )

            # If imported but not found in any specific function, still note the import
            if not any(r["module_path"] == filepath for r in relationships[entity_key]):
                relationships[entity_key].append(
                    {
                        "module": mod_name,
                        "module_page": mod_page,
                        "module_path": filepath,
                        "function": None,
                        "rel": "imported_by",
                    }
                )

    return dict(relationships)


def _format_signature(fn: dict) -> str:
    """Build a readable function signature string."""
    if fn.get("signature") and not fn.get("params"):
        return str(fn["signature"])

    records = list(fn.get("params", []))
    params: list[str] = []
    inserted_keyword_separator = False
    for index, p in enumerate(records):
        kind = p.get("kind", "positional_or_keyword")
        if kind == "keyword_only" and not inserted_keyword_separator:
            if not any(
                item.get("kind") == "var_positional" for item in records[:index]
            ):
                params.append("*")
            inserted_keyword_separator = True

        part = p["name"]
        if p.get("rest"):
            part = f"...{part}"
        elif kind == "var_positional":
            part = f"*{part}"
            inserted_keyword_separator = True
        elif kind == "var_keyword":
            part = f"**{part}"
        if p.get("optional"):
            part += "?"
        if p.get("type"):
            part += f": {p['type']}"
        if p.get("default") not in (None, ""):
            part += f" = {p['default']}"
        params.append(part)
        if kind == "positional_only" and (
            index + 1 == len(records)
            or records[index + 1].get("kind") != "positional_only"
        ):
            params.append("/")

    ret = fn.get("return_type", "")
    sig = f"({', '.join(params)})"
    if fn.get("type_params"):
        sig = f"<{', '.join(fn['type_params'])}>{sig}"
    if ret:
        sig += f" -> {ret}"
    return sig


def _append_declared_overloads(lines, records, label):
    """Render public overload declarations without replacing implementation rows."""
    rows = [(record, overload) for record in records for overload in record.get("overloads", [])]
    if not rows:
        return
    lines.extend([
        f"For {label.lower()}s listed below, the preceding row describes the implementation. "
        "The overload declarations define the public call signatures.",
        "",
        f"## {GENERATED_OVERLOADS_HEADING}",
        "",
        f"| {label} | Line | Signature |",
        "|--------|------|-----------|",
    ])
    for record, overload in rows:
        lines.append(
            f"| {_table_inline_code(record['name'])} | {overload['line']} | "
            f"{_table_inline_code(_format_signature(overload))} |"
        )
    lines.append("")


def _table_text(value: object) -> str:
    if value in (None, ""):
        return "—"
    return str(value).replace("\n", "<br>").replace("|", "\\|")


def _table_inline_code(value: object, *, table: bool = True) -> str:
    if value in (None, ""):
        return "—"
    text = str(value)
    if text.isspace() or any(char in text for char in "\r\n\t"):
        # A Markdown code span folds line breaks, changing template-literal
        # types. Keep one physical table line while preserving code whitespace
        # and making both HTML and Markdown punctuation inert.
        encoded = "".join(
            char if char.isalnum() or char == " " or ord(char) >= 128 else f"&#{ord(char)};"
            for char in text
        )
        return f"<pre><code>{encoded}</code></pre>"
    if table:
        text = text.replace("|", "\\|")
    runs = [len(match.group(0)) for match in re.finditer(r"`+", text)]
    fence = "`" * (max(runs, default=0) + 1)
    padding = " " if runs or text.startswith(" ") or text.endswith(" ") else ""
    return f"{fence}{padding}{text}{padding}{fence}"


def _haskell_declaration_label(kind: object) -> str:
    normalized = str(kind).strip().casefold() if kind not in (None, "") else ""
    return _HASKELL_DECLARATION_LABELS.get(normalized, "Declaration")


def _haskell_function_label(kind: object) -> str:
    normalized = str(kind).strip().casefold() if kind not in (None, "") else ""
    return _HASKELL_FUNCTION_LABELS.get(normalized, "Function")


def _dash(value: object) -> str:
    return "—" if value in (None, "") else str(value)


def _code_or_dash(value: object) -> str:
    return "—" if value in (None, "") else f"`{_md_cell(value)}`"


def _yes_no(value: object) -> str:
    return "yes" if bool(value) else "no"


def _line_sort_value(value: object) -> int:
    try:
        if value in (None, ""):
            return 0
        if isinstance(value, (int, float)):
            return int(value)
        return int(str(value))
    except (TypeError, ValueError):
        return 0


def _module_page_stem(
    filepath: str | None, module_page_map: Mapping[str, str] | None = None
) -> str | None:
    if not filepath:
        return None
    return (module_page_map or {}).get(filepath, _module_name_from_path(filepath))


def _module_link(
    filepath: str | None, module_page_map: Mapping[str, str] | None = None
) -> str:
    stem = _module_page_stem(filepath, module_page_map)
    if not stem:
        return "—"
    return f"[{stem}](../modules/{stem}.md)"


def _code_join(values: list[str]) -> str:
    return ", ".join(f"`{value}`" for value in values) if values else "—"


def _entity_node_label(summary: Mapping) -> str:
    file_label = summary.get("file") or "unknown"
    return f"{summary.get('name', 'entity')} ({file_label})"


def _class_ref_label(ref: Mapping) -> str:
    file_label = ref.get("file")
    if file_label:
        return f"{ref.get('name', 'class')} ({file_label})"
    return str(ref.get("name") or "class")


def _reference_label(ref: Mapping) -> str:
    symbol = ref.get("symbol")
    file_label = ref.get("file") or ref.get("module") or "unknown"
    return f"{symbol} ({file_label})" if symbol else str(file_label)


@dataclass(frozen=True)
class _BoundedGeneratedDiagram:
    diagram: str | None
    total_items: int
    shown_items: int
    omitted_items: int


def _entity_relationship_projection(
    summary: Mapping,
    module_page_map: Mapping[str, str] | None,
    diagram_style: Mapping[str, Any] | None = None,
) -> _BoundedGeneratedDiagram:
    """Render the longest bounded relationship prefix.

    The focal entity is fixed. Relationship priority is bases, subclasses, and
    then references, matching the order of the authoritative tables below the
    visualization.
    """
    current = _entity_node_label(summary)
    current_file = summary.get("file")
    current_stem = _module_page_stem(
        str(current_file) if current_file else None, module_page_map
    )
    fixed_links = (
        {current: f"../modules/{current_stem}.md"} if current_stem else {}
    )
    relationships: list[tuple[str, tuple[str, str], str | None]] = []
    seen_edges: set[tuple[str, str]] = set()

    def add_relationship(
        node: str,
        edge: tuple[str, str],
        filepath: object,
    ) -> None:
        if edge in seen_edges:
            return
        seen_edges.add(edge)
        stem = _module_page_stem(
            str(filepath) if filepath not in (None, "") else None,
            module_page_map,
        )
        relationships.append(
            (node, edge, f"../modules/{stem}.md" if stem else None)
        )

    for base in summary.get("bases", []) or []:
        target = _class_ref_label(base)
        add_relationship(target, (current, target), base.get("file"))
    for subclass in summary.get("subclasses", []) or []:
        source = _class_ref_label(subclass)
        add_relationship(source, (source, current), subclass.get("file"))
    for reference in summary.get("references", []) or []:
        source = _reference_label(reference)
        add_relationship(source, (source, current), reference.get("file"))

    total = len(relationships)
    if not total:
        return _BoundedGeneratedDiagram(None, 0, 0, 0)
    if diagram_style is None:
        diagram_style = _generated_diagram_style(
            "relationships",
            entity=summary.get("name"),
            file=summary.get("file"),
        )

    selected: list[tuple[str, tuple[str, str], str | None]] = []
    bounded_diagram: str | None = None
    for relationship in relationships:
        candidate = [*selected, relationship]
        nodes = list(
            dict.fromkeys([current, *(node for node, _edge, _link in candidate)])
        )
        edges = [edge for _node, edge, _link in candidate]
        links = dict(fixed_links)
        links.update(
            {
                node: link
                for node, _edge, link in candidate
                if link is not None
            }
        )
        diagram = flowchart(
            nodes,
            edges,
            direction="LR",
            links=links,
            style=diagram_style,
        )
        if not _generated_diagram_fits(diagram, node_count=len(nodes)):
            break
        selected = candidate
        bounded_diagram = diagram

    shown = len(selected)
    return _BoundedGeneratedDiagram(
        bounded_diagram,
        total,
        shown,
        total - shown,
    )


def _entity_relationship_graph(
    summary: Mapping,
    module_page_map: Mapping[str, str] | None,
    diagram_style: Mapping[str, Any] | None = None,
) -> str | None:
    return _entity_relationship_projection(
        summary, module_page_map, diagram_style
    ).diagram


def _relationship_source_cell(
    record: Mapping, module_page_map: Mapping[str, str] | None
) -> str:
    filepath = record.get("file")
    return _module_link(str(filepath) if filepath else None, module_page_map)


def _is_haskell_declaration_summary(summary: Mapping) -> bool:
    filepath = summary.get("file")
    if not filepath or not _is_haskell_filepath(str(filepath)):
        return False
    kind = summary.get("kind")
    normalized = str(kind).strip().casefold() if kind not in (None, "") else ""
    return normalized in _HASKELL_DECLARATION_LABELS


def _append_haskell_relationship_summary_table(
    lines: list[str],
    summary: Mapping,
    module_page_map: Mapping[str, str] | None,
) -> None:
    lines.append("| Module | Declaration kind |")
    lines.append("|---|---|")
    lines.append(
        f"| {_module_link(summary.get('file'), module_page_map)} | "
        f"{_haskell_declaration_label(summary.get('kind'))} |"
    )
    lines.append("")


def _append_default_relationship_summary_table(
    lines: list[str],
    summary: Mapping,
    module_page_map: Mapping[str, str] | None,
) -> None:
    lines.append("| Module | Methods | Attributes |")
    lines.append("|---|---:|---|")
    lines.append(
        "| "
        + " | ".join(
            [
                _module_link(summary.get("file"), module_page_map),
                str(summary.get("methods_count", 0)),
                _code_join(list(summary.get("attributes", []) or [])),
            ]
        )
        + " |"
    )
    lines.append("")


def _append_entity_relationship_tables(
    lines: list[str],
    summary: Mapping,
    module_page_map: Mapping[str, str] | None,
) -> None:
    lines.extend(["### Summary", ""])
    if _is_haskell_declaration_summary(summary):
        _append_haskell_relationship_summary_table(lines, summary, module_page_map)
    else:
        _append_default_relationship_summary_table(lines, summary, module_page_map)

    structure_rows = []
    for base in summary.get("bases", []) or []:
        structure_rows.append(("Base", base))
    for subclass in summary.get("subclasses", []) or []:
        structure_rows.append(("Subclass", subclass))
    if structure_rows:
        lines.extend(["### Structure", ""])
        lines.append("| Kind | Entity | Module |")
        lines.append("|---|---|---|")
        for kind, item in structure_rows:
            lines.append(
                f"| {kind} | `{_md_cell(item.get('name'))}` | "
                f"{_relationship_source_cell(item, module_page_map)} |"
            )
        lines.append("")

    references = list(summary.get("references", []) or [])
    if references:
        lines.extend(["### References", ""])
        lines.append("| Reference | Kind | Source | Call sites |")
        lines.append("|---|---|---|---:|")
        for reference in references:
            symbol = reference.get("symbol") or reference.get("module") or "module"
            call_sites: object = "—"
            if reference.get("kind") == "call":
                call_sites = reference.get("call_site_count", 1)
                if call_sites in (None, ""):
                    call_sites = 1
            lines.append(
                f"| `{_md_cell(symbol)}` | {_md_cell(reference.get('kind'))} | "
                f"{_relationship_source_cell(reference, module_page_map)} | "
                f"{_md_cell(call_sites)} |"
            )
        lines.append("")

        coverage = summary.get("reference_coverage") or {}
        if coverage.get("truncated"):
            lines.extend(
                [
                    f"> References: showing {coverage.get('emitted')} of "
                    f"{coverage.get('observed')} logical references; "
                    f"{coverage.get('omitted')} omitted by the "
                    f"{coverage.get('limit')}-row generated summary limit.",
                    "",
                ]
            )


def _generate_entity_relationship_section(
    summary: Mapping | None,
    module_page_map: Mapping[str, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> list[str]:
    lines = [
        "## Relationships",
        "",
        "<!-- Auto-generated relationship summary. Do not edit by hand. -->",
    ]
    if not summary:
        lines.extend(["*No generated relationships detected.*", ""])
        return lines

    rendered = _entity_relationship_projection(
        summary, module_page_map, diagram_style
    )
    if rendered.diagram:
        lines.append(rendered.diagram)
        if rendered.omitted_items:
            lines.extend(
                [
                    "",
                    f"> Relationship diagram shows {rendered.shown_items} of "
                    f"{rendered.total_items} relationships; "
                    f"{rendered.omitted_items} omitted to keep the visualization "
                    "within the generated-diagram limits. Bounded structure and "
                    "reference summaries remain in the tables below; table-level "
                    "reference omissions are reported there.",
                ]
            )
    elif rendered.total_items:
        lines.append(
            f"> Relationship diagram shows 0 of {rendered.total_items} "
            f"relationships; {rendered.omitted_items} omitted because its focal "
            "node, links, or style exceed the generated-diagram limits. Bounded "
            "structure and reference summaries remain in the tables below; "
            "table-level reference omissions are reported there."
        )
    else:
        lines.append("*No generated relationships detected.*")
    lines.append("")
    _append_entity_relationship_tables(lines, summary, module_page_map)
    return lines


def _module_map_node_link(
    node: str, module_page_map: Mapping[str, str] | None = None
) -> str | None:
    stem = (module_page_map or {}).get(node)
    if stem:
        return f"../modules/{stem}.md"
    return None


@dataclass(frozen=True)
class _ModuleDependencyDiagram:
    diagram: str | None
    total_edges: int
    shown_edges: int
    omitted_edges: int
    projection: str


def _dependency_sort_key(value: object) -> tuple[str, str]:
    text = str(value)
    return text.casefold(), text


def _normalized_dependency_nodes(summary: Mapping) -> list[str]:
    return list(dict.fromkeys(str(node) for node in summary.get("nodes", []) or []))


def _normalized_dependency_edges(
    raw_edges: Iterable[object], nodes: Iterable[str]
) -> list[tuple[str, str]]:
    known_nodes = set(nodes)
    edges: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for raw_edge in raw_edges:
        if isinstance(raw_edge, (str, bytes)):
            continue
        try:
            values = list(raw_edge)  # type: ignore[arg-type]
        except TypeError:
            continue
        if len(values) < 2:
            continue
        edge = str(values[0]), str(values[1])
        if edge in seen or edge[0] not in known_nodes or edge[1] not in known_nodes:
            continue
        seen.add(edge)
        edges.append(edge)
    return edges


def _mermaid_body(diagram: str) -> list[str]:
    lines = diagram.splitlines()
    if len(lines) < 2:
        return []
    return lines[1:-1]


def _generated_diagram_fits(diagram: str, *, node_count: int) -> bool:
    body = _mermaid_body(diagram)
    return (
        node_count <= GENERATED_DIAGRAM_NODE_LIMIT
        and len(body) <= GENERATED_DIAGRAM_LINE_LIMIT
        and len("\n".join(body)) <= GENERATED_DIAGRAM_CHAR_LIMIT
    )


_FLOWCHART_NODE_LINE = re.compile(r"^\s+[A-Za-z_][A-Za-z0-9_]*\s*[\[({]")


def _rendered_flowchart_node_count(diagram: str) -> int:
    """Count serialized flowchart node declarations, excluding edges/styles."""
    return sum(
        1 for line in _mermaid_body(diagram) if _FLOWCHART_NODE_LINE.match(line)
    )


def _dependency_edge_priority(
    edge: tuple[str, str],
    *,
    focal_module: str,
    cycle_edges: set[tuple[str, str]],
) -> tuple[int, tuple[str, str], tuple[str, str]]:
    if focal_module in edge:
        priority = 0
    elif edge in cycle_edges:
        priority = 1
    else:
        priority = 2
    return priority, _dependency_sort_key(edge[0]), _dependency_sort_key(edge[1])


def _render_module_dependency_projection(
    *,
    nodes: list[str],
    edges: list[tuple[str, str]],
    links: Mapping[str, str],
    cycle_edges: set[tuple[str, str]],
    focal_module: str,
    diagram_style: Mapping[str, Any] | None,
    projection: str,
    allow_edge_omission: bool,
) -> _ModuleDependencyDiagram | None:
    diagram = flowchart(
        nodes,
        edges,
        direction="LR",
        links=links,
        highlight_edges=cycle_edges,
        style=diagram_style,
    )
    if _generated_diagram_fits(diagram, node_count=len(nodes)):
        return _ModuleDependencyDiagram(
            diagram=diagram,
            total_edges=len(edges),
            shown_edges=len(edges),
            omitted_edges=0,
            projection=projection,
        )
    if not allow_edge_omission or len(nodes) > GENERATED_DIAGRAM_NODE_LIMIT:
        return None

    fixed_diagram = flowchart(
        nodes,
        [],
        direction="LR",
        links=links,
        highlight_edges=cycle_edges,
        style=diagram_style,
    )
    if not _generated_diagram_fits(fixed_diagram, node_count=len(nodes)):
        return None

    prioritized = sorted(
        edges,
        key=lambda edge: _dependency_edge_priority(
            edge,
            focal_module=focal_module,
            cycle_edges=cycle_edges,
        ),
    )
    selected: set[tuple[str, str]] = set()
    bounded_diagram = fixed_diagram
    for edge in prioritized:
        candidate_edges = selected | {edge}
        candidate_diagram = flowchart(
            nodes,
            [candidate for candidate in edges if candidate in candidate_edges],
            direction="LR",
            links=links,
            highlight_edges=cycle_edges,
            style=diagram_style,
        )
        if not _generated_diagram_fits(candidate_diagram, node_count=len(nodes)):
            break
        selected = candidate_edges
        bounded_diagram = candidate_diagram
    if not selected:
        return None

    shown_edges = [edge for edge in edges if edge in selected]
    return _ModuleDependencyDiagram(
        diagram=bounded_diagram,
        total_edges=len(edges),
        shown_edges=len(shown_edges),
        omitted_edges=len(edges) - len(shown_edges),
        projection=projection,
    )


def _package_dependency_projection(
    summary: Mapping,
    cycle_edges: set[tuple[str, str]],
) -> tuple[list[str], list[tuple[str, str]], set[tuple[str, str]]] | None:
    if summary.get("detail") != "module":
        return None
    focal_module = str(summary.get("file") or "")
    if not focal_module:
        return None

    package_edges: set[tuple[str, str]] = set()
    projected_cycle_edges: set[tuple[str, str]] = set()
    for inbound in summary.get("inbound", []) or []:
        source = str(inbound)
        edge = top_level_package(source), focal_module
        package_edges.add(edge)
        if (source, focal_module) in cycle_edges:
            projected_cycle_edges.add(edge)
    for outbound in summary.get("outbound", []) or []:
        target = str(outbound)
        edge = focal_module, top_level_package(target)
        package_edges.add(edge)
        if (focal_module, target) in cycle_edges:
            projected_cycle_edges.add(edge)

    edges = sorted(
        package_edges,
        key=lambda edge: (_dependency_sort_key(edge[0]), _dependency_sort_key(edge[1])),
    )
    if not edges:
        return None
    nodes = sorted(
        {focal_module, *(node for edge in edges for node in edge)},
        key=_dependency_sort_key,
    )
    return nodes, edges, projected_cycle_edges


def _module_dependency_graph(
    summary: Mapping,
    module_page_map: Mapping[str, str] | None,
    diagram_style: Mapping[str, Any] | None = None,
) -> _ModuleDependencyDiagram | None:
    nodes = _normalized_dependency_nodes(summary)
    edges = _normalized_dependency_edges(summary.get("edges", []) or [], nodes)
    if not edges:
        return None
    focal_module = str(summary.get("file") or "")
    cycle_edges = set(
        _normalized_dependency_edges(summary.get("cycle_edges", []) or [], nodes)
    )
    projection = str(summary.get("detail") or "module")
    if projection == "package":
        focal_link = _module_map_node_link(focal_module, module_page_map)
        links = {focal_module: focal_link} if focal_link else {}
    else:
        links = {
            str(node): link
            for node in nodes
            for link in [_module_map_node_link(str(node), module_page_map)]
            if link
        }
    if diagram_style is None:
        diagram_style = _generated_diagram_style(
            "module_dependency",
            file=summary.get("file"),
        )
    rendered = _render_module_dependency_projection(
        nodes=nodes,
        edges=edges,
        links=links,
        cycle_edges=cycle_edges,
        focal_module=focal_module,
        diagram_style=diagram_style,
        projection=projection,
        allow_edge_omission=True,
    )
    if rendered is not None:
        return rendered

    package_projection = _package_dependency_projection(summary, cycle_edges)
    if package_projection is not None:
        package_nodes, package_edges, package_cycle_edges = package_projection
        focal_link = _module_map_node_link(focal_module, module_page_map)
        package_links = {focal_module: focal_link} if focal_link else {}
        rendered = _render_module_dependency_projection(
            nodes=package_nodes,
            edges=package_edges,
            links=package_links,
            cycle_edges=package_cycle_edges,
            focal_module=focal_module,
            diagram_style=diagram_style,
            projection="package",
            allow_edge_omission=False,
        )
        if rendered is not None:
            return rendered

    return _ModuleDependencyDiagram(
        diagram=None,
        total_edges=len(edges),
        shown_edges=0,
        omitted_edges=len(edges),
        projection="none",
    )


def _module_dependency_cell(
    item: object, module_page_map: Mapping[str, str] | None
) -> str:
    if isinstance(item, Mapping):
        return f"`{_md_cell(item.get('package'))}` ({_md_cell(item.get('count'))})"
    return _module_link(str(item), module_page_map)


def _append_module_dependency_tables(
    lines: list[str],
    summary: Mapping,
    module_page_map: Mapping[str, str] | None,
) -> None:
    rows = [("Inbound", item) for item in summary.get("inbound", []) or []] + [
        ("Outbound", item) for item in summary.get("outbound", []) or []
    ]
    if rows:
        lines.extend(["### Internal neighbors", ""])
        lines.append("| Direction | Module |")
        lines.append("|---|---|")
        for direction, item in rows:
            lines.append(
                f"| {direction} | {_module_dependency_cell(item, module_page_map)} |"
            )
        lines.append("")

    external = summary.get("external", {}) or {}
    if external:
        lines.extend(["### External packages", ""])
        lines.append("| Language | Used packages | Undeclared packages |")
        lines.append("|---|---:|---:|")
        for language in sorted(external):
            data = external[language]
            lines.append(
                f"| {_md_cell(language)} | {_md_cell(data.get('used_count'))} | "
                f"{_md_cell(data.get('undeclared_count'))} |"
            )
        lines.append("")

    overflow = summary.get("overflow", {}) or {}
    if overflow.get("omitted_count"):
        if summary.get("detail") == "package":
            lines.append(
                f"> All {overflow.get('total_neighbor_count')} module neighbor(s) "
                "are summarized by package because the module-level view exceeds "
                f"the {overflow.get('node_limit')}-node limit."
            )
        else:
            lines.append(
                f"> Showing {overflow.get('node_limit')} local graph nodes; "
                f"{overflow.get('omitted_count')} neighbor(s) are summarized by "
                "package."
            )
        lines.append("")


def _generate_module_dependency_section(
    summary: Mapping | None,
    module_page_map: Mapping[str, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> list[str]:
    lines = [
        "## Local dependency map",
        "",
        "<!-- Auto-generated local dependency summary. Do not edit by hand. -->",
    ]
    if not summary:
        lines.extend(["*No internal module dependencies detected.*", ""])
        return lines

    if summary.get("type_dependencies") or summary.get("conditional_cycle"):
        lines.extend(["This graph shows full source coupling. Type dependencies can be erased; "
            "compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.", ""])
    if summary.get("preserved_cycles"):
        lines.extend(["### Preserved startup cycles", ""])
        for group in summary["preserved_cycles"]:
            lines.append("- " + " ⇄ ".join(_module_dependency_cell(node, module_page_map) for node in group))
        lines.append("")
    rendered = _module_dependency_graph(summary, module_page_map, diagram_style)
    if rendered and rendered.diagram:
        if summary.get("cycle_participation") and "==>" in rendered.diagram:
            lines.append(
                "<!-- Thick arrows mark a compiler-dependent startup cycle candidate. -->"
                if summary.get("conditional_cycle") else
                "<!-- Thick arrows (==>) mark edges inside an import cycle. -->"
            )
        lines.append(rendered.diagram)
        if rendered.projection == "package":
            lines.append("")
            if summary.get("detail") == "package":
                lines.append(
                    "> Module-level dependencies exceed the generated-diagram "
                    "limits, so the diagram and table below group them by top-level "
                    "package. Counts report the number of module neighbors in each "
                    "package."
                )
            else:
                lines.append(
                    "> Module-level visualization was collapsed to package "
                    "relationships to keep the diagram within the "
                    "generated-diagram limits. Complete inbound and outbound "
                    "dependencies remain in the tables below."
                )
        elif rendered.omitted_edges:
            lines.append("")
            lines.append(
                f"> Diagram shows {rendered.shown_edges} of "
                f"{rendered.total_edges} local dependency edges; "
                f"{rendered.omitted_edges} omitted to keep the visualization "
                "within the generated-diagram limits. Complete inbound and "
                "outbound dependencies remain in the tables below."
            )
    elif rendered:
        if summary.get("detail") == "package":
            lines.append(
                f"> Diagram shows 0 of {rendered.total_edges} package relationship "
                f"edges; {rendered.omitted_edges} omitted because its fixed nodes, "
                "links, or style exceed the generated-diagram limits. The grouped "
                "tables below retain every module neighbor count by top-level "
                "package."
            )
        else:
            lines.append(
                f"> Diagram shows 0 of {rendered.total_edges} local dependency "
                f"edges; {rendered.omitted_edges} omitted because its fixed nodes, "
                "links, or style exceed the generated-diagram limits. Complete "
                "inbound and outbound dependencies remain in the tables below."
            )
    else:
        lines.append("*No internal module dependencies detected.*")
    lines.append("")
    _append_module_dependency_tables(lines, summary, module_page_map)
    return lines


def _append_relationships_to_entity(
    lines: list[str],
    name: str,
    filepath: str,
    relationships: dict,
    *,
    relationship_summary: Mapping | None,
    module_page_map: Mapping[str, str] | None,
    diagram_style: Mapping[str, Any] | None,
) -> None:
    if relationship_summary is not None:
        lines.extend(
            _generate_entity_relationship_section(
                relationship_summary, module_page_map, diagram_style
            )
        )
        return

    rels = relationships.get((name, filepath), relationships.get(name, []))
    lines.append("## Relationships")
    lines.append("")
    if rels:
        for r in rels:
            page = r.get("module_page", r["module"])
            mod_link = f"[{r['module']}](../modules/{page}.md)"
            if r.get("function"):
                lines.append(f"- **{r['rel']}**: `{r['function']}()` in {mod_link}")
            else:
                lines.append(f"- **{r['rel']}**: {mod_link}")
    else:
        lines.append("*No cross-module references detected.*")
    lines.append("")


def _generate_haskell_entity_md(
    class_info: dict,
    filepath: str,
    relationships: dict,
    mod_page_name: str | None = None,
    *,
    relationship_summary: Mapping | None = None,
    module_page_map: Mapping[str, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> str:
    name = class_info["name"]
    line = class_info.get("line", "?")
    docstring = class_info.get("docstring", "")
    kind_label = _haskell_declaration_label(class_info.get("kind"))
    mod_name = (
        mod_page_name if mod_page_name is not None else _module_name_from_path(filepath)
    )

    lines = [
        f"# {name}",
        "",
        f"**Location:** `{filepath}:{line}`",
        f"**Kind:** `{kind_label}`",
        f"**Module:** [{mod_name}](../modules/{mod_name}.md)",
        "",
        "## Description",
        "",
    ]
    if docstring:
        lines.append(_sanitize_source_doc_markdown(docstring))
    else:
        lines.append(f"_Auto-generated from `{name}` in `{filepath}`._")
    lines.extend(
        [
            "",
            "## Declaration",
            "",
            "| Kind | Line | Module |",
            "|---|---:|---|",
            f"| {kind_label} | {line} | [{mod_name}](../modules/{mod_name}.md) |",
            "",
        ]
    )

    _append_relationships_to_entity(
        lines,
        name,
        filepath,
        relationships,
        relationship_summary=relationship_summary,
        module_page_map=module_page_map,
        diagram_style=diagram_style,
    )
    return "\n".join(lines)


def _append_import_section(
    lines: list[str], imports: list[dict], *, haskell: bool
) -> None:
    if not imports:
        return

    lines.append("## Imports")
    lines.append("")
    if haskell:
        lines.append("| Module | Qualified | Alias | Line |")
        lines.append("|---|---|---|---:|")
        for imp in sorted(
            imports,
            key=lambda item: (
                str(item.get("module", "")),
                _line_sort_value(item.get("line")),
                str(item.get("alias") or ""),
            ),
        ):
            lines.append(
                f"| `{_md_cell(imp.get('module'))}` | {_yes_no(imp.get('qualified'))} | "
                f"{_code_or_dash(imp.get('alias'))} | {_dash(imp.get('line'))} |"
            )
        lines.append("")
        return

    qualified = any("runtime" in imp or "type_only" in imp for imp in imports)
    grouped: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    unresolved: list[dict] = []
    for imp in imports:
        if not imp.get("module") and imp.get("resolution") == "unresolved":
            unresolved.append(imp)
            continue
        type_only = ("Declaration" if imp.get("type_only_declaration") else "Specifier") if imp.get("type_only") else "—"
        runtime = str(imp.get("runtime", "unclassified"))
        if runtime == "conditional":
            runtime = "compiler-dependent"
        grouped[imp["module"], type_only, runtime].append(imp["name"])

    lines.append("| Source | Symbols | Type-only | Runtime emission |" if qualified else "| Source | Symbols |")
    lines.append("|--------|---------|-----------|------------------|" if qualified else "|--------|---------|")
    for (module, type_only, runtime), names in sorted(grouped.items()):
        symbols = ", ".join(_table_inline_code(n) for n in names if n) or "—"
        phase = f" {type_only} | {runtime} |" if qualified else ""
        lines.append(f"| {_table_inline_code(module)} | {symbols} |{phase}")
    for imp in unresolved:
        reason = _md_cell(imp.get("reason"))
        location = f"line {_md_cell(imp.get('line'))}"
        scope = "; deferred" if imp.get("scope") == "deferred" else ""
        phase = " — | unclassified |" if qualified else ""
        lines.append(f"| Unresolved `{reason}` | — ({location}{scope}) |{phase}")
    lines.append("")


def _append_haskell_declarations(
    lines: list[str],
    declarations: list[dict],
    entity_page_map: Mapping | None,
    *,
    filepath: str | None = None,
    entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str] | None = None,
) -> None:
    if not declarations:
        return
    lines.append("## Declarations")
    lines.append("")
    lines.append("| Declaration | Kind | Line | Description |")
    lines.append("|---|---|---:|---|")
    seen_names: defaultdict[str, int] = defaultdict(int)
    for declaration in declarations:
        name = declaration["name"]
        seen_names[name] += 1
        page_name = _entity_page_from_maps(
            name,
            filepath,
            seen_names[name],
            entity_page_map,
            entity_occurrence_page_map,
        )
        entity_link = f"[{name}](../entities/{page_name}.md)"
        kind = _haskell_declaration_label(declaration.get("kind"))
        doc = _source_doc_first_line(declaration.get("docstring")) or "—"
        lines.append(
            f"| {entity_link} | {kind} | {_dash(declaration.get('line'))} | {doc} |"
        )
    lines.append("")


def _entity_page_from_maps(
    name: str,
    filepath: str | None,
    occurrence: int,
    entity_page_map: Mapping | None,
    entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str] | None = None,
) -> str:
    if filepath is not None and entity_occurrence_page_map is not None:
        page_name = entity_occurrence_page_map.get((name, filepath, occurrence))
        if page_name:
            return page_name
    return (entity_page_map or {}).get(name, _page_name_for_entity(name))


def _append_haskell_functions(lines: list[str], functions: list[dict]) -> None:
    if not functions:
        return
    lines.append("## Functions")
    lines.append("")
    lines.append("| Function | Kind | Signature | Line | Description |")
    lines.append("|---|---|---|---:|---|")
    for fn in functions:
        doc = _source_doc_first_line(fn.get("docstring")) or "—"
        lines.append(
            f"| `{fn['name']}` | {_haskell_function_label(fn.get('kind'))} | "
            f"{_code_or_dash(fn.get('signature'))} | {_dash(fn.get('line'))} | {doc} |"
        )
    lines.append("")


def _append_module_signals_section(lines: list[str], file_data: Mapping) -> None:
    if file_data.get("language") not in {"typescript", "javascript"}:
        return

    rows: list[tuple[str, str]] = []
    exports = [str(name) for name in file_data.get("exports", []) if str(name)]
    if exports:
        rows.append(("Exports", ", ".join(f"`{name}`" for name in exports)))

    constants = [
        str(constant.get("name"))
        for constant in file_data.get("constants", [])
        if isinstance(constant, Mapping) and constant.get("name")
    ]
    if constants:
        rows.append(("Constants", ", ".join(f"`{name}`" for name in constants)))

    module_calls = [
        f"`{_format_side_effect_call(call)}`"
        for call in file_data.get("module_calls", [])
        if isinstance(call, Mapping)
    ]
    if module_calls:
        rows.append(("Module calls", ", ".join(module_calls)))

    if not rows:
        return

    lines.append("## Module Signals")
    lines.append("")
    lines.append("| Signal | Values |")
    lines.append("|--------|--------|")
    for label, value in rows:
        lines.append(f"| {label} | {value} |")
    lines.append("")


def _entity_kind_label(class_info: Mapping) -> str:
    if class_info.get("model_kind") == "pydantic":
        return "Pydantic model"
    return {
        "class": "Class",
        "enum": "Enum",
        "interface": "Interface",
        "type_alias": "Type alias",
    }.get(str(class_info.get("kind") or "class"), "Class")


def _field_wire_name(attribute: Mapping) -> str:
    alias = attribute.get("alias")
    input_name = attribute.get("validation_alias") or alias
    output_name = attribute.get("serialization_alias") or alias
    if input_name and output_name and input_name != output_name:
        return f"input: {input_name}; output: {output_name}"
    if input_name or output_name:
        return str(input_name or output_name)
    for unknown in attribute.get("unknowns", []):
        if unknown.get("property") in {
            "alias",
            "validation_alias",
            "serialization_alias",
        }:
            return f"unknown ({unknown.get('expression', '?')})"
    return str(attribute.get("name") or "—")


def _field_default(attribute: Mapping) -> str:
    if attribute.get("value") not in (None, ""):
        return _table_inline_code(attribute["value"])
    if "default" in attribute:
        return _table_inline_code(attribute["default"])
    if attribute.get("default_factory"):
        return f"factory: {_table_inline_code(attribute['default_factory'])}"
    return "—"


def _field_constraints(attribute: Mapping) -> str:
    # Fresh extraction and canonical analysis storage can have different key order.
    parts = [
        f"{name}={value}"
        for name, value in sorted(attribute.get("constraints", {}).items())
    ]
    parts.extend(str(value) for value in attribute.get("annotated_metadata", []))
    parts.extend(
        f"{str(unknown.get('property')).split(':', 1)[-1]}=unknown "
        f"({unknown.get('expression', '?')})"
        for unknown in attribute.get("unknowns", [])
        if str(unknown.get("property", "")).startswith("constraint:")
    )
    return _table_text("; ".join(parts)) if parts else "—"


def _model_config_value(setting: Mapping) -> str:
    unknowns = setting.get("unknowns", [])
    if unknowns:
        expression = unknowns[0].get("expression", "?")
        return _table_inline_code(f"unknown ({expression})")
    return _table_inline_code(setting.get("value"))


def _append_model_contract_sections(lines: list[str], class_info: Mapping) -> None:
    model_config = class_info.get("model_config", [])
    if model_config:
        lines.extend(
            [
                "## Model Configuration",
                "",
                "| Setting | Value | Source |",
                "|---------|-------|--------|",
            ]
        )
        for setting in model_config:
            lines.append(
                f"| `{_table_text(setting.get('name'))}` | "
                f"{_model_config_value(setting)} | "
                f"{_table_text(setting.get('source'))} |"
            )
        lines.append("")

    validators = [
        (method, method.get("validator"))
        for method in class_info.get("methods", [])
        if method.get("validator")
    ]
    if validators:
        lines.extend(
            [
                "## Validators",
                "",
                "| Method | Scope | Fields | Mode | Options |",
                "|--------|-------|--------|------|---------|",
            ]
        )
        for method, validator in validators:
            fields = ", ".join(validator.get("fields", [])) or "—"
            options = "; ".join(
                f"{name}={value}"
                for name, value in validator.get("options", {}).items()
            )
            lines.append(
                f"| `{_table_text(method.get('name'))}` | "
                f"{_table_text(validator.get('kind'))} | {_table_text(fields)} | "
                f"{_table_text(validator.get('mode'))} | {_table_text(options)} |"
            )
        lines.append("")


def _append_attribute_contract(lines: list[str], class_info: Mapping) -> None:
    attributes = list(class_info.get("attributes", []))
    lines.extend(["## Attributes", ""])
    if not attributes:
        note = "*See the alias definition for its member types.*" if class_info.get("kind") == "type_alias" else "*No annotated attributes found.*"
        lines.extend([note, ""])
        return

    if class_info.get("kind") == "enum":
        lines.extend(
            [
                "| Name | Declared value | Description |",
                "|------|-------|-------------|",
            ]
        )
        for attribute in attributes:
            lines.append(
                f"| `{_table_text(attribute.get('name'))}` | "
                f"{_field_default(attribute)} | "
                f"{_table_text(attribute.get('description'))} |"
            )
        lines.append("")
        return

    if class_info.get("model_kind") == "typeddict":
        lines.extend(
            [
                "| Name | Type | Presence | Description |",
                "|------|------|----------|-------------|",
            ]
        )
        for attribute in attributes:
            required = attribute.get("required")
            presence = (
                "required"
                if required is True
                else "optional"
                if required is False
                else "unknown"
            )
            lines.append(
                f"| `{_table_text(attribute.get('name'))}` | "
                f"{_table_inline_code(attribute.get('type'))} | *{presence}* | "
                f"{_table_text(attribute.get('description'))} |"
            )
        lines.append("")
        return

    if any(isinstance(attribute.get("optional"), bool) for attribute in attributes):
        lines.extend(
            [
                "| Name | Type | Required | Default | Description |",
                "|------|------|----------|---------|-------------|",
            ]
        )
        for attribute in attributes:
            optional = attribute.get("optional")
            required = "No" if optional is True else "Yes" if optional is False else "—"
            lines.append(
                f"| `{_table_text(attribute.get('name'))}` | "
                f"{_table_inline_code(attribute.get('type'))} | {required} | "
                f"{_table_inline_code(attribute.get('default'))} | "
                f"{_table_text(attribute.get('description'))} |"
            )
        lines.append("")
        return

    enriched = class_info.get("model_kind") == "pydantic" or any(
        any(
            key in attribute
            for key in (
                "alias",
                "validation_alias",
                "serialization_alias",
                "constraints",
                "annotated_metadata",
            )
        )
        for attribute in attributes
    )
    if not enriched:
        lines.extend(
            [
                "| Name | Type | Default | Description |",
                "|------|------|---------|-------------|",
            ]
        )
        for attribute in attributes:
            default = (
                _table_inline_code(attribute["default"])
                if attribute.get("default")
                else "*required*"
            )
            lines.append(
                f"| `{_table_text(attribute.get('name'))}` | "
                f"{_table_inline_code(attribute.get('type'))} | {default} | "
                f"{_table_text(attribute.get('description'))} |"
            )
        lines.append("")
        return

    lines.extend(
        [
            "| Name | Type | Wire name | Required | Nullable | Default | "
            "Constraints | Examples | Description |",
            "|------|------|-----------|----------|----------|---------|"
            "-------------|-------------|----------|",
        ]
    )
    for attribute in attributes:
        required = "Yes" if attribute.get("required") else "No"
        nullable = "Yes" if attribute.get("nullable") else "No"
        example_values = list(attribute.get("examples", []))
        example_values.extend(
            f"unknown ({unknown.get('expression', '?')})"
            for unknown in attribute.get("unknowns", [])
            if unknown.get("property") == "examples"
        )
        examples = ", ".join(example_values)
        lines.append(
            f"| `{_table_text(attribute.get('name'))}` | "
            f"{_table_inline_code(attribute.get('type'))} | "
            f"{_table_inline_code(_field_wire_name(attribute))} | {required} | "
            f"{nullable} | {_field_default(attribute)} | "
            f"{_field_constraints(attribute)} | "
            f"{_table_text(examples)} | "
            f"{_table_text(attribute.get('description'))} |"
        )
    lines.append("")


def _builtin_entity_md(
    class_info: dict,
    filepath: str,
    relationships: dict,
    mod_page_name: str | None = None,
    *,
    relationship_summary: Mapping | None = None,
    module_page_map: Mapping[str, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> str:
    """The built-in markdown for a class entity."""
    if _is_haskell_filepath(filepath):
        return _generate_haskell_entity_md(
            class_info,
            filepath,
            relationships,
            mod_page_name,
            relationship_summary=relationship_summary,
            module_page_map=module_page_map,
            diagram_style=diagram_style,
        )

    name = class_info["name"]
    bases = class_info.get("bases", [])
    line = class_info.get("line", "?")
    docstring = class_info.get("docstring", "")
    decorators = class_info.get("decorators", [])
    methods = class_info.get("methods", [])
    mod_name = (
        mod_page_name if mod_page_name is not None else _module_name_from_path(filepath)
    )

    bases_str = ", ".join(_table_inline_code(b, table=False) for b in bases) if bases else "—"

    lines = [
        f"# {name}",
        "",
        f"**Location:** `{filepath}:{line}`",
        f"**Kind:** {_entity_kind_label(class_info)}",
        f"**Bases:** {bases_str}",
        f"**Module:** [{mod_name}](../modules/{mod_name}.md)",
    ]
    if class_info.get("target"):
        if class_info.get("kind") == "type_alias" and Path(filepath).suffix.lower() in {".ts", ".tsx", ".mts", ".cts"}:
            # Normalize before adding the fence separator. A preview ending in
            # CR must not merge with that separator and lose its own line break.
            target = normalize_markdown(str(class_info["target"]))
            fence = "`" * max(3, 1 + max((len(m[0]) for m in re.finditer(r"`+", target)), default=0))
            lines.extend(["**Target:**", "", f"{fence}typescript", target, fence])
        else:
            lines.append(f"**Target:** {_table_inline_code(class_info['target'])}")
    if class_info.get("target_truncated"):
        lines.append("**Definition truncated:** first 4,096 characters only; see source for the complete definition.")
    if class_info.get("type_params"):
        lines.append(f"**Type parameters:** {_table_inline_code(', '.join(class_info['type_params']), table=False)}")
    lines.append("")

    if decorators:
        lines.append(f"**Decorators:** {', '.join(f'`@{d}`' for d in decorators)}")
        lines.append("")

    # Description
    lines.append("## Description")
    lines.append("")
    if docstring:
        lines.append(_sanitize_source_doc_markdown(docstring))
    else:
        lines.append(f"_Auto-generated from `{name}` in `{filepath}`._")
    lines.append("")

    _append_model_contract_sections(lines, class_info)
    _append_attribute_contract(lines, class_info)

    # Methods
    lines.append("## Methods")
    lines.append("")
    if methods:
        include_lines = any(method.get("overloads") for method in methods)
        lines.append("| Method | Line | Signature | Decorators | Description |" if include_lines else "| Method | Signature | Decorators | Description |")
        lines.append("|--------|------|-----------|------------|-------------|" if include_lines else "|--------|-----------|------------|-------------|")
        for m in methods:
            sig = _format_signature(m)
            decs = (
                ", ".join(_table_inline_code(f"@{d}") for d in m.get("decorators", []))
                or "—"
            )
            doc = _source_doc_first_line(m.get("docstring")) or "—"
            async_tag = "*(async)* " if m.get("is_async") else ""
            source_line = f"{m.get('line', '?')} | " if include_lines else ""
            lines.append(
                f"| `{_table_text(m['name'])}` | {source_line}{async_tag}{_table_inline_code(sig)} | "
                f"{decs} | {_table_text(doc)} |"
            )
    else:
        lines.append("*See the alias definition for callable and member types.*" if class_info.get("kind") == "type_alias" else "*No declared methods.*")
    lines.append("")
    _append_declared_overloads(lines, methods, "Method")

    # Relationships
    _append_relationships_to_entity(
        lines,
        name,
        filepath,
        relationships,
        relationship_summary=relationship_summary,
        module_page_map=module_page_map,
        diagram_style=diagram_style,
    )

    return "\n".join(lines)


def _builtin_module_md(
    filepath: str,
    file_data: dict,
    entity_page_map: dict | None = None,
    *,
    module_dependency_map: Mapping | None = None,
    module_page_map: Mapping[str, str] | None = None,
    entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> str:
    """The built-in markdown for a module page."""
    is_haskell = _is_haskell_file_data(file_data)
    declared_haskell_module = _haskell_module_name(file_data)
    mod_name = _display_module_name(filepath, file_data)
    classes = file_data.get("classes", [])
    functions = file_data.get("functions", [])
    imports = file_data.get("imports", [])
    module_docstring = file_data.get("module_docstring", "")

    lines = [
        f"# {mod_name} Module",
        "",
        f"**Path:** `{filepath}`",
    ]
    if declared_haskell_module:
        lines.append(f"**Declared module:** `{declared_haskell_module}`")
    lines.append("")

    # Description
    lines.append("## Description")
    lines.append("")
    if module_docstring:
        lines.append(_sanitize_source_doc_markdown(module_docstring))
    else:
        lines.append(f"_Auto-generated from `{filepath}`._")
    lines.append("")

    _append_import_section(lines, imports, haskell=is_haskell)
    _append_module_signals_section(lines, file_data)

    if module_dependency_map is not None:
        lines.extend(
            _generate_module_dependency_section(
                module_dependency_map, module_page_map, diagram_style
            )
        )

    # Classes / declarations
    if is_haskell:
        _append_haskell_declarations(
            lines,
            classes,
            entity_page_map,
            filepath=filepath,
            entity_occurrence_page_map=entity_occurrence_page_map,
        )
    elif classes:
        lines.append("## Classes")
        lines.append("")
        include_kind = any(
            item.get("kind") not in (None, "", "class") for item in classes
        )
        if include_kind:
            lines.append("| Class | Kind | Line | Bases / Target | Description |")
            lines.append("|-------|------|------|----------------|-------------|")
        else:
            lines.append("| Class | Line | Bases | Description |")
            lines.append("|-------|------|-------|-------------|")
        seen_names: defaultdict[str, int] = defaultdict(int)
        for c in classes:
            seen_names[c["name"]] += 1
            page_name = _entity_page_from_maps(
                c["name"],
                filepath,
                seen_names[c["name"]],
                entity_page_map,
                entity_occurrence_page_map,
            )
            entity_link = f"[{c['name']}](../entities/{page_name}.md)"
            bases = ", ".join(_table_inline_code(base) for base in c.get("bases", []))
            bases = bases or _table_inline_code(c.get("target"))
            if c.get("target_truncated"):
                bases += " *(definition truncated; see source)*"
            doc = _source_doc_first_line(c.get("docstring")) or "—"
            if include_kind:
                lines.append(
                    f"| {entity_link} | {_entity_kind_label(c)} | "
                    f"{c.get('line', '?')} | {bases} | {_table_text(doc)} |"
                )
            else:
                lines.append(
                    f"| {entity_link} | {c.get('line', '?')} | {bases} | "
                    f"{_table_text(doc)} |"
                )
        lines.append("")

    # Functions
    if is_haskell:
        _append_haskell_functions(lines, functions)
    elif functions:
        lines.append("## Functions")
        lines.append("")
        include_lines = any(fn.get("overloads") for fn in functions)
        lines.append("| Function | Line | Signature | Decorators | Description |" if include_lines else "| Function | Signature | Decorators | Description |")
        lines.append("|----------|------|-----------|------------|-------------|" if include_lines else "|----------|-----------|------------|-------------|")
        for fn in functions:
            sig = _format_signature(fn)
            decs = (
                ", ".join(_table_inline_code(f"@{d}") for d in fn.get("decorators", []))
                or "—"
            )
            doc = _source_doc_first_line(fn.get("docstring")) or "—"
            async_tag = "*(async)* " if fn.get("is_async") else ""
            source_line = f"{fn.get('line', '?')} | " if include_lines else ""
            lines.append(
                f"| `{_table_text(fn['name'])}` | {source_line}{async_tag}{_table_inline_code(sig)} | "
                f"{decs} | {_table_text(doc)} |"
            )
        lines.append("")

    if not is_haskell:
        _append_declared_overloads(lines, functions, "Function")
    return "\n".join(lines)


def _flow_index_category(flow: dict) -> str:
    """Category for a flow index entry, derived from the id prefix when absent."""
    return flow.get("category") or flow["id"].split("-", 1)[0]


def _overview_target(count: int, heading: str) -> str:
    if count <= 0:
        return "No pages"
    anchor = heading.casefold().replace(" ", "-")
    return f"[Open section](#{anchor})"


def _overview_row(label: str, count: int, target: str) -> str:
    return f"| {label} | {count} | {target} |"


def _append_surface_overview(
    lines: list[str],
    *,
    entity_count: int,
    module_count: int,
    workflow_count: int,
    guide_count: int,
    flow_count: int,
    infrastructure_count: int,
    api_contracts_present: bool,
    architecture_count: int,
    log_present: bool,
) -> None:
    lines.extend(
        [
            "## Surface Overview",
            "",
            "| Surface | Count | Start here |",
            "|---|---:|---|",
            _overview_row(
                _SURFACE_LABELS[PageKind.ENTITIES],
                entity_count,
                _overview_target(entity_count, _SURFACE_LABELS[PageKind.ENTITIES]),
            ),
            _overview_row(
                _SURFACE_LABELS[PageKind.MODULES],
                module_count,
                _overview_target(module_count, _SURFACE_LABELS[PageKind.MODULES]),
            ),
            _overview_row(
                _SURFACE_LABELS[PageKind.WORKFLOWS],
                workflow_count,
                _overview_target(workflow_count, _SURFACE_LABELS[PageKind.WORKFLOWS]),
            ),
            _overview_row(
                _SURFACE_LABELS[PageKind.GUIDES],
                guide_count,
                _overview_target(guide_count, _SURFACE_LABELS[PageKind.GUIDES]),
            ),
            _overview_row(
                _INDEX_FLOW_LABEL,
                flow_count,
                _overview_target(flow_count, _INDEX_FLOW_LABEL),
            ),
            _overview_row(
                _SURFACE_LABELS[PageKind.INFRASTRUCTURE],
                infrastructure_count,
                _overview_target(
                    infrastructure_count, _SURFACE_LABELS[PageKind.INFRASTRUCTURE]
                ),
            ),
            _overview_row(
                _INDEX_API_CONTRACTS_LABEL,
                1 if api_contracts_present else 0,
                f"[Open contracts]({canonical_path(PageKind.API_CONTRACTS)})"
                if api_contracts_present
                else "No pages",
            ),
            _overview_row(
                "Dependency architecture",
                architecture_count,
                _overview_target(architecture_count, "Dependency Architecture"),
            ),
            _overview_row(
                _SURFACE_LABELS[PageKind.LOG],
                1 if log_present else 0,
                f"[Open log]({canonical_path(PageKind.LOG)})"
                if log_present
                else "No pages",
            ),
            "",
        ]
    )


_EMPTY_MAPPING: Mapping[Any, Any] = MappingProxyType({})


def _generate_entity_md(
    class_info: dict,
    filepath: str,
    relationships: dict,
    mod_page_name: str | None = None,
    *,
    relationship_summary: Mapping | None = None,
    module_page_map: Mapping[str, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> str:
    """Render a class entity page with the current pack's page renderer."""
    return render_with_pack(
        EntityPageRequest(
            entity=class_info,
            source_path=filepath,
            module_page=mod_page_name,
            relationships=relationships or _EMPTY_MAPPING,
            relationship_summary=relationship_summary or _EMPTY_MAPPING,
            module_pages=module_page_map or _EMPTY_MAPPING,
            diagram_style=diagram_style,
            _builtin=partial(
                _builtin_entity_md,
                class_info,
                filepath,
                relationships,
                mod_page_name,
                relationship_summary=relationship_summary,
                module_page_map=module_page_map,
                diagram_style=diagram_style,
            ),
        )
    )


def _generate_module_md(
    filepath: str,
    file_data: dict,
    entity_page_map: dict | None = None,
    *,
    module_dependency_map: Mapping | None = None,
    module_page_map: Mapping[str, str] | None = None,
    entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> str:
    """Render a module page with the current pack's page renderer."""
    return render_with_pack(
        ModulePageRequest(
            source_path=filepath,
            file_data=file_data,
            entity_pages=entity_page_map or _EMPTY_MAPPING,
            module_pages=module_page_map or _EMPTY_MAPPING,
            entity_occurrence_pages=entity_occurrence_page_map or _EMPTY_MAPPING,
            module_dependencies=module_dependency_map,
            diagram_style=diagram_style,
            _builtin=partial(
                _builtin_module_md,
                filepath,
                file_data,
                entity_page_map,
                module_dependency_map=module_dependency_map,
                module_page_map=module_page_map,
                entity_occurrence_page_map=entity_occurrence_page_map,
                diagram_style=diagram_style,
            ),
        )
    )


def _render_page(page_kind: PageKind, builtin: Callable[[], str], **inputs: Any) -> str:
    return render_with_pack(PageRequest(page_kind, inputs, builtin))


def _generate_index_md(
    entity_names: list[str],
    module_entries: list[dict],
    workflow_entries: list[dict] | None = None,
    guide_entries: list[dict] | None = None,
    infra_entries: list[dict] | None = None,
    flow_entries: list[dict] | None = None,
    architecture_entries: list[dict] | None = None,
    *,
    retired_entity_pages: list[str] | None = None,
    api_contracts_present: bool = False,
    log_present: bool = True,
) -> str:
    """Render the index page with the current pack's page renderer."""
    return _render_page(
        PageKind.INDEX,
        partial(
            _builtin_index_md,
            entity_names,
            module_entries,
            workflow_entries,
            guide_entries,
            infra_entries,
            flow_entries,
            architecture_entries,
            retired_entity_pages=retired_entity_pages,
            api_contracts_present=api_contracts_present,
            log_present=log_present,
        ),
        entity_names=entity_names,
        module_entries=module_entries,
        workflow_entries=workflow_entries,
        guide_entries=guide_entries,
        infra_entries=infra_entries,
        flow_entries=flow_entries,
        architecture_entries=architecture_entries,
        retired_entity_pages=retired_entity_pages,
        api_contracts_present=api_contracts_present,
        log_present=log_present,
    )


def _generate_workflow_md(
    name: str,
    wf: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> str:
    """Render a workflow page with the current pack's page renderer."""
    return _render_page(
        PageKind.WORKFLOWS,
        partial(_builtin_workflow_md, name, wf, module_page_map),
        name=name,
        workflow=wf,
        module_pages=module_page_map,
    )


def _generate_flow_md(
    flow: dict,
    module_page_map: Mapping[str, str] | None = None,
    *,
    data_flow: Mapping | None = None,
    diagram_style: Mapping[str, Any] | None = None,
    api_contract_operations: Sequence[Mapping[str, Any]] | None = None,
) -> str:
    """Render a flow page with the current pack's page renderer."""
    return _render_page(
        PageKind.FLOWS,
        partial(
            _builtin_flow_md,
            flow,
            module_page_map,
            data_flow=data_flow,
            diagram_style=diagram_style,
            api_contract_operations=api_contract_operations,
        ),
        flow=flow,
        module_pages=module_page_map,
        data_flow=data_flow,
        diagram_style=diagram_style,
        api_contract_operations=api_contract_operations,
    )


def _generate_dependencies_md(
    analysis: dict,
    module_page_map: Mapping[str, str] | None = None,
    *,
    detail: str = "auto",
    diagram_style: Mapping[str, Any] | None = None,
) -> str:
    """Render the dependencies page with the current pack's page renderer."""
    return _render_page(
        PageKind.DEPENDENCIES,
        partial(
            _builtin_dependencies_md,
            analysis,
            module_page_map,
            detail=detail,
            diagram_style=diagram_style,
        ),
        analysis=analysis,
        module_pages=module_page_map,
        detail=detail,
        diagram_style=diagram_style,
    )


def _generate_load_order_md(
    analysis: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> str:
    """Render the load-order page with the current pack's page renderer."""
    return _render_page(
        PageKind.LOAD_ORDER,
        partial(_builtin_load_order_md, analysis, module_page_map),
        analysis=analysis,
        module_pages=module_page_map,
    )


def _generate_infrastructure_md(
    filename: str,
    info: dict,
    module_links: Mapping[str, str] | set[str] | None = None,
    unsupported_sources: dict[str, dict[str, object]] | None = None,
    *,
    notes_placeholder: bool = True,
) -> str:
    """Render an infrastructure page with the current pack's page renderer."""
    return _render_page(
        PageKind.INFRASTRUCTURE,
        partial(
            _builtin_infrastructure_md,
            filename,
            info,
            module_links,
            unsupported_sources,
            notes_placeholder=notes_placeholder,
        ),
        source_path=filename,
        info=info,
        module_links=module_links,
        unsupported_sources=unsupported_sources,
    )


def _generate_api_contracts_md(
    contracts: Mapping[str, Any],
    *,
    module_page_map: Mapping[str, str] | None = None,
    entity_page_map: Mapping[Any, str] | None = None,
) -> str:
    """Render the API contracts page with the current pack's page renderer."""
    return _render_page(
        PageKind.API_CONTRACTS,
        partial(
            render_api_contracts_markdown,
            contracts,
            module_page_map=module_page_map,
            entity_page_map=entity_page_map,
        ),
        contracts=contracts,
        module_pages=module_page_map,
        entity_pages=entity_page_map,
    )


def _append_index_entities(lines: list[str], entity_names: list[str], retired_entity_pages: list[str] | None = None) -> None:
    if not entity_names and not retired_entity_pages:
        return
    lines.append(f"## {_SURFACE_LABELS[PageKind.ENTITIES]}")
    lines.append("")
    for name in sorted(entity_names):
        lines.append(f"- [{name}]({canonical_path(PageKind.ENTITIES, name)})")
    lines.append("")
    if retired_entity_pages:
        lines.extend(["### Retired source members", "", "Retained history; these declarations are absent from the selected source inventory.", ""])
        for path in sorted(retired_entity_pages):
            lines.append(f"- [{Path(path).stem}]({path})")
        lines.append("")


def _append_index_modules(lines: list[str], module_entries: list[dict]) -> None:
    if not module_entries:
        return
    lines.append(f"## {_SURFACE_LABELS[PageKind.MODULES]}")
    lines.append("")
    for entry in sorted(module_entries, key=lambda e: e["name"]):
        desc = _source_doc_first_paragraph(entry.get("docstring"))
        source_path = entry.get("path")
        suffix = f" - {desc}" if desc else f" - `{source_path}`" if source_path else ""
        path = canonical_path(PageKind.MODULES, entry["name"])
        lines.append(f"- [{entry['name']}]({path}){suffix}")
    lines.append("")


def _append_index_workflows(
    lines: list[str], workflow_entries: list[dict] | None
) -> None:
    if not workflow_entries:
        return
    lines.append(f"## {_SURFACE_LABELS[PageKind.WORKFLOWS]}")
    lines.append("")
    for wf in sorted(workflow_entries, key=lambda w: w["name"]):
        entry_point = wf.get("entry", "")
        path = canonical_path(PageKind.WORKFLOWS, wf["name"])
        lines.append(f"- [{wf['name']}]({path}) - entry: `{entry_point}`")
    lines.append("")


def _append_index_guides(lines: list[str], guide_entries: list[dict] | None) -> None:
    if not guide_entries:
        return
    lines.append(f"## {_SURFACE_LABELS[PageKind.GUIDES]}")
    lines.append("")
    for guide in sorted(guide_entries, key=lambda entry: entry["name"]):
        label = guide.get("label") or guide["name"]
        path = canonical_path(PageKind.GUIDES, guide["name"])
        lines.append(f"- [{label}]({path})")
    lines.append("")


def _append_index_entry_point_flows(
    lines: list[str], flow_entries: list[dict] | None
) -> None:
    """Append the grouped entry-point flow section to *lines* (in place).

    Tolerates minimal entries (``{"id"}``) so ``sync`` can re-index existing flow
    pages without re-running entry-point detection.
    """
    if not flow_entries:
        return
    lines.extend(
        [
            '<a id="entry-point-flows"></a>',
            '<a id="user-flows"></a>',
            f"## {GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING}",
            "",
        ]
    )
    for category in sorted({_flow_index_category(f) for f in flow_entries}):
        lines.append(f"**{category}**")
        lines.append("")
        for flow in sorted(
            (f for f in flow_entries if _flow_index_category(f) == category),
            key=lambda f: f["id"],
        ):
            entry = flow.get("entry", "")
            suffix = f" - entry: `{entry}`" if entry else ""
            path = canonical_path(PageKind.FLOWS, flow["id"])
            lines.append(f"- [{flow['id']}]({path}){suffix}")
        lines.append("")


def _append_index_infrastructure(
    lines: list[str], infra_entries: list[dict] | None
) -> None:
    if not infra_entries:
        return
    lines.append(f"## {_SURFACE_LABELS[PageKind.INFRASTRUCTURE]}")
    lines.append("")
    for entry in sorted(infra_entries, key=lambda e: e["name"]):
        label = entry.get("label") or entry["name"]
        desc = entry.get("type", "")
        suffix = f" - {desc}" if desc else ""
        path = canonical_path(PageKind.INFRASTRUCTURE, entry["name"])
        lines.append(f"- [{_infrastructure_label(label)}]({path}){suffix}")
    lines.append("")


def _append_index_api_contracts(
    lines: list[str], *, api_contracts_present: bool
) -> None:
    if not api_contracts_present:
        return
    lines.extend(
        [
            '<a id="http-api-contracts"></a>',
            '<a id="api-contracts"></a>',
            f"## {GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING}",
            "",
        ]
    )
    lines.append(
        f"- [Production HTTP API inventory]({canonical_path(PageKind.API_CONTRACTS)})"
    )
    lines.append("")


def _architecture_path(page: str) -> str:
    if page == PageKind.DEPENDENCIES.value:
        return canonical_path(PageKind.DEPENDENCIES)
    if page == PageKind.LOAD_ORDER.value:
        return canonical_path(PageKind.LOAD_ORDER)
    return f"{page}.md"


def _architecture_order(entry: dict) -> int:
    order = {
        PageKind.DEPENDENCIES.value: 0,
        PageKind.LOAD_ORDER.value: 1,
    }
    return order.get(entry.get("page", ""), 99)


def _append_index_architecture(
    lines: list[str], architecture_entries: list[dict] | None
) -> None:
    """Append the dependency architecture section linking top-level analysis pages.

    Keeps ``dependencies.md`` / ``load-order.md`` linked from the index so lint
    does not flag them as orphans. Omitted entirely when no such pages exist.
    """
    if not architecture_entries:
        return
    lines.append("## Dependency Architecture")
    lines.append("")
    for entry in sorted(
        architecture_entries,
        key=lambda e: (_architecture_order(e), e["page"]),
    ):
        lines.append(f"- [{entry['name']}]({_architecture_path(entry['page'])})")
    lines.append("")


def _append_index_log(lines: list[str], *, log_present: bool) -> None:
    if not log_present:
        return
    lines.append(f"## {_SURFACE_LABELS[PageKind.LOG]}")
    lines.append("")
    lines.append(f"- [Architectural log]({canonical_path(PageKind.LOG)})")
    lines.append("")


def _builtin_index_md(
    entity_names: list[str],
    module_entries: list[dict],
    workflow_entries: list[dict] | None = None,
    guide_entries: list[dict] | None = None,
    infra_entries: list[dict] | None = None,
    flow_entries: list[dict] | None = None,
    architecture_entries: list[dict] | None = None,
    *,
    retired_entity_pages: list[str] | None = None,
    api_contracts_present: bool = False,
    log_present: bool = True,
) -> str:
    """Generate the full index.md content."""
    workflow_entries = workflow_entries or []
    guide_entries = guide_entries or []
    infra_entries = infra_entries or []
    flow_entries = flow_entries or []
    architecture_entries = architecture_entries or []
    lines = [
        "# LLM Wiki Index",
        "",
        (
            GENERATED_INDEX_INTRO_WITH_GUIDES
            if guide_entries
            else GENERATED_INDEX_INTRO_WITHOUT_GUIDES
        ),
        "",
    ]

    _append_surface_overview(
        lines,
        entity_count=len(entity_names) + len(retired_entity_pages or []),
        module_count=len(module_entries),
        workflow_count=len(workflow_entries),
        guide_count=len(guide_entries),
        flow_count=len(flow_entries),
        infrastructure_count=len(infra_entries),
        api_contracts_present=api_contracts_present,
        architecture_count=len(architecture_entries),
        log_present=log_present,
    )
    _append_index_entities(lines, entity_names, retired_entity_pages)
    _append_index_modules(lines, module_entries)
    _append_index_workflows(lines, workflow_entries)
    _append_index_guides(lines, guide_entries)
    _append_index_entry_point_flows(lines, flow_entries)
    _append_index_infrastructure(lines, infra_entries)
    _append_index_api_contracts(lines, api_contracts_present=api_contracts_present)
    _append_index_architecture(lines, architecture_entries)
    _append_index_log(lines, log_present=log_present)

    return "\n".join(lines)


def _workflow_module_refs(
    wf: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> list[tuple[str, str]]:
    """Return ``(label, page_stem)`` pairs for workflow module links."""
    page_map = module_page_map or {}
    paths = wf.get("modules_touched_paths") or []
    if paths:
        refs = []
        for path in paths:
            page = page_map.get(path, _module_name_from_path(path))
            refs.append((page, page))
        return sorted(set(refs), key=lambda item: item[0])

    return [(m, m) for m in wf.get("modules_touched", [])]


def _builtin_workflow_md(
    name: str,
    wf: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> str:
    """Generate a workflow page from call-graph data."""
    entry = wf["entry"]
    modules = _workflow_module_refs(wf, module_page_map)
    chain = wf.get("chain", [])
    if wf.get("call_sites"):
        chain = [
            f"{(module_page_map or {}).get(site['file'], _module_name_from_path(site['file']))}.{site['symbol']}"
            for site in wf["call_sites"]
        ]
    docstring = wf.get("docstring", "")

    lines = [
        f"# {name}",
        "",
        f"**Entry point:** `{entry}`",
        f"**Modules involved:** {', '.join(f'[{label}](../modules/{page}.md)' for label, page in modules)}",
        "",
    ]

    if docstring:
        lines.append(f"> {_sanitize_source_doc_markdown(docstring)}")
        lines.append("")

    lines.append("## Sequence")
    lines.append("")
    lines.append(
        "<!-- Auto-generated static call-chain projection. Reviewed runtime "
        "ordering, branching, and side effects belong in Behavior. -->"
    )
    if chain:
        for i, step in enumerate(chain, 1):
            lines.append(f"{i}. `{step}`")
    else:
        lines.append("*No call-chain steps were detected by static analysis.*")
    lines.append("")

    lines.append("## Touches")
    lines.append("")
    for label, page in modules:
        lines.append(f"- [{label}](../modules/{page}.md)")
    lines.append("")

    lines.append("## Behavior")
    lines.append("")
    lines.append(
        f"This workflow starts at `{entry}`. The generated sequence is a bounded "
        "static projection; runtime ordering, branching, and side effects require "
        "source-level confirmation."
    )
    lines.append("")

    return "\n".join(lines)


def _flow_module_refs(
    flow: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> list[tuple[str, str]]:
    """Return sorted ``(label, page_stem)`` pairs for a flow's touched modules."""
    page_map = module_page_map or {}
    refs = [
        (
            page_map.get(path, _module_name_from_path(path)),
            page_map.get(path, _module_name_from_path(path)),
        )
        for path in flow.get("modules_touched", [])
    ]
    return sorted(set(refs), key=lambda item: item[0])


def _flow_related_module_refs(
    flow: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> list[tuple[str, str]]:
    """Return sorted module links for process-related internal imports."""
    page_map = module_page_map or {}
    refs = [
        (
            page_map.get(path, _module_name_from_path(path)),
            page_map.get(path, _module_name_from_path(path)),
        )
        for path in flow.get("related_modules", [])
    ]
    return sorted(set(refs), key=lambda item: item[0])


def _flow_module_link(ref: tuple[str, str]) -> str:
    label, page = ref
    return f"[{label}](../modules/{page}.md)"


def _append_flow_module_summary(
    lines: list[str], label: str, refs: list[tuple[str, str]]
) -> None:
    """Render compact flow metadata and retain a complete linked list when long."""
    if not refs:
        return
    links = [_flow_module_link(ref) for ref in refs]
    prefix = f"**{label}:** "
    joined = ", ".join(links)
    if len(prefix) + len(joined) <= _FLOW_MODULE_HEADER_CHAR_LIMIT:
        lines.append(prefix + joined)
        return

    preview: list[str] = []
    for link in links[:_FLOW_MODULE_PREVIEW_LIMIT]:
        candidate = [*preview, link]
        remaining = len(links) - len(candidate)
        suffix = f", and {remaining} more" if remaining else ""
        if (
            len(prefix) + len(", ".join(candidate)) + len(suffix)
            > _FLOW_MODULE_HEADER_CHAR_LIMIT
        ):
            break
        preview = candidate

    if preview:
        remaining = len(links) - len(preview)
        suffix = f", and {remaining} more" if remaining else ""
        lines.append(prefix + ", ".join(preview) + suffix)
    else:
        noun = "module" if len(links) == 1 else "modules"
        lines.append(f"{prefix}{len(links)} {noun}; complete list below.")

    lines.extend(["", f"**Complete {label.casefold()}:**", ""])
    lines.extend(f"- {link}" for link in links)


def _compact_flow_target(expression: str, fallback: str) -> str:
    """Elide receiver arguments using syntax alone, without inferring a type."""
    if "(" not in expression and "[" not in expression:
        return expression
    # Expressions come from source or legacy inventories. Bound parser work and
    # walk only the receiver spine, never argument subtrees or application code.
    if len(expression) > 8192:
        return fallback
    try:
        node = ast.parse(expression, mode="eval").body
    except (SyntaxError, ValueError, RecursionError):
        return fallback
    suffixes: list[str] = []
    for _ in range(32):
        if isinstance(node, ast.Name):
            return node.id + "".join(reversed(suffixes))
        if isinstance(node, ast.Attribute):
            suffixes.append("." + node.attr)
            node = node.value
        elif isinstance(node, ast.Call):
            suffixes.append("(…)" if node.args or node.keywords else "()")
            node = node.func
        elif isinstance(node, ast.Subscript):
            suffixes.append("[…]")
            node = node.value
        else:
            break
    return "(…)" + "".join(reversed(suffixes)) if suffixes else fallback


def _flow_display_label(label: str, *, limit: int, context: str = "") -> str:
    """Reserve the end of a callable and its disambiguator before Mermaid caps."""

    def clip(text: str, budget: int) -> str:
        if len(text) <= budget:
            return text
        head = (budget - 1) // 2
        return text[:head] + "…" + text[-(budget - head - 1) :]

    label = _normalize_display_text(label, replacements="#;%", limit=None)
    if label == "end":
        label = "(end)"
    suffix = ""
    if context:
        context = _normalize_display_text(context, replacements="#;%", limit=None)
        suffix = f" ({clip(context, limit // 3)})"
    return clip(label, limit - len(suffix)) + suffix


def _flow_actors(flow: dict) -> list[tuple[str, str]]:
    """Return stable participant identities and unambiguous display labels."""
    actors: list[str] = []
    descriptions: dict[str, tuple[str, str]] = {}
    scopes: dict[int, dict] = {}
    identities_by_label: dict[str, set[str]] = defaultdict(set)
    # Leave room for data-flow step numbers and compact call parentheses.
    limit = _DISPLAY_LABEL_LIMIT - max(3, len(str(len(flow.get("steps", [])))) + 2)
    for step in flow.get("steps", []):
        depth = step["depth"]
        symbol = step["symbol"]
        if step["kind"] in {"external", "unresolved"}:
            edge = step.get("edge", {})
            caller = edge.get("from") or scopes.get(depth - 1, {})
            label = edge.get("name") or symbol
            identity = json.dumps(
                [step["kind"], caller.get("file"), caller.get("symbol"), label]
            )
            context = f"{caller.get('file') or '?'}:{caller.get('symbol') or '?'}"
            if identity not in descriptions:
                label = _compact_flow_target(label, symbol)
        else:
            label = symbol
            identity = json.dumps(["internal", step.get("file"), symbol])
            context = step.get("file") or "?"
        actors.append(identity)
        if identity not in descriptions:
            descriptions[identity] = (label, context)
            identities_by_label[_flow_display_label(label, limit=limit)].add(identity)
        scopes[depth] = step
        for deeper in [known for known in scopes if known > depth]:
            del scopes[deeper]
    labels: dict[str, str] = {}
    used: set[str] = set()
    ordinals: dict[str, int] = defaultdict(int)
    for identity, (label, context) in sorted(descriptions.items()):
        display = _flow_display_label(label, limit=limit)
        if len(identities_by_label[display]) > 1:
            display = _flow_display_label(label, limit=limit, context=context)
        candidate = display
        while candidate in used:
            ordinals[display] += 1
            candidate = _flow_display_label(
                label, limit=limit, context=f"{context}, {ordinals[display]}"
            )
        used.add(candidate)
        labels[identity] = candidate
    return [(identity, labels[identity]) for identity in actors]


def _flow_interactions(flow: dict) -> list[dict]:
    """Convert depth-tagged flow steps into caller→callee sequence interactions.

    Reconstructs each step's caller from the most recent shallower step so the
    nested call tree renders as an ordered sequence. External and unresolved
    calls are marked ``dashed``.
    """
    interactions: list[dict] = []
    stack: dict[int, tuple[str, str]] = {}
    for step, actor in zip(flow.get("steps", []), _flow_actors(flow)):
        depth = step["depth"]
        if depth == 0:
            stack = {0: actor}
            continue
        caller = stack.get(depth - 1, ("?", "?"))
        interactions.append(
            {
                "from": caller[0],
                "to": actor[0],
                "from_label": caller[1],
                "to_label": actor[1],
                "label": actor[1],
                "dashed": step["kind"] in ("external", "unresolved"),
            }
        )
        stack[depth] = actor
        for deeper in [d for d in stack if d > depth]:
            del stack[deeper]
    return interactions


def _flow_overview_interactions(flow: Mapping, interactions: list[dict]) -> list[dict]:
    """Enrich boundary messages from captured arguments; retain actor identities."""
    result = []
    for step, interaction in zip((step for step in flow.get("steps", []) if step["depth"] > 0), interactions):
        display = dict(interaction)
        edge = step.get("edge") or {}
        args, kwargs = edge.get("args", []), edge.get("kwargs", [])
        if (interaction.get("dashed") and (args or kwargs)
                and isinstance(args, (list, tuple)) and isinstance(kwargs, (list, tuple))
                and all(isinstance(arg, Mapping) for arg in (*args, *kwargs))):
            arguments = _call_args(edge)
            candidate = f"{interaction['label']}({', '.join(arguments)})"
            if len(candidate) > _DISPLAY_LABEL_LIMIT:
                candidate = f"{interaction['label']}(…)"
            display["label"] = _flow_display_label(candidate, limit=_DISPLAY_LABEL_LIMIT)
        result.append(display)
    return result


def _append_overview_disclosure(lines: list[str], overview: FlowOverview, page_map: Mapping) -> None:
    counts = overview.counts
    external, unresolved = counts["boundaries"]["external"], counts["boundaries"]["unresolved"]
    lines.extend(["", f"> Captured boundary calls: external {external['displayed']} of {external['captured']} "
        f"({external['omitted']} omitted); unresolved {unresolved['displayed']} of {unresolved['captured']} "
        f"({unresolved['omitted']} omitted). These counts cover the captured static trace."])
    gaps = counts["parent_gaps"]
    if gaps["unknown"] or gaps["conflicting"] or counts["conflicting_targets"] or counts["unknown_kinds"]:
        lines.append(f"> Qualified display omissions: unknown parents {gaps['unknown']}; "
            f"conflicting parents {gaps['conflicting']}; conflicting targets {counts['conflicting_targets']}; "
            f"unknown call kinds {counts['unknown_kinds']}. No replacement caller or target is inferred.")
    groups = overview.omission_groups
    if groups:
        lines.extend(["", "Omitted captured detail, grouped by actual caller occurrence and target module:", "",
            "| Caller | Parent step | Target module | Kind | Omitted interactions |",
            "| --- | --- | --- | --- | --- |"])
        for group in groups[:8]:
            caller = group["caller"]
            owner = f"{caller.get('file') or '?'}:{caller.get('symbol') or '?'}"
            target = group["target_module"]
            module = _md_cell(target)
            if target:
                stem = page_map.get(target, _module_name_from_path(target))
                module = f"[{_md_cell(target)}](../modules/{stem}.md)"
            lines.append(f"| `{_md_cell(owner)}` | {_md_cell(group['parent_step_index'])} | {module} | "
                         f"{_md_cell(group['kind'])} | {group['count']} |")
        if len(groups) > 8:
            lines.append(f"> Omission summary shows 8 of {len(groups)} groups; {len(groups) - 8} further groups "
                         "are not expanded here. Counts above include all omitted interactions.")
    if overview.upstream_coverage is not None:
        steps = overview.upstream_coverage.get("steps", {})
        if all(key in steps for key in ("observed", "emitted", "omitted", "depth_limit")):
            lines.extend(["", f"> Underlying static traversal: {steps['emitted']} of {steps['observed']} steps "
                f"emitted; {steps['omitted']} omitted under recorded bounds "
                f"(step limit {steps.get('limit')}, depth limit {steps['depth_limit']}). "
                "These are separate from presentation omissions."])
    lines.append("> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.")


def _flow_data_display(flow: dict, data_flow: Mapping) -> dict:
    """Apply the same labels to display copies without changing analysis data."""
    labels = {index: actor[1] for index, actor in enumerate(_flow_actors(flow), 1)}
    targets = {
        index: step.get("edge", {}).get("name") or step.get("symbol")
        for index, step in enumerate(flow.get("steps", []), 1)
    }
    transfers = []
    for transfer in data_flow.get("transfers", []):
        target_index = transfer.get("to_step")
        label = labels.get(target_index, transfer.get("to"))
        display = {
            **transfer,
            "from": labels.get(transfer.get("from_step"), transfer.get("from")),
            "to": label,
        }
        call = str(transfer.get("call") or "")
        target = targets.get(target_index)
        if label and call and (len(call) > _DISPLAY_LABEL_LIMIT or label != target):
            arguments = (
                call[len(target) :] if target and call.startswith(target + "(") else ""
            )
            candidate = label + (arguments or "(…)")
            if len(candidate) > _DISPLAY_LABEL_LIMIT:
                candidate = label + "(…)"
            display["call_label"] = candidate
        transfers.append(display)
    return {
        **data_flow,
        "steps": [
            {**step, "symbol": labels.get(step.get("index"), step.get("symbol"))}
            for step in data_flow.get("steps", [])
        ],
        "transfers": transfers,
    }


_FLOW_SEQUENCE_INTERACTION_LIMIT = 30


def _bounded_sequence_diagram(
    interactions: list[dict],
) -> _BoundedGeneratedDiagram:
    total = len(interactions)
    selected: list[dict] = []
    bounded_diagram: str | None = None
    for interaction in interactions[:_FLOW_SEQUENCE_INTERACTION_LIMIT]:
        candidate = [*selected, interaction]
        diagram = sequence_diagram(candidate)
        participants = {
            actor
            for item in candidate
            for actor in (item["from"], item["to"])
        }
        if not _generated_diagram_fits(diagram, node_count=len(participants)):
            break
        selected = candidate
        bounded_diagram = diagram
    shown = len(selected)
    return _BoundedGeneratedDiagram(
        bounded_diagram,
        total,
        shown,
        total - shown,
    )


def _md_cell(value: object) -> str:
    return str(value).replace("|", "\\|") if value not in (None, "") else "-"


def _effect_label(effect: Mapping) -> str:
    label = (
        effect.get("name")
        or effect.get("value")
        or effect.get("target")
        or effect.get("annotation")
        or effect.get("kind")
        or "?"
    )
    if effect.get("type"):
        label = f"{label}: {effect['type']}"
    return str(label)


def _effects_cell(effects: list[Mapping]) -> str:
    if not effects:
        return "-"
    return ", ".join(f"`{_md_cell(_effect_label(effect))}`" for effect in effects)


def _bounded_data_flow_diagram(
    data_flow: Mapping,
    module_page_map: Mapping[str, str] | None,
    diagram_style: Mapping[str, Any] | None,
) -> _BoundedGeneratedDiagram:
    """Keep all step nodes and the longest fitting transfer/boundary prefixes."""
    steps = list(data_flow.get("steps", []) or [])
    transfers = list(data_flow.get("transfers", []) or [])
    boundaries = list(data_flow.get("boundaries", []) or [])
    total = len(transfers) + len(boundaries)

    def render(
        shown_transfers: list[object],
        shown_boundaries: list[object],
    ) -> str:
        projection = dict(data_flow)
        projection["steps"] = steps
        projection["transfers"] = shown_transfers
        projection["boundaries"] = shown_boundaries
        return data_flow_diagram(
            projection,
            module_page_map,
            style=diagram_style,
        )

    selected_transfers: list[object] = []
    selected_boundaries: list[object] = []
    bounded_diagram = render(selected_transfers, selected_boundaries)
    if not _generated_diagram_fits(
        bounded_diagram,
        node_count=_rendered_flowchart_node_count(bounded_diagram),
    ):
        return _BoundedGeneratedDiagram(None, total, 0, total)

    for transfer in transfers:
        candidate = [*selected_transfers, transfer]
        diagram = render(candidate, selected_boundaries)
        if not _generated_diagram_fits(
            diagram,
            node_count=_rendered_flowchart_node_count(diagram),
        ):
            break
        selected_transfers = candidate
        bounded_diagram = diagram

    for boundary in boundaries:
        candidate = [*selected_boundaries, boundary]
        diagram = render(selected_transfers, candidate)
        if not _generated_diagram_fits(
            diagram,
            node_count=_rendered_flowchart_node_count(diagram),
        ):
            break
        selected_boundaries = candidate
        bounded_diagram = diagram

    shown = len(selected_transfers) + len(selected_boundaries)
    return _BoundedGeneratedDiagram(
        bounded_diagram,
        total,
        shown,
        total - shown,
    )


def _flow_analysis_limitations(data_flow: Mapping) -> list[str]:
    analysis = data_flow.get("analysis")
    limitations = set(analysis.get("limitations", [])) if isinstance(analysis, Mapping) else {
        "upstream-callable-effect-coverage-unavailable"
    }
    for record in (data_flow.get("coverage", {}) or {}).values():
        if isinstance(record, Mapping):
            limitations.update(reason for reason in record.get("limitations", [])
                               if isinstance(reason, str) and reason.startswith("upstream-"))
    return sorted(limitations)


def _append_flow_analysis_coverage(lines: list[str], data_flow: Mapping) -> bool:
    raw_analysis = data_flow.get("analysis")
    analysis = raw_analysis if isinstance(raw_analysis, Mapping) else {}
    state = analysis.get("state")
    if not isinstance(state, str):
        state = "unknown"
    limitations = _flow_analysis_limitations(data_flow)
    labels = {
        "evaluated": "Effect analysis evaluated",
        "partial": "Effect analysis partially available",
        "unavailable": "Effect analysis unavailable",
        "not_applicable": "No source-callable effect analysis in this trace",
    }
    lines.extend(["", "### Analysis coverage", "",
        f"**{labels.get(state, 'Analysis coverage metadata unavailable')}.** "
        "Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.", ""])
    if isinstance(analysis.get("effects"), Mapping):
        counts = analysis["effects"]
        lines.extend([f"Source steps: {analysis.get('source_steps', 0)}; effect analysis evaluated: "
            f"{counts.get('evaluated', 0)}, partial: {counts.get('partial', 0)}, "
            f"unavailable: {counts.get('unavailable', 0)}. Counts include steps omitted from the displayed trace.", ""])
    collector_counts = analysis.get("collector_observations")
    if isinstance(collector_counts, Mapping):
        known_steps = (analysis.get("collector_totals", {}) or {}).get("available", 0)
        lines.extend([f"Collector observations for {known_steps} source steps with known totals: "
            f"observed: {collector_counts.get('observed', 0)}, emitted: {collector_counts.get('emitted', 0)}, "
            f"omitted: {collector_counts.get('omitted', 0)}. Unavailable totals are excluded.", ""])
    messages = {
        "upstream-callable-record-unavailable": "Callable record unavailable for one or more source steps; those steps have no represented callable body.",
        "upstream-effect-observations-unavailable": "Effect observations unavailable for one or more represented callables.",
        "upstream-effect-collector-totals-may-be-unavailable": "Effect collector totals unavailable; observed counts cover captured records only.",
        "upstream-effect-collector-limit-reached": "Effect collector omitted observations before flow assembly; displayed effects are partial.",
        "upstream-callable-effect-coverage-unavailable": "Callable/effect coverage metadata unavailable in this legacy projection.",
        "upstream-flow-depth-limit-reached": "Flow depth limit reached; deeper source observations are unavailable.",
    }
    for reason in limitations:
        lines.append("- " + messages.get(reason, str(_table_inline_code(reason, table=False))))
    if limitations:
        lines.extend(["", "| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |", "|---|---|---|---|---:|---:|---:|"])
        for step in data_flow.get("steps", []):
            coverage = step.get("analysis", {}) or {}
            counts = coverage.get("collector_counts", {}) or {}
            lines.append("| " + " | ".join(_table_inline_code(value) for value in (
                step.get("symbol"), coverage.get("callable_record", "unknown"),
                coverage.get("effect_analysis", "unknown"), coverage.get("collector_totals", "unknown"),
                counts.get("observed"), counts.get("emitted"), counts.get("omitted"))) + " |")
        lines.append("")
    return bool(limitations) or state not in {"evaluated", "not_applicable"}


def _generate_data_flow_section(
    data_flow: Mapping,
    module_page_map: Mapping[str, str] | None = None,
    diagram_style: Mapping[str, Any] | None = None,
) -> list[str]:
    rendered = _bounded_data_flow_diagram(
        data_flow, module_page_map, diagram_style
    )
    lines = [
        "## Data flow",
        "",
        "<!-- Auto-generated static analysis. Treat values and boundaries as "
        "best-effort hints, not runtime proof. -->",
    ]
    coverage_limited = _append_flow_analysis_coverage(lines, data_flow)
    if rendered.diagram:
        lines.append(rendered.diagram)
        if rendered.omitted_items:
            lines.extend(
                [
                    "",
                    f"> Data-flow diagram shows {rendered.shown_items} of "
                    f"{rendered.total_items} transfer and boundary relationships; "
                    f"{rendered.omitted_items} omitted to keep the visualization "
                    "within the generated-diagram limits. Complete step, call, "
                    "boundary, and gap data remain in the tables below.",
                ]
            )
    else:
        step_count = len(list(data_flow.get("steps", []) or []))
        lines.append(
            f"> Data-flow diagram shows 0 of {step_count} step nodes "
            f"({step_count} omitted) and 0 of {rendered.total_items} transfer "
            f"and boundary relationships ({rendered.omitted_items} omitted) "
            "because its fixed step nodes, links, or style exceed the "
            "generated-diagram limits. Complete step, call, boundary, and gap "
            "data remain in the tables below."
        )
    lines.extend(
        [
            "",
            "### Step data",
            "",
            "| Step | Inputs | Reads | Writes | Returns |",
            "|---|---|---|---|---|",
        ]
    )
    for step in data_flow.get("steps", []):
        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{_md_cell(step.get('symbol'))}`",
                    _effects_cell(step.get("inputs", [])),
                    _effects_cell(step.get("reads", [])),
                    _effects_cell(step.get("writes", [])),
                    _effects_cell(step.get("returns", [])),
                ]
            )
            + " |"
        )
    lines.extend(["", "### Call data", ""])
    transfers = data_flow.get("transfers", [])
    if transfers:
        lines.extend(["| From | To | Line | Call |", "|---|---|---:|---|"])
        for transfer in transfers:
            lines.append(
                "| "
                + " | ".join(
                    [
                        _md_cell(transfer.get("from")),
                        _md_cell(transfer.get("to")),
                        _md_cell(transfer.get("line")),
                        f"`{_md_cell(transfer.get('call'))}`",
                    ]
                )
                + " |"
            )
    else:
        lines.append("*No call data transfers detected.*")
    lines.extend(["", "### Boundary effects", ""])
    boundaries = data_flow.get("boundaries", [])
    if boundaries:
        lines.extend(["| Kind | Target | Step | Line |", "|---|---|---|---:|"])
        for boundary in boundaries:
            lines.append(
                "| "
                + " | ".join(
                    [
                        _md_cell(boundary.get("kind")),
                        f"`{_md_cell(boundary.get('target'))}`",
                        f"`{_md_cell(boundary.get('step'))}`",
                        _md_cell(boundary.get("line")),
                    ]
                )
                + " |"
            )
    else:
        lines.append("*No boundary-effect observations were captured in this static trace.*")
    lines.extend(["", "### Static analysis gaps", ""])
    gaps = data_flow.get("gaps", [])
    if gaps:
        lines.extend(["| Kind | Step | Target | Line |", "|---|---|---|---:|"])
        for gap in gaps:
            lines.append(
                "| "
                + " | ".join(
                    [
                        _md_cell(gap.get("kind")),
                        f"`{_md_cell(gap.get('step'))}`",
                        f"`{_md_cell(gap.get('target'))}`",
                        _md_cell(gap.get("line")),
                    ]
                )
                + " |"
            )
    else:
        lines.append("*No additional call-resolution gaps were captured; analysis coverage limitations above apply.*"
                     if coverage_limited else "*No static call-resolution gaps detected in the captured trace.*")
    lines.append("")
    return lines


def _builtin_flow_md(
    flow: dict,
    module_page_map: Mapping[str, str] | None = None,
    *,
    data_flow: Mapping | None = None,
    diagram_style: Mapping[str, Any] | None = None,
    api_contract_operations: Sequence[Mapping[str, Any]] | None = None,
) -> str:
    """Generate a user-flow page with a Mermaid sequence diagram from *flow*."""
    entry = flow["entry"]
    page_map = module_page_map or {}
    interactions = _flow_interactions(flow)
    overview = select_flow_overview(flow, _flow_overview_interactions(flow, interactions),
                                    limit=_FLOW_SEQUENCE_INTERACTION_LIMIT)
    modules = _flow_module_refs(flow, page_map)
    related_modules = _flow_related_module_refs(flow, page_map)

    lines = [
        f"# {entry['label']}",
        "",
        f"**Entry point:** `{entry['symbol']}` (`{entry['category']}`)",
    ]
    if entry.get("file"):
        stem = page_map.get(entry["file"], _module_name_from_path(entry["file"]))
        lines.append(f"**Source:** [{stem}](../modules/{stem}.md)")
    _append_flow_module_summary(lines, "Modules touched", modules)
    if modules and related_modules:
        lines.append("")
    _append_flow_module_summary(lines, "Related modules", related_modules)
    lines.append("")

    lines.append("## Call sequence")
    lines.append("")
    lines.append("> Static overview in presentation order, not runtime execution order. "
                 "Arrows retain captured callers; representative internal continuations "
                 "and boundary examples precede repeated helper detail.")
    lines.append("")
    lines.append(
        "<!-- Auto-generated from static call edges. Dashed arrows are external "
        "or unresolved calls. Reviewed runtime conditions and side effects belong "
        "in Behavior. -->"
    )
    if interactions:
        rendered_sequence = _bounded_sequence_diagram([dict(item) for item in overview.interactions])
        overview = trim_flow_overview(overview, rendered_sequence.shown_items)
        counts = overview.counts
        if rendered_sequence.diagram:
            lines.append(rendered_sequence.diagram)
        else:
            lines.append(f"> Call sequence diagram shows 0 of {counts['captured']} interactions; "
                f"{counts['omitted']} omitted because coherent participants are unavailable or "
                "exceed the generated-diagram limits.")
        if rendered_sequence.diagram:
            lines.extend(["", f"> Call sequence diagram shows {counts['displayed']} of "
                f"{counts['captured']} interactions; {counts['omitted']} omitted to keep the "
                f"visualization within the {_FLOW_SEQUENCE_INTERACTION_LIMIT}-interaction and "
                "generated-diagram limits, with uncertain identities omitted rather than inferred."])
        _append_overview_disclosure(lines, overview, page_map)
    else:
        lines.append("*No outbound interactions are available in this bounded static trace.*" if flow.get("truncated")
                     else "*No outbound call observations are available in this static trace.*")
    if flow.get("truncated"):
        lines.append("")
        lines.append("> Trace truncated at the depth limit; deeper calls are omitted.")
    lines.append("")

    if data_flow is not None:
        if diagram_style is None:
            diagram_style = _generated_diagram_style(
                "data_flow",
                flow_id=entry.get("id"),
                category=entry.get("category"),
                symbol=entry.get("symbol"),
            )
        lines.extend(
            _generate_data_flow_section(
                _flow_data_display(flow, data_flow), page_map, diagram_style
            )
        )

    api_contract_section = render_flow_api_contract_section(
        api_contract_operations or []
    )
    if api_contract_section:
        lines.extend(api_contract_section.rstrip().splitlines())
        lines.append("")

    lines.append("## Behavior")
    lines.append("")
    lines.append(
        f"This flow starts at `{entry['symbol']}` and is classified as "
        f"`{entry['category']}`. The generated call and data-flow sections are "
        "bounded static projections; runtime conditions and side effects require "
        "source-level confirmation."
    )
    lines.append("")

    return "\n".join(lines)


def _preserve_level_two_section(existing: str, generated: str, heading: str) -> str:
    """Carry one human-owned level-two section into regenerated Markdown."""
    return _service_preserve_level_two_section_exact(existing, generated, heading)


# ── Architecture pages: dependencies + load order ──────────


def _dependency_module_link(filepath: str, module_page_map: Mapping[str, str]) -> str:
    """Markdown link from an architecture page (wiki root) to a module page."""
    stem = module_page_map.get(filepath, _module_name_from_path(filepath))
    return f"[{stem}](modules/{stem}.md)"


def _cyclic_edges(
    edges: list[tuple[str, str]], cycles: list[list[str]]
) -> set[tuple[str, str]]:
    """Return the edges whose endpoints sit in the same import cycle."""
    group_of: dict[str, int] = {}
    for index, cycle in enumerate(cycles):
        for node in cycle:
            group_of[node] = index
    return {
        (src, dst)
        for src, dst in edges
        if src in group_of and group_of[src] == group_of.get(dst)
    }


@dataclass(frozen=True)
class _RootDependencyDiagram:
    diagram: str | None
    rendered_detail: str
    total_edges: int
    shown_edges: int
    omitted_edges: int
    node_count: int


def _render_root_dependency_projection(
    *,
    nodes: list[str],
    edges: list[tuple[str, str]],
    links: Mapping[str, str],
    highlight_edges: set[tuple[str, str]],
    diagram_style: Mapping[str, Any] | None,
    rendered_detail: str,
) -> _RootDependencyDiagram:
    """Render cycle-first edges within the shared generated-diagram limits."""
    prioritized = sorted(
        edges,
        key=lambda edge: (
            0 if edge in highlight_edges else 1,
            _dependency_sort_key(edge[0]),
            _dependency_sort_key(edge[1]),
        ),
    )
    full_diagram = flowchart(
        nodes,
        prioritized,
        links=links,
        highlight_edges=highlight_edges,
        style=diagram_style,
    )
    if _generated_diagram_fits(full_diagram, node_count=len(nodes)):
        return _RootDependencyDiagram(
            full_diagram,
            rendered_detail,
            len(edges),
            len(edges),
            0,
            len(nodes),
        )

    fixed_diagram = flowchart(
        nodes,
        [],
        links=links,
        highlight_edges=highlight_edges,
        style=diagram_style,
    )
    if not _generated_diagram_fits(fixed_diagram, node_count=len(nodes)):
        return _RootDependencyDiagram(
            None,
            rendered_detail,
            len(edges),
            0,
            len(edges),
            len(nodes),
        )

    selected: set[tuple[str, str]] = set()
    bounded_diagram = fixed_diagram
    for edge in prioritized:
        candidate_edges = selected | {edge}
        candidate_diagram = flowchart(
            nodes,
            [
                candidate
                for candidate in prioritized
                if candidate in candidate_edges
            ],
            links=links,
            highlight_edges=highlight_edges,
            style=diagram_style,
        )
        if not _generated_diagram_fits(candidate_diagram, node_count=len(nodes)):
            break
        selected = candidate_edges
        bounded_diagram = candidate_diagram

    return _RootDependencyDiagram(
        bounded_diagram,
        rendered_detail,
        len(edges),
        len(selected),
        len(edges) - len(selected),
        len(nodes),
    )


def _package_cycle_edges(
    cyclic_edges: Iterable[tuple[str, str]],
) -> set[tuple[str, str]]:
    projected: set[tuple[str, str]] = set()
    for source, target in cyclic_edges:
        edge = top_level_package(source), top_level_package(target)
        if edge[0] != edge[1]:
            projected.add(edge)
    return projected


def _render_dependency_graph_result(
    analysis: dict,
    module_page_map: Mapping[str, str],
    detail: str,
    diagram_style: Mapping[str, Any] | None = None,
) -> _RootDependencyDiagram:
    """Render a bounded dependency projection, choosing module or package detail."""
    graph = analysis["graph"]
    nodes = _normalized_dependency_nodes(graph)
    edges = _normalized_dependency_edges(graph.get("edges", []) or [], nodes)
    if diagram_style is None:
        diagram_style = _generated_diagram_style("dependencies", detail=detail)
    if not nodes:
        rendered_detail = "package" if detail == "package" else "module"
        return _RootDependencyDiagram(None, rendered_detail, 0, 0, 0, 0)
    use_package = detail == "package" or (
        detail == "auto" and len(nodes) > GENERATED_DIAGRAM_NODE_LIMIT
    )

    startup_edges = _normalized_dependency_edges(graph.get("import_time_edges", edges), nodes)
    cyclic_edges = _cyclic_edges(startup_edges, analysis["cycles"])
    if not use_package:
        links = {
            node: f"modules/{module_page_map.get(node, _module_name_from_path(node))}.md"
            for node in nodes
        }
        rendered = _render_root_dependency_projection(
            nodes=nodes,
            edges=edges,
            links=links,
            highlight_edges=cyclic_edges,
            diagram_style=diagram_style,
            rendered_detail="module",
        )
        if rendered.diagram is not None or detail != "auto":
            return rendered
        use_package = True

    if use_package:
        collapsed = package_dependency_graph(graph)
        package_nodes = _normalized_dependency_nodes(collapsed)
        package_edges = _normalized_dependency_edges(
            collapsed.get("edges", []) or [],
            package_nodes,
        )
        return _render_root_dependency_projection(
            nodes=package_nodes,
            edges=package_edges,
            links={},
            highlight_edges=_package_cycle_edges(cyclic_edges),
            diagram_style=diagram_style,
            rendered_detail="package",
        )

    return _RootDependencyDiagram(
        None,
        "module",
        len(edges),
        0,
        len(edges),
        len(nodes),
    )


def _render_dependency_graph(
    analysis: dict,
    module_page_map: Mapping[str, str],
    detail: str,
    diagram_style: Mapping[str, Any] | None = None,
) -> tuple[str | None, str]:
    """Return the bounded diagram and rendered detail for compatibility."""
    rendered = _render_dependency_graph_result(
        analysis,
        module_page_map,
        detail,
        diagram_style,
    )
    return rendered.diagram, rendered.rendered_detail


def _format_package_list(packages: list[str]) -> str:
    return ", ".join(f"`{pkg}`" for pkg in packages) if packages else "—"


def _append_external_dependencies(lines: list[str], reconciliation: dict) -> None:
    """Append the per-language external-dependency section to *lines*."""
    lines.append("## External dependencies")
    lines.append("")
    languages = reconciliation.get("languages", {})
    emitted = False
    for language in sorted(languages):
        lang = languages[language]
        if not (lang["used"] or lang["undeclared"] or lang["unused"]):
            continue
        emitted = True
        lines.append(f"### {language}")
        lines.append("")
        lines.append(f"- **Used:** {_format_package_list(sorted(lang['used']))}")
        if lang["undeclared"]:
            lines.append(
                f"- ⚠️ **Undeclared:** {_format_package_list(lang['undeclared'])}"
            )
        if lang["unused"]:
            lines.append(
                f"- **Unused (declared, not imported):** "
                f"{_format_package_list(lang['unused'])}"
            )
        lines.append("")
    if not emitted:
        lines.append("*No external dependencies detected.*")
        lines.append("")


def _builtin_dependencies_md(
    analysis: dict,
    module_page_map: Mapping[str, str] | None = None,
    *,
    detail: str = "auto",
    diagram_style: Mapping[str, Any] | None = None,
) -> str:
    """Render ``dependencies.md`` from a :func:`analyze_dependencies` bundle.

    Sections: a linked internal-module Mermaid ``flowchart`` (cyclic edges
    thickened), import **Cycles**, a **Fan-in / Fan-out** table, **External
    dependencies** grouped by language, and semantic ``## Notes``.
    Deterministic; degrades cleanly with no cycles or no external deps.

    **Cycles** keeps preserved startup cycles visible alongside larger groups
    that depend on compiler emission. Type and deferred coupling are shown
    separately from the possible startup projection.
    """
    page_map = module_page_map or {}
    cycles = [group for group, _conditional in startup_cycle_groups(analysis)]
    deferred_cycles = analysis.get("deferred_cycles", [])
    type_groups = {tuple(group) for group in analysis.get("type_cycles", [])}
    deferred_cycles = [group for group in deferred_cycles if tuple(group) not in type_groups]
    conditional_cycles = {tuple(group) for group in analysis.get("conditional_cycles", [])}
    type_edges = analysis.get("graph", {}).get("type_only_edges", [])
    metrics = analysis["metrics"]

    lines = [
        "# Dependencies",
        "",
        "Internal module dependency graph and external package reconciliation.",
        "",
        "## Module graph",
        "",
    ]
    if type_edges or analysis.get("graph", {}).get("conditional_import_time_edges"):
        lines.extend(["This is the full coupling graph, including type dependencies. "
            "Runtime startup cycles and explicit type dependencies are distinguished below.", ""])
    rendered = _render_dependency_graph_result(
        analysis, page_map, detail, diagram_style
    )
    if rendered.diagram and rendered.rendered_detail == "package":
        lines.append(
            "<!-- Collapsed to top-level packages; the full module list is in the "
            "Fan-in / Fan-out table below. -->"
        )
        lines.append(rendered.diagram)
    elif rendered.diagram:
        lines.append("<!-- Thick arrows (==>) mark edges inside an import cycle. -->")
        lines.append(rendered.diagram)
    elif rendered.node_count:
        lines.append(
            f"> Dependency diagram shows 0 of {rendered.total_edges} "
            f"{rendered.rendered_detail} dependency edges; "
            f"{rendered.omitted_edges} omitted because its fixed nodes, links, "
            "or style exceed the generated-diagram limits. Complete module "
            "fan-in and fan-out data remain in the table below."
        )
    else:
        lines.append("*No internal module dependencies detected.*")
    if rendered.diagram and rendered.omitted_edges:
        lines.extend(
            [
                "",
                f"> Dependency diagram shows {rendered.shown_edges} of "
                f"{rendered.total_edges} {rendered.rendered_detail} dependency "
                f"edges; {rendered.omitted_edges} omitted to keep the "
                "visualization within the generated-diagram limits. Complete "
                "module fan-in and fan-out data remain in the table below.",
            ]
        )
    lines.append("")

    lines.append("## Cycles")
    lines.append("")
    if cycles:
        lines.append(
            "> Preserved startup cycles and compiler-dependent candidates are listed below. "
            "A smaller preserved cycle remains even when uncertain imports join more modules."
            if conditional_cycles else
            "> Import cycles are legal but complicate load order — review the modules below."
        )
        lines.append("")
        for cycle in cycles:
            joined = " ⇄ ".join(_dependency_module_link(fp, page_map) for fp in cycle)
            qualifier = " *(compiler-dependent TypeScript emission)*" if tuple(cycle) in conditional_cycles else ""
            lines.append(f"- {joined}{qualifier}")
    else:
        lines.append("*No runtime import cycles detected.*" if type_edges else "*No import cycles detected.*")
    if deferred_cycles:
        lines.append("")
        lines.append(
            "> These additional coupling groups include deferred, `TYPE_CHECKING`, or "
            "erased TypeScript imports. Startup cycles, including any smaller cycles "
            "within these groups, are listed above."
        )
        lines.append("")
        for cycle in deferred_cycles:
            joined = " ⇄ ".join(_dependency_module_link(fp, page_map) for fp in cycle)
            lines.append(f"- {joined}")
    if type_edges:
        lines.extend(["", "### Explicit type dependencies", "",
            "Type-only bindings and declaration-file dependencies remain part of the coupling graph. "
            "Declaration-level `import type` is erased. Specifier-only type imports can retain "
            "module evaluation depending on compiler settings; see each module's Imports table.", "",
            "| From | To |", "|------|----|"])
        for source, target in type_edges:
            lines.append(f"| {_dependency_module_link(source, page_map)} | {_dependency_module_link(target, page_map)} |")
        if analysis.get("type_cycles"):
            lines.extend(["", "#### Type dependency cycles", ""])
            for group in analysis["type_cycles"]:
                lines.append("- " + " ⇄ ".join(_dependency_module_link(fp, page_map) for fp in group))
    lines.append("")

    lines.append("## Fan-in / Fan-out")
    lines.append("")
    ranking = metrics.get("most_depended_on", [])
    if ranking:
        lines.append("| Module | Fan-in | Fan-out |")
        lines.append("|--------|--------|---------|")
        for module in ranking:
            counts = metrics["metrics"][module]
            link = _dependency_module_link(module, page_map)
            lines.append(f"| {link} | {counts['fan_in']} | {counts['fan_out']} |")
    else:
        lines.append("*No internal modules detected.*")
    lines.append("")

    _append_external_dependencies(lines, analysis["reconciliation"])

    lines.append("## Notes")
    lines.append("")
    lines.append(_DEPENDENCIES_NOTES)
    lines.append("")
    return "\n".join(lines)


def _format_side_effect_call(call: Mapping) -> str:
    """Render a ``module_calls`` record as ``target = label`` or ``label``."""
    label = str(call.get("attr") or call.get("name", ""))
    target = call.get("target")
    return f"{target} = {label}" if target else label


def _builtin_load_order_md(
    analysis: dict,
    module_page_map: Mapping[str, str] | None = None,
) -> str:
    """Render ``load-order.md`` from a :func:`analyze_dependencies` bundle.

    Sections: the topological **Load order** (numbered, dependency-first),
    **Module-level side effects**, a heuristic **Factory / wiring** table,
    **Indeterminate (cyclic) groups** whose order cannot be resolved, and a
    semantic ``## Notes``. Deterministic; degrades cleanly when empty.
    """
    page_map = module_page_map or {}
    load_order = analysis["load_order"]
    side_effects = analysis["side_effects"]
    order = load_order.get("order", [])
    cycle_groups = load_order.get("cycle_groups", [])
    if "preserved_cycles" in analysis:
        cycle_groups = [group for group, _conditional in startup_cycle_groups(analysis)]

    lines = [
        "# Load order",
        "",
        "Topological module load / startup order and import-time side effects.",
        "",
        "## Load order",
        "",
        "<!-- Dependency-first order: each module loads after the internal "
        "modules it imports. -->",
    ]
    if analysis.get("graph", {}).get("conditional_import_time_edges"):
        lines.extend(["", "TypeScript binding imports are possible startup constraints: "
            "their emission depends on compiler settings. Guaranteed-erased type imports "
            "are excluded. This is a static projection, not an emitted-JavaScript execution trace.", ""])
    if order:
        for index, filepath in enumerate(order, 1):
            lines.append(f"{index}. {_dependency_module_link(filepath, page_map)}")
    else:
        lines.append("*No modules detected.*")
    lines.append("")

    lines.append("## Module-level side effects")
    lines.append("")
    effects = side_effects.get("side_effects", [])
    if effects:
        lines.append("| Module | Import-time calls |")
        lines.append("|--------|-------------------|")
        for entry in effects:
            calls = ", ".join(
                f"`{_format_side_effect_call(call)}`" for call in entry["calls"]
            )
            link = _dependency_module_link(entry["file"], page_map)
            lines.append(f"| {link} | {calls} |")
    else:
        lines.append("*No import-time side effects detected.*")
    lines.append("")

    lines.append("## Factory / wiring")
    lines.append("")
    factories = side_effects.get("factories", [])
    if factories:
        lines.append(
            "<!-- Heuristic, name-based detection of app-factory / wiring "
            "functions. -->"
        )
        lines.append("")
        lines.append("| Function | Kind | Module |")
        lines.append("|----------|------|--------|")
        for factory in factories:
            link = _dependency_module_link(factory["file"], page_map)
            lines.append(f"| `{factory['symbol']}` | {factory['kind']} | {link} |")
    else:
        lines.append("*No factory or wiring functions detected.*")
    lines.append("")

    if cycle_groups:
        lines.append("## Indeterminate (cyclic) groups")
        lines.append("")
        conditional_groups = {tuple(group) for group in analysis.get("conditional_cycles", [])}
        lines.append(
            "> Preserved-import cycles stay indeterminate regardless of compiler elision. "
            "Larger compiler-dependent groups may also form runtime cycles if their imports are emitted."
            if conditional_groups else
            "> These modules form import cycles, so their relative load order is indeterminate."
        )
        lines.append("")
        for group in cycle_groups:
            joined = " ⇄ ".join(_dependency_module_link(fp, page_map) for fp in group)
            qualifier = " *(compiler-dependent TypeScript emission)*" if tuple(group) in conditional_groups else ""
            lines.append(f"- {joined}{qualifier}")
        lines.append("")

    lines.append("## Notes")
    lines.append("")
    lines.append(_LOAD_ORDER_NOTES)
    lines.append("")
    return "\n".join(lines)


_SOURCE_EXTS = (".py", *TYPESCRIPT_FAMILY_EXTENSIONS, ".go", ".rs")


def _normalize_source_path(path: str) -> str:
    """Normalize Docker COPY source paths for comparison with inventory keys."""
    return normalize_source_path(path) or ""


def _coerce_module_links(
    module_links: Mapping[str, str] | set[str] | None,
) -> dict[str, str]:
    """Return ``{source_path: module_page_stem}`` for Docker COPY linking.

    ``set[str]`` is accepted for backward compatibility with older tests that
    passed raw module stems.
    """
    if not module_links:
        return {}
    if isinstance(module_links, Mapping):
        return {
            _normalize_source_path(source_path): page_name
            for source_path, page_name in module_links.items()
        }

    coerced: dict[str, str] = {}
    for stem in module_links:
        for ext in _SOURCE_EXTS:
            coerced[f"{stem}{ext}"] = stem
    return coerced


def _copy_source_candidates(source: str, docker_filename: str) -> list[str]:
    """Return likely project-relative source paths for a Docker COPY source."""
    source = _normalize_source_path(source)
    if not source:
        return []

    docker_path = Path(docker_filename.replace("\\", "/"))
    docker_parent = docker_path.parent

    candidates: list[str] = []
    if str(docker_parent) not in ("", "."):
        # Common repo layout: Dockerfiles live in ./docker while the build
        # context is the project/worktree root one level above that directory.
        if docker_parent.name == "docker":
            candidates.append((docker_parent.parent / source).as_posix())
        candidates.append((docker_parent / source).as_posix())
    candidates.append(source)

    seen: set[str] = set()
    result: list[str] = []
    for candidate in candidates:
        normalized = _normalize_source_path(candidate)
        if normalized and normalized not in seen:
            result.append(normalized)
            seen.add(normalized)
    return result


def _module_page_for_copy_source(
    source: str,
    docker_filename: str,
    module_links: Mapping[str, str] | set[str] | None,
) -> str | None:
    """Resolve a Docker COPY source to a module page stem if unambiguous."""
    source = _normalize_source_path(source)
    if not source or "*" in source or source.endswith("/"):
        return None

    links = _coerce_module_links(module_links)
    if not links:
        return None

    for candidate in _copy_source_candidates(source, docker_filename):
        if candidate in links:
            return links[candidate]

    suffix_matches = {
        page_name
        for source_path, page_name in links.items()
        if source_path == source or source_path.endswith(f"/{source}")
    }
    if len(suffix_matches) == 1:
        return next(iter(suffix_matches))
    return None


def _split_copy_sources(source: str) -> list[str]:
    """Split a Docker COPY source field while preserving a safe fallback."""
    source = source.strip()
    if not source:
        return []
    try:
        parts = shlex.split(source)
    except ValueError:
        return [source]
    return parts or [source]


def _format_copy_source_links(
    source: str,
    docker_filename: str,
    module_links: Mapping[str, str] | set[str] | None,
) -> str:
    """Format a Docker COPY source cell with module links where safe."""
    sources = _split_copy_sources(source)
    if not sources:
        return "—"

    formatted: list[str] = []
    for item in sources:
        page_name = _module_page_for_copy_source(item, docker_filename, module_links)
        source_code = _table_inline_code(item)
        if page_name and not any(char in item for char in "\r\n\t"):
            formatted.append(f"[{source_code}](../modules/{page_name}.md)")
        else:
            formatted.append(source_code)
    return ", ".join(formatted)


def _unsupported_source_path_map(
    unsupported_sources: dict[str, dict[str, object]] | None,
) -> dict[str, str]:
    """Return ``{source_path: language}`` for unsupported-source advisories."""
    if not unsupported_sources:
        return {}
    result: dict[str, str] = {}
    for language, data in sorted(unsupported_sources.items()):
        paths = data.get("paths", [])
        if not isinstance(paths, list):
            continue
        for path in paths:
            normalized = _normalize_source_path(str(path))
            if normalized:
                result[normalized] = language
    return result


def _unsupported_copy_source_matches(
    source: str,
    docker_filename: str,
    unsupported_sources: dict[str, dict[str, object]] | None,
) -> list[dict[str, str]]:
    """Resolve Docker COPY sources to known unsupported source paths."""
    unsupported = _unsupported_source_path_map(unsupported_sources)
    if not unsupported:
        return []

    matches: list[dict[str, str]] = []
    for item in _split_copy_sources(source):
        for candidate in _copy_source_candidates(item, docker_filename):
            language = unsupported.get(candidate)
            if language:
                matches.append(
                    {"source": item, "path": candidate, "language": language}
                )
                break
    return matches


def _unsupported_language_label(language: str) -> str:
    return "Shell" if language == "shell" else language.title()


def _generate_docker_md(
    filename: str,
    info: dict,
    module_links: Mapping[str, str] | set[str] | None = None,
    *,
    module_stems: set[str] | None = None,
    unsupported_sources: dict[str, dict[str, object]] | None = None,
) -> str:
    """Generate a wiki page for a Dockerfile or docker-compose file."""
    if module_links is None and module_stems is not None:
        module_links = module_stems
    if info["type"] == "dockerfile":
        return _generate_dockerfile_md(
            filename, info, module_links, unsupported_sources
        )
    return _generate_compose_md(filename, info, module_links)


def _builtin_infrastructure_md(
    filename: str,
    info: dict,
    module_links: Mapping[str, str] | set[str] | None = None,
    unsupported_sources: dict[str, dict[str, object]] | None = None,
    *,
    notes_placeholder: bool = True,
) -> str:
    """Generate a wiki page for any supported infrastructure inventory entry."""
    if info["type"] in {"dockerfile", "compose"}:
        generated = _generate_docker_md(
            filename, info, module_links, unsupported_sources=unsupported_sources
        )
    elif info["type"] == "github_actions":
        generated = _generate_github_actions_md(filename, info)
    elif info["type"] == "kubernetes":
        generated = _generate_kubernetes_md(filename, info)
    elif info["type"] == "yaml_format":
        generated = _generate_yaml_format_md(filename, info)
    elif info["type"] in RUNTIME_CONFIG_TYPES:
        generated = _generate_runtime_config_md(filename, info)
    else:
        generated = _generate_unsupported_infrastructure_md(filename, info)
    if not notes_placeholder:
        return generated
    return _with_infrastructure_notes_placeholder(generated)


def _with_infrastructure_notes_placeholder(markdown: str) -> str:
    """Append the sole supported semantic surface to generated infra pages."""

    return (
        markdown.rstrip()
        + f"\n\n## Notes\n\n{_INFRASTRUCTURE_NOTES}\n"
    )


def _append_infrastructure_advisories(lines: list[str], advisories: list[str]) -> None:
    if not advisories:
        return
    lines.append("## Advisories")
    lines.append("")
    for advisory in advisories:
        lines.append(f"- {advisory}")
    lines.append("")


def _generate_yaml_format_md(filename: str, info: dict) -> str:
    """Render named structural summaries without exposing arbitrary config values."""
    title = infrastructure_display_label(filename, info)
    lines = [
        f"# {title}",
        "",
        f"**Path:** `{filename}`",
        f"**Format:** `{info['yaml_format']}`",
        "",
        "Structural summary only; templates, expressions and referenced files "
        "are not evaluated. Read the source for complete configuration.",
        "",
    ]
    for heading, values in info.get("sections", {}).items():
        if not values:
            continue
        lines.extend([f"## {heading}", ""])
        for value in values:
            # A single code span keeps source labels inert, including embedded
            # backticks; normalize multiline scalar labels to one Markdown row.
            lines.append(f"- {_infrastructure_code(value)}")
        lines.append("")
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _infrastructure_label(value: object) -> str:
    """Keep a source label on one line with Markdown punctuation inert."""
    return re.sub(r"([\\`*{}\[\]()<>#!|])", r"\\\1", " ".join(str(value).split()))


def _infrastructure_code(value: object) -> str:
    """Quote a single line of source text, including embedded backticks."""
    label = " ".join(str(value).split()).replace("|", "\\|")
    longest = max((len(part) for part in re.findall(r"`+", label)), default=0)
    delimiter = "`" * (longest + 1)
    padding = " " if label.startswith("`") or label.endswith("`") else ""
    return f"{delimiter}{padding}{label}{padding}{delimiter}"


def _generate_github_actions_md(filename: str, info: dict) -> str:
    """Generate markdown for a GitHub Actions workflow file."""
    title = infrastructure_display_label(filename, info)
    lines = [
        f"# {_infrastructure_label(title)}",
        "",
        f"**Path:** `{filename}`",
        "**Type:** `github_actions`",
        "",
    ]
    triggers = info.get("triggers") or []
    if triggers:
        lines.append("## Triggers")
        lines.append("")
        for trigger in triggers:
            lines.append(f"- {_infrastructure_code(trigger)}")
        lines.append("")

    jobs = info.get("jobs") or []
    if jobs:
        lines.append("## Jobs")
        lines.append("")
        lines.append("| Job | Display Name | Runs On | Needs | Steps |")
        lines.append("|---|---|---|---|---:|")
        for job in jobs:
            needs = job.get("needs") or []
            needs_text = ", ".join(_infrastructure_code(item) for item in needs) if needs else "—"
            name = _infrastructure_code(job['name']) if job.get("name") else "—"
            runs_on = _infrastructure_code(job['runs_on']) if job.get("runs_on") else "—"
            step_count = len(job.get("steps") or [])
            lines.append(
                f"| {_infrastructure_code(job['id'])} | {name} | {runs_on} | {needs_text} | {step_count} |"
            )
        lines.append("")

        for job in jobs:
            lines.append(f"### {_infrastructure_label(job['id'])}")
            lines.append("")
            for step in job.get("steps") or []:
                label = (
                    step.get("name") or step.get("uses") or step.get("run") or "step"
                )
                details = []
                if step.get("uses"):
                    details.append(f"uses {_infrastructure_code(step['uses'])}")
                if step.get("run"):
                    details.append(f"runs {_infrastructure_code(step['run'])}")
                suffix = f" - {'; '.join(details)}" if details else ""
                lines.append(f"- {_infrastructure_code(label)}{suffix}")
            lines.append("")

    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_kubernetes_md(filename: str, info: dict) -> str:
    """Generate markdown for a Kubernetes manifest file."""
    title = infrastructure_display_label(filename, info)
    lines = [
        f"# {_infrastructure_label(title)}",
        "",
        f"**Path:** `{filename}`",
        "**Type:** `kubernetes`",
        "",
    ]
    resources = info.get("resources") or []
    if resources:
        lines.append("## Resources")
        lines.append("")
        lines.append("| Kind | Name | Namespace | API Version | Replicas |")
        lines.append("|---|---|---|---|---:|")
        for resource in resources:
            kind = resource.get("kind") or "unknown"
            name = resource.get("name") or "unknown"
            api_version = resource.get("api_version") or "unknown"
            namespace = resource.get("namespace") or "—"
            replicas = resource.get("replicas") or "—"
            lines.append(
                f"| {_infrastructure_code(kind)} | {_infrastructure_code(name)} | "
                f"{_infrastructure_label(namespace)} | {_infrastructure_code(api_version)} | {_infrastructure_label(replicas)} |"
            )
        lines.append("")

        for resource in resources:
            heading = (
                f"{resource.get('kind') or 'Resource'} "
                f"{resource.get('name') or 'unknown'}"
            )
            lines.append(f"### {_infrastructure_label(heading)}")
            lines.append("")
            containers = resource.get("containers") or []
            if containers:
                lines.append("#### Containers")
                lines.append("")
                lines.append("| Name | Image | Ports | Requests | Limits |")
                lines.append("|---|---|---|---|---|")
                for container in containers:
                    ports = ", ".join(_infrastructure_code(p) for p in container.get("ports") or [])
                    requests = _format_resource_map(container.get("requests") or {})
                    limits = _format_resource_map(container.get("limits") or {})
                    name = container.get("name") or "unknown"
                    image = container.get("image") or "unknown"
                    lines.append(
                        f"| {_infrastructure_code(name)} | {_infrastructure_code(image)} | {ports or '—'} | "
                        f"{requests} | {limits} |"
                    )
                lines.append("")
            service_ports = resource.get("service_ports") or []
            if service_ports:
                lines.append("#### Service Ports")
                lines.append("")
                lines.append("| Port | Target Port | Protocol |")
                lines.append("|---:|---|---|")
                for port in service_ports:
                    port_value = port.get("port") or "unknown"
                    target_port = port.get("target_port") or "unknown"
                    protocol = port.get("protocol") or "TCP"
                    lines.append("| " + " | ".join(_infrastructure_code(value) for value in (port_value, target_port, protocol)) + " |")
                lines.append("")
            selector = resource.get("selector") or {}
            if selector:
                lines.append(f"**Selector:** {_format_resource_map(selector)}")
                lines.append("")

    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _format_resource_map(values: Mapping[str, str]) -> str:
    if not values:
        return "—"
    return ", ".join(_infrastructure_code(f"{key}={value}") for key, value in sorted(values.items()))


def _runtime_config_header(filename: str, info: dict) -> list[str]:
    title = infrastructure_display_label(filename, info)
    return [
        f"# {_infrastructure_label(title)}",
        "",
        f"**Path:** `{filename}`",
        f"**Type:** `{info['type']}`",
        "",
    ]


def _append_value_list(lines: list[str], title: str, values: Iterable[str]) -> None:
    values = list(values)
    if not values:
        return
    lines.append(f"## {title}")
    lines.append("")
    for value in values:
        lines.append(f"- {_infrastructure_code(value)}")
    lines.append("")


def _append_setting_table(lines: list[str], settings: Mapping[str, str]) -> None:
    visible = [(key, value) for key, value in settings.items() if value]
    if not visible:
        return
    lines.append("## Settings")
    lines.append("")
    lines.append("| Setting | Value |")
    lines.append("|---|---|")
    for key, value in visible:
        lines.append(f"| {_infrastructure_code(key)} | {_infrastructure_code(value)} |")
    lines.append("")


def _generate_runtime_config_md(filename: str, info: dict) -> str:
    entry_type = info["type"]
    if entry_type == "prometheus":
        return _generate_prometheus_md(filename, info)
    if entry_type == "prometheus_rules":
        return _generate_prometheus_rules_md(filename, info)
    if entry_type == "grafana_provisioning":
        return _generate_grafana_provisioning_md(filename, info)
    if entry_type == "promtail":
        return _generate_promtail_md(filename, info)
    if entry_type == "loki":
        return _generate_loki_md(filename, info)
    if entry_type == "envoy":
        return _generate_envoy_md(filename, info)
    if entry_type == "buf":
        return _generate_buf_md(filename, info)
    if entry_type == "model_service_config":
        return _generate_model_service_config_md(filename, info)
    return _generate_unsupported_infrastructure_md(filename, info)


def _generate_prometheus_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    _append_value_list(lines, "Rule Files", info.get("rule_files") or [])
    _append_value_list(lines, "Scrape Jobs", info.get("scrape_jobs") or [])
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_prometheus_rules_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    groups = info.get("groups") or []
    if groups:
        lines.append("## Rule Groups")
        lines.append("")
        lines.append("| Group | Interval | Rules |")
        lines.append("|---|---|---:|")
        for group in groups:
            name = group.get("name") or "unknown"
            interval = group.get("interval") or "—"
            rules = group.get("rules") or 0
            lines.append(f"| {_infrastructure_code(name)} | {_infrastructure_code(interval)} | {rules} |")
        lines.append("")
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_grafana_provisioning_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    lines.extend(
        [
            f"**Provisioning Kind:** `{info.get('provisioning_kind') or 'unknown'}`",
            "",
        ]
    )
    _append_value_list(lines, "Entries", info.get("entries") or [])
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_promtail_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    _append_setting_table(lines, {"http_listen_port": info.get("listen_port") or ""})
    _append_value_list(lines, "Clients", info.get("clients") or [])
    _append_value_list(lines, "Scrape Jobs", info.get("scrape_jobs") or [])
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_loki_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    _append_setting_table(
        lines,
        {
            "auth_enabled": info.get("auth_enabled") or "",
            "http_listen_port": info.get("listen_port") or "",
            "retention_period": info.get("retention_period") or "",
        },
    )
    _append_value_list(lines, "Schema Stores", info.get("schema_stores") or [])
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_envoy_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    _append_value_list(lines, "Listeners", info.get("listeners") or [])
    _append_value_list(lines, "Clusters", info.get("clusters") or [])
    _append_value_list(lines, "Admin Ports", info.get("admin_ports") or [])
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_buf_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    _append_setting_table(
        lines,
        {
            "config_kind": info.get("config_kind") or "",
            "version": info.get("version") or "",
        },
    )
    _append_value_list(lines, "Modules", info.get("modules") or [])
    _append_value_list(lines, "Dependencies", info.get("deps") or [])
    _append_value_list(lines, "Plugins", info.get("plugins") or [])
    _append_value_list(lines, "Outputs", info.get("outputs") or [])
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_model_service_config_md(filename: str, info: dict) -> str:
    lines = _runtime_config_header(filename, info)
    _append_setting_table(lines, info.get("settings") or {})
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _generate_unsupported_infrastructure_md(filename: str, info: dict) -> str:
    lines = [
        f"# {filename}",
        "",
        f"**Path:** `{filename}`",
        f"**Type:** `{info.get('type') or 'unknown'}`",
        "",
        "## Advisories",
        "",
        "- This infrastructure file type is recognized but does not have a renderer yet.",
        "",
    ]
    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


def _dockerfile_base_images(stages: list[dict]) -> list[str]:
    return [s["image"] for s in stages] if stages else ["unknown"]


def _dockerfile_header_lines(filename: str, stages: list[dict]) -> list[str]:
    return [
        f"# {filename}",
        "",
        f"**Path:** {_table_inline_code(filename, table=False)}",
        f"**Base Image(s):** {', '.join(_table_inline_code(img, table=False) for img in _dockerfile_base_images(stages))}",
        "",
    ]


def _append_dockerfile_build_stages(lines: list[str], stages: list[dict]) -> None:
    if not (len(stages) > 1 or (stages and stages[0].get("alias"))):
        return

    lines.append("## Build Stages")
    lines.append("")
    lines.append("| Stage | Base Image |")
    lines.append("|-------|-----------|")
    for s in stages:
        alias = f"`{s['alias']}`" if s.get("alias") else "*(final)*"
        lines.append(f"| {alias} | `{s['image']}` |")
    lines.append("")


def _append_dockerfile_list_section(
    lines: list[str], title: str, values: list[str]
) -> None:
    if not values:
        return

    lines.append(f"## {title}")
    lines.append("")
    for value in values:
        lines.append(f"- {_table_inline_code(value, table=False)}")
    lines.append("")


def _append_dockerfile_default_table(
    lines: list[str],
    title: str,
    first_column: str,
    rows: list[dict],
) -> None:
    if not rows:
        return

    lines.append(f"## {title}")
    lines.append("")
    lines.append(f"| {first_column} | Default |")
    lines.append("|----------|---------|")
    for row in rows:
        default = _table_inline_code(row["default"]) if row["default"] else "—"
        lines.append(f"| {_table_inline_code(row['name'])} | {default} |")
    lines.append("")


def _append_dockerfile_workdir(lines: list[str], workdir: str) -> None:
    if not workdir:
        return

    lines.append(f"**Working Directory:** {_table_inline_code(workdir, table=False)}")
    lines.append("")


def _append_dockerfile_entrypoint(lines: list[str], entrypoint: str, cmd: str) -> None:
    if not (entrypoint or cmd):
        return

    lines.append("## Entry Point")
    lines.append("")
    if entrypoint:
        lines.append(f"**ENTRYPOINT:** {_table_inline_code(entrypoint, table=False)}")
    if cmd:
        lines.append(f"**CMD:** {_table_inline_code(cmd, table=False)}")
    lines.append("")


def _append_dockerfile_copies(
    lines: list[str],
    copies: list[dict],
    filename: str,
    module_links: Mapping[str, str] | set[str] | None,
) -> None:
    if not copies:
        return

    lines.append("## File Copies")
    lines.append("")
    lines.append("| Instruction | Source | Destination | From Stage |")
    lines.append("|-------------|--------|-------------|------------|")
    for copy_info in copies:
        stage = _table_inline_code(copy_info["from_stage"]) if copy_info.get("from_stage") else "—"
        src_text = (_table_inline_code(copy_info["src"]) if copy_info.get("from_stage") or copy_info.get("inline")
                    else _format_copy_source_links(copy_info["src"], filename, module_links))
        lines.append(
            f"| {_table_inline_code(copy_info['instruction'])} | {src_text} | {_table_inline_code(copy_info['dest'])} | {stage} |"
        )
    lines.append("")


def _append_dockerfile_unsupported_copies(
    lines: list[str],
    copies: list[dict],
    filename: str,
    unsupported_sources: dict[str, dict[str, object]] | None,
) -> None:
    matches: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()
    for copy_info in copies:
        if copy_info.get("from_stage") or copy_info.get("inline"):
            continue
        for match in _unsupported_copy_source_matches(
            copy_info.get("src", ""), filename, unsupported_sources
        ):
            key = (match["source"], match["path"], match["language"])
            if key not in seen:
                matches.append(match)
                seen.add(key)
    if not matches:
        return

    lines.append("## Unsupported Copied Sources")
    lines.append("")
    lines.append(
        "Shell extraction is not yet supported; these copied deployment scripts "
        "are reported as unsupported-source coverage notices."
    )
    lines.append("")
    lines.append("| COPY Source | Resolved Source | Language |")
    lines.append("|-------------|-----------------|----------|")
    for match in matches:
        lines.append(
            f"| {_table_inline_code(match['source'])} | {_table_inline_code(match['path'])} | "
            f"{_unsupported_language_label(match['language'])} |"
        )
    lines.append("")


def _append_dockerfile_labels(lines: list[str], labels: dict[str, str]) -> None:
    if not labels:
        return

    lines.append("## Labels")
    lines.append("")
    lines.append("| Key | Value |")
    lines.append("|-----|-------|")
    for key, value in labels.items():
        lines.append(f"| {_table_inline_code(key)} | {_table_inline_code(value)} |")
    lines.append("")


def _append_dockerfile_healthcheck(lines: list[str], healthcheck: str) -> None:
    if not healthcheck:
        return

    lines.append(f"**Healthcheck:** {_table_inline_code(healthcheck, table=False)}")
    lines.append("")


def _append_dockerfile_declarations(lines, filename, info, module_links, unsupported_sources):
    """Render parsed source fields in the caller's explicitly scoped section."""
    _append_dockerfile_list_section(lines, "Exposed Ports", info.get("ports", []))
    _append_dockerfile_default_table(
        lines, "Build Arguments", "Argument", info.get("build_args", [])
    )
    _append_dockerfile_default_table(
        lines, "Environment Variables", "Variable", info.get("env_vars", [])
    )
    _append_dockerfile_list_section(lines, "Volumes", info.get("volumes", []))
    _append_dockerfile_workdir(lines, info.get("workdir", ""))
    _append_dockerfile_entrypoint(
        lines, info.get("entrypoint", ""), info.get("cmd", "")
    )
    _append_dockerfile_copies(lines, info.get("copies", []), filename, module_links)
    _append_dockerfile_unsupported_copies(
        lines, info.get("copies", []), filename, unsupported_sources
    )
    _append_dockerfile_labels(lines, info.get("labels", {}))
    _append_dockerfile_healthcheck(lines, info.get("healthcheck", ""))
    for key, instruction in (("user", "USER"), ("shell", "SHELL"), ("stop_signal", "STOPSIGNAL")):
        if info.get(key):
            lines.extend([f"**Declared {instruction}:** {_table_inline_code(info[key], table=False)}", ""])


def _append_dockerfile_scoped_stages(lines, filename, info, module_links, unsupported_sources):
    lines.extend(["**Configuration view:** source declarations owned by each stage.", "",
        "Image defaults, variable expansion, and Docker's inheritance/reset rules also affect "
        "effective configuration. External base-image defaults remain unknown here.", ""])
    if info.get("global_build_args"):
        _append_dockerfile_default_table(lines, "Build Arguments", "Global argument (before FROM)", info["global_build_args"])
    lines.extend(["## Build Stages", ""])
    stages = info.get("stages", [])
    if not stages:
        lines.extend(["*No FROM stage found; stage configuration is unavailable.*", ""])
    for stage in stages:
        number = stage["index"] + 1
        alias = f" {_table_inline_code(stage['alias'], table=False)}" if stage.get("alias") else ""
        lines.extend([f"### Stage {number}{alias}", "",
            f"**FROM:** {_table_inline_code(stage['image'], table=False)} (source line {stage['line']})", ""])
        if stage.get("platform"):
            lines.extend([f"**Declared platform:** {_table_inline_code(stage['platform'], table=False)}", ""])
        parent = stage.get("base_stage")
        if parent is not None:
            lines.extend([f"**Base relationship:** inherits the image from stage {parent + 1}. "
                "The fields below show declarations authored in this stage; inherited settings follow Docker's rules.", ""])
        elif stage.get("base_kind") == "scratch":
            lines.extend(["**Base relationship:** independent scratch stage, with no inherited image configuration.", ""])
        else:
            lines.extend(["**Base relationship:** external or unresolved base; inherited defaults are unknown.", ""])
        declared: list[str] = []
        _append_dockerfile_declarations(declared, filename, stage, module_links, unsupported_sources)
        if not declared:
            declared = ["*No recognized configuration declarations in this stage.*", ""]
        for line in declared:
            if line.startswith("## "):
                line = "##" + line
            if line.startswith("**Working Directory:**"):
                line = line.replace("**Working Directory:**", "**Declared WORKDIR:**", 1)
            lines.append(line)
    unscoped = [record for record in info.get("unscoped_instructions", []) if record["instruction"] != "ARG"]
    if unscoped:
        lines.extend(["### Unscoped source instructions", "",
            "These instructions precede a FROM stage; they do not establish a stage configuration.", ""])
        lines.extend(f"- {_table_inline_code(record['instruction'])} at source line {record['line']}" for record in unscoped)
        lines.append("")


def _generate_dockerfile_md(
    filename: str,
    info: dict,
    module_links: Mapping[str, str] | set[str] | None = None,
    unsupported_sources: dict[str, dict[str, object]] | None = None,
) -> str:
    """Generate a stage-owned source view, retaining safe legacy handling."""
    stages = info.get("stages", [])
    lines = _dockerfile_header_lines(filename, stages)
    if info.get("stage_schema_version") == DOCKERFILE_STAGES_SCHEMA:
        _append_dockerfile_scoped_stages(lines, filename, info, module_links, unsupported_sources)
    elif len(stages) > 1:
        _append_dockerfile_build_stages(lines, stages)
        lines.extend(["Stage ownership is unavailable in this legacy inventory. "
            "Refresh extraction to view configuration declarations for each stage.", ""])
    else:
        _append_dockerfile_build_stages(lines, stages)
        _append_dockerfile_declarations(lines, filename, info, module_links, unsupported_sources)
    return "\n".join(lines)


def _generate_compose_md(
    filename: str, info: dict, module_links: Mapping[str, str] | set[str] | None = None
) -> str:
    """Generate markdown for a docker-compose / compose file."""
    services = info.get("services", {})
    networks = info.get("networks", [])
    named_volumes = info.get("volumes", [])

    lines = [
        f"# {filename}",
        "",
        f"**Path:** `{filename}`",
        "",
    ]

    # Services summary table
    if services:
        lines.append("## Services")
        lines.append("")
        lines.append("| Service | Image / Build | Ports | Depends On |")
        lines.append("|---------|---------------|-------|------------|")
        for name, svc in services.items():
            image = svc.get("image", "")
            build = svc.get("build", "")
            if isinstance(build, dict):
                build = build.get("context", ".")
            img_str = f"build: {_infrastructure_code(build)}" if build else (_infrastructure_code(image) if image else "—")
            ports = svc.get("ports", [])
            ports_str = (
                ", ".join(_infrastructure_code(p) for p in ports)
                if isinstance(ports, list)
                else (_infrastructure_code(ports) if ports else "—")
            )
            depends = svc.get("depends_on", [])
            deps_str = (
                ", ".join(_infrastructure_code(d) for d in depends)
                if isinstance(depends, list)
                else (_infrastructure_code(depends) if depends else "—")
            )
            lines.append(f"| {_infrastructure_code(name)} | {img_str} | {ports_str} | {deps_str} |")
        lines.append("")

        # Per-service detail
        for name, svc in services.items():
            lines.append(f"### {_infrastructure_label(name)}")
            lines.append("")
            image = svc.get("image", "")
            build = svc.get("build", "")
            if build:
                ctx = build if isinstance(build, str) else build.get("context", ".")
                lines.append(f"- **Build context:** {_infrastructure_code(ctx)}")
            if image:
                lines.append(f"- **Image:** {_infrastructure_code(image)}")
            ports = svc.get("ports", [])
            if ports:
                ports_list = ports if isinstance(ports, list) else [ports]
                lines.append(f"- **Ports:** {', '.join(_infrastructure_code(p) for p in ports_list)}")
            vols = svc.get("volumes", [])
            if vols:
                vols_list = vols if isinstance(vols, list) else [vols]
                lines.append(f"- **Volumes:** {', '.join(_infrastructure_code(v) for v in vols_list)}")
            env = svc.get("environment", [])
            if env:
                env_list = env if isinstance(env, list) else [env]
                lines.append(
                    f"- **Environment:** {', '.join(_infrastructure_code(e) for e in env_list)}"
                )
            depends = svc.get("depends_on", [])
            if depends:
                deps_list = depends if isinstance(depends, list) else [depends]
                lines.append(
                    f"- **Depends on:** {', '.join(_infrastructure_code(d) for d in deps_list)}"
                )
            command = svc.get("command", "")
            if command:
                lines.append(f"- **Command:** {_infrastructure_code(command)}")
            lines.append("")

    # Networks
    if networks:
        lines.append("## Networks")
        lines.append("")
        for n in networks:
            lines.append(f"- {_infrastructure_code(n)}")
        lines.append("")

    # Named volumes
    if named_volumes:
        lines.append("## Named Volumes")
        lines.append("")
        for v in named_volumes:
            lines.append(f"- {_infrastructure_code(v)}")
        lines.append("")

    _append_infrastructure_advisories(lines, info.get("advisories") or [])
    return "\n".join(lines)


@dataclass(frozen=True)
class _BootstrapRunOptions:
    src_dir: str
    wiki_dir: Path
    src_dir_for_scan: str
    depth: str
    deep: bool
    skip_workflows: bool
    skip_flows: bool
    skip_data_flow: bool
    skip_dependencies: bool
    api_contracts: bool
    openapi_file: str | None
    dependency_graph_detail: str
    overwrite: bool
    json_mode: bool
    source_adapter: bool
    helper_cache_dir: str | None
    include_tests: Iterable[str] | None
    trust_source_plugins: bool
    source_selection: str | Path | None
    progress_stream: TextIO
    diagnostic_stream: TextIO | None = None
    knowledge_format: str | None = None
    publication_snapshot: bool = False


@dataclass
class _BootstrapRunState:
    options: _BootstrapRunOptions
    source_snapshot: Any = None
    created_files: list[str] = field(default_factory=list)
    updated_files: list[str] = field(default_factory=list)
    skipped_files: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    unsupported_sources: dict[str, dict[str, object]] = field(default_factory=dict)
    rendered_module_hashes: dict[str, str] = field(default_factory=dict)
    written_structural_page_paths: set[str] = field(default_factory=set)
    summary: dict[str, Any] | None = None
    completion_message: str | None = None


@dataclass(frozen=True)
class _BootstrapPageMaps:
    module_page_map: dict[str, str]
    entity_page_name_cache: dict[tuple[str, str], str]
    entity_occurrence_page_name_cache: dict[EntityOccurrenceKey, str]


@dataclass(frozen=True)
class _EntityModuleResult:
    all_entity_names: list[str]
    module_entries: list[dict]
    entities_created: int
    modules_created: int


@dataclass(frozen=True)
class _WorkflowResult:
    entries: list[dict]
    created: int


@dataclass(frozen=True)
class _FlowResult:
    entries: list[dict]
    created: int
    data_flow_summary: dict
    entrypoint_observations: dict = field(default_factory=dict)
    flows: list[dict] = field(default_factory=list)
    data_flows: list[dict] = field(default_factory=list)
    detected_entries: list[dict] = field(default_factory=list)


@dataclass(frozen=True)
class _InfrastructureResult:
    entries: list[dict]
    created: int
    docker_inventory: dict
    yaml_inventory: dict
    infrastructure_inventory: dict
    written_sources: tuple[str, ...] = ()
    skipped_sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class _DependencyResult:
    architecture_entries: list[dict]
    created: int
    summary: dict
    evidence: dict


@dataclass(frozen=True)
class _ApiContractResult:
    contracts: dict | None
    present: bool
    created: int


@dataclass(frozen=True)
class _BootstrapGenerationResult:
    entity: _EntityModuleResult
    workflow: _WorkflowResult
    flow: _FlowResult
    infrastructure: _InfrastructureResult
    dependency: _DependencyResult
    api_contract: _ApiContractResult
    cross_reference_count: int
    call_observations: dict = field(default_factory=dict)
    dependency_observations: dict = field(default_factory=dict)
    external_dependencies: list[dict] = field(default_factory=list)
    graph_analyzer_limitations: dict[str, tuple[str, ...]] = field(
        default_factory=dict
    )
    reuse_observations_hash: str | None = None


def _data_flow_summary(
    *, generated: bool, analyzed: int = 0, boundary_effects: int = 0, gaps: int = 0
) -> dict:
    return {
        "generated": generated,
        "analyzed": analyzed,
        "boundary_effects": boundary_effects,
        "gaps": gaps,
    }


def _with_unsupported_sources(
    payload: dict, unsupported_sources: dict[str, dict[str, object]]
) -> dict:
    if unsupported_sources:
        payload["unsupported_sources"] = unsupported_sources
    return payload


def _bootstrap_run_options_from_args(args) -> _BootstrapRunOptions:
    src_dir = args.src_dir
    wiki_dir = Path(args.wiki_dir)
    validate_path(str(wiki_dir), "--wiki-dir")
    src_root = validate_source_root(
        src_dir,
        "--src-dir",
        allow_external=getattr(args, "allow_external_src", False),
    )
    openapi_file = getattr(args, "openapi_file", None)
    api_contracts = bool(getattr(args, "api_contracts", False) or openapi_file)
    depth = "full" if api_contracts else getattr(args, "depth", "full")
    json_mode = getattr(args, "format", "text") == "json"
    return _BootstrapRunOptions(
        src_dir=src_dir,
        wiki_dir=wiki_dir,
        src_dir_for_scan=str(src_root),
        depth=depth,
        deep=depth == "full",
        skip_workflows=getattr(args, "skip_workflows", False),
        skip_flows=getattr(args, "skip_flows", False),
        skip_data_flow=getattr(args, "skip_data_flow", False),
        skip_dependencies=getattr(args, "skip_dependencies", False),
        api_contracts=api_contracts,
        openapi_file=openapi_file,
        dependency_graph_detail=getattr(args, "dependency_graph_detail", "auto"),
        overwrite=args.overwrite,
        json_mode=json_mode,
        source_adapter=getattr(args, "source_adapter", False),
        helper_cache_dir=getattr(args, "helper_cache_dir", None),
        include_tests=getattr(args, "include_tests", None),
        trust_source_plugins=True,
        source_selection=getattr(args, "source_selection", None),
        progress_stream=current_host().stderr if json_mode else current_host().stdout,  # type: ignore[arg-type]
        diagnostic_stream=current_host().stderr,  # type: ignore[arg-type]
        knowledge_format=getattr(args, "knowledge_format", None),
    )


def _bootstrap_run_options_from_request(
    request: BootstrapRequest,
    *,
    progress_stream: TextIO,
    publication_snapshot: bool = False,
) -> _BootstrapRunOptions:
    source_root = Path(request.source_root).expanduser().resolve()
    if not source_root.is_dir():
        raise BootstrapContractError(
            f"Bootstrap source root does not exist: {source_root}"
        )
    wiki_root = Path(request.wiki_root).expanduser().resolve()
    if (
        wiki_root == source_root
        or source_root in wiki_root.parents
        or wiki_root in source_root.parents
    ):
        raise BootstrapRequestError(
            "Bootstrap wiki output must not overlap the read-only source root."
        )
    if request.depth not in {"shallow", "full"}:
        raise BootstrapRequestError("Bootstrap depth must be shallow or full.")
    api_contracts = bool(request.api_contracts or request.openapi_file)
    depth = "full" if api_contracts else request.depth
    return _BootstrapRunOptions(
        src_dir=str(source_root),
        wiki_dir=wiki_root,
        src_dir_for_scan=str(source_root),
        depth=depth,
        deep=depth == "full",
        skip_workflows=request.skip_workflows,
        skip_flows=request.skip_flows,
        skip_data_flow=request.skip_data_flow,
        skip_dependencies=request.skip_dependencies,
        api_contracts=api_contracts,
        openapi_file=request.openapi_file,
        dependency_graph_detail=request.dependency_graph_detail,
        overwrite=request.overwrite,
        json_mode=False,
        source_adapter=request.source_adapter,
        helper_cache_dir=request.helper_cache_dir,
        include_tests=request.include_tests,
        trust_source_plugins=request.trust_source_plugins,
        source_selection=request.source_selection,
        progress_stream=progress_stream,
        knowledge_format=request.knowledge_format,
        publication_snapshot=publication_snapshot,
    )


def _path_text(path: Path) -> str:
    return shared_posix_path_text(path)


def _emit_bootstrap(
    state: _BootstrapRunState, message: str = "", *, flush: bool = False
) -> None:
    print(message, file=state.options.progress_stream, flush=flush)


def _emit_bootstrap_warnings(state: _BootstrapRunState, warnings: list[str]) -> None:
    state.warnings.extend(warnings)
    for warning in warnings:
        _emit_bootstrap(state, f"Warning: {warning}", flush=True)


def _record_bootstrap_write(
    state: _BootstrapRunState, path: Path, existed: bool
) -> None:
    target = state.updated_files if existed else state.created_files
    target.append(_path_text(path))


def _bootstrap_plugin_roots(
    state: _BootstrapRunState,
) -> tuple[str | Path, str | Path | None]:
    if state.options.trust_source_plugins:
        source_root = Path(state.options.src_dir_for_scan).resolve()
        fallback_root = (
            None
            if (
                state.options.source_adapter
                or state.source_snapshot.source_selection_policy is not None
            )
            and source_root != Path.cwd().resolve()
            else Path.cwd()
        )
        return source_root, fallback_root
    # A new workspace wiki contains no installed plugins.  Pointing plugin
    # discovery there keeps the deterministic service path inert without
    # changing the managed bootstrap default.
    return state.options.wiki_dir, None


def _write_bootstrap_file(state: _BootstrapRunState, path: Path, text: str) -> None:
    existed = path.exists()
    write_md(path, text)
    _record_bootstrap_write(state, path, existed)


def _start_bootstrap(state: _BootstrapRunState) -> None:
    options = state.options
    _emit_bootstrap(
        state,
        f"Bootstrapping wiki from source: {options.src_dir_for_scan} (depth={options.depth})",
        flush=True,
    )
    _emit_bootstrap(state, f"Wiki output directory: {options.wiki_dir}", flush=True)
    for surface in iter_directory_kinds():
        if surface.directory is None:
            continue
        directory = options.wiki_dir / surface.directory
        # Git cannot preserve an empty directory. Match init/upgrade so a
        # freshly checked-out wiki retains every directory required by strict
        # validation even when a surface currently has zero pages.
        gitkeep = directory / ".gitkeep"
        if not gitkeep.exists():
            write_bytes_atomic(gitkeep, b"")


def _extract_bootstrap_inventory(state: _BootstrapRunState):
    options = state.options
    _emit_bootstrap(state, "Extracting source inventory...", flush=True)
    state.source_snapshot = state.source_snapshot or build_source_snapshot(
        options.src_dir_for_scan, include_tests=options.include_tests,
        source_selection=options.source_selection,
    )
    inventory_result = get_inventory_result(
        options.src_dir_for_scan,
        deep=options.deep,
        source_snapshot=state.source_snapshot,
        helper_cache_dir=options.helper_cache_dir,
        include_tests=options.include_tests,
        include_plugins=options.trust_source_plugins,
        capture_data_effect_observations=options.deep,
        capture_import_observations=options.deep,
        capture_implementation_observations=True,
        source_plugins_only=options.trust_source_plugins
        and (
            options.source_adapter
            or state.source_snapshot.source_selection_policy is not None
        ),
    )
    if inventory_result.failed:
        print_inventory_failures(
            inventory_result,
            file=options.diagnostic_stream if options.diagnostic_stream is not None else options.progress_stream,
        )
        details = "; ".join(
            f"{status.language}: {status.message or 'extraction failed'}"
            for status in inventory_result.failed
        )
        raise BootstrapExtractionError(details or "Source extraction failed.")
    state.source_snapshot = inventory_result.source_snapshot or state.source_snapshot
    state.unsupported_sources = unsupported_source_summary(
        state.source_snapshot, supported_languages=inventory_result.statuses
    )
    unsupported_message = format_unsupported_source_summary(state.unsupported_sources)
    if unsupported_message:
        _emit_bootstrap(state, unsupported_message, flush=True)
    _emit_bootstrap(
        state,
        f"Extracted source inventory: {len(inventory_result.inventory)} file(s).",
        flush=True,
    )
    return inventory_result


def _finish_if_empty_bootstrap_inventory(
    state: _BootstrapRunState, inventory: dict
) -> bool:
    if inventory:
        return False

    options = state.options
    _emit_bootstrap(
        state,
        "No supported source files with documentable inventory found. Nothing to bootstrap.",
    )
    state.summary = _with_unsupported_sources(
        {
            "schema_version": BOOTSTRAP_SUMMARY_SCHEMA_VERSION,
            "src_dir": options.src_dir_for_scan,
            "generated_wiki_path": _path_text(options.wiki_dir),
            "depth": options.depth,
            "source_files": len(state.source_snapshot.all_source_paths),
            "classes": 0,
            "functions": 0,
            "docker_files": 0,
            "workflows": 0,
            "flows": 0,
            "dependencies": {"generated": False},
            "cross_references": 0,
            "created_files": state.created_files,
            "updated_files": state.updated_files,
            "skipped_files": state.skipped_files,
            "manifest_path": None,
            "knowledge_path": None,
            "knowledge_status": None,
            "knowledge_schema_version": KNOWLEDGE_SCHEMA_VERSION,
        },
        state.unsupported_sources,
    )
    return True


def _prepare_bootstrap_page_maps(inventory: dict) -> _BootstrapPageMaps:
    module_page_map = build_module_page_map(inventory)
    entity_occurrence_page_map = build_entity_occurrence_page_map(
        inventory, module_page_map
    )
    return _BootstrapPageMaps(
        module_page_map=module_page_map,
        entity_page_name_cache=_legacy_entity_page_map(entity_occurrence_page_map),
        entity_occurrence_page_name_cache=entity_occurrence_page_map,
    )


def _build_bootstrap_relationships(
    state: _BootstrapRunState,
    inventory: dict,
    module_page_map: dict[str, str],
) -> tuple[dict, int]:
    if state.options.deep:
        _emit_bootstrap(state, "Building cross-reference relationships...", flush=True)
    relationships = (
        _build_relationships(inventory, module_page_map) if state.options.deep else {}
    )
    cross_reference_count = sum(len(v) for v in relationships.values())
    if state.options.deep:
        _emit_bootstrap(
            state,
            f"Built cross-reference relationships: {cross_reference_count}.",
            flush=True,
        )
    return relationships, cross_reference_count


def _build_entity_relationship_summary_map(
    inventory: dict, call_edges: Sequence[Mapping]
) -> dict[tuple[str, str], Mapping]:
    summaries = build_entity_page_relationship_summaries(
        inventory, call_edges=call_edges
    )
    return {
        (str(summary["name"]), str(summary["file"])): summary
        for summary in summaries.get("classes", [])
        if summary.get("name") and summary.get("file")
    }


def _build_bootstrap_dependency_analysis(
    state: _BootstrapRunState, inventory: dict
) -> dict | None:
    if not state.options.deep or state.options.skip_dependencies:
        return None
    return analyze_dependencies(
        inventory,
        state.options.src_dir_for_scan,
        source_snapshot=state.source_snapshot,
    )


def _write_bootstrap_entity_pages(
    state: _BootstrapRunState,
    filepath: str,
    file_data: dict,
    relationships: dict,
    mod_page_name: str,
    module_page_map: Mapping[str, str],
    entity_relationship_summaries: Mapping[tuple[str, str], Mapping] | None,
    entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str],
    seen_entity_pages: set[str],
    all_entity_names: list[str],
) -> int:
    entities_created = 0
    seen_names: defaultdict[str, int] = defaultdict(int)
    for cls in file_data.get("classes", []):
        seen_names[cls["name"]] += 1
        entity_page_name = entity_occurrence_page_map[
            (cls["name"], filepath, seen_names[cls["name"]])
        ]
        entity_path = state.options.wiki_dir / "entities" / f"{entity_page_name}.md"
        relationship_summary = (entity_relationship_summaries or {}).get(
            (cls["name"], filepath)
        )
        diagram_style = None
        if relationship_summary is not None:
            plugin_root, plugin_fallback = _bootstrap_plugin_roots(state)
            diagram_style = _generated_diagram_style(
                "relationships",
                root=plugin_root,
                fallback_root=plugin_fallback,
                entity=relationship_summary.get("name"),
                file=relationship_summary.get("file"),
            )
        if entity_path.exists() and not state.options.overwrite:
            state.skipped_files.append(_path_text(entity_path))
            _emit_bootstrap(state, f"  SKIP entity (exists): {entity_page_name}")
        else:
            _write_bootstrap_file(
                state,
                entity_path,
                _generate_entity_md(
                    cls,
                    filepath,
                    relationships,
                    mod_page_name,
                    relationship_summary=relationship_summary,
                    module_page_map=module_page_map,
                    diagram_style=diagram_style,
                ),
            )
            state.written_structural_page_paths.add(f"entities/{entity_page_name}.md")
            entities_created += 1
            _emit_bootstrap(state, f"  CREATE entity: {entity_page_name}")
        if entity_page_name not in seen_entity_pages:
            all_entity_names.append(entity_page_name)
            seen_entity_pages.add(entity_page_name)
    return entities_created


def _write_bootstrap_module_page(
    state: _BootstrapRunState,
    filepath: str,
    file_data: dict,
    mod_page_name: str,
    file_entity_page_map: dict[str, str],
    entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str],
    module_dependency_map: Mapping | None,
    module_page_map: Mapping[str, str],
) -> bool:
    module_path = state.options.wiki_dir / "modules" / f"{mod_page_name}.md"
    if module_path.exists() and not state.options.overwrite:
        state.skipped_files.append(_path_text(module_path))
        _emit_bootstrap(state, f"  SKIP module (exists): {mod_page_name}")
        return False

    plugin_root, plugin_fallback = _bootstrap_plugin_roots(state)
    from .module_retirement import rendered_hash

    generated = _generate_module_md(
        filepath,
        file_data,
        file_entity_page_map,
        module_dependency_map=module_dependency_map,
        module_page_map=module_page_map,
        entity_occurrence_page_map=entity_occurrence_page_map,
        diagram_style=_generated_diagram_style(
            "module_dependency",
            root=plugin_root,
            fallback_root=plugin_fallback,
            file=filepath,
        )
        if module_dependency_map is not None
        else None,
    )
    _write_bootstrap_file(state, module_path, generated)
    state.rendered_module_hashes[f"modules/{mod_page_name}.md"] = rendered_hash(generated)
    state.written_structural_page_paths.add(f"modules/{mod_page_name}.md")
    _emit_bootstrap(state, f"  CREATE module: {mod_page_name}")
    return True


def _file_entity_page_map_from_occurrences(
    filepath: str,
    file_data: Mapping,
    entity_occurrence_page_map: Mapping[EntityOccurrenceKey, str],
) -> dict[str, str]:
    page_map: dict[str, str] = {}
    seen_names: defaultdict[str, int] = defaultdict(int)
    for cls in file_data.get("classes", []):
        name = cls["name"]
        seen_names[name] += 1
        page_map.setdefault(
            name,
            entity_occurrence_page_map[(name, filepath, seen_names[name])],
        )
    return page_map


def _write_entity_and_module_pages(
    state: _BootstrapRunState,
    inventory: dict,
    page_maps: _BootstrapPageMaps,
    relationships: dict,
    entity_relationship_summaries: Mapping[tuple[str, str], Mapping] | None,
    module_dependency_maps: Mapping[str, Mapping] | None,
) -> _EntityModuleResult:
    all_entity_names: list[str] = []
    module_entries: list[dict] = []
    seen_entity_pages: set[str] = set()
    entities_created = 0
    modules_created = 0

    _emit_bootstrap(state, "Generating entity and module pages...", flush=True)
    for filepath, file_data in inventory.items():
        mod_page_name = page_maps.module_page_map[filepath]
        file_entity_page_map = _file_entity_page_map_from_occurrences(
            filepath, file_data, page_maps.entity_occurrence_page_name_cache
        )
        entities_created += _write_bootstrap_entity_pages(
            state,
            filepath,
            file_data,
            relationships,
            mod_page_name,
            page_maps.module_page_map,
            entity_relationship_summaries,
            page_maps.entity_occurrence_page_name_cache,
            seen_entity_pages,
            all_entity_names,
        )
        if _write_bootstrap_module_page(
            state,
            filepath,
            file_data,
            mod_page_name,
            file_entity_page_map,
            page_maps.entity_occurrence_page_name_cache,
            (module_dependency_maps or {}).get(filepath)
            if module_dependency_maps is not None
            else None,
            page_maps.module_page_map,
        ):
            modules_created += 1
        module_entries.append(
            {
                "name": mod_page_name,
                "path": filepath,
                "docstring": file_data.get("module_docstring", ""),
            }
        )

    _emit_bootstrap(
        state,
        f"Generated entity/module pages: {entities_created} entities, {modules_created} modules.",
        flush=True,
    )
    return _EntityModuleResult(
        all_entity_names=all_entity_names,
        module_entries=module_entries,
        entities_created=entities_created,
        modules_created=modules_created,
    )


def _write_bootstrap_workflow_pages(
    state: _BootstrapRunState,
    inventory: dict,
    module_page_map: dict[str, str],
) -> _WorkflowResult:
    workflow_entries: list[dict] = []
    workflows_created = 0
    if not state.options.deep or state.options.skip_workflows:
        return _WorkflowResult(workflow_entries, workflows_created)

    call_graph = get_call_graph(inventory)
    for wf_name, wf_data in call_graph.items():
        wf_path = state.options.wiki_dir / "workflows" / f"{wf_name}.md"
        if wf_path.exists() and not state.options.overwrite:
            state.skipped_files.append(_path_text(wf_path))
            _emit_bootstrap(state, f"  SKIP workflow (exists): {wf_name}")
        else:
            workflow_markdown = _generate_workflow_md(
                wf_name, wf_data, module_page_map
            )
            if wf_path.exists():
                workflow_markdown = _preserve_level_two_section(
                    read_md(wf_path), workflow_markdown, "Behavior"
                )
            _write_bootstrap_file(
                state,
                wf_path,
                workflow_markdown,
            )
            workflows_created += 1
            _emit_bootstrap(state, f"  CREATE workflow: {wf_name}")
        workflow_entries.append(
            {
                "name": wf_name,
                "entry": wf_data["entry"],
                "source_path": wf_data["entry_module_path"],
            }
        )
    return _WorkflowResult(workflow_entries, workflows_created)


def _build_bootstrap_api_contracts(
    state: _BootstrapRunState, inventory: dict
) -> dict | None:
    if not state.options.deep:
        return None
    # Static contracts also supply route observations when the optional page is off.
    if state.options.api_contracts:
        _emit_bootstrap(state, "Assembling API contracts...", flush=True)
    contracts = build_api_contracts(
        inventory,
        openapi_file=state.options.openapi_file,
        source_root=state.options.src_dir_for_scan,
        source_snapshot=state.source_snapshot,
    )
    if state.options.api_contracts:
        _emit_bootstrap(
            state,
            f"Assembled API contracts: {len(contracts.get('operations', []))} operation(s).",
            flush=True,
        )
    return contracts


def _write_bootstrap_api_contract_page(
    state: _BootstrapRunState,
    contracts: dict | None,
    page_maps: _BootstrapPageMaps,
) -> _ApiContractResult:
    page_path = state.options.wiki_dir / canonical_path(PageKind.API_CONTRACTS)
    if contracts is None:
        return _ApiContractResult(None, page_path.is_file(), 0)

    generated = _generate_api_contracts_md(
        contracts,
        module_page_map=page_maps.module_page_map,
        entity_page_map=page_maps.entity_page_name_cache,
    )
    if page_path.exists() and not state.options.overwrite:
        state.skipped_files.append(_path_text(page_path))
        _emit_bootstrap(state, "  SKIP API contracts (exists): api-contracts.md")
        return _ApiContractResult(contracts, True, 0)
    if page_path.exists():
        generated = _preserve_level_two_section(read_md(page_path), generated, "Notes")
    _write_bootstrap_file(state, page_path, generated)
    _emit_bootstrap(state, "  CREATE API contracts: api-contracts.md")
    return _ApiContractResult(contracts, True, 1)


def _api_operations_for_entry_point(
    contracts: Mapping[str, Any] | None, entry_point: Mapping[str, Any]
) -> list[Mapping[str, Any]]:
    if not contracts:
        return []
    filepath = str(entry_point.get("file") or "")
    symbol = str(entry_point.get("symbol") or "").rsplit(".", 1)[-1]
    matches = []
    for operation in contracts.get("operations", []):
        handler = operation.get("handler")
        if not isinstance(handler, Mapping):
            continue
        if str(handler.get("file") or "") != filepath:
            continue
        if str(handler.get("symbol") or "") != symbol:
            continue
        matches.append(operation)
    return matches


def _write_bootstrap_flow_pages(
    state: _BootstrapRunState,
    inventory: dict,
    module_page_map: dict[str, str],
    call_edges: Sequence[Mapping] | None = None,
    api_contracts: Mapping[str, Any] | None = None,
    data_effect_observations: Mapping | None = None,
) -> _FlowResult:
    flow_entries: list[dict] = []
    flows: list[dict] = []
    data_flows: list[dict] = []
    flows_created = 0
    data_flow_summary = _data_flow_summary(generated=False)
    if not state.options.deep:
        return _FlowResult(flow_entries, flows_created, data_flow_summary)

    if not state.options.skip_flows:
        _emit_bootstrap(state, "Generating user-flow pages...", flush=True)
    console_scripts = read_console_scripts(
        state.options.src_dir_for_scan,
        source_snapshot=state.source_snapshot,
    )
    entrypoint_observations = get_detailed_entry_points(
        inventory,
        console_scripts=console_scripts,
        root=state.options.src_dir_for_scan,
        fallback_root=_bootstrap_plugin_roots(state)[1],
        include_plugins=(
            state.options.trust_source_plugins and not state.options.skip_flows
        ),
        include_warnings=True,
    )
    _emit_bootstrap_warnings(
        state,
        list(entrypoint_observations.pop("warnings", [])),
    )
    entry_points = attach_routes_to_entry_points(
        entry_points_from_detailed_observations(
            entrypoint_observations,
            include_provenance=True,
        ),
        api_contracts or {},
    )
    if state.options.skip_flows:
        return _FlowResult(
            flow_entries,
            flows_created,
            data_flow_summary,
            entrypoint_observations=entrypoint_observations,
            detected_entries=entry_points,
        )
    edges: list[dict]
    if not entry_points:
        edges = []
    elif call_edges is not None:
        edges = [dict(edge) for edge in call_edges]
    else:
        edges = resolve_call_edges(inventory)
    data_flow_enabled = not state.options.skip_data_flow
    data_flow_context = (
        build_data_flow_context(
            inventory,
            edges,
            data_effect_observations=data_effect_observations,
        )
        if data_flow_enabled and entry_points
        else None
    )
    if not data_flow_enabled:
        _emit_bootstrap(state, "  SKIP data flow (--skip-data-flow)")
    analyzed = 0
    boundary_effects = 0
    gaps = 0
    for entry_point in entry_points:
        flow = build_flow(entry_point, edges)
        detailed_flow = build_flow_detailed(entry_point, edges)
        flows.append(detailed_flow)
        data_flow = None
        if data_flow_enabled:
            # Keep historical line-zero placeholders in the page projection;
            # detailed locations use None. Both carry additive source-analysis
            # qualifications so empty observations cannot conceal unavailable coverage.
            data_flow = analyze_data_flow(
                inventory, flow, edges, context=data_flow_context
            )
            data_flows.append(
                analyze_data_flow_detailed(
                    inventory,
                    detailed_flow,
                    edges,
                    context=data_flow_context,
                )
            )
            analyzed += 1
            boundary_effects += len(data_flow.get("boundaries", []))
            gaps += len(data_flow.get("gaps", []))
        flow_path = state.options.wiki_dir / "flows" / f"{entry_point['id']}.md"
        if flow_path.exists() and not state.options.overwrite:
            state.skipped_files.append(_path_text(flow_path))
            _emit_bootstrap(state, f"  SKIP flow (exists): {entry_point['id']}")
        else:
            plugin_root, plugin_fallback = _bootstrap_plugin_roots(state)
            flow_markdown = _generate_flow_md(
                flow,
                module_page_map,
                data_flow=data_flow,
                diagram_style=_generated_diagram_style(
                    "data_flow",
                    root=plugin_root,
                    fallback_root=plugin_fallback,
                    flow_id=entry_point.get("id"),
                    category=entry_point.get("category"),
                    symbol=entry_point.get("symbol"),
                )
                if data_flow is not None
                else None,
                api_contract_operations=_api_operations_for_entry_point(
                    api_contracts if state.options.api_contracts else None, entry_point
                ),
            )
            if flow_path.exists():
                flow_markdown = _preserve_level_two_section(
                    read_md(flow_path), flow_markdown, "Behavior"
                )
            _write_bootstrap_file(
                state,
                flow_path,
                flow_markdown,
            )
            flows_created += 1
            _emit_bootstrap(state, f"  CREATE flow: {entry_point['id']}")
        flow_entry = {
            "id": entry_point["id"],
            "category": entry_point["category"],
            "entry": entry_point["symbol"],
            "file": entry_point.get("file"),
            "label": entry_point.get("label"),
            "detector": entry_point.get("detector", "unknown"),
            "language": (
                inventory.get(entry_point.get("file"), {}).get("language") or "unknown"
            ),
            "evidence": {
                "flow": {
                    "step_count": len(flow.get("steps", [])),
                    "truncated": bool(flow.get("truncated")),
                    "modules_touched": list(flow.get("modules_touched", [])),
                },
                "data_flow": (
                    {
                        "generated": True,
                        "step_count": len(data_flow.get("steps", [])),
                        "transfer_count": len(data_flow.get("transfers", [])),
                        "truncated": bool(data_flow.get("truncated")),
                        "boundary_effects": list(data_flow.get("boundaries", [])),
                        "gaps": list(data_flow.get("gaps", [])),
                    }
                    if data_flow is not None
                    else None
                ),
            },
        }
        if entry_point.get("routes"):
            flow_entry["routes"] = entry_point["routes"]
        flow_entries.append(flow_entry)
    _emit_bootstrap(state, f"Generated user-flow pages: {flows_created}.", flush=True)
    data_flow_summary = _data_flow_summary(
        generated=data_flow_enabled,
        analyzed=analyzed,
        boundary_effects=boundary_effects,
        gaps=gaps,
    )
    return _FlowResult(
        flow_entries,
        flows_created,
        data_flow_summary,
        entrypoint_observations,
        flows,
        data_flows,
        detected_entries=entry_points,
    )


def _write_bootstrap_infrastructure_pages(
    state: _BootstrapRunState,
    module_page_map: dict[str, str],
) -> _InfrastructureResult:
    infra_entries: list[dict] = []
    infra_created = 0
    _emit_bootstrap(state, "Generating infrastructure pages...", flush=True)
    docker_inventory = get_docker_inventory(
        state.options.src_dir_for_scan,
        source_snapshot=state.source_snapshot,
    )
    yaml_inventory = get_yaml_infrastructure_inventory(
        state.options.src_dir_for_scan,
        source_snapshot=state.source_snapshot,
    )
    infrastructure_inventory = dict(docker_inventory)
    for yaml_file, yaml_info in yaml_inventory.items():
        if yaml_file not in infrastructure_inventory:
            infrastructure_inventory[yaml_file] = yaml_info
    yaml_candidates = {
        source_file.rel_path for source_file in state.source_snapshot.yaml_candidates
    }
    unsupported_yaml = sorted(yaml_candidates - set(infrastructure_inventory))
    _emit_bootstrap(
        state,
        "Infrastructure discovery root: . "
        f"({len(infrastructure_inventory)} supported source(s), "
        f"{len(unsupported_yaml)} unsupported YAML candidate(s)).",
    )
    if unsupported_yaml:
        _emit_bootstrap(
            state,
            "Unsupported infrastructure YAML: " + ", ".join(unsupported_yaml),
        )
    infrastructure_page_map = build_infrastructure_page_map(
        infrastructure_inventory
    )

    advisory_warnings: list[str] = []
    written_sources: list[str] = []
    skipped_sources: list[str] = []
    for source_file, info in sorted(infrastructure_inventory.items()):
        relative_page = infrastructure_page_map[source_file]
        page_name = Path(relative_page).stem
        infra_path = state.options.wiki_dir / relative_page
        if infra_path.exists() and not state.options.overwrite:
            skipped_sources.append(source_file)
            state.skipped_files.append(_path_text(infra_path))
            _emit_bootstrap(state, f"  SKIP infrastructure (exists): {page_name}")
        else:
            written_sources.append(source_file)
            _write_bootstrap_file(
                state,
                infra_path,
                _generate_infrastructure_md(
                    source_file,
                    info,
                    module_page_map,
                    state.unsupported_sources,
                ),
            )
            infra_created += 1
            _emit_bootstrap(state, f"  CREATE infrastructure: {page_name}")
        infra_entries.append(
            {
                "name": page_name,
                "type": info["type"],
                "label": infrastructure_display_label(source_file, info),
            }
        )
        for advisory in info.get("advisories") or []:
            advisory_warnings.append(f"{source_file}: {advisory}")
    if advisory_warnings:
        _emit_bootstrap_warnings(state, advisory_warnings)
    _emit_bootstrap(
        state, f"Generated infrastructure pages: {infra_created}.", flush=True
    )
    return _InfrastructureResult(
        infra_entries,
        infra_created,
        docker_inventory,
        yaml_inventory,
        infrastructure_inventory,
        tuple(written_sources),
        tuple(skipped_sources),
    )


def _dependency_counts(analysis: dict) -> dict:
    """Scalar counts about *analysis* for the bootstrap JSON summary."""
    graph = analysis["graph"]
    recon_summary = analysis["reconciliation"]["summary"]
    return {
        "modules": len(graph["nodes"]),
        "edges": len(graph["edges"]),
        "cycles": len(analysis["cycles"]),
        "external": recon_summary["external_count"],
        "undeclared": recon_summary["undeclared_count"],
        "unused": recon_summary["unused_count"],
    }


def _infrastructure_type_count(
    infrastructure_result: _InfrastructureResult, entry_type: str
) -> int:
    return sum(
        1
        for info in infrastructure_result.infrastructure_inventory.values()
        if info.get("type") == entry_type
    )


def _runtime_config_type_counts(
    infrastructure_result: _InfrastructureResult,
) -> dict[str, int]:
    counts = {
        entry_type: _infrastructure_type_count(infrastructure_result, entry_type)
        for entry_type in sorted(RUNTIME_CONFIG_TYPES)
    }
    return {entry_type: count for entry_type, count in counts.items() if count}


def _runtime_config_count(infrastructure_result: _InfrastructureResult) -> int:
    return sum(_runtime_config_type_counts(infrastructure_result).values())


def _write_bootstrap_dependency_pages(
    state: _BootstrapRunState,
    inventory: dict,
    module_page_map: dict[str, str],
    *,
    analysis: dict | None = None,
) -> _DependencyResult:
    if not state.options.deep or state.options.skip_dependencies:
        return _DependencyResult([], 0, {"generated": False}, {})

    _emit_bootstrap(state, "Generating architecture pages...", flush=True)
    analysis = analysis or analyze_dependencies(
        inventory,
        state.options.src_dir_for_scan,
        source_snapshot=state.source_snapshot,
    )
    if not analysis["graph"]["nodes"]:
        _emit_bootstrap(
            state,
            "Generated architecture pages: 0 (no dependency graph nodes).",
            flush=True,
        )
        return _DependencyResult(
            [],
            0,
            {"generated": False, "pages_created": 0, **_dependency_counts(analysis)},
            analysis.get("metrics", {}),
        )
    plugin_root, plugin_fallback = _bootstrap_plugin_roots(state)
    pages = (
        (
            "dependencies",
            "Dependencies",
            _generate_dependencies_md(
                analysis,
                module_page_map,
                detail=state.options.dependency_graph_detail,
                diagram_style=_generated_diagram_style(
                    "dependencies",
                    root=plugin_root,
                    fallback_root=plugin_fallback,
                    detail=state.options.dependency_graph_detail,
                ),
            ),
        ),
        (
            "load-order",
            "Load order",
            _generate_load_order_md(analysis, module_page_map),
        ),
    )

    architecture_entries: list[dict] = []
    created = 0
    for stem, label, content in pages:
        page_path = state.options.wiki_dir / f"{stem}.md"
        if page_path.exists() and not state.options.overwrite:
            state.skipped_files.append(_path_text(page_path))
            _emit_bootstrap(state, f"  SKIP architecture (exists): {stem}")
        else:
            _write_bootstrap_file(state, page_path, content)
            created += 1
            _emit_bootstrap(state, f"  CREATE architecture: {stem}")
        # Linked from the index regardless of skip so existing pages are not
        # orphaned by lint.
        architecture_entries.append({"name": label, "page": stem})

    _emit_bootstrap(state, f"Generated architecture pages: {created}.", flush=True)
    summary = {
        "generated": True,
        "pages_created": created,
        **_dependency_counts(analysis),
    }
    return _DependencyResult(
        architecture_entries,
        created,
        summary,
        analysis.get("metrics", {}),
    )


def _write_bootstrap_index(
    state: _BootstrapRunState,
    entity_result: _EntityModuleResult,
    workflow_result: _WorkflowResult,
    flow_result: _FlowResult,
    infrastructure_result: _InfrastructureResult,
    dependency_result: _DependencyResult,
    api_contract_result: _ApiContractResult,
) -> None:
    index_path = state.options.wiki_dir / "index.md"
    _write_bootstrap_file(
        state,
        index_path,
        _generate_index_md(
            entity_result.all_entity_names,
            entity_result.module_entries,
            workflow_entries=workflow_result.entries or None,
            guide_entries=None,
            infra_entries=infrastructure_result.entries or None,
            flow_entries=flow_result.entries or None,
            architecture_entries=dependency_result.architecture_entries or None,
            api_contracts_present=api_contract_result.present,
        ),
    )
    _emit_bootstrap(state, "  WRITE index.md")


def _append_bootstrap_log(
    state: _BootstrapRunState,
    inventory: dict,
    entity_result: _EntityModuleResult,
    workflow_result: _WorkflowResult,
    flow_result: _FlowResult,
    infrastructure_result: _InfrastructureResult,
    dependency_result: _DependencyResult,
    api_contract_result: _ApiContractResult,
    cross_reference_count: int,
    *,
    generation_inputs: Mapping[str, object],
    plugin_lock_path: str | None,
    plugin_lock_hash: str | None,
) -> None:
    log_path = state.options.wiki_dir / "log.md"
    github_actions_count = _infrastructure_type_count(
        infrastructure_result, "github_actions"
    )
    kubernetes_count = _infrastructure_type_count(infrastructure_result, "kubernetes")
    runtime_config_count = _runtime_config_count(infrastructure_result)
    provenance_lines = _source_snapshot_log_lines(
        state.source_snapshot,
        generation_inputs=generation_inputs,
        plugin_lock_path=plugin_lock_path,
        plugin_lock_hash=plugin_lock_hash,
    )
    if state.options.publication_snapshot:
        # The temporary wiki describes the declared source root itself. Its
        # full log participates in review across checkouts and dates.
        heading, source_label = "Source snapshot", "."
    else:
        heading = current_host().today().isoformat()
        source_label = portable_source_root_label(state.options.src_dir_for_scan)
    log_entry = (
        f"\n## {heading}\n\n"
        f"### Wiki bootstrap\n"
        f"- Source: `{source_label}`\n"
        f"{provenance_lines}"
        f"- Depth: `{state.options.depth}`\n"
        f"- Entities created: {entity_result.entities_created}\n"
        f"- Modules created: {entity_result.modules_created}\n"
        f"- Workflows created: {workflow_result.created}\n"
        f"- Entry-point flows created: {flow_result.created}\n"
        f"- Infrastructure created: {infrastructure_result.created}\n"
        f"- Architecture pages created: {dependency_result.created}\n"
        f"- HTTP API contract pages created: {api_contract_result.created}\n"
        f"- API operations tracked: "
        f"{len((api_contract_result.contracts or {}).get('operations', []))}\n"
        f"- Total classes tracked: {len(entity_result.all_entity_names)}\n"
        f"- Total files scanned: {len(inventory)}\n"
        f"- Docker/Compose files: {len(infrastructure_result.docker_inventory)}\n"
        f"- GitHub Actions files: {github_actions_count}\n"
        f"- Kubernetes files: {kubernetes_count}\n"
        f"- Runtime/config YAML files: {runtime_config_count}\n"
        f"- Cross-references resolved: {cross_reference_count}\n"
    )
    if log_path.exists():
        existing_log = read_md(log_path)
        _write_bootstrap_file(state, log_path, existing_log + log_entry)
    else:
        _write_bootstrap_file(
            state,
            log_path,
            "# Architectural Log\n\nAppend-only chronological log.\n" + log_entry,
        )


def _source_snapshot_log_lines(
    snapshot: SourceSnapshot,
    *,
    generation_inputs: Mapping[str, object] | None = None,
    plugin_lock_path: str | None = None,
    plugin_lock_hash: str | None = None,
) -> str:
    """Render portable public provenance for an evaluated source snapshot."""

    if not isinstance(snapshot, SourceSnapshot):
        raise TypeError("snapshot must be a SourceSnapshot")
    profile = snapshot.source_selection_path
    fingerprint = snapshot.source_selection_fingerprint
    profile_text = f"`{profile}`" if profile is not None else "none (default discovery)"
    fingerprint_text = f"`{fingerprint}`" if fingerprint is not None else "none"
    digest = runtime_source_snapshot_hash(
        snapshot,
        generation_inputs={} if generation_inputs is None else generation_inputs,
        plugin_lock_path=plugin_lock_path,
        plugin_lock_hash=plugin_lock_hash,
    )
    return (
        f"- Generator version: `{__version__}`\n"
        f"- Source selection profile: {profile_text}\n"
        f"- Source selection fingerprint: {fingerprint_text}\n"
        f"- Source snapshot digest: `{digest}`\n"
    )


def _bootstrap_complete_message(
    inventory: dict,
    entity_result: _EntityModuleResult,
    workflow_result: _WorkflowResult,
    flow_result: _FlowResult,
    infrastructure_result: _InfrastructureResult,
    dependency_result: _DependencyResult,
    api_contract_result: _ApiContractResult,
    cross_reference_count: int,
) -> str:
    return (
        f"\nBootstrap complete: {entity_result.entities_created} entities, "
        f"{entity_result.modules_created} modules, {workflow_result.created} workflows, "
        f"{flow_result.created} flows, "
        f"{infrastructure_result.created} infrastructure, "
        f"{dependency_result.created} architecture "
        f"and {api_contract_result.created} API contract pages "
        f"created from {len(inventory)} source files "
        f"({cross_reference_count} cross-references)."
    )


def _update_bootstrap_agent_constraints(state: _BootstrapRunState) -> None:
    if not state.options.source_adapter:
        _update_agent_constraints(
            str(state.options.wiki_dir),
            source_selection=state.source_snapshot.source_selection_path,
            file=state.options.progress_stream,
        )


def _bootstrap_manifest_generation_state(
    state: _BootstrapRunState,
    api_contract_result: _ApiContractResult,
    infrastructure_result: _InfrastructureResult,
    *,
    previous_manifest: SyncManifest | None,
) -> tuple[dict[str, dict[str, object]], dict[str, object]]:
    surfaces: dict[str, dict[str, object]] = {
        "flows": {
            "enabled": bool(state.options.deep and not state.options.skip_flows),
            "categories": None,
            "exclude_tests": False,
        },
        "dependencies": {
            "enabled": bool(state.options.deep and not state.options.skip_dependencies),
            "exclude_tests": False,
        },
        "api_contracts": {
            "enabled": bool(state.options.api_contracts or api_contract_result.present)
        },
    }
    generation_inputs = persist_runtime_generation_policy(
        {},
        data_flow_enabled=bool(
            state.options.deep
            and not state.options.skip_flows
            and not state.options.skip_data_flow
        ),
        dependency_graph_detail=state.options.dependency_graph_detail,
        workflows_enabled=bool(state.options.deep and not state.options.skip_workflows),
    )
    openapi = (api_contract_result.contracts or {}).get("openapi")
    if isinstance(openapi, Mapping):
        generation_inputs["openapi"] = {
            key: openapi[key] for key in ("path", "sha256", "format") if key in openapi
        }
    infrastructure_plan = build_infrastructure_sync_plan(
        state.source_snapshot,
        infrastructure_result.infrastructure_inventory,
        generation_inputs=(
            previous_manifest.generation_inputs
            if previous_manifest is not None
            else None
        ),
    )
    if infrastructure_result.skipped_sources:
        next_state = deepcopy(infrastructure_plan.next_state)
        current_sources = next_state.get("sources")
        current_sources = (
            dict(current_sources) if isinstance(current_sources, Mapping) else {}
        )
        prior_state = (
            previous_manifest.generation_inputs.get(
                INFRASTRUCTURE_GENERATION_INPUT_KEY
            )
            if previous_manifest is not None
            else None
        )
        prior_sources_value = (
            prior_state.get("sources")
            if isinstance(prior_state, Mapping)
            and prior_state.get("schema_version")
            == INFRASTRUCTURE_SYNC_SCHEMA_VERSION
            else None
        )
        prior_sources = (
            prior_sources_value
            if isinstance(prior_sources_value, Mapping)
            else {}
        )
        deferred_sources: list[str] = []
        for source_path in infrastructure_result.skipped_sources:
            current_record = current_sources.get(source_path)
            prior_record = prior_sources.get(source_path)
            if prior_record == current_record:
                continue
            deferred_sources.append(source_path)
            if (
                isinstance(prior_record, Mapping)
                and isinstance(current_record, Mapping)
                and prior_record.get("page_path") == current_record.get("page_path")
            ):
                current_sources[source_path] = deepcopy(dict(prior_record))
            else:
                current_sources.pop(source_path, None)
        next_state["sources"] = dict(sorted(current_sources.items()))
        if deferred_sources:
            next_state["deferred_sources"] = sorted(deferred_sources)
        else:
            next_state.pop("deferred_sources", None)
        infrastructure_plan = replace(
            infrastructure_plan,
            next_state=next_state,
            state_changed=next_state != infrastructure_plan.next_state,
        )
    generation_inputs = with_infrastructure_generation_input(
        generation_inputs,
        infrastructure_plan,
    )
    return surfaces, generation_inputs


def _load_previous_bootstrap_manifest(wiki_dir: Path) -> SyncManifest | None:
    try:
        return SyncManifest.load(wiki_dir)
    except (FileNotFoundError, json.JSONDecodeError, TypeError, ValueError):
        return None


def _governance_moves_for_bootstrap(
    manifest: SyncManifest | None,
    inventory: Mapping[str, Mapping],
    page_maps: _BootstrapPageMaps,
) -> dict[str, str]:
    """Carry IDs only across one-to-one page renames observed by bootstrap."""

    if manifest is None:
        return {}
    candidates: dict[str, set[str]] = {}

    def add(kind: PageKind, old_page: str, new_page: str) -> None:
        if old_page == new_page:
            return
        try:
            old_locator = mcp_uri(kind, old_page)
            new_locator = mcp_uri(kind, new_page)
        except WikiSurfaceError:
            return
        candidates.setdefault(old_locator, set()).add(new_locator)

    for filepath in inventory:
        old_source = manifest.sources.get(filepath)
        if not isinstance(old_source, Mapping):
            continue
        old_module_page = str(
            old_source.get("module_page") or _module_name_from_path(filepath)
        )
        new_module_page = page_maps.module_page_map.get(
            filepath, _page_name_for_module(filepath)
        )
        add(PageKind.MODULES, old_module_page, new_module_page)

    # Bootstrap has no rename detector equivalent to SyncDiff. Restrict
    # entity carry-forward to the same persisted source coordinate so a
    # delete/recreate in a different file cannot silently inherit identity.
    for filepath, file_data in inventory.items():
        old_source = manifest.sources.get(filepath)
        if not isinstance(old_source, Mapping):
            continue
        old_names = [
            value
            for value in old_source.get("entities", [])
            if isinstance(value, str) and value
        ]
        new_names = [
            value
            for entity in file_data.get("classes", [])
            if isinstance(entity, Mapping)
            and isinstance((value := entity.get("name")), str)
            and value
        ]
        old_counts: dict[str, int] = defaultdict(int)
        new_counts: dict[str, int] = defaultdict(int)
        for entity_name in old_names:
            old_counts[entity_name] += 1
        for entity_name in new_names:
            new_counts[entity_name] += 1
        old_pages = old_source.get("entity_pages")
        for entity_name in sorted(set(old_names) & set(new_names)):
            if old_counts[entity_name] != 1 or new_counts[entity_name] != 1:
                continue
            old_page = (
                str(old_pages[entity_name])
                if isinstance(old_pages, Mapping) and entity_name in old_pages
                else entity_name
            )
            new_page = page_maps.entity_page_name_cache.get(
                (entity_name, filepath)
            )
            if new_page is not None:
                add(PageKind.ENTITIES, old_page, new_page)

    one_target_per_source = {
        old_locator: next(iter(targets))
        for old_locator, targets in sorted(candidates.items())
        if len(targets) == 1
    }
    source_count_by_target: dict[str, int] = defaultdict(int)
    for target_locator in one_target_per_source.values():
        source_count_by_target[target_locator] += 1
    return {
        old_locator: target_locator
        for old_locator, target_locator in one_target_per_source.items()
        if source_count_by_target[target_locator] == 1
    }


def _record_bootstrap_artifact(
    state: _BootstrapRunState,
    *,
    path: Path,
    write_state: ArtifactWriteState,
) -> None:
    if write_state is ArtifactWriteState.UNCHANGED:
        state.skipped_files.append(_path_text(path))
        _emit_bootstrap(state, f"  SKIP {path} (unchanged)")
        return
    _record_bootstrap_write(
        state,
        path,
        write_state is ArtifactWriteState.UPDATED,
    )
    action = "CREATE" if write_state is ArtifactWriteState.CREATED else "UPDATE"
    _emit_bootstrap(state, f"  {action} {path}")


def _finalize_bootstrap_artifacts(
    state: _BootstrapRunState,
    inventory_result: InventoryResult,
    page_maps: _BootstrapPageMaps,
    result: _BootstrapGenerationResult,
    *,
    previous_manifest: SyncManifest | None,
    surfaces: Mapping[str, Mapping[str, object]],
    generation_inputs: Mapping[str, object],
) -> KnowledgeCommitResult:
    from .current_contracts import CURRENT_KNOWLEDGE_FORMAT

    inventory = inventory_result.inventory
    surface = evaluate_surface_index(
        state.options.wiki_dir,
        inventory,
        src_dir=state.options.src_dir_for_scan,
        entity_page_cache=page_maps.entity_page_name_cache,
        entity_occurrence_page_cache=page_maps.entity_occurrence_page_name_cache,
        module_page_map=page_maps.module_page_map,
        entry_points=result.flow.entries,
        workflow_entries=result.workflow.entries,
    )
    _emit_bootstrap(state, "Writing generated knowledge artifacts...", flush=True)
    _emit_bootstrap(state, "Writing sync manifest...", flush=True)
    repository_evidence = collect_runtime_repository_evidence(
        state.options.src_dir_for_scan,
        state.options.wiki_dir,
        source_snapshot=state.source_snapshot,
    )
    generation_options = runtime_generation_options(
        surfaces=surfaces,
        generation_inputs=generation_inputs,
        include_tests=state.options.include_tests,
        preserve_semantic=True,
    )
    reuse_basis = knowledge_reuse.build_reuse_input_basis(
        state.options.wiki_dir,
        inventory_result,
        state.source_snapshot,
        generation_inputs,
        generation_options,
        repository_evidence,
        include_plugins=state.options.trust_source_plugins,
        manifest=previous_manifest,
        inventory_complete=state.options.deep,
        observation_inputs_hash=result.reuse_observations_hash,
    )
    committed = finalize_runtime_knowledge(
        RuntimeKnowledgeInputs(
            target_wiki_dir=state.options.wiki_dir,
            knowledge_format=(CURRENT_KNOWLEDGE_FORMAT if state.options.knowledge_format is None
                              else state.options.knowledge_format),
            inventory=inventory,
            surface=surface,
            source_snapshot=state.source_snapshot,
            module_page_map=page_maps.module_page_map,
            entity_occurrence_page_map=(page_maps.entity_occurrence_page_name_cache),
            repository_evidence=repository_evidence,
            reuse_input_basis=reuse_basis,
            inventory_complete=state.options.deep,
            previous_manifest=previous_manifest,
            manifest_surfaces=surfaces,
            manifest_generation_inputs=generation_inputs,
            untrusted_evidence_page_paths={
                page.relative_path
                for page in surface.pages
                if page.kind in {PageKind.ENTITIES, PageKind.MODULES}
                and page.relative_path not in state.written_structural_page_paths
            },
            rendered_module_hashes=state.rendered_module_hashes,
            regenerated_evidence_page_paths=frozenset(
                state.written_structural_page_paths
            ),
            analysis_components=inventory_result.analysis_components,
            implementation_observations=inventory_result.implementation_observations,
            extractor_registry=inventory_result.extractor_registry,
            plugin_extractor_components=inventory_result.plugin_components,
            plugin_components=inventory_result.producer_plugin_components,
            plugin_lock_path=inventory_result.plugin_lock_path,
            plugin_lock_hash=inventory_result.plugin_lock_hash,
            generation_options=generation_options,
            generation_option_defaults=RUNTIME_GENERATION_OPTION_DEFAULTS,
            generation_option_allowlist=tuple(RUNTIME_GENERATION_OPTION_DEFAULTS),
            call_edges=result.call_observations,
            dependency_observations=result.dependency_observations,
            entrypoint_observations=result.flow.entrypoint_observations,
            flows=result.flow.flows,
            data_flows=result.flow.data_flows,
            external_dependencies=result.external_dependencies,
            graph_analyzer_limitations=result.graph_analyzer_limitations,
            governance_moves=_governance_moves_for_bootstrap(
                previous_manifest,
                inventory,
                page_maps,
            )
            if (state.options.wiki_dir / GOVERNANCE_FILENAME).is_file()
            else {},
        )
    )
    for artifact in (
        committed.surface_index,
        committed.knowledge_index,
        committed.manifest,
        *committed.storage_objects,
    ):
        _record_bootstrap_artifact(
            state,
            path=artifact.path,
            write_state=artifact.state,
        )
    return committed


def _emit_bootstrap_json_summary(
    state: _BootstrapRunState,
    inventory: dict,
    workflow_result: _WorkflowResult,
    flow_result: _FlowResult,
    infrastructure_result: _InfrastructureResult,
    dependency_result: _DependencyResult,
    api_contract_result: _ApiContractResult,
    cross_reference_count: int,
    artifacts: KnowledgeCommitResult,
) -> dict[str, Any]:
    summary = _with_unsupported_sources(
        {
            "schema_version": BOOTSTRAP_SUMMARY_SCHEMA_VERSION,
            "src_dir": state.options.src_dir_for_scan,
            "generated_wiki_path": _path_text(state.options.wiki_dir),
            "depth": state.options.depth,
            "source_files": len(state.source_snapshot.all_source_paths),
            "classes": sum(len(data.get("classes", [])) for data in inventory.values()),
            "functions": sum(
                len(data.get("functions", [])) for data in inventory.values()
            ),
            "docker_files": len(infrastructure_result.docker_inventory),
            "infrastructure_files": len(infrastructure_result.infrastructure_inventory),
            "github_actions_files": _infrastructure_type_count(
                infrastructure_result, "github_actions"
            ),
            "kubernetes_files": _infrastructure_type_count(
                infrastructure_result, "kubernetes"
            ),
            "runtime_config_files": _runtime_config_count(infrastructure_result),
            "runtime_config_by_type": _runtime_config_type_counts(
                infrastructure_result
            ),
            "workflows": len(workflow_result.entries),
            "flows": len(flow_result.entries),
            "flow_evidence": flow_result.entries,
            "data_flows": flow_result.data_flow_summary,
            "dependencies": dependency_result.summary,
            "dependency_evidence": dependency_result.evidence,
            "api_contracts": {
                "generated": api_contract_result.present,
                "source": (api_contract_result.contracts or {}).get("source"),
                "operations": len(
                    (api_contract_result.contracts or {}).get("operations", [])
                ),
            },
            "cross_references": cross_reference_count,
            "created_files": state.created_files,
            "updated_files": state.updated_files,
            "skipped_files": state.skipped_files,
            "manifest_path": _path_text(artifacts.manifest.path),
            "knowledge_path": _path_text(artifacts.knowledge_index.path),
            "knowledge_status": artifacts.knowledge_index.state.value,
            "knowledge_schema_version": KNOWLEDGE_SCHEMA_VERSION,
        },
        state.unsupported_sources,
    )
    if state.warnings:
        summary["warnings"] = state.warnings
    state.summary = summary
    return summary


def _generate_bootstrap_content(
    state: _BootstrapRunState,
    inventory: dict,
    page_maps: _BootstrapPageMaps,
    *,
    data_effect_observations: Mapping | None = None,
    import_observations: Mapping | None = None,
) -> _BootstrapGenerationResult:
    api_contracts = _build_bootstrap_api_contracts(state, inventory)
    call_edges = resolve_call_edges(inventory) if state.options.deep else []
    call_observations = (
        resolve_call_observations(inventory) if state.options.deep else {}
    )
    dependency_observations = (
        build_dependency_observations(
            inventory,
            state.options.src_dir_for_scan,
            source_snapshot=state.source_snapshot,
            import_observations=import_observations,
        )
        if state.options.deep
        else {}
    )
    entity_relationship_summaries = (
        _build_entity_relationship_summary_map(inventory, call_edges)
        if state.options.deep
        else None
    )
    dependency_analysis = _build_bootstrap_dependency_analysis(state, inventory)
    external_dependencies = (
        build_external_dependency_observations(dependency_analysis)
        if dependency_analysis is not None
        else []
    )
    graph_analyzer_limitations = runtime_graph_analyzer_limitations(
        deep=state.options.deep,
        data_flow_enabled=(
            not state.options.skip_flows and not state.options.skip_data_flow
        ),
        dependency_analysis=dependency_analysis,
    )
    module_dependency_maps = (
        build_module_dependency_maps(dependency_analysis)
        if dependency_analysis is not None
        else None
    )
    relationships, cross_reference_count = _build_bootstrap_relationships(
        state,
        inventory,
        page_maps.module_page_map,
    )
    entity_result = _write_entity_and_module_pages(
        state,
        inventory,
        page_maps,
        relationships,
        entity_relationship_summaries,
        module_dependency_maps,
    )
    workflow_result = _write_bootstrap_workflow_pages(
        state, inventory, page_maps.module_page_map
    )
    flow_result = _write_bootstrap_flow_pages(
        state,
        inventory,
        page_maps.module_page_map,
        call_edges=call_edges,
        api_contracts=api_contracts,
        data_effect_observations=data_effect_observations,
    )
    if api_contracts is not None:
        api_contracts = link_entry_point_flows(api_contracts, flow_result.detected_entries)
    api_contract_result = _write_bootstrap_api_contract_page(
        state, api_contracts if state.options.api_contracts else None, page_maps
    )
    infrastructure_result = _write_bootstrap_infrastructure_pages(
        state, page_maps.module_page_map
    )
    dependency_result = _write_bootstrap_dependency_pages(
        state,
        inventory,
        page_maps.module_page_map,
        analysis=dependency_analysis,
    )
    return _BootstrapGenerationResult(
        entity=entity_result,
        workflow=workflow_result,
        flow=flow_result,
        infrastructure=infrastructure_result,
        dependency=dependency_result,
        api_contract=api_contract_result,
        cross_reference_count=cross_reference_count,
        call_observations=call_observations,
        dependency_observations=dependency_observations,
        external_dependencies=external_dependencies,
        graph_analyzer_limitations=graph_analyzer_limitations,
        reuse_observations_hash=knowledge_reuse.observation_inputs_hash(
            entrypoint_observations=flow_result.entrypoint_observations,
            entry_points=flow_result.detected_entries,
            api_contracts=api_contracts or {},
            dependency_analysis=dependency_analysis,
        )
        if state.options.deep
        else None,
    )


def _finalize_bootstrap(
    state: _BootstrapRunState,
    inventory_result: InventoryResult,
    page_maps: _BootstrapPageMaps,
    result: _BootstrapGenerationResult,
) -> BootstrapResult:
    inventory = inventory_result.inventory
    previous_manifest = _load_previous_bootstrap_manifest(state.options.wiki_dir)
    surfaces, generation_inputs = _bootstrap_manifest_generation_state(
        state,
        result.api_contract,
        result.infrastructure,
        previous_manifest=previous_manifest,
    )
    _write_bootstrap_index(
        state,
        result.entity,
        result.workflow,
        result.flow,
        result.infrastructure,
        result.dependency,
        result.api_contract,
    )
    _append_bootstrap_log(
        state,
        inventory,
        result.entity,
        result.workflow,
        result.flow,
        result.infrastructure,
        result.dependency,
        result.api_contract,
        result.cross_reference_count,
        generation_inputs=generation_inputs,
        plugin_lock_path=inventory_result.plugin_lock_path,
        plugin_lock_hash=inventory_result.plugin_lock_hash,
    )
    _update_bootstrap_agent_constraints(state)
    artifacts = _finalize_bootstrap_artifacts(
        state,
        inventory_result,
        page_maps,
        result,
        previous_manifest=previous_manifest,
        surfaces=surfaces,
        generation_inputs=generation_inputs,
    )
    _emit_bootstrap_json_summary(
        state,
        inventory,
        result.workflow,
        result.flow,
        result.infrastructure,
        result.dependency,
        result.api_contract,
        result.cross_reference_count,
        artifacts,
    )
    if state.options.knowledge_format is None:
        from types import SimpleNamespace
        from .current_contracts import upgrade_current_knowledge
        from llm_wiki_engine.knowledge_consumption import load_knowledge_read_view

        # Use the exact writer capture: no second inventory with different
        # helper, plugin, include-tests or source-selection authority.
        view = load_knowledge_read_view(state.options.wiki_dir, snapshot_only=True)
        assert view.knowledge is not None
        content = {concept.document.canonical_path:
            (state.options.wiki_dir / concept.document.canonical_path).read_text(encoding="utf-8")
            for concept in view.knowledge.concepts}
        current = upgrade_current_knowledge(state.options.src_dir_for_scan, state.options.wiki_dir,
            _captured=SimpleNamespace(inventory_result=inventory_result, source_snapshot=state.source_snapshot,
                wiki_root=state.options.wiki_dir.resolve(), surface_evaluation=SimpleNamespace(content_by_path=content),
                knowledge_view=view))
        assert state.summary is not None
        state.summary["current_contracts"] = current
        from llm_wiki_engine.knowledge_packs import LOCAL_PACKED_SCHEMA
        state.summary["knowledge_schema_version"] = LOCAL_PACKED_SCHEMA
        if current.get("recovery_dir"):
            _emit_bootstrap(state, f"Native setup recovery: {current['recovery_dir']}")
    state.completion_message = _bootstrap_complete_message(
        inventory,
        result.entity,
        result.workflow,
        result.flow,
        result.infrastructure,
        result.dependency,
        result.api_contract,
        result.cross_reference_count,
    )
    return _bootstrap_result(state)


def _bootstrap_result(state: _BootstrapRunState) -> BootstrapResult:
    if state.summary is None:
        raise BootstrapContractError("Bootstrap completed without a summary payload.")
    return BootstrapResult(
        summary=dict(state.summary),
        created_files=tuple(state.created_files),
        updated_files=tuple(state.updated_files),
        skipped_files=tuple(state.skipped_files),
        warnings=tuple(state.warnings),
    )


def _is_pristine_bootstrap_target(wiki_dir: Path) -> bool:
    """Return whether *wiki_dir* is empty or is the complete init scaffold."""

    return is_pristine_wiki_target(wiki_dir)


def _first_use_guidance(options: _BootstrapRunOptions) -> str:
    from .bootstrap_recovery import pending_bootstrap

    if pending_bootstrap(options.wiki_dir):
        return (
            "An interrupted first-use bootstrap is recorded. Retry the same "
            "bootstrap command without `overwrite` to recover unchanged output. "
            "Preserve any user edits if recovery refuses them."
        )
    state = classify_wiki_lifecycle(options.wiki_dir)
    if state is WikiLifecycleState.MIGRATION_REQUIRED:
        route = migration_guidance(
            src_dir=options.src_dir,
            wiki_dir=options.wiki_dir,
        )
    elif state in {
        WikiLifecycleState.MANAGED,
        WikiLifecycleState.SYNC_SEEDABLE,
    }:
        route = sync_guidance(
            src_dir=options.src_dir,
            wiki_dir=options.wiki_dir,
        )
        unavailable_provenance = state is WikiLifecycleState.SYNC_SEEDABLE
        if state is WikiLifecycleState.MANAGED:
            try:
                previous = SyncManifest.load(options.wiki_dir)
                unavailable_provenance = any(
                    baseline.unknown_reason == "manifest-state-unavailable"
                    for baseline in previous.evidence_baselines.values()
                )
            except (OSError, ValueError):
                # Corrupt authority keeps its existing recovery/refusal route.
                pass
        if unavailable_provenance:
            route += (
                " Seeding preserves unknown provenance; it cannot recover evidence "
                "from an unjournaled failed bootstrap. If this is only output from "
                "a failed first setup, preserve the entire incomplete wiki outside "
                "the configured wiki path, then retry bootstrap."
            )
    else:
        route = (
            "Run the same bootstrap command without the compatibility "
            "`overwrite` option."
        )
    return (
        f"Bootstrap is first-use only. {route} "
        "The phrase 're-bootstrap' never authorizes replacement."
    )


def _preflight_public_bootstrap(options: _BootstrapRunOptions) -> None:
    """Reject overwrite and existing wiki content without reading source."""

    if options.overwrite:
        raise BootstrapRequestError(
            "The compatibility `overwrite` option is no longer supported. "
            + _first_use_guidance(options)
            + " No files were changed."
        )
    if not _is_pristine_bootstrap_target(options.wiki_dir):
        raise BootstrapContractError(
            f"Existing wiki content was found at '{options.wiki_dir}'. "
            + _first_use_guidance(options)
            + " No files were changed."
        )


def _preflight_bootstrap_source_selection(options: _BootstrapRunOptions) -> None:
    """Protect private workspace refreshes from configured-to-broad downgrade."""

    try:
        previous = SyncManifest.load(options.wiki_dir)
    except FileNotFoundError:
        return
    except (OSError, json.JSONDecodeError, SyncManifestError) as exc:
        raise BootstrapContractError(
            "Cannot validate the existing wiki's persisted source-selection "
            f"boundary: {exc}"
        ) from exc
    try:
        policy = resolve_source_selection(
            options.src_dir_for_scan,
            options.source_selection,
        )
        validate_persisted_source_selection_identity(
            previous.generation_inputs,
            None if policy is None else policy.identity,
            operation="documentation workspace refresh",
            explicit_path_authorized=options.source_selection is not None,
            allow_same_path_update=True,
        )
    except SourceSelectionError as exc:
        raise BootstrapContractError(str(exc)) from exc


def _execute_bootstrap_options(
    options: _BootstrapRunOptions,
    *,
    _workspace_refresh_authorized: bool = False,
) -> BootstrapResult:
    from llm_wiki_engine.maintenance_protocol import guard_maintenance_owner, maintenance_write_operation
    from .bootstrap_recovery import bootstrap_write_operation, pending_bootstrap

    interrupted = not _workspace_refresh_authorized and pending_bootstrap(options.wiki_dir)
    if not interrupted:
        try:
            guard_maintenance_owner(options.wiki_dir)
        except SyncManifestError:
            # Preserve first-use refusal for malformed legacy manifests.
            if not _workspace_refresh_authorized:
                _preflight_public_bootstrap(options)
            raise
    if not _workspace_refresh_authorized and (not interrupted or options.overwrite):
        _preflight_public_bootstrap(options)
    state = _BootstrapRunState(options)

    def preflight() -> None:
        _preflight_public_bootstrap(options)
        _preflight_bootstrap_analysis(state)
        # Helper setup may run for some time. Do not adopt content added to a
        # first-use target during preparation as an authorized write preimage.
        _preflight_public_bootstrap(options)

    operation = (
        maintenance_write_operation(options.wiki_dir) if _workspace_refresh_authorized
        else bootstrap_write_operation(options.wiki_dir, preflight=preflight)
    )
    basis = None
    try:
        with operation as basis:
            if _workspace_refresh_authorized:
                _preflight_bootstrap_analysis(state)
            result = _execute_bootstrap_options_locked(state, write_basis=basis)
    except BaseException:
        if not _workspace_refresh_authorized and basis is not None:
            print("Bootstrap was interrupted. Retry the same bootstrap command after fixing the cause. "
                  "Recovery preserves user edits and only restores unchanged journaled output; do not use sync to recover this operation.",
                  file=options.diagnostic_stream or options.progress_stream)
        raise
    if state.completion_message is not None:
        _emit_bootstrap(state, state.completion_message)
    if options.json_mode:
        emit(json.dumps(result.summary, indent=2))
    return result


def _preflight_bootstrap_analysis(state: _BootstrapRunState) -> None:
    """Validate and ready selected helpers under locks, before journal creation."""
    options = state.options
    _preflight_bootstrap_source_selection(options)
    try:
        _preflight_bootstrap_governance(options.wiki_dir)
    except (GovernanceError, InfrastructureSyncError) as exc:
        raise BootstrapContractError(str(exc)) from exc
    from .helper_runtime import current_helper_operation
    if current_helper_operation() is not None:
        from .extraction_service import InventoryRequest, prepare_inventory_helpers
        state.source_snapshot = build_source_snapshot(
            options.src_dir_for_scan, include_tests=options.include_tests,
            source_selection=options.source_selection,
        )
        prepare_inventory_helpers(InventoryRequest(
            src_dir=options.src_dir_for_scan, source_snapshot=state.source_snapshot,
            helper_cache_dir=options.helper_cache_dir,
            include_tests=options.include_tests,
            include_plugins=options.trust_source_plugins,
            source_plugins_only=options.trust_source_plugins and (
                options.source_adapter or state.source_snapshot.source_selection_policy is not None
            ),
        ))


def _execute_bootstrap_options_locked(
    state: _BootstrapRunState,
    *,
    write_basis=None,
) -> BootstrapResult:
    _start_bootstrap(state)

    inventory_result = _extract_bootstrap_inventory(state)
    if write_basis is not None:
        write_basis.source_snapshot = inventory_result.source_snapshot
        write_basis.assert_current()
    inventory = inventory_result.inventory
    if not state.options.openapi_file and _finish_if_empty_bootstrap_inventory(
        state, inventory
    ):
        return _bootstrap_result(state)

    page_maps = _prepare_bootstrap_page_maps(inventory)
    try:
        result = _generate_bootstrap_content(
            state,
            inventory,
            page_maps,
            data_effect_observations=inventory_result.data_effect_observations,
            import_observations=inventory_result.import_observations,
        )
    except ApiContractError as exc:
        raise BootstrapRequestError(str(exc)) from exc
    try:
        return _finalize_bootstrap(state, inventory_result, page_maps, result)
    except InfrastructureSyncError as exc:
        raise BootstrapContractError(str(exc)) from exc


def _preflight_bootstrap_governance(wiki_dir: Path) -> None:
    """Reject corrupt or missing committed governance before creating pages."""

    previous = _load_previous_bootstrap_manifest(wiki_dir)
    if previous is not None:
        validate_infrastructure_generation_input(previous.generation_inputs)
    try:
        load_governance(
            wiki_dir,
            expected_bundle_id=committed_governance_bundle_id(
                wiki_dir,
                previous,
            ),
        )
    except FileNotFoundError:
        marker = previous.artifact_hashes if previous is not None else None
        if getattr(marker, "governance_hash", None) is not None:
            raise GovernanceError(
                GOVERNANCE_FILENAME,
                "is missing but prior bootstrap artifacts were governed; "
                "restore the ledger from version control before bootstrapping",
                code="governance-missing",
            )


def execute_bootstrap(
    request: BootstrapRequest,
    *,
    progress_stream: TextIO | None = None,
    publication_snapshot: bool = False,
) -> BootstrapResult:
    """Execute first-use deterministic bootstrap without argparse or exits."""

    stream = progress_stream if progress_stream is not None else io.StringIO()
    options = _bootstrap_run_options_from_request(
        request, progress_stream=stream, publication_snapshot=publication_snapshot
    )
    return _execute_bootstrap_options(options)


def _execute_documentation_workspace_refresh(
    request: BootstrapRequest,
    *,
    workspace_root: str | Path,
    progress_stream: TextIO | None = None,
) -> BootstrapResult:
    """Refresh an isolated documentation-workspace snapshot.

    This private path preserves the standalone documentation workflow's
    workspace-only refresh.  It cannot authorize writes to a source or adopted
    input wiki and is intentionally absent from the CLI and public Python API.
    """

    stream = progress_stream if progress_stream is not None else io.StringIO()
    options = _bootstrap_run_options_from_request(request, progress_stream=stream)
    workspace = Path(workspace_root).expanduser().resolve()
    if not request.overwrite or not request.source_adapter:
        raise BootstrapRequestError(
            "Internal documentation refresh requires overwrite and source-adapter "
            "mode."
        )
    expected_wiki_root = workspace / "wiki"
    if options.wiki_dir != expected_wiki_root:
        raise BootstrapRequestError(
            "Internal documentation refresh target must be exactly the "
            "documentation workspace's `wiki` directory."
        )
    return _execute_bootstrap_options(
        options,
        _workspace_refresh_authorized=True,
    )


def run(args):
    options = _bootstrap_run_options_from_args(args)
    try:
        _execute_bootstrap_options(options)
    except BootstrapExtractionError:
        raise SystemExit(1)
    except BootstrapContractError as exc:
        emit(f"Error: {exc}", stream="stderr")
        raise SystemExit(2) from exc


def _update_agent_constraints(
    wiki_dir: str,
    *,
    source_selection: str | Path | None = None,
    file=None,
) -> None:
    """Replace docs/llm_wiki path references inside the constraint block
    in any existing agent schema files to match the actual wiki_dir."""
    stream = file or sys.stdout
    # Normalize: treat both as Path to allow absolute/relative comparison
    wiki_path = Path(wiki_dir)
    default_path = Path(_DEFAULT_WIKI_DIR)
    # Nothing to do if the resolved paths are the same or wiki_dir already
    # contains the default string (handles the relative == relative case)
    default_wiki_dir = wiki_path == default_path or wiki_dir == _DEFAULT_WIKI_DIR
    if default_wiki_dir and source_selection is None:
        return
    # Also skip if the resolved absolute paths are equivalent
    try:
        if wiki_path.resolve() == default_path.resolve() and source_selection is None:
            return
    except OSError:
        pass

    updated = []
    for filename in _AGENT_SCHEMA_FILES:
        p = Path(filename)
        if not p.exists():
            continue
        text = decode_managed_document_bytes(p.read_bytes())
        if _CONSTRAINT_START not in text or _CONSTRAINT_END not in text:
            continue

        # Replace only within the constraint block to avoid touching user content
        start_idx = text.index(_CONSTRAINT_START)
        end_idx = text.index(_CONSTRAINT_END, start_idx) + len(_CONSTRAINT_END)
        block = text[start_idx:end_idx]
        new_block = (
            block
            if default_wiki_dir
            else block.replace(_DEFAULT_WIKI_DIR, wiki_dir)
        )
        new_block = pin_source_selection_command_recipes(
            new_block,
            source_selection,
        )
        if new_block != block:
            write_bytes_atomic(
                p,
                encode_managed_document_text(
                    text[:start_idx] + new_block + text[end_idx:]
                ),
            )
            updated.append(filename)

    if updated:
        print(
            f"\nUpdated wiki path to `{wiki_dir}` in: {', '.join(updated)}", file=stream
        )
