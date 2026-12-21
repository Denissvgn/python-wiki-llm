"""Private size previews on real Git snapshots and trusted ownership inputs."""

import json
from dataclasses import replace
from datetime import date, timedelta

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import extraction_service, team
from llm_wiki_cli.services.drift_ownership import AcceptedPolicy, AuthenticatedWriter, Change
from llm_wiki_cli.services.large_draft_policy import POLICY_PATH
from llm_wiki_cli.services.large_draft_preview import (
    DraftLease, StalePreview, _measure, preview_large_draft, revalidate_large_draft, wiki_digest,
)
from llm_wiki_engine.host import Host, current_host
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from tests.test_change_selection import git
from tests.test_drift_snapshots import _protect, _state
from tests.test_exact_change_ranges import _commit, _write
from tests.test_large_draft_policy import DRAFT, LIMITS

WIKI = "docs/wiki"
BRANCH = "docs/wiki-sync"


def _event(target, head):
    return Change("repo", "main", "repo", BRANCH, head, AuthenticatedWriter("repo", BRANCH, "writer", head, target))


def _build(repo, monkeypatch, *, enrollment: bytes | None = DRAFT, count=4):
    monkeypatch.chdir(repo)
    git(repo, "init", "-q", "-b", "main")
    for index in range(10):
        _write(repo, f"src/mod{index}.py", f"def call_{index}(x: int): return x\n")
    api.bootstrap_wiki("src", WIKI)
    config = team.default_team_config(WIKI, ownership={"mode": "trunk", "writer_branches": [BRANCH]})
    _write(repo, team.TEAM_CONFIG_PATH, json.dumps(config))
    if enrollment is not None:
        _write(repo, POLICY_PATH, enrollment.decode())
    for index in range(count):
        _write(repo, f"src/mod{index}.py", f"def call_{index}(x: str): return x\n")
    tip = _commit(repo, "accepted sources, still pending refresh")
    basis = wiki_digest(repo / WIKI)
    # Construct a historical candidate using the existing local manual operation.
    api.sync_wiki("src", WIKI, force=count > 3)
    head = _commit(repo, "candidate")
    return DraftLease(
        lease_id="lease:1", installation_id="installation:1",
        expires_at=int(current_host().now().timestamp()) + 600,
        accepted=AcceptedPolicy("repo", tip, WIKI, source_root="src", writer_ids=("writer",)),
        change=_event(tip, head), accepted_wiki_digest=basis, host_limits=LIMITS.copy(),
    )


def test_draft_recomputes_fresh_v01_and_d09_on_accepted_bytes(tmp_path, monkeypatch):
    lease = _build(tmp_path, monkeypatch)
    _write(tmp_path, POLICY_PATH, "uncommitted corruption")
    _write(tmp_path, team.TEAM_CONFIG_PATH, "uncommitted corruption")
    _write(tmp_path, ".llm-wiki/plugins.lock.json", "uncommitted lock")
    cache = extraction_service.InventoryCache

    def disabled_cache(root, options):
        assert not options.enabled and options.destination is None
        return cache(root, options)

    _protect(monkeypatch)
    monkeypatch.setattr(extraction_service, "InventoryCache", disabled_cache)
    state = _state(tmp_path)
    preview = preview_large_draft(tmp_path, read_lease=lambda: lease)
    assert preview.disposition == "draft-review", preview.plan.reasons
    assert {g.guard for g in preview.plan.reasons} == {"sources-ratio"}
    assert preview.output_digest == wiki_digest(tmp_path / WIKI)
    next_day = date.fromisoformat(lease.log_date) + timedelta(days=1)
    monkeypatch.setattr(Host, "today", lambda _: next_day)
    assert preview == revalidate_large_draft(tmp_path, preview, read_lease=lambda: lease)
    assert _state(tmp_path) == state


@pytest.mark.parametrize("accepted,changed,expected", [
    (None, 4, "hold"), (DRAFT, 3, "ordinary"), (b"{}", 4, "blocked"),
])
def test_default_hold_and_ordinary_update(tmp_path, monkeypatch, accepted, changed, expected):
    lease = _build(tmp_path, monkeypatch, enrollment=accepted, count=changed)
    preview = preview_large_draft(tmp_path, read_lease=lambda: lease)
    assert preview.disposition == expected, preview.plan.reasons


def test_head_policy_change_and_authored_edit_preserve_all_reasons(tmp_path, monkeypatch):
    lease = _build(tmp_path, monkeypatch, enrollment=None)
    _write(tmp_path, POLICY_PATH, DRAFT.decode())
    _write(tmp_path, f"{WIKI}/guides/setup.md", "untrusted")
    head = _commit(tmp_path, "try self enrollment")
    lease = replace(lease, change=_event(lease.accepted.tip_sha, head))
    result = preview_large_draft(tmp_path, read_lease=lambda: lease)
    assert result.disposition in {"blocked", "hold"}
    assert {"sources-ratio", "policy-edit", "authored-edit"} <= {g.guard for g in result.plan.reasons}


def test_measured_paths_include_both_sides_of_moves_binary_blobs_and_shrinks(tmp_path):
    base, head = tmp_path / "before", tmp_path / "after"
    _write(base, "a.md", "123")
    _write(head, "moved.MD", "123")
    _write(base, "changed.md", "12345")
    _write(head, "changed.md", "1")
    _write(head, "object.pack", "é")
    measured = _measure(base, head, frozenset({"a.md", "moved.MD", "changed.md", "object.pack"}))
    assert measured.markdown == 3 and measured.blob_bytes == 13 and measured.removed == 1


