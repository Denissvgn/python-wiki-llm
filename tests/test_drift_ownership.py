"""Ownership decisions on cold Git captures, with out-of-band authority."""

import json
import subprocess
from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import team
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_report import validate_drift_report
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME
from tests.test_change_selection import git
from tests.test_drift_snapshots import _state
from tests.test_exact_change_ranges import _commit, _write

_WIKI = "docs/wiki"
_TEAM = team.TEAM_CONFIG_PATH.as_posix()
_PAGE = "modules/app.md"
_OLD = "def run(value: int) -> int:\n    return value\n"
_NEW = _OLD.replace("int", "str")
_GUIDE = "# Guide\n\n## Calling\nPass a value.\n\n## History\nOld.\n"
_BRANCH = "docs/wiki-sync"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    _write(tmp_path, "src/app.py", _OLD)
    _write(tmp_path, "src/other.py", "def other(): return 42\n")
    api.bootstrap_wiki("src", _WIKI)
    return tmp_path


def _trunk(repo):
    config = team.default_team_config(_WIKI, ownership={
        "mode": "trunk", "writer_branches": [_BRANCH],
    })
    _write(repo, _TEAM, json.dumps(config))


def _decide(repo, *, base="HEAD~", tip=None, writer=False, policy=None, change=None, **options):
    from llm_wiki_cli.services import drift_ownership as service

    selected = select_diff_range(repo, f"{base}..HEAD", source_root="src")
    target = tip or selected.base_sha
    accepted = service.AcceptedPolicy("repo:1", target, _WIKI, source_root="src", writer_ids=("app:42",))
    event = service.Change("repo:1", "main", "repo:1", _BRANCH if writer else "work", selected.head_sha)
    if writer:
        event = replace(event, writer=service.AuthenticatedWriter(
            "repo:1", _BRANCH, "app:42", selected.head_sha, target,
        ))
    with open_drift_snapshots(repo, selected, policy_sha=target, allow_partial=True) as snapshots:
        result = service.evaluate_ownership(
            snapshots, policy=replace(accepted, **(policy or {})),
            change=change(event) if change else event, **options,
        )
    validate_drift_report(result.report)
    return result


def _kinds(result):
    return {(r["kind"], r["target"]["path"]) for r in result.report["findings"]}


def _exit(result, expected):
    report = result.report
    assert report["exit_code"] == expected, (
        report["limitations"], [(r["rule"], r["reason"]) for r in report["coverage"]
                                if r["status"] in {"unavailable", "partial"}],
        _kinds(result),
    )


def test_mode_only_edits_and_optional_policy_are_captured_independently(repo):
    _trunk(repo)
    base = _commit(repo, "trunk")
    path = f"{_WIKI}/{_PAGE}"
    git(repo, "update-index", "--chmod=+x", path)
    git(repo, "commit", "-qm", "mode change only")
    selection = select_diff_range(repo, f"{base}..HEAD", source_root="src")
    with open_drift_snapshots(repo, selection, policy_sha=base) as snapshots:
        assert snapshots.changed_paths == {path}
        assert snapshots.policy[_TEAM] == (repo / _TEAM).read_bytes()
    result = _decide(repo)
    _exit(result, 1)
    assert result.generated_paths == (_PAGE,)
    _exit(_decide(repo, writer=True), 1)


@pytest.mark.parametrize("trunk", [False, True])
def test_same_pr_freshness_or_trunk_lag_then_repaired_by_the_owner(repo, trunk):
    if trunk:
        _trunk(repo)
    base = _commit(repo, "accepted")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "code only")
    state = _state(repo)
    result = _decide(repo)
    assert _state(repo) == state
    _exit(result, 0 if trunk else 1)
    assert result.pending_refresh is trunk
    assert ("review" if trunk else "structural", _PAGE) in _kinds(result)
    assert not result.verified_writer
    assert all(result.report["rules"][rule.rule]["required"] for rule in result.content.rules)
    api.sync_wiki("src", _WIKI)
    _commit(repo, "repaired")
    fresh = _decide(repo, base=base, writer=trunk)
    _exit(fresh, 0)
    assert fresh.verified_writer is trunk
    assert not fresh.pending_refresh
    assert not fresh.content.introduced


