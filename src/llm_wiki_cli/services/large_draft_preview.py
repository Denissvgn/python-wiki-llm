"""Private, read-only eligibility for a pinned, prospective wiki commit.

The host authenticates the repository, installation, accepted target and last
landed wiki, writer attestation and lease independently of repository content.
It must supply a live lease reader, including the current target and candidate.
These diagnostics are neither a credential nor an execution or merge grant.
"""

from __future__ import annotations

import hashlib
import os
from collections.abc import Callable
from copy import deepcopy
from dataclasses import asdict, dataclass, field, replace
from datetime import date
from pathlib import Path

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest
from llm_wiki_engine.host import current_host, discarding_output, using_host
from llm_wiki_engine.knowledge_model import WorkingTreeState
from llm_wiki_engine.knowledge_storage import GIT_FAILURE_BYTES
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.maintenance_protocol import maintenance_write_operation
from llm_wiki_engine.source_selection import SourceSelectionError, locate_exact_repository_path
from llm_wiki_engine.validation import require_portable_relative_path, require_sha256

from . import sync_runtime
from .change_selection import GitRangeSelection
from .drift_ownership import AcceptedPolicy, Change, evaluate_ownership
from .drift_snapshots import DriftSnapshotError, DriftSnapshots, _PrivateHost, open_drift_snapshots
from .helper_runtime import PreparedHelperHandle
from .large_draft_policy import POLICY_PATH, SizeAssessment, _assess, _ceilings, _output_guards
from .sync_guards import SyncGuard, SyncGuardPlan
from .sync_service import SyncRequest
from .team import TEAM_CONFIG_PATH


@dataclass(frozen=True)
class DraftLease:
    """Current trusted host state. Expiry is an integer UTC Unix timestamp."""

    lease_id: str
    installation_id: str
    expires_at: int
    accepted: AcceptedPolicy
    change: Change
    accepted_wiki_digest: str
    host_limits: dict[str, int]
    log_date: str = field(default_factory=lambda: current_host().today().isoformat())


class StalePreview(ValueError):
    """The host must start again from the current verified landing."""


@dataclass(frozen=True)
class DraftPreview(SizeAssessment):
    binding_digest: str = ""
    output_digest: str = ""


def _validate_wiki(lease: DraftLease) -> None:
    require_sha256(lease.accepted_wiki_digest, digest_error=StalePreview("Missing accepted wiki digest"))
    require_portable_relative_path(lease.accepted.wiki_dir)


def _active(read_lease: Callable[[], DraftLease | None]) -> DraftLease:
    lease = deepcopy(read_lease())
    if (type(lease) is not DraftLease or type(lease.expires_at) is not int
            or lease.expires_at <= current_host().now().timestamp()
            or any(type(value) is not str or not value.strip() or value != value.strip() or not value.isprintable()
                   for value in (lease.lease_id, lease.installation_id))):
        raise StalePreview("Missing, expired or invalid active lease")
    try:
        if type(lease.log_date) is not str or date.fromisoformat(lease.log_date).isoformat() != lease.log_date:
            raise ValueError("Invalid generation date")
        _validate_wiki(lease)
        _ceilings(lease.host_limits)
    except ValueError as exc:
        raise StalePreview("Invalid lease basis or host envelope") from exc
    return lease


_LOCKS = {DEFAULT_LAYOUT.governance_lock, DEFAULT_LAYOUT.storage_lock}
_Blobs = dict[str, tuple[int, str]]


def _blobs(root: Path) -> _Blobs:
    """Fingerprint exact raw bytes. Only root-level runtime locks are transient."""
    blobs = {}
    pending = [root]
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                path = Path(entry.path)
                if entry.is_dir(follow_symlinks=False):
                    pending.append(path)
                    continue
                relative = path.relative_to(root).as_posix()
                if not entry.is_file(follow_symlinks=False):
                    raise ValueError("Unverified wiki entry")
                if relative not in _LOCKS:
                    with path.open("rb") as stream:
                        blobs[relative] = (os.fstat(stream.fileno()).st_size,
                                           hashlib.file_digest(stream, "sha256").hexdigest())
    return blobs


def wiki_digest(root: Path) -> str:
    """Bind the host's verified, fully materialized landed wiki, including native files."""
    return sha256_digest(compact_bytes(_blobs(root)))


@dataclass(frozen=True)
class _Output:
    markdown: int
    blob_bytes: int
    removed: int
    bookkeeping_only: bool
    base_digest: str
    output_digest: str
    oversized: int


