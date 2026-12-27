"""Retire missing-source modules only when their complete renderer output is known."""

from collections import Counter, defaultdict, deque
from collections.abc import Mapping
from dataclasses import dataclass, field

from llm_wiki_engine.filesystem_guard import unlink_guarded_bytes
from llm_wiki_engine.historical_sources import STALE_HEADER, read_records, latest_released_pages
from llm_wiki_engine.host import emit
from llm_wiki_engine.knowledge_evidence import is_valid_sha256, sha256_bytes
from llm_wiki_engine.knowledge_links import iter_retained_page_links
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.knowledge_storage import MAX_EXPANDED_BYTES
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.markdown_sections import normalize_markdown
from llm_wiki_engine.source_retirement import SourceRetirementError
from llm_wiki_engine.validation import portable_path_key
from .source_snapshot import confirmed_missing_source_paths

EXTENSION = "llm-wiki/generated-module-bodies"
_HEADER = STALE_HEADER.encode()


def rendered_hash(text):
    return sha256_bytes(normalize_markdown(text).encode())


def _basis(manifest, path):
    baseline = manifest.evidence_baselines.get(path)
    if baseline is not None and baseline.is_known:
        return baseline.basis
    tombstone = manifest.tombstones.get(path)
    if tombstone is not None and tombstone.reason == "source-missing":
        return tombstone.last_valid_basis
    return None


def body_records(manifest, rendered, prior, moved=()):
    """Carry commitments only across an identical source coordinate and source hash.

    ``moved`` names the pages of former modules that made room for others.
    """
    previous = prior.knowledge.extensions.get(EXTENSION, {}) if prior is not None else {}
    if not previous and not rendered:
        return {}
    if not isinstance(previous, Mapping):
        previous = {}
    former = {new: old for old, new in dict(moved).items()}
    records = {}
    for path, owner in manifest.page_source_mappings.items():
        if owner.scope != "module":
            continue
        basis = _basis(manifest, path)
        if basis is None:
            continue
        row = previous.get(former.get(path, path), {})
        if path in rendered and path in manifest.evidence_baselines:
            records[path] = {"source": owner.source_path, "source_hash": basis.source_content_hash,
                             "body_hash": rendered[path]}
        elif (isinstance(row, Mapping) and row.get("source") == owner.source_path
              and row.get("source_hash") == basis.source_content_hash and is_valid_sha256(row.get("body_hash"))):
            records[path] = row
    return records


@dataclass(frozen=True)
class DeselectedPageEvidence:
    """Whole-body evidence for concept pages leaving the selected scope."""

    edited: int = 0
    unverified: int = 0


def _matches_generated_body(manifest, path, raw, row):
    body = raw.removeprefix(_HEADER) if path in manifest.tombstones else raw
    return sha256_bytes(body) == row["body_hash"]


def inspect_deselections(wiki_dir, manifest, committed, paths) -> DeselectedPageEvidence:
    """Inspect prior mappings before pruning. This does not select pages for deletion."""
    if not paths:
        return DeselectedPageEvidence()
    committed.require_for(wiki_dir)
    records = body_records(manifest, {}, committed.artifacts)
    edited = unverified = 0
    with StorageReadSession(wiki_dir).phase() as reader:
        for path in paths:
            if not (wiki_dir / path).is_file():
                continue
            row = records.get(path)
            if row is None:
                # Entity pages and legacy modules may lack a full renderer
                # commitment. Membership alone cannot establish authorship.
                unverified += 1
            elif not _matches_generated_body(manifest, path, reader.read(path, MAX_EXPANDED_BYTES), row):
                edited += 1
    return DeselectedPageEvidence(edited, unverified)


@dataclass(frozen=True)
class ModuleRetirementPlan:
    """Potential removals and retained pages, independent of write permission."""

    candidates: dict[str, tuple[str, str]] = field(default_factory=dict)
    edited: int = 0
    unverified: int = 0