def test_team_edit_cannot_reclassify_an_edit_or_grant_its_branch_an_exemption(repo):
    _trunk(repo)
    _commit(repo, "accepted")
    _write(repo, _TEAM, json.dumps(team.default_team_config(_WIKI)))
    _write(repo, f"{_WIKI}/guides/setup.md", "# Setup\n")
    _write(repo, f"{_WIKI}/guides-old/setup.md", "# Generated\n")
    _write(repo, f"{_WIKI}/provenance.bin", "unclassified binary")
    _commit(repo, "relax policy")
    result = _decide(repo)
    _exit(result, 1)
    assert result.generated_paths == ("guides-old/setup.md", "provenance.bin")
    assert result.authored_paths == ("guides/setup.md",)
    assert ("review", _TEAM) in _kinds(result)
    assert ("policy", "guides-old/setup.md") in _kinds(result)


def test_separate_target_tip_overrules_both_endpoints_and_the_worktree(repo):
    base = _commit(repo, "branch-owned")
    _trunk(repo)
    target = _commit(repo, "accepted policy")
    git(repo, "switch", "--detach", base)
    _write(repo, f"{_WIKI}/extra.bin", "not a guide")
    _commit(repo, "would have been allowed on the old base")
    _write(repo, _TEAM, "garbage")
    result = _decide(repo, tip=target)
    _exit(result, 1)
    assert ("policy", "extra.bin") in _kinds(result)
    assert ("review", _TEAM) not in _kinds(result)
    _exit(_decide(repo), 0)


def test_proposed_trunk_mode_cannot_turn_branch_owned_drift_into_pending(repo):
    _commit(repo, "no team file")
    _trunk(repo)
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "change the policy and leave the wiki stale")
    result = _decide(repo)
    _exit(result, 1)
    assert not result.pending_refresh
    assert {("review", _TEAM), ("structural", _PAGE)} <= _kinds(result)


@pytest.mark.parametrize("attack", ["fork", "named", "actor", "head", "tip", "repository", "branch"])
def test_writer_identity_requires_all_independent_bindings(repo, attack):
    _trunk(repo)
    _commit(repo, "trunk")
    _write(repo, f"{_WIKI}/extra.bin", "generated")
    _commit(repo, "writer claim")

    def impersonate(event):
        if attack == "fork":
            return replace(event, head_repository_id="repo:2")
        if attack == "named":
            return replace(event, writer=None)
        change = {
            "actor": {"identity": "app:666"}, "head": {"head_sha": "1" * 40},
            "tip": {"target_sha": "2" * 40}, "repository": {"repository_id": "repo:2"},
            "branch": {"branch": "work"},
        }[attack]
        return replace(event, writer=replace(event.writer, **change))

    result = _decide(repo, writer=True, change=impersonate)
    _exit(result, 1)
    assert not result.verified_writer
    assert ("policy", "extra.bin") in _kinds(result)
    assert result.report["writer"]["disposition"] == "blocked"


def test_writer_freshness_checks_untouched_debt_but_ordinary_pr_does_not_inherit_it(repo):
    _trunk(repo)
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "already stale")
    _write(repo, "unrelated.txt", "a change")
    _commit(repo, "untouched debt")
    _exit(_decide(repo), 0)
    writer = _decide(repo, writer=True)
    _exit(writer, 1)
    assert writer.verified_writer and not writer.pending_refresh
    assert _PAGE in {item.path for item in writer.content.base_debt}
    assert ("structural", _PAGE) in _kinds(writer)
    assert "other.py" in writer.content.mapping.head.paths
    limited = _decide(repo, writer=True, lookup_limits=LookupLimits(pages=1))
    _exit(limited, 2)
    assert limited.report["writer"]["disposition"] == "blocked"