class _IncompleteOutput(ValueError):
    """A missing Git path is not a zero-byte change."""


def _measure(base: Path, head: Path, paths: frozenset[str]) -> _Output:
    """Count each exact Git path once. No rename inference or compression."""
    old, new = _blobs(base), _blobs(head)
    if paths - (old.keys() | new.keys()) or any(
        old.get(p) != new.get(p) and p not in paths for p in old.keys() | new.keys()
    ):
        raise _IncompleteOutput("Incomplete changed path or blob inventory")
    markdown = {p for p in paths if p.lower().endswith((".md", ".markdown"))}
    return _Output(
        len(markdown), sum(max(old.get(p, (0, ""))[0], new.get(p, (0, ""))[0]) for p in paths),
        len(paths - new.keys()), not (markdown - {"log.md"}),
        sha256_digest(compact_bytes(old)), sha256_digest(compact_bytes(new)),
        sum(size >= GIT_FAILURE_BYTES for size, _ in new.values()),
    )


def _dry_run(snapshots: DriftSnapshots, lease: DraftLease, expected_digest: str) -> SyncGuardPlan:
    """Use V01's ordinary planner on the sealed target with no checkout authority."""
    base = snapshots.base
    if not base.accepted.admission.complete or not snapshots.head.accepted.admission.complete:
        return SyncGuardPlan(()).failed(
            "invalid", "incomplete-extraction", "source-coverage",
            "Restore complete source coverage and trusted prepared helpers",
        )
    if snapshots.helpers:
        # A helper verified for a cold D09 comparison cannot be executed by
        # this process-free V01 simulation. Do not retry via local setup.
        return SyncGuardPlan(()).failed(
            "invalid", "helper-simulation-unavailable", "private-sync-preview",
            "Review separately with a verified helper-capable planner",
        )
    plan = None
    observed = []
    try:
        # Keep the host-relative source label stable. Never read a caller's
        # checkout policy or grant processes to the materialized repository.
        with using_host(_PrivateHost(base.root, dict(current_host().environ))), discarding_output():
            options = sync_runtime._sync_run_options_from_request(SyncRequest(
                source_root=base.accepted.snapshot.root, wiki_root=base.root / lease.accepted.wiki_dir,
                dry_run=True, plugins=False, cache_dir=base.root.parent / "cache",
            ))
            # Only the rendered log date is pinned. Expiry uses the live clock.
            options = replace(options, log_date=lease.log_date)
            with maintenance_write_operation(options.wiki_dir, dry_run=True):
                prepared = sync_runtime._prepare_sync_run(options)
                if isinstance(prepared, sync_runtime._ReusedSync):
                    plan = prepared.guard_plan
                    observed.append(wiki_digest(options.wiki_dir))
                elif isinstance(prepared, sync_runtime._PreparedSyncRun):
                    plan = sync_runtime._sync_guard_plan(options, prepared)
                    # The verified target tree is a clean image of base.sha.
                    # Its isolated materialization deliberately has no .git.
                    evidence = replace(prepared.repository_evidence, evaluated_revision=base.sha,
                                       working_tree=WorkingTreeState.CLEAN)
                    sync_runtime._simulate_sync_dry_run(
                        options, replace(prepared, guard_plan=plan, repository_evidence=evidence),
                        visit_staged=lambda path: observed.append(wiki_digest(path)),
                        scratch_parent=base.root.parent,
                    )
    except (sync_runtime.SyncAborted, ValueError, OSError, RuntimeError) as exc:
        return sync_runtime._failed_guard_plan(plan, exc)
    if plan is None:
        return SyncGuardPlan(()).failed("invalid", "no-plan", "sync-inputs", "replan")
    if observed != [expected_digest]:
        return replace(plan, checks=(*plan.checks, SyncGuard(
            "output", "unexpected-output", "protected", 1, next_action="verify-generated-tree",
        )))
    return plan


