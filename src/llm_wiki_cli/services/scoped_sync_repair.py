"""Fail-closed boundaries for scoped evidence application after full analysis."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from typing import Any

from . import analysis_capture
from llm_wiki_engine import analysis_compatibility as ac
from llm_wiki_engine.contracts import SECTION_OWNERSHIP_EXTENSION_KEY, TYPED_GRAPH_EXTENSION_KEY
from llm_wiki_engine.knowledge_artifacts import KnowledgeCommitPlan, validate_knowledge_artifacts
from llm_wiki_engine.knowledge_envelope import INVENTORY_HASH_EXTENSION, hash_inventory
from llm_wiki_engine.knowledge_evidence import MODULE_OBSERVATION_SCOPE, semantic_hash_for_file
from llm_wiki_engine.knowledge_graph import KnowledgeGraphError, validate_typed_graph
from llm_wiki_engine.knowledge_model import knowledge_index_to_payload
from llm_wiki_engine.knowledge_storage import canonical_bytes
from .knowledge_reuse import implementation_hash, wiki_input_hashes
from .source_snapshot import SourceSnapshotError, source_snapshot_matches_current_files
from llm_wiki_engine.validation import require_repository_relative_path


class ScopedRepairError(ValueError):
    """The requested repair cannot preserve its declared scope."""


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise ScopedRepairError(
            f"Scoped evidence repair refused: {reason}. "
            "Use ordinary sync --dry-run with the same roots/options to review the full owning update."
        )


def repair_paths(value) -> tuple[str, ...]:
    if value is None:
        return ()
    return tuple(sorted({_repair_path(path) for path in value}))


def _repair_path(path) -> str:
    error = ScopedRepairError("--repair-evidence paths must be canonical POSIX paths relative to --src-dir")
    return require_repository_relative_path(
        path, text_error=error, posix_error=error, normalized_error=error,
    )


@analysis_capture.capture_operation
def _recapture(registry, root, helper_cache, languages):
    # A new operation is deliberate: the original capture's cache must not
    # conceal a provider/helper mutation after planning or isolated preview.
    return analysis_capture.capture_analysis(
        registry, source_root=root, helper_cache_dir=helper_cache, languages=languages,
    )


def _multiset(values):
    return Counter(json.dumps(v, sort_keys=True, separators=(",", ":")) for v in values)


def _markdown_hashes(root):
    from llm_wiki_engine.knowledge_storage import MAX_EXPANDED_BYTES
    from llm_wiki_engine.knowledge_storage_io import read_guarded
    from llm_wiki_engine.wiki_surface import collect_wiki_pages

    return {page.relative_path: hashlib.sha256(read_guarded(page.path, MAX_EXPANDED_BYTES).content).hexdigest()
            for page in collect_wiki_pages(root)}


def _source_current(snapshot):
    try:
        return source_snapshot_matches_current_files(snapshot)
    except (OSError, SourceSnapshotError):
        return False


def _strip_implementation_issuer(evidence):
    # These are closed, validated application fields. Semantic/source/syntax
    # facts and opaque extensions are never excluded from comparison.
    evidence.pop("comparison_id", None)
    producer = evidence.get("producer")
    if isinstance(producer, dict):
        producer.pop("analysis_compatibility_hash", None)
        producer.pop("parser_version", None)


def _check_current_implementation_issuer(evidence, captures):
    if evidence["status"] != "available":
        return
    capture = captures.get("files", {}).get(evidence["coordinate"]["source_path"], {})
    _require(capture.get("status") == "available" and capture.get("source_hash") == evidence["source_hash"]
             and canonical_bytes(capture.get("producer")) == canonical_bytes(evidence["producer"]),
             "candidate executable issuer differs from the current captured analysis")


def _strip_concept_issuers(concept, *, current_captures=None):
    from .implementation_evidence import IMPLEMENTATION_KEY, DECLARATIONS_KEY

    extensions = concept["extensions"]
    rows = [extensions[IMPLEMENTATION_KEY]] if IMPLEMENTATION_KEY in extensions else []
    if DECLARATIONS_KEY in extensions:
        rows.extend(row["evidence"] for row in extensions[DECLARATIONS_KEY]["observations"])
    for row in rows:
        if current_captures is not None:
            _check_current_implementation_issuer(row, current_captures)
        _strip_implementation_issuer(row)


def _strip_maintenance_issuer(basis):
    if isinstance(basis, dict):
        basis.pop("comparison_id", None)
        basis.pop("producer_hash", None)


def _check_maintenance_requalification(left, right, record_id, captures):
    old, new = (state["observations"][record_id] for state in (left, right))
    _check_current_implementation_issuer(new["implementation"], captures)
    if canonical_bytes(old) == canonical_bytes(new):
        return
    _strip_implementation_issuer(old["implementation"])
    _strip_implementation_issuer(new["implementation"])
    _strip_maintenance_issuer(old["basis"])
    _strip_maintenance_issuer(new["basis"])
    _require(canonical_bytes(old) == canonical_bytes(new),
             "unselected source, syntax, prose or maintenance identity changed")
    prior, current = (state["records"][record_id] for state in (left, right))
    _require(current["status"] == "pending" and current["current_acknowledgment_id"] is None
             and current["reasons"] == sorted(set(prior["reasons"]) | {"producer-incompatible"}),
             "producer requalification must reopen review without acknowledging it")
    for record in (prior, current):
        _strip_maintenance_issuer(record["last_present_basis"])
        for key in ("status", "current_acknowledgment_id", "reasons"):
            record.pop(key)
    _require(canonical_bytes(prior) == canonical_bytes(current),
             "producer requalification changed review history or mapping")


def _rebind_graph_inventory_for_comparison(before, after, prior_hash, current_hash):
    prior = before["extensions"].get(TYPED_GRAPH_EXTENSION_KEY)
    current = after["extensions"].get(TYPED_GRAPH_EXTENSION_KEY)
    if prior is None or current is None:
        return  # The full extension comparison still checks graph presence.
    for graph, expected_hash in ((prior, prior_hash), (current, current_hash)):
        try:
            inputs = validate_typed_graph(graph)["input_hashes"]
        except KnowledgeGraphError:
            inputs = {}
        _require(inputs.get("inventory") == expected_hash,
                 "typed graph commitments differ from the checked inventories")

    # Validation verifies both aggregate hashes. Only these two derived values
    # may differ when the checked inventory gains the selected exports.
    current["input_hashes"]["inventory"] = prior_hash
    current["input_hashes"]["aggregate"] = prior["input_hashes"]["aggregate"]


@dataclass(frozen=True)
class ScopedRepairBoundary:
    """Original global inputs and the only concept pages allowed to change."""

    options: Any
    prepared_inputs: Any
    paths: frozenset[str]
    pages: frozenset[str]
    wiki_hashes: tuple[str, str]
    producer: Any
    markdown_hashes: dict[str, str]
    package_hash: str

    def assert_current(self) -> None:
        p = self.prepared_inputs
        p.committed_state.assert_current()
        _require(_source_current(p.source_snapshot), "source or selection changed during repair")
        _require(wiki_input_hashes(self.options.wiki_dir) == self.wiki_hashes, "wiki inputs changed during repair")
        _require(_markdown_hashes(self.options.wiki_dir) == self.markdown_hashes, "Markdown bytes changed during repair")
        self.assert_analysis_current()

    def assert_analysis_current(self) -> None:
        p = self.prepared_inputs
        _require(_source_current(p.source_snapshot), "source or selection changed during repair")
        _require(implementation_hash() == self.package_hash, "installed provider changed during repair")
        current = _recapture(
            p.inventory_result.extractor_registry, p.source_snapshot.root,
            self.options.helper_cache_dir, {language for language, files in p.source_snapshot.files_by_language.items() if files},
        )
        _require(current == p.inventory_result.analysis_components, "provider, helper or runtime changed during repair")

    def validate_markdown(self, root) -> None:
        candidate = _markdown_hashes(root)
        _require(candidate.keys() == self.markdown_hashes.keys(), "page creation/removal needs full review")
        allowed = self.pages | {"log.md"}
        _require(all(candidate[k] == v for k, v in self.markdown_hashes.items() if k not in allowed),
                 "unselected Markdown bytes changed")

    def _historical_js_entries_without_exports(self) -> dict[str, dict[str, Any]]:
        # A previously invalid JS module can gain named exports while its
        # bytes stay fixed. Reproduce the committed full hash by removing
        # only that formerly absent field on selected modules.
        p = self.prepared_inputs
        entries = {}
        for page in self.pages:
            baseline = p.manifest.evidence_baselines.get(page)
            if baseline is None or baseline.unknown_reason != "invalid-inventory-shape":
                continue
            basis = baseline.basis
            if (basis is None or basis.scope != MODULE_OBSERVATION_SCOPE
                    or basis.extractor_ref != "llm-wiki/extractor/javascript"
                    or basis.source_path not in self.paths
                    or basis.source_content_hash != p.source_snapshot.captured_content_hashes.get(basis.source_path)):
                continue
            entry = p.inventory[basis.source_path]
            exports = entry.get("exports")
            if (entry.get("language") != "javascript" or not isinstance(exports, list) or not exports
                    or any(not isinstance(name, str) or not name.strip() or name in {"*", "=", "default"}
                           for name in exports)):
                continue
            without_exports = {key: value for key, value in entry.items() if key != "exports"}
            if p.manifest.sources[basis.source_path].get("semantic_hash") == semantic_hash_for_file(without_exports):
                entries[basis.source_path] = without_exports
        return entries

    def validate_plan(self, plan: KnowledgeCommitPlan) -> None:
        """Verify the full candidate, including globals, before root publication."""
        p = self.prepared_inputs
        self.assert_analysis_current()
        self.validate_markdown(self.options.wiki_dir)
        old = p.committed_state.artifacts.knowledge
        writes = {item.relative_path: item for item in plan.storage_objects}

        def read_object(name, maximum):
            item = writes.get(name)
            data = item.content if item is not None else p.committed_state.artifacts.storage_objects[name]
            _require(len(data) <= maximum, "planned native object exceeds its reader limit")
            return data

        validated = validate_knowledge_artifacts(
            surface_index_bytes=plan.surface_index.content,
            knowledge_index_bytes=plan.knowledge_index.content,
            manifest=plan.committed_manifest,
            object_reader=read_object,
        )
        new = validated.knowledge
        _require(canonical_bytes(asdict(new.bundle.producer)) == canonical_bytes(asdict(self.producer)),
                 "candidate producer differs from the checked current analysis")
        before, after = (json.loads(json.dumps(knowledge_index_to_payload(k))) for k in (old, new))
        before_snapshot = before["bundle"]["snapshot"]["extensions"]
        after_snapshot = after["bundle"]["snapshot"]["extensions"]
        current_hash = hash_inventory(p.inventory)
        _require(after_snapshot.get(INVENTORY_HASH_EXTENSION) == current_hash,
                 "candidate inventory differs from the checked current analysis")
        prior_hash = before_snapshot[INVENTORY_HASH_EXTENSION]
        historical_js_entries = {}
        if prior_hash != current_hash:
            historical_js_entries = self._historical_js_entries_without_exports()
            _require(hash_inventory(p.inventory | historical_js_entries) == prior_hash,
                     "global source, options or repository basis changed")
            after_snapshot[INVENTORY_HASH_EXTENSION] = prior_hash
            _rebind_graph_inventory_for_comparison(before, after, prior_hash, current_hash)
        # The checked full analysis owns the new producer. It may requalify
        # identical known observations, never launder changed or unknown ones.
        # Revision and snapshot roots are transaction metadata. All other
        # source inputs/options and repository identity must remain unchanged.
        for payload in (before, after):
            payload["bundle"].pop("producer")
            payload["bundle"]["repository"].pop("evaluated_revision", None)
            payload["bundle"]["snapshot"].pop("markdown_snapshot_hash", None)
            payload["bundle"]["snapshot"].pop("surface_index_hash", None)
        _require(canonical_bytes(before["bundle"]) == canonical_bytes(after["bundle"]),
                 "global source, options or repository basis changed")
        allowed = {c["locator"] for c in before["concepts"] if c["document"]["canonical_path"] in self.pages | {"log.md"}}
        left = {c["locator"]: c for c in before["concepts"]}
        right = {c["locator"]: c for c in after["concepts"]}
        _require(left.keys() == right.keys(), "concept creation or retirement needs full review")
        for key in left.keys() - allowed:
            _strip_concept_issuers(left[key])
            _strip_concept_issuers(right[key], current_captures=p.inventory_result.implementation_observations or {})
        _require(all(canonical_bytes(left[k]) == canonical_bytes(right[k]) for k in left.keys() - allowed),
                 "unselected concept facts changed")
        _require(
            _multiset(r for r in before["relationships"] if r["from"] not in allowed)
            == _multiset(r for r in after["relationships"] if r["from"] not in allowed),
            "unselected relationship facts changed",
        )
        for payload in (before, after):
            extensions = payload["extensions"]
            # This closed operational extension commits globally collected
            # observations/cache inputs, not refreshed per-concept evidence.
            extensions.pop("llm-wiki/sync-analysis-v2", None)
            binding = extensions.get("llm-wiki/maintenance-binding")
            if binding is not None:
                binding.pop("state_hash", None)
            sections = extensions.get(SECTION_OWNERSHIP_EXTENSION_KEY)
            if sections is not None:
                sections["pages"] = [row for row in sections["pages"] if row["page_locator"] not in allowed]
        changed = [key for key in before["extensions"].keys() | after["extensions"].keys()
                   if key not in before["extensions"] or key not in after["extensions"]
                   or canonical_bytes(before["extensions"][key]) != canonical_bytes(after["extensions"][key])]
        _require(not changed, "global graph, custody or unselected sections changed: "
                 + ", ".join(json.dumps(key[:128]) for key in sorted(changed)[:3]))
        left_manifest, right_manifest = (json.loads(json.dumps(m.to_payload()))
                                         for m in (p.manifest, plan.committed_manifest))
        for path, entry in historical_js_entries.items():
            prior_semantic_hash = semantic_hash_for_file(entry)
            current_semantic_hash = semantic_hash_for_file(p.inventory[path])
            prior_source = left_manifest["sources"][path]
            current_source = right_manifest["sources"].get(path, {})
            _require(prior_source.get("semantic_hash") == prior_semantic_hash
                     and current_source.get("semantic_hash") == current_semantic_hash,
                     "selected source semantic commitments differ from the checked inventories")
            current_source["semantic_hash"] = prior_semantic_hash
        left_state, right_state = left_manifest["maintenance_state"], right_manifest["maintenance_state"]
        _require(left_state is not None and right_state is not None, "maintenance custody disappeared")
        assert left_state is not None and right_state is not None
        _require(right_state["generation"] >= left_state["generation"], "maintenance generation regressed")
        for record_id, observation in list(left_state["observations"].items()):
            if observation["target"]["canonical_path"] not in self.pages:
                _require(record_id in right_state["observations"] and record_id in right_state["records"],
                         "unselected maintenance identity disappeared")
                _check_maintenance_requalification(left_state, right_state, record_id,
                                                   p.inventory_result.implementation_observations or {})
                continue
            _require(record_id in right_state["observations"] and record_id in right_state["records"],
                     "selected maintenance identity disappeared")
            prior_record, current_record = left_state["records"][record_id], right_state["records"][record_id]
            _require(all(canonical_bytes(prior_record[k]) == canonical_bytes(current_record[k]) for k in
                         ("acknowledgment_history", "coordinate_history", "target_history")),
                     "repair changed review history or semantic identity")
            _require(current_record["current_acknowledgment_id"] in (None, prior_record["current_acknowledgment_id"])
                     and (prior_record["status"] != "pending" or current_record["status"] == "pending"),
                     "repair cannot acknowledge review")
            for state in (left_state, right_state):
                state["observations"].pop(record_id)
                state["records"].pop(record_id)
        for state in (left_state, right_state):
            state.pop("generation")
        for payload in (left_manifest, right_manifest):
            payload.pop("artifact_hashes", None)
            payload.pop("maintenance_state_hash", None)
            evidence = payload["evidence_baselines"]
            assert isinstance(evidence, dict)
            for page in self.pages:
                evidence.pop(page, None)
        _require(canonical_bytes(left_manifest) == canonical_bytes(right_manifest),
                 "unselected manifest facts or maintenance history changed")


def prepare_boundary(options, prepared) -> ScopedRepairBoundary:
    """Accept an adopted unchanged-source repair after complete revalidation."""
    from .knowledge_orchestration import (
        RuntimeLiveEvaluationInputs, build_runtime_live_evaluation,
        runtime_generation_options, runtime_source_snapshot_hash, RUNTIME_GENERATION_OPTION_DEFAULTS,
    )

    p = prepared
    _require(not p.seed_manifest and not p.repair_only and p.committed_state is not None
             and p.committed_state.artifacts is not None, "complete committed authority is required")
    assert p.committed_state is not None and p.committed_state.artifacts is not None
    paths = frozenset(options.repair_paths)
    _require(p.manifest.maintenance_state is not None, "ordinary maintenance ownership and its recovery preimage are required")
    _require(not replace(p.diff, generated_page_repairs={}).has_changes
             and all(owner.source_path in paths for owner in p.diff.generated_page_repairs.values()),
             "mixed source edits, retirement or projection repairs require full review")
    _require(not p.surface_plan.has_work and not p.infrastructure_plan.has_changes
             and not p.source_selection_prune.deselected_source_paths,
             "surface, infrastructure or selection changes require full review")
    for path in sorted(paths):
        _require(path in p.manifest.sources and path in p.inventory
                 and path in p.source_snapshot.captured_content_hashes,
                 f"requested source is not previously owned, selected and documentable: {json.dumps(path[:256])}")
        baselines = [b for name, b in p.manifest.evidence_baselines.items()
                     if p.manifest.page_source_mappings[name].source_path == path]
        _require(bool(baselines) and all(b.is_known or b.unknown_reason == "invalid-inventory-shape" for b in baselines),
                 "requested evidence has unsupported or unavailable provenance")
        _require(all(b.is_known for b in baselines) or path in p.evidence_refresh_sources,
                 "requested invalid evidence does not normalize successfully")
    artifacts = p.committed_state.artifacts
    wiki_hashes = wiki_input_hashes(options.wiki_dir)
    _require(wiki_hashes[0] == artifacts.knowledge.bundle.snapshot.markdown_snapshot_hash,
             "canonical Markdown changed since the committed snapshot")
    live = build_runtime_live_evaluation(RuntimeLiveEvaluationInputs(
        knowledge=artifacts.knowledge, manifest=p.manifest, inventory=p.inventory,
        source_snapshot=p.source_snapshot,
        generation_options=runtime_generation_options(
            surfaces=p.surface_plan.surfaces, generation_inputs=p.surface_plan.generation_inputs,
            include_tests=options.include_tests, preserve_semantic=options.preserve_semantic,
        ), generation_option_defaults=RUNTIME_GENERATION_OPTION_DEFAULTS,
        generation_option_allowlist=tuple(RUNTIME_GENERATION_OPTION_DEFAULTS),
        analysis_components=p.inventory_result.analysis_components,
        infrastructure_inventory=p.infrastructure_plan.inventory,
        extractor_registry=p.inventory_result.extractor_registry,
        plugin_extractor_components=p.inventory_result.plugin_components,
        plugin_components=p.inventory_result.producer_plugin_components,
    ))
    prior = artifacts.knowledge.bundle.producer
    _require(not prior.plugins and not live.producer.plugins,
             "plugin capture requires a full owning update")

    def annotations(producer):
        return {"producer": producer.extensions, "components": {
            component.component_id: {k: v for k, v in component.extensions.items() if k != ac.EXTENSION}
            for component in (producer.tool, *producer.extractors)
        }}

    _require(canonical_bytes(annotations(prior)) == canonical_bytes(annotations(live.producer)),
             "producer annotations or component selection changed")
    _require(all(ac.component_record(c) is not None for c in (live.producer.tool, *live.producer.extractors)),
             "complete current producer analysis commitments are required; version labels are insufficient")
    _require(artifacts.knowledge.bundle.snapshot.generation_options_hash == live.generation_options_hash
             and artifacts.knowledge.bundle.snapshot.source_snapshot_hash == runtime_source_snapshot_hash(
                 p.source_snapshot, generation_inputs=p.surface_plan.generation_inputs,
                 plugin_lock_path=p.inventory_result.plugin_lock_path,
                 plugin_lock_hash=p.inventory_result.plugin_lock_hash),
             "global source or generation policy changed")
    pages = frozenset(name for name, owner in p.manifest.page_source_mappings.items() if owner.source_path in paths)
    # A shared producer can advance only after every retained known observation
    # is reproduced. Unselected unknowns stay unknown in the candidate; the
    # complete plan check also protects graph facts, custody and page bytes.
    for concept in artifacts.knowledge.concepts:
        page = concept.document.canonical_path
        baseline = p.manifest.evidence_baselines.get(page)
        if baseline is None or (page not in pages and not baseline.is_known):
            continue
        recorded = baseline.basis
        current = live.concept_bases.get(concept.locator)
        _require(recorded is not None and current is not None and current.is_known,
                 "complete captured source coordinates and valid fresh evidence are required")
        assert recorded is not None and current is not None
        _require((recorded.scope, recorded.source_path, recorded.extractor_ref, recorded.source_content_hash)
                 == (current.scope, current.source_path, current.extractor_ref, current.source_content_hash),
                 "captured source coordinates or bytes differ from current evidence")
        _require(not recorded.is_known or recorded.concept_observation_hash == current.concept_observation_hash,
                 "known observation changed despite unchanged source; full review is required")
    package_hash = implementation_hash()
    _require(package_hash is not None, "installed provider identity is unavailable")
    assert package_hash is not None
    boundary = ScopedRepairBoundary(options, p, paths, pages, wiki_hashes, live.producer,
                                    _markdown_hashes(options.wiki_dir), package_hash)
    boundary.assert_current()
    return boundary