def test_writer_answers_for_mismatches_that_no_accepted_manifest_explains(repo):
    _trunk(repo)
    manifest = repo / _WIKI / MANIFEST_FILENAME
    accepted = manifest.read_bytes()
    manifest.unlink()
    _commit(repo, "accepted without a manifest")
    manifest.write_bytes(accepted)
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "manifest is back, page is stale")
    writer = _decide(repo, writer=True)
    assert writer.content.unclassified and not writer.content.mapping.base.manifest
    assert ("structural", _PAGE) in _kinds(writer)
    assert ("structural", _PAGE) not in _kinds(_decide(repo))


def test_only_a_writer_has_to_explain_each_mismatch_between_two_manifests(repo, monkeypatch):
    from llm_wiki_cli.services import drift_ownership as service

    verify = service.verify_generated_content

    def without_a_baseline(*args, **options):
        content = verify(*args, **options)
        return replace(content, introduced=(), unclassified=content.introduced)

    base = _commit(repo, "accepted")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "stale page")
    monkeypatch.setattr(service, "verify_generated_content", without_a_baseline)
    ordinary = _decide(repo)
    _exit(ordinary, 1)
    assert ("structural", _PAGE) in _kinds(ordinary)
    git(repo, "reset", "-q", "--hard", base)
    _trunk(repo)
    _commit(repo, "trunk")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "stale page")
    writer = _decide(repo, writer=True)
    _exit(writer, 2)
    assert writer.verified_writer and ("structural", _PAGE) in _kinds(writer)


def test_writer_requires_a_fresh_manifest_even_when_rendered_sections_match(repo):
    _trunk(repo)
    _commit(repo, "trunk")
    _write(repo, "src/other.py", "def other(): return 1234\n")
    _commit(repo, "no signature change")
    result = _decide(repo, writer=True)
    _exit(result, 1)
    assert not result.content.introduced
    assert any("manifest" in row["reason"].lower() for row in result.report["findings"])


@pytest.mark.parametrize("binding", [
    "head_sha", "target_repository_id", "target_branch", "tip_sha", "wiki_dir", "source_root",
])
def test_mixed_policy_and_endpoint_evidence_is_incomplete(repo, binding):
    _trunk(repo)
    _commit(repo, "trunk")
    _write(repo, "file.txt", "updated")
    _commit(repo, "new commit")
    if binding in {"tip_sha", "wiki_dir", "source_root"}:
        result = _decide(repo, writer=True, policy={binding: "a" * 40})
    else:
        result = _decide(repo, writer=True, change=lambda event: replace(event, **{binding: "a" * 40}))
    _exit(result, 2)
    assert not result.verified_writer


@pytest.mark.parametrize("broken", ["syntax", "duplicate", "version", "mode"])
def test_malformed_accepted_policy_never_defaults_to_branch_owned(repo, broken):
    config = json.dumps(team.default_team_config(_WIKI))
    raw = {"syntax": "{", "duplicate": '{"version": 1,' + config[1:],
           "version": config.replace('"version": 1', '"version": true'),
           "mode": '{"ownership": {"mode": []},' + config[1:]}[broken]
    _write(repo, _TEAM, raw)
    _commit(repo, "broken policy")
    _write(repo, f"{_WIKI}/generated.bin", "modified")
    _commit(repo, "generated")
    result = _decide(repo)
    _exit(result, 2)
    assert not result.verified_writer