def test_revalidation_rejects_replaced_lease_forged_decision_and_changed_envelope(tmp_path, monkeypatch):
    lease = _build(tmp_path, monkeypatch)
    saved = preview_large_draft(tmp_path, read_lease=lambda: lease)
    assert saved.disposition == "draft-review"
    for changed in (
        replace(lease, installation_id="installation:2"),
        replace(lease, accepted_wiki_digest="sha256:" + "1" * 64),
        replace(lease, host_limits={**LIMITS, "max_changed_blob_bytes": 1}),
    ):
        with pytest.raises(StalePreview):
            revalidate_large_draft(tmp_path, saved, read_lease=lambda: changed)
    with pytest.raises(StalePreview):
        revalidate_large_draft(tmp_path, replace(saved, disposition="ordinary"), read_lease=lambda: lease)
    successive = iter((lease, None))
    with pytest.raises(StalePreview):
        preview_large_draft(tmp_path, read_lease=lambda: next(successive))

    page = f"{WIKI}/modules/mod0.md"
    text = (tmp_path / page).read_text()
    assert "## Description" in text
    _write(tmp_path, page, text.replace("## Description", "## Description\nChanged human text."))
    head = _commit(tmp_path, "same source counts, different human text")
    changed = replace(lease, change=_event(lease.accepted.tip_sha, head))
    result = preview_large_draft(tmp_path, read_lease=lambda: changed)
    assert result.disposition in {"blocked", "hold"}
    assert {"unexpected-output", "sources-ratio"} <= {g.guard for g in result.plan.reasons}
    with pytest.raises(StalePreview):
        revalidate_large_draft(tmp_path, saved, read_lease=lambda: changed)


def test_mixed_mode_edit_and_failed_writer_identity_cannot_qualify(tmp_path, monkeypatch):
    lease = _build(tmp_path, monkeypatch)
    git(tmp_path, "update-index", "--chmod=+x", f"{WIKI}/modules/mod0.md")
    git(tmp_path, "commit", "-qm", "also change executable bit")
    head = git(tmp_path, "rev-parse", "HEAD")
    lease = replace(lease, change=replace(_event(lease.accepted.tip_sha, head), head_repository_id="fork"))
    result = preview_large_draft(tmp_path, read_lease=lambda: lease)
    assert result.disposition == "blocked"
    assert {"mode-change", "unverified-writer", "sources-ratio"} <= {g.guard for g in result.plan.reasons}


def test_expired_or_invalid_lease_cannot_begin_a_capture(tmp_path):
    sha = "1" * 40
    lease = DraftLease("l", "i", 1, AcceptedPolicy("repo", sha, WIKI),
                       _event(sha, "2" * 40), "sha256:" + "3" * 64, LIMITS)
    for expiry in (0, 1, True, 1.1e15, "2099"):
        with pytest.raises(StalePreview):
            preview_large_draft(tmp_path, read_lease=lambda: replace(lease, expires_at=expiry))
    with pytest.raises(StalePreview):
        preview_large_draft(tmp_path, read_lease=lambda: None)


def test_missing_blob_information_and_changed_locks_are_never_discounted(tmp_path):
    base, head = tmp_path / "before", tmp_path / "after"
    _write(base, "unchanged.md", "old")
    _write(head, "unchanged.md", "old")
    assert wiki_digest(base) == wiki_digest(head)
    _write(head, DEFAULT_LAYOUT.storage_lock, "private")
    assert wiki_digest(base) == wiki_digest(head)
    for unknown in ("missing.md", DEFAULT_LAYOUT.storage_lock):
        with pytest.raises(ValueError, match="Incomplete"):
            _measure(base, head, frozenset({unknown}))
    _write(head, "inside/" + DEFAULT_LAYOUT.storage_lock, "human")
    assert wiki_digest(base) != wiki_digest(head)
    with pytest.raises(ValueError, match="Incomplete"):
        _measure(base, head, frozenset())


def test_unavailable_helper_blocks_without_attempting_setup(tmp_path, monkeypatch):
    lease = _build(tmp_path, monkeypatch)
    _write(tmp_path, "src/missing.ts", "export function example() { return 1 }\n")
    head = _commit(tmp_path, "introduce an unqualified helper input")
    lease = replace(lease, change=_event(lease.accepted.tip_sha, head))
    _protect(monkeypatch)
    result = preview_large_draft(tmp_path, read_lease=lambda: lease)
    assert result.disposition == "blocked"
    assert any(g.guard == "incomplete-extraction" and "trusted prepared helpers" in g.next_action
               for g in result.plan.reasons)


def test_missing_snapshot_has_no_reusable_binding(tmp_path):
    sha = "1" * 40
    lease = DraftLease("l", "i", int(current_host().now().timestamp()) + 600,
                       AcceptedPolicy("repo", sha, WIKI), _event(sha, "2" * 40),
                       "sha256:" + "3" * 64, LIMITS)
    result = preview_large_draft(tmp_path, read_lease=lambda: lease)
    assert result.disposition == "blocked" and not result.binding_digest
    with pytest.raises(StalePreview):
        revalidate_large_draft(tmp_path, result, read_lease=lambda: lease)
