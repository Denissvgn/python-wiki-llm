"""Read-only ownership decisions for a trusted caller with pinned Git inputs.

The caller authenticates repository and user IDs, the target tip, head event,
writer attestations and accepted reviews independently of PR contents. Neither
a branch name, a digest nor a successful decision confers write authority.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace

from llm_wiki_engine.knowledge_evidence import hash_json
from llm_wiki_engine.knowledge_storage import MAX_OBJECT_BYTES
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.source_selection import validate_persisted_source_selection_identity
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME
from llm_wiki_engine.validation import portable_path_key

from .change_selection import _safe_diff_path
from .drift_content import ContentMismatch, ContentVerification, manifest_present, verify_generated_content
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_lookups import LookupLimits
from .drift_owners import _generator_inventory
from .drift_python import PythonExport
from .drift_report import build_drift_report
from .drift_snapshots import DriftSnapshots
from .publication_impact import publication_target_observation
from .sync_analysis import compute_sync_diff
from .team import TEAM_CONFIG_PATH, TeamConfigError, WikiOwnership, accepted_ownership, ownership_root


def _identity(value: str) -> bool:
    return type(value) is str and bool(value) and value == value.strip() and value.isprintable()


def _identities(values: tuple[str, ...]) -> None:
    if type(values) is not tuple or not all(_identity(value) for value in values):
        raise ValueError("Expected a tuple of complete authenticated identities")


@dataclass(frozen=True)
class AuthenticatedWriter:
    """Verified principal for this exact ref, commit and integration basis."""

    repository_id: str
    branch: str
    identity: str
    head_sha: str
    target_sha: str


@dataclass(frozen=True)
class Change:
    target_repository_id: str
    target_branch: str
    head_repository_id: str
    branch: str
    head_sha: str
    writer: AuthenticatedWriter | None = None
    queued: bool = False  # The head is a merge group that the host built on the base.


@dataclass(frozen=True)
class NarrativeTopic:
    """Accepted source-relative inputs for a wiki-relative page or ATX section."""

    topic: str
    owner: str
    sources: tuple[str, ...]
    path: str
    anchor: str | None
    reviewers: tuple[str, ...]

    def __post_init__(self) -> None:
        _identities(self.reviewers)
        if (not _identity(self.topic) or not _identity(self.owner)
                or not self.sources or type(self.sources) is not tuple
                or (self.anchor is not None and not _identity(self.anchor))):
            raise ValueError("Expected a named narrative topic, owner and source paths")


@dataclass(frozen=True)
class AcceptedReview:
    """Authenticated still-current decision from the accepted review ledger."""

    repository_id: str
    reviewer: str
    topic: str
    basis: str


@dataclass(frozen=True)
class AcceptedPolicy:
    """Host grants and rule inputs at the actual target tip, never the PR head."""

    repository_id: str
    tip_sha: str
    wiki_dir: str
    source_root: str = "."
    writer_ids: tuple[str, ...] = ()
    topics: tuple[NarrativeTopic, ...] = ()
    reviews: tuple[AcceptedReview, ...] = ()
    public_api: tuple[PythonExport, ...] = ()
    boundaries: tuple[tuple[str, str], ...] = ()
    manifests: tuple[str, ...] = ()
    lockfiles: tuple[str, ...] = ()
    required_analysis: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _identities(self.writer_ids)
        if len({t.topic for t in self.topics}) != len(self.topics):
            raise ValueError("Duplicate narrative topic")


@dataclass(frozen=True)
class OwnershipDecision:
    report: dict
    content: ContentVerification
    verified_writer: bool
    pending_refresh: bool
    generated_paths: tuple[str, ...]
    authored_paths: tuple[str, ...]
    reviewed_topics: tuple[str, ...]


def _source_root(snapshots: DriftSnapshots) -> str:
    return snapshots.head.proposed.snapshot.root.relative_to(snapshots.head.root).as_posix()


def _authority(
    snapshots: DriftSnapshots, policy: AcceptedPolicy, change: Change, gaps: set[str],
) -> tuple[WikiOwnership | None, bool]:
    try:
        owner = accepted_ownership(
            snapshots.policy.get(TEAM_CONFIG_PATH.as_posix()), wiki_dir=policy.wiki_dir,
        )
    except TeamConfigError:
        gaps.add("Invalid accepted team policy or mismatched wiki root")
        return None, False
    if (policy.tip_sha != snapshots.policy_sha or policy.repository_id != change.target_repository_id
            or change.head_sha != snapshots.head.sha
            or snapshots.policy_sha == snapshots.head.sha
            or policy.source_root != _source_root(snapshots)
            or not all(_identity(v) for v in (policy.repository_id, change.target_branch,
                                               change.head_repository_id, change.branch))
            or (owner.trunk_owned and owner.trunk != change.target_branch)):
        gaps.add("Event, accepted target and comparison identities disagree")
        return owner, False
    if change.queued:
        # The parent of a merge group can still wait in the queue. It describes
        # the state before this change, while policy stays with the target tip.
        if snapshots.queued_on_target is None or not snapshots.queued_on_target():
            gaps.add("Merge group comparison requires complete history and a base built on the target")
            return owner, False
    elif snapshots.pr_merge_base is None or snapshots.pr_merge_base() != snapshots.base.sha:
        gaps.add("PR comparison requires complete history and the unique target/head merge base")
        return owner, False

    attestation = change.writer
    verified = (
        owner.trunk_owned and owner.may_write(change.branch)
        and change.head_repository_id == policy.repository_id
        and attestation is not None and _identity(attestation.identity)
        and attestation.identity in policy.writer_ids
        and attestation.repository_id == policy.repository_id
        and attestation.branch == change.branch
        and attestation.head_sha == snapshots.head.sha
        and attestation.target_sha == snapshots.policy_sha
    )
    if verified and snapshots.base.sha != snapshots.policy_sha:
        gaps.add("Writer freshness requires the integration tree against the accepted tip")
        return owner, False
    return owner, verified


def _wiki_changes(
    snapshots: DriftSnapshots, wiki_dir: str, owner: WikiOwnership | None,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    generated: set[str] = set()
    authored: set[str] = set()
    prefix = "" if wiki_dir == "." else wiki_dir + "/"
    key = portable_path_key(prefix)
    for path in sorted(snapshots.changed_paths):
        if not portable_path_key(path).startswith(key):
            continue
        relative = "/".join(path.split("/")[prefix.count("/"):])
        if owner and path.startswith(prefix) and owner.is_authored(relative):
            authored.add(relative)
        else:
            generated.add(relative)
    # A case-only root rename can put both sides at the same relative
    # destination. Keep the stricter obligation once per reported path.
    return tuple(sorted(generated)), tuple(sorted(authored - generated))


def _finding(
    kind: str, path: str, reason: str, repair: str, *, rule: str = "ownership",
    section: str = "page", source: str | None = None, entity: str | None = None,
    ownership: str = "generated", expected: str | None = None, actual: str | None = None,
) -> dict:
    return {
        "rule": rule, "entity": entity or path, "kind": kind, "source": source or path,
        "before": actual, "after": reason if actual is None and expected is None else expected,
        "target": {"path": path, "section": section}, "ownership": ownership,
        "expected_digest": expected, "actual_digest": actual, "reason": reason, "repair": repair,
    }


def _structural(item: ContentMismatch, kind: str, *, pending: bool = False) -> dict:
    delta = item.difference
    return _finding(
        kind, item.path, ("Pending trunk refresh: " if pending else "") + delta.reason,
        "Leave the generated page to the trunk writer" if pending else "Refresh the generated section",
        rule="generated-head", section=delta.locator, source=item.source,
        entity=item.path if delta.row_key is None else hash_json([item.path, delta.row_key]),
        expected=delta.expected_hash, actual=delta.actual_hash,
    )


def _manifest_changed(snapshots: DriftSnapshots, content: ContentVerification) -> bool:
    source = snapshots.head.accepted
    manifest = content.mapping.head.manifest
    if not manifest or not source.admission.complete:
        raise ValueError("Incomplete manifest or source inventory")
    validate_persisted_source_selection_identity(
        manifest.generation_inputs, source.snapshot.source_selection_identity,
        operation="lint", live_selection_inputs=source.snapshot.source_selection_inputs,
    )
    inventory = _generator_inventory(source, frozenset(manifest.sources))
    return compute_sync_diff(
        manifest, inventory, str(source.snapshot.root), source_content_hashes=source.snapshot.hashes_for(inventory),
    ).has_changes


def _narratives(
    snapshots: DriftSnapshots, policy: AcceptedPolicy, findings: list[dict], limits: LookupLimits,
) -> tuple[RuleFacts, tuple[str, ...]]:
    """Bind the entire watched source set and exact available content to its owner."""
    collector = Collector("topic-reviews", "head")
    reviewed = []
    gaps: set[str] = set()
    before = snapshots.base.accepted
    after = snapshots.head.accepted
    session = StorageReadSession(snapshots.head.root / policy.wiki_dir, max_bytes=limits.bytes)
    with session.phase():
        for topic in policy.topics:
            path = _safe_diff_path(topic.path)
            target = (session.root / path).relative_to(snapshots.head.root).as_posix()
            sources = sorted(_safe_diff_path(p) for p in topic.sources)
            old, current = (
                {p: side.snapshot.captured_content_hashes.get(p) for p in sources}
                for side in (before, after)
            )
            try:
                if target not in snapshots.head_paths:
                    raise ValueError("Missing exact committed narrative destination")
                raw = session.read(path, MAX_OBJECT_BYTES)
                observed = publication_target_observation({"wiki_page": path, "anchor": topic.anchor}, raw)
            except (OSError, ValueError):
                observed = {"state": "unavailable", "hash": None}
            available = observed["state"] == "available" and all(
                current[p] and p in after.admission.paths and after.admission.paths[p].complete
                for p in sources
            )
            basis = None
            if not available:
                gaps.add(f"Unavailable narrative facts or content for {topic.topic}")
            elif old == current and target not in snapshots.changed_paths:
                continue
            else:
                basis = hash_json({
                    "repository": policy.repository_id, "profile": snapshots.head.profile,
                    "wiki": policy.wiki_dir, "topic": asdict(topic), "facts": current, "target": observed,
                })
                if any(
                    review.repository_id == policy.repository_id and review.topic == topic.topic
                    and review.basis == basis and _identity(review.reviewer)
                    and review.reviewer in topic.reviewers for review in policy.reviews
                ):
                    reviewed.append(topic.topic)
                    continue
            findings.append(_finding(
                "review", path, "Review the affected narrative with its owner",
                "Update the prose or record an authenticated still-current review",
                rule="narrative", section=topic.anchor or "page", source=sources[0], entity=topic.topic,
                ownership=topic.owner, expected=basis, actual=observed["hash"],
            ))
    row = collector.row(
        "narrative", observed=len(policy.topics), emitted=len(policy.topics) - len(gaps),
        reason=", ".join(sorted(gaps)) or None,
        recovery="Restore the mapped source and unique review target" if gaps else None,
    )
    return RuleFacts("narrative", "1", (collector,), (row,), limitations=tuple(gaps)), tuple(sorted(reviewed))


def evaluate_ownership(
    snapshots: DriftSnapshots, *, policy: AcceptedPolicy, change: Change,
    lookup_limits: LookupLimits = LookupLimits(),
) -> OwnershipDecision:
    """Run inside open_drift_snapshots. Use the result only after successful exit.

    This is a PR drift check. Native integrity and write admission remain
    independent requirements. In particular no disposition authorizes delivery.
    """
    wiki = ownership_root(policy.wiki_dir)
    if wiki != ".":
        wiki = _safe_diff_path(wiki)
    policy = replace(policy, wiki_dir=wiki)
    gaps: set[str] = set()
    owner, writer = _authority(snapshots, policy, change, gaps)
    trusted = not gaps
    generated, authored = _wiki_changes(snapshots, wiki, owner)
    content = verify_generated_content(
        snapshots, wiki_dir=wiki, full_scope=writer, public_api=policy.public_api,
        boundaries=dict(policy.boundaries), manifests=policy.manifests,
        lockfiles=policy.lockfiles, lookup_limits=lookup_limits,
    )
    if not writer:
        content = content.attributed()
    trunk = bool(owner and owner.trunk_owned)
    claimed = change.writer is not None or (
        owner is not None and change.head_repository_id == policy.repository_id and owner.may_write(change.branch)
    )
    defer = trusted and trunk and not writer and not claimed
    findings = []
    # With both manifests, a page that differs is stale, whoever left it so.
    bound = bool(content.mapping.base.manifest and content.mapping.head.manifest)
    team = TEAM_CONFIG_PATH.as_posix()
    if trunk and not writer:
        if claimed:
            findings.append(_finding(
                "policy", team, "Unverified trunk writer identity",
                "Verify repository, principal, branch, head and accepted target", ownership="team",
            ))
        for path in generated:
            findings.append(_finding(
                "policy", path, "Unauthorized change to a trunk-owned path",
                "Revert the generated edit and use the authenticated trunk writer",
            ))
    if writer:
        prefix = "" if wiki == "." else wiki + "/"
        for path in generated:
            if prefix + path in snapshots.new_executables:
                findings.append(_finding(
                    "policy", path, "New executable in generated wiki",
                    "Remove executable permission from the generated path",
                ))
    if team in snapshots.changed_paths:
        findings.append(_finding(
            "review", team, "Proposed team policy change", "Review the policy separately",
            ownership="team",
        ))
    for items, kind in (
        (content.introduced, "review" if defer else "structural"),
        (content.base_debt, "structural" if writer else "base-debt"),
        (content.unclassified, "structural" if writer or (bound and not defer) else "review"),
    ):
        findings.extend(_structural(item, kind, pending=defer and kind == "review") for item in items)
    if content.unclassified and (writer or not bound):
        gaps.add("Unverified baseline for a generated obligation")
    pending = defer and bool(content.introduced or content.base_debt)
    if trunk:
        try:
            if _manifest_changed(snapshots, content):
                pending = defer
                findings.append(_finding(
                    "review" if defer else "policy", MANIFEST_FILENAME,
                    "Pending trunk manifest refresh" if defer else "Stale writer manifest",
                    "Refresh the manifest from the current source inventory",
                ))
        except (ValueError, KeyError, TypeError, OSError):
            if writer or content.reaches_wiki:
                gaps.add("Cannot verify current source and manifest bindings")
    narrative, reviewed = _narratives(
        snapshots, policy if trusted else replace(policy, reviews=()), findings, lookup_limits,
    )
    rules = content.definitions()
    rules[narrative.rule] = narrative.definition(required=False)
    for name in policy.required_analysis:
        if name not in rules:
            gaps.add("Unknown required analysis rule")
        else:
            rules[name]["required"] = True
    collector = Collector("accepted-policy", "target")
    row = collector.row(
        "ownership", observed=1, emitted=0 if gaps else 1, reason=", ".join(sorted(gaps)) or None,
        recovery="Verify accepted policy, repository and exact comparison inputs" if gaps else None,
    )
    authority = RuleFacts("ownership", "1", (collector,), (row,), limitations=tuple(gaps))
    rules[authority.rule] = authority.definition(required=True)
    facts = (*content.rules, *content.analysis, authority, narrative)
    baseline = "verified" if content.mapping.base.manifest else "unavailable"
    if not manifest_present(snapshots.base, wiki):
        baseline = "missing"
    incomplete = baseline != "verified" or any(
        not fact.complete and rules[fact.rule]["required"] for fact in facts
    )
    blocked = incomplete or any(f["kind"] in {"policy", "structural"} for f in findings)
    report = build_drift_report(
        comparison={
            "mode": "range", "base_sha": snapshots.base.sha, "head_sha": snapshots.head.sha,
            "source_root": _source_root(snapshots),
            "wiki_root": wiki, "baseline": baseline, "provider": snapshots.provider,
            "helpers": dict(snapshots.helpers),
            "scope_digest": hash_json([snapshots.head.profile, asdict(change), writer, asdict(lookup_limits)]),
            "policy_digest": hash_json([snapshots.policy_digest, asdict(policy)]),
        },
        rules=rules, coverage=[row for fact in facts for row in fact.coverage], findings=findings,
        limitations=sorted({gap for fact in facts for gap in fact.limitations}), fallbacks=[],
        writer={"disposition": "blocked" if blocked else "not-evaluated",
                "reasons": ["Incomplete required evidence" if incomplete else "Unresolved drift"] if blocked else []},
        display={}, runtime={},
    )
    return OwnershipDecision(report, content, writer, pending, generated, authored, reviewed)