def test_accepted_acknowledgment_binds_facts_section_owner_and_identity_and_never_waives_drift(repo):
    from llm_wiki_cli.services.drift_ownership import AcceptedReview, NarrativeTopic

    _write(repo, f"{_WIKI}/guides/setup.md", _GUIDE)
    base = _commit(repo, "original")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "new signature")
    topic = NarrativeTopic("calling", "docs", ("app.py",), "guides/setup.md", "calling", ("user:8",))
    policy: dict = {"topics": (topic,)}

    def evaluate(**fields):
        return _decide(repo, base=base, policy={**policy, **fields})

    outstanding = evaluate()
    _exit(outstanding, 1)
    finding, = [r for r in outstanding.report["findings"] if r["rule"] == "narrative"]
    review = AcceptedReview("repo:1", "user:8", topic.topic, finding["expected_digest"])
    policy["reviews"] = (review,)
    accepted = evaluate()
    assert accepted.reviewed_topics == ("calling",)
    _exit(accepted, 1)
    assert ("structural", _PAGE) in _kinds(accepted)
    assert ("review", topic.path) not in _kinds(accepted)
    assert not evaluate(reviews=(replace(review, reviewer="user:9"),)).reviewed_topics
    assert not evaluate(reviews=(replace(review, repository_id="repo:2"),)).reviewed_topics
    assert not evaluate(topics=(replace(topic, owner="other"),)).reviewed_topics
    _write(repo, f"{_WIKI}/guides/setup.md", _GUIDE.replace("Old.", "New."))
    _commit(repo, "outside the approved section")
    assert evaluate().reviewed_topics == ("calling",)
    _write(repo, f"{_WIKI}/guides/setup.md", _GUIDE.replace("Pass", "Supply"))
    _commit(repo, "changed prose")
    assert not evaluate().reviewed_topics
    _write(repo, f"{_WIKI}/guides/setup.md", _GUIDE)
    _write(repo, "src/app.py", _NEW.replace("str", "float"))
    _commit(repo, "changed fact")
    assert not evaluate().reviewed_topics


def test_pending_refresh_and_narrative_decisions_cannot_suppress_required_gaps(repo):
    from llm_wiki_cli.services.drift_ownership import AcceptedReview, NarrativeTopic

    _trunk(repo)
    _write(repo, f"{_WIKI}/guides/setup.md", _GUIDE)
    base = _commit(repo, "original")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "new signature")
    topic = NarrativeTopic("calling", "docs", ("app.py",), "guides/setup.md", "calling", ("user:8",))
    policy: dict = {"topics": (topic,)}
    result = _decide(repo, policy=policy)
    _exit(result, 0)
    finding, = [r for r in result.report["findings"] if r["rule"] == "narrative"]
    policy["reviews"] = (AcceptedReview("repo:1", "user:8", topic.topic, finding["expected_digest"]),)
    _write(repo, f"{_WIKI}/generated.bin", "unauthorized")
    _commit(repo, "unauthorized edit")
    result = _decide(repo, base=base, policy=policy, lookup_limits=LookupLimits(pages=1))
    _exit(result, 2)
    assert ("policy", "generated.bin") in _kinds(result)
    assert result.report["writer"]["disposition"] == "blocked"


def test_review_does_not_replace_storage_verification_for_authored_description(repo):
    from llm_wiki_cli.services.drift_ownership import AcceptedReview, NarrativeTopic

    base = _commit(repo, "current storage")
    page = repo / _WIKI / _PAGE
    _write(repo, f"{_WIKI}/{_PAGE}", page.read_text(encoding="utf-8").replace(
        "## Description", "## Description\n\nWritten by an owner.",
    ))
    _commit(repo, "edit only prose")
    topic = NarrativeTopic("about", "docs", ("app.py",), _PAGE, "description", ("user:8",))
    policy: dict = {"topics": (topic,)}
    changed = _decide(repo, policy=policy)
    assert not changed.content.introduced
    finding, = [r for r in changed.report["findings"] if r["rule"] == "narrative"]
    policy["reviews"] = (AcceptedReview("repo:1", "user:8", topic.topic, finding["expected_digest"]),)
    reviewed = _decide(repo, policy=policy)
    _exit(reviewed, 2)
    assert reviewed.reviewed_topics == ("about",)
    api.sync_wiki("src", _WIKI)
    _commit(repo, "record storage for current prose")
    repaired = _decide(repo, base=base, policy=policy)
    _exit(repaired, 0)
    assert repaired.reviewed_topics == ("about",)