def _preview(
    snapshots: DriftSnapshots, lease: DraftLease, helpers: tuple[PreparedHelperHandle, ...],
) -> DraftPreview:
    wiki = lease.accepted.wiki_dir
    prefix = wiki + "/"
    paths = frozenset(p.removeprefix(prefix) for p in snapshots.changed_paths if p.startswith(prefix))
    outside = {p for p in snapshots.changed_paths if not p.startswith(prefix)}
    base, head = snapshots.base, snapshots.head
    output = _measure(base.root / wiki, head.root / wiki, paths)
    accepted = locate_exact_repository_path(base.root, POLICY_PATH)
    policy = accepted.read_bytes() if accepted is not None else None
    controls = {POLICY_PATH, TEAM_CONFIG_PATH.as_posix()}
    policy_changes = snapshots.changed_paths & controls
    ownership = evaluate_ownership(snapshots, policy=lease.accepted, change=lease.change)
    report = ownership.report
    plan = _dry_run(snapshots, lease, output.output_digest)
    checks = (
        *plan.checks, *_output_guards(output.markdown, output.blob_bytes),
        SyncGuard("output", "blob-hard-limit", "storage", output.oversized),
        SyncGuard("output", "removed-path", "destructive", output.removed),
        SyncGuard("output", "authored-edit", "protected", len(ownership.authored_paths)),
        SyncGuard("output", "outside-wiki", "invalid", len(outside - controls)),
        SyncGuard("output", "mode-change", "invalid", len(snapshots.changed_modes)),
        SyncGuard("policy", "policy-edit", "policy", len(policy_changes)),
        SyncGuard("policy", "selection-edit", "policy", len(head.changed_controls)),
        SyncGuard("ownership", "unverified-writer", "ownership", int(
            not ownership.verified_writer or lease.change.branch == lease.change.target_branch
        )),
        SyncGuard("ownership", "stale-basis", "ownership", int(output.base_digest != lease.accepted_wiki_digest)),
        SyncGuard("ownership", "incomplete-or-stale", "ownership", int(report["exit_code"] != 0)),
        SyncGuard("ownership", "pending-review", "policy",
                  sum(row["kind"] == "review" for row in report["findings"])),
    )
    assessment = _assess(replace(plan, checks=checks), policy, lease.host_limits,
                         bookkeeping_only=output.bookkeeping_only)
    binding = sha256_digest(compact_bytes({
        "schema": "size-preview/v1", "lease": asdict(lease),
        "target": base.sha, "candidate": head.sha, "output": asdict(output),
        "source": sha256_digest(compact_bytes(dict(base.accepted.snapshot.captured_content_hashes))),
        "policy": None if policy is None else sha256_digest(policy),
        "provider": snapshots.provider, "helpers": dict(snapshots.helpers),
        "prepared": sorted((h.language, h.key, h.receipt["artifact_fingerprint"]) for h in helpers),
        "profile": head.profile, "ownership": report["decision_digest"],
        "assessment": asdict(assessment),
    }))
    return DraftPreview(assessment.disposition, assessment.plan, assessment.effective_limits,
                        binding, output.output_digest)


def preview_large_draft(
    repository: Path, *, read_lease: Callable[[], DraftLease | None],
    trusted_helpers: tuple[PreparedHelperHandle, ...] = (),
) -> DraftPreview:
    """Compute a private review disposition. Missing evidence never admits a draft."""
    lease = _active(read_lease)
    accepted = lease.accepted
    selection = GitRangeSelection(accepted.tip_sha, lease.change.head_sha, accepted.source_root, ())
    try:
        with open_drift_snapshots(
            repository, selection, policy_sha=accepted.tip_sha, trusted_helpers=trusted_helpers,
            allow_partial=True,
        ) as snapshots:
            preview = _preview(snapshots, lease, trusted_helpers)
    except (DriftSnapshotError, SourceSelectionError, _IncompleteOutput, OSError):
        preview = DraftPreview("blocked", SyncGuardPlan(()).failed(
            "invalid", "unverified-snapshot", "snapshot-or-blob-inventory",
            "Restore exact Git inputs, trusted providers and full blob coverage",
        ))
    if compact_bytes(asdict(_active(read_lease))) != compact_bytes(asdict(lease)):
        raise StalePreview("Lease or candidate changed during preview")
    return preview


def revalidate_large_draft(
    repository: Path, previous: DraftPreview, *, read_lease: Callable[[], DraftLease | None],
    trusted_helpers: tuple[PreparedHelperHandle, ...] = (),
) -> DraftPreview:
    """Rebuild the whole preview under the live lease. Never trust a saved disposition."""
    current = preview_large_draft(repository, read_lease=read_lease, trusted_helpers=trusted_helpers)
    if type(previous) is not DraftPreview or not current.binding_digest or current != previous:
        raise StalePreview("Preview inputs, output or findings changed")
    return current