def plan(options, manifest, committed, snapshot, inventory, transitions, generation_inputs) -> ModuleRetirementPlan:
    """Select exact preimages before sync can change either pages or source mappings."""
    if (transitions is None or options.repair_paths
            or options.initialize_surfaces or snapshot.only_files is not None):
        return ModuleRetirementPlan()
    claimed = {portable_path_key(path) for item in transitions.transitions
               for path in (item.old_path, item.source_path, item.final_path) if path is not None}
    claimed.update(portable_path_key(path) for item in transitions.retained if item.moved
                   for path in (item.old_path, item.final_path))
    claimed.update(portable_path_key(item.path) for item in transitions.retained_page_repairs)
    archived = read_records(generation_inputs).keys() | latest_released_pages(generation_inputs).keys()
    owners = Counter(manifest.page_source_mappings.values())
    paths = Counter(portable_path_key(path) for path in manifest.page_source_mappings)
    outgoing = {
        path: owner for path, owner in manifest.page_source_mappings.items()
        if owner.scope == "module" and owner.source_path not in inventory
        and portable_path_key(path) not in claimed and path not in archived
        and owners[owner] == 1 and paths[portable_path_key(path)] == 1
    }
    missing = confirmed_missing_source_paths(snapshot, {owner.source_path for owner in outgoing.values()})
    if not missing:
        return ModuleRetirementPlan()
    committed.require_for(options.wiki_dir)
    records = body_records(manifest, {}, committed.artifacts)
    result = {}
    edited = unverified = 0
    describe_removals = options.force or options.dry_run
    with StorageReadSession(options.wiki_dir).phase() as reader:
        for path, owner in sorted(outgoing.items()):
            if owner.source_path not in missing or not (options.wiki_dir / path).is_file():
                continue
            row = records.get(path)
            if row is None:
                unverified += 1
                if describe_removals:
                    emit(f"  KEEP module: {path} (missing generated-body evidence). Restore the matching source "
                         "and wiki snapshot, run sync --rebuild-knowledge, then preview the deletion again.")
                continue
            raw = reader.read(path, MAX_EXPANDED_BYTES)
            if not _matches_generated_body(manifest, path, raw, row):
                edited += 1
                if describe_removals:
                    emit(f"  KEEP module: {path} (page differs from the generated body)")
                continue
            result[path] = (owner.source_path, sha256_bytes(raw))
    return ModuleRetirementPlan(result, edited, unverified)


def confirm_absence(snapshot, sources):
    if confirmed_missing_source_paths(snapshot, sources) != sources:
        raise SourceRetirementError("A module source returned during retirement. Preview sync again.")


def retained_documents(content_by_path, reader):
    """Include nested and root Markdown outside the generated page registry."""
    yield from content_by_path.items()
    for page in reader.root.rglob("*"):
        if page.suffix.casefold() != ".md":
            continue
        relative = page.relative_to(reader.root)
        if (relative.parts[0] == "legacy" or relative.parts[0].startswith(DEFAULT_LAYOUT.page_move_recovery_prefix)
                or relative.as_posix() in content_by_path):
            continue
        path = relative.as_posix()
        yield path, decode_markdown_bytes(reader.read(path, MAX_EXPANDED_BYTES), page=str(page))


def local_alias_resolver(live_wiki_dir, candidates):
    """Require an actual filesystem alias before treating a spelling as a retained link."""
    candidate_spellings = {portable_path_key(path): path for path in candidates}

    def resolve_local_alias(path):
        canonical = candidate_spellings.get(portable_path_key(path))
        if canonical is not None:
            # A staged preview can be on a volume with different casing rules.
            try:
                if (live_wiki_dir / path).samefile(live_wiki_dir / canonical):
                    return canonical
            except (FileNotFoundError, NotADirectoryError):
                pass
        return None

    return resolve_local_alias


def retire(wiki_dir, candidates, snapshot, surface, live_wiki_dir):
    """Check links in the final projected pages, then unlink against the planned bytes."""
    from markdown_it import MarkdownIt

    # Only the block rules are needed for reference definitions. They resolve
    # continuations, container prefixes and duplicate labels as CommonMark does.
    parser = MarkdownIt("commonmark", {"maxNesting": 64}).disable("inline")

    def reference_destinations(content):
        if "]:" in content:
            environment = {}
            parser.parse(content, environment)
            for record in environment.get("references", {}).values():
                yield record["href"]

    resolve_local_alias = local_alias_resolver(live_wiki_dir, candidates)
    links = defaultdict(set)
    protected = set()
    with StorageReadSession(wiki_dir).phase() as reader:
        for origin, target in iter_retained_page_links(
            surface.pages, retained_documents(surface.content_by_path, reader),
            reference_destinations=reference_destinations, resolve_local_alias=resolve_local_alias,
        ):
            if target in candidates:
                links[origin].add(target)
                if origin not in candidates:
                    protected.add(target)
    queue = deque(protected)
    while queue:
        for target in links[queue.popleft()] - protected:
            protected.add(target)
            queue.append(target)
    selected = candidates.keys() - protected
    confirm_absence(snapshot, {candidates[path][0] for path in selected})
    with StorageReadSession(wiki_dir).phase() as reader:
        for path in sorted(selected):
            raw = reader.read(path, MAX_EXPANDED_BYTES)
            if sha256_bytes(raw) != candidates[path][1]:
                raise SourceRetirementError(f"Module page {path!r} changed after retirement planning. Preview sync again.")
    for path in sorted(selected):
        unlink_guarded_bytes(reader.root / path, expected=reader.observations[path].content)
        emit(f"  RETIRE generated module: {path}")
    for path in sorted(protected):
        emit(f"  KEEP module: {path} (referenced by a retained wiki page)")
    return selected