def test_authenticated_writer_must_recheck_the_integration_tree_after_target_moves(repo):
    _trunk(repo)
    base = _commit(repo, "trunk")
    _write(repo, "src/app.py", _NEW)
    target = _commit(repo, "new trunk")
    git(repo, "switch", "--detach", base)
    _write(repo, "doc.txt", "unused")
    _commit(repo, "stale writer")
    result = _decide(repo, tip=target, writer=True)
    _exit(result, 2)
    assert not result.verified_writer


def test_invalid_writer_claim_cannot_downgrade_to_pending_without_wiki_changes(repo):
    _trunk(repo)
    _commit(repo, "trunk")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "stale writer")
    result = _decide(repo, writer=True, change=lambda e: replace(e, writer=replace(e.writer, identity="app:4")))
    _exit(result, 1)
    assert not result.verified_writer


def test_branch_owned_base_debt_remains_advisory_for_a_related_edit(repo):
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "already stale")
    _write(repo, "src/app.py", _NEW + "\n# Comment only\n")
    _commit(repo, "same obligation")
    result = _decide(repo)
    _exit(result, 0)
    assert ("base-debt", _PAGE) in _kinds(result)


@pytest.mark.parametrize("roster", ["app:42", "user:80"])
def test_wrong_typed_writer_and_reviewer_rosters_cannot_match_by_substring(roster):
    from llm_wiki_cli.services.drift_ownership import AcceptedPolicy, NarrativeTopic

    with pytest.raises(ValueError):
        AcceptedPolicy("repo:1", "a" * 40, _WIKI, writer_ids=roster)
    with pytest.raises(ValueError):
        NarrativeTopic("calling", "docs", ("app.py",), "guides/setup.md", "calling", roster)


def test_unresolved_analysis_is_advisory_until_accepted_policy_requires_it(repo):
    _trunk(repo)
    _commit(repo, "ordinary source")
    _write(repo, "src/app.py", "__all__ = ['run']\ndef run(cb): return cb()\n")
    _commit(repo, "dynamic behavior")
    result = _decide(repo)
    _exit(result, 0)
    optional = [rule.rule for rule in result.content.analysis if not rule.complete]
    assert optional
    strict = _decide(repo, policy={"required_analysis": tuple(optional)})
    _exit(strict, 2)
    assert strict.pending_refresh
    assert ("review", _PAGE) in _kinds(strict)


def test_missing_topic_cannot_accept_a_review_and_cannot_mask_an_unauthorized_edit(repo):
    from llm_wiki_cli.services.drift_ownership import AcceptedReview, NarrativeTopic

    _trunk(repo)
    _commit(repo, "baseline")
    _write(repo, "src/app.py", _NEW)
    _write(repo, f"{_WIKI}/provenance.bin", "unapproved")
    _commit(repo, "change")
    topic = NarrativeTopic("about", "docs", ("app.py",), "guides/missing.md", "about", ("user:8",))
    policy = {"topics": (topic,), "reviews": (AcceptedReview("repo:1", "user:8", "about", "invented"),)}
    result = _decide(repo, policy=policy)
    _exit(result, 1)
    assert not result.reviewed_topics
    assert {("review", topic.path), ("policy", "provenance.bin")} <= _kinds(result)
    _exit(_decide(repo, policy={**policy, "required_analysis": ("narrative",)}), 2)


def test_pr_head_policy_cannot_be_its_own_accepted_tip(repo):
    _commit(repo, "branch-owned")
    _trunk(repo)
    _write(repo, "src/app.py", _NEW)
    head = _commit(repo, "would allow pending")
    result = _decide(repo, tip=head)
    _exit(result, 2)
    assert not result.verified_writer and not result.pending_refresh


def test_verified_writer_cannot_leave_untouched_unowned_generated_pages(repo):
    _trunk(repo)
    _write(repo, f"{_WIKI}/modules/ghost.md", "# Ghost\n")
    _commit(repo, "unowned page")
    _write(repo, "elsewhere.txt", "no wiki changes")
    _commit(repo, "unrelated")
    result = _decide(repo, writer=True)
    _exit(result, 2)
    assert any("ghost.md" in reason for reason in result.report["limitations"])


def test_move_to_an_authored_destination_still_changes_the_generated_origin(repo):
    _trunk(repo)
    _write(repo, f"{_WIKI}/provenance.bin", "unchanged bytes")
    _commit(repo, "generated state")
    destination = repo / _WIKI / "guides" / "manual.bin"
    destination.parent.mkdir(exist_ok=True)
    (repo / _WIKI / "provenance.bin").rename(destination)
    _commit(repo, "rename into guides")
    result = _decide(repo)
    _exit(result, 1)
    assert result.generated_paths == ("provenance.bin",)
    assert result.authored_paths == ("guides/manual.bin",)


def test_pr_requires_the_unique_merge_base_and_writer_includes_accepted_tip(repo):
    _trunk(repo)
    common = _commit(repo, "common")
    _write(repo, "src/app.py", _NEW)
    api.sync_wiki("src", _WIKI)
    tip = _commit(repo, "target advances with a synchronized wiki")
    git(repo, "switch", "--detach", common)
    _write(repo, "note.txt", "sibling")
    sibling = _commit(repo, "does not include target")
    assert git(repo, "merge-base", tip, sibling) == common
    _exit(_decide(repo, base=common, tip=tip), 0)
    for base in (common, tip):
        stale = _decide(repo, base=base, tip=tip, writer=True)
        _exit(stale, 2)
        assert not stale.verified_writer
    integration = git(repo, "commit-tree", f"{tip}^{{tree}}", "-p", tip, "-p", sibling, "-m", "integrate")
    git(repo, "switch", "--detach", integration)
    verified = _decide(repo, base=tip, tip=tip, writer=True)
    _exit(verified, 0)
    assert verified.verified_writer
    git(repo, "switch", "--detach", tip)
    _write(repo, f"{_WIKI}/payload.bin", "unapproved")
    head = _commit(repo, "generated edit")
    _exit(_decide(repo, base=tip), 1)
    _exit(_decide(repo, base=head, tip=tip), 2)
    _exit(_decide(repo, base=common, tip=tip), 2)


def test_criss_cross_with_two_merge_bases_cannot_be_attributed(repo):
    _trunk(repo)
    start = _commit(repo, "baseline")
    tree = git(repo, "rev-parse", "HEAD^{tree}")

    def child(message, *parents):
        args = [value for parent in parents for value in ("-p", parent)]
        return git(repo, "commit-tree", tree, "-m", message, *args)

    left = child("left", start)
    right = child("right", start)
    tip = child("tip", left, right)
    head = child("head", right, left)
    assert set(git(repo, "merge-base", "--all", tip, head).splitlines()) == {left, right}
    git(repo, "switch", "--detach", head)
    _exit(_decide(repo, base=left, tip=tip), 2)
    _exit(_decide(repo, base=right, tip=tip), 2)


@pytest.mark.parametrize("kind", ["shallow", "replace", "graft", "unrelated"])
def test_pr_ancestry_cannot_be_fabricated_by_local_history_controls(repo, kind):
    _trunk(repo)
    base = _commit(repo, "base")
    _write(repo, "target.txt", "accepted")
    target = _commit(repo, "target")
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    parents = [] if kind == "unrelated" else ["-p", target if kind == "shallow" else base]
    head = git(repo, "commit-tree", tree, "-m", kind, *parents)
    git(repo, "switch", "--detach", head)
    if kind == "shallow":
        _write(repo, ".git/shallow", target + "\n")
        assert git(repo, "rev-parse", "--is-shallow-repository") == "true"
    elif kind == "replace":
        git(repo, "replace", "--graft", head, target)
        assert git(repo, "merge-base", head, target) == target
    elif kind == "graft":
        git(repo, "config", "advice.graftFileDeprecated", "false")
        _write(repo, ".git/info/grafts", f"{head} {target}\n")
        assert git(repo, "merge-base", head, target) == target
    state = _state(repo)
    result = _decide(repo, base=target, tip=target, writer=True)
    _exit(result, 2)
    assert not result.verified_writer and _state(repo) == state


def test_missing_parent_does_not_invalidly_certify_a_pr_or_change_two_dot_ranges(repo):
    _trunk(repo)
    base = _commit(repo, "base")
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    who = "Fixture <fixture@example.invalid> 1700000000 +0000"
    raw = f"tree {tree}\nparent {'a' * len(base)}\nauthor {who}\ncommitter {who}\n\nmissing parent\n"
    head = subprocess.run(
        ["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=repo,
        input=raw, check=True, capture_output=True, text=True,
    ).stdout.strip()
    git(repo, "switch", "--detach", head)
    selected = select_diff_range(repo, f"{base}..{head}", source_root="src")
    with open_drift_snapshots(repo, selected, policy_sha=base) as snapshots:
        assert not snapshots.changed_paths
    _exit(_decide(repo, base=base, writer=True), 2)


@pytest.mark.parametrize("rename", ["page", "parent", "wiki"])
def test_case_only_rename_invalidates_required_narrative_destination(repo, rename):
    from llm_wiki_cli.services.drift_ownership import AcceptedReview, NarrativeTopic

    _trunk(repo)
    relative = "guides/setup.md"
    _write(repo, f"{_WIKI}/{relative}", _GUIDE)
    start = _commit(repo, "baseline")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "source change")
    topic = NarrativeTopic("calling", "docs", ("app.py",), relative, "calling", ("user:8",))
    policy: dict = {"topics": (topic,), "required_analysis": ("narrative",)}
    pending = _decide(repo, policy=policy)
    finding, = [r for r in pending.report["findings"] if r["rule"] == "narrative"]
    policy["reviews"] = (AcceptedReview("repo:1", "user:8", topic.topic, finding["expected_digest"]),)
    path = {"page": f"{_WIKI}/{relative}", "parent": f"{_WIKI}/guides", "wiki": _WIKI}[rename]
    alias = path.rpartition("/")[0] + "/" + path.rpartition("/")[2].capitalize()
    git(repo, "mv", path, "intermediate")
    git(repo, "mv", "intermediate", alias)
    head = _commit(repo, "case-only rename")
    assert f"{_WIKI}/{relative}" not in git(repo, "ls-tree", "-r", "--name-only", head).splitlines()
    result = _decide(repo, base=start, policy=policy)
    _exit(result, 2)
    assert not result.reviewed_topics
    assert any(row["rule"] == "narrative" and row["status"] == "partial" for row in result.report["coverage"])


def test_trunk_policy_accepts_equivalent_relative_root_from_team_init(repo):
    from tests.test_trunk_owned_wiki import _run

    with pytest.MonkeyPatch.context() as patch:
        assert _run(patch, repo, "team", "init", "--wiki-dir", "./" + _WIKI, "--ownership", "trunk") == 0
    assert team.resolve_team_policy(_WIKI).wiki_dir == _WIKI
    _commit(repo, "team init")
    _write(repo, "src/app.py", _NEW)
    _commit(repo, "ordinary source change")
    result = _decide(repo)
    _exit(result, 0)
    assert result.pending_refresh


@pytest.mark.parametrize("wiki_dir", ["Docs/wiki", "/docs/wiki", "docs/tmp/../wiki", "../docs/wiki", "C:/docs/wiki"])
def test_team_path_normalization_preserves_exact_safe_repository_boundary(wiki_dir):
    raw = json.dumps(team.default_team_config(wiki_dir)).encode()
    with pytest.raises(team.TeamConfigError):
        team.accepted_ownership(raw, wiki_dir=_WIKI)
