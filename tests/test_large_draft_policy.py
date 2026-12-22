"""Finite exceptions for size measurements retain all other obligations."""

import json
from dataclasses import replace

import pytest

from llm_wiki_cli.services.large_draft_policy import (
    BLOB_LIMIT, MARKDOWN_LIMIT, _assess, _output_guards, parse_size_policy,
)
from llm_wiki_cli.services.sync_guards import SyncGuard, SyncGuardPlan, size_guards

LIMITS = {
    "max_affected_sources": 100,
    "max_source_ratio_percent": 40,
    "max_affected_infrastructure": 100,
    "max_infrastructure_ratio_percent": 40,
    "max_surface_changes": 100,
    "max_surface_ratio_percent": 40,
    "max_changed_markdown_paths": 40,
    "max_changed_blob_bytes": 10 << 20,
}
POLICY = {"schema_version": "llm-wiki-automation/v1", "size_only": {"mode": "draft", **LIMITS}}
DRAFT = json.dumps(POLICY).encode()


def _plan(n=0, prior=300, dimension="sources", *, pages=1, size=1, extra=()):
    checks = tuple(
        check
        for item in ("sources", "infrastructure", "surfaces")
        for check in size_guards(item, n if item == dimension else 0, prior,
                                 maximum=50, ratio=0.3, minimum_prior=10)
    )
    return SyncGuardPlan((*checks, *_output_guards(pages, size), *extra),
                         n if dimension == "surfaces" else 0, 0)


def _review(plan, policy: bytes | None = DRAFT, **limits):
    return _assess(plan, policy, {**LIMITS, **limits}, bookkeeping_only=False)


@pytest.mark.parametrize("dimension", ["sources", "infrastructure", "surfaces"])
@pytest.mark.parametrize("n,prior,expected", [
    (9, 9, "ordinary"), (3, 10, "ordinary"), (4, 10, "draft-review"),
    (30, 100, "ordinary"), (31, 101, "draft-review"), (41, 101, "hold"),
    (50, 300, "ordinary"), (51, 300, "draft-review"), (100, 300, "draft-review"),
    (101, 300, "hold"),
])
def test_review_dimensions_retain_exact_cli_guards(dimension, n, prior, expected):
    plan = _plan(n, prior, dimension)
    assert _review(plan).disposition == expected
    assert _review(plan, None).disposition == ("ordinary" if expected == "ordinary" else "hold")


@pytest.mark.parametrize("pages,size,expected", [
    (20, 5 << 20, "ordinary"), (21, 1, "draft-review"), (1, (5 << 20) + 1, "draft-review"),
    (32, 10 << 20, "draft-review"), (33, 1, "hold"), (20, (10 << 20) + 1, "hold"),
])
def test_pilot_triggers_and_stricter_host_envelope(pages, size, expected):
    assert (MARKDOWN_LIMIT, BLOB_LIMIT) == (20, 5 << 20)
    plan = _plan(pages=pages, size=size)
    assert _review(plan, max_changed_markdown_paths=32).disposition == expected
    if expected != "ordinary":
        assert _review(plan, None).disposition == "hold"


def test_even_an_uncrossed_dimension_must_fit_the_effective_limit():
    result = _review(_plan(51, pages=8), max_changed_markdown_paths=7)
    assert result.disposition == "hold"
    assert {g.guard for g in result.plan.reasons} == {"sources-count", "ceiling-markdown"}
    assert _review(_plan(2), max_affected_sources=1).disposition == "hold"
    assert _review(_plan(60, 300, pages=24)).disposition == "draft-review"
    assert _review(_plan(60, 100, pages=24)).disposition == "hold"


@pytest.mark.parametrize("invalid", [True, False, -1, 0.1, 1.0, "40", None, {}, [], float("inf")])
def test_numeric_limits_are_exact_and_finite(invalid):
    policy = json.dumps({**POLICY, "size_only": {**POLICY["size_only"], "max_affected_sources": invalid}}).encode()
    with pytest.raises(ValueError):
        parse_size_policy(policy)
    assert _review(_plan(51), policy).disposition == "blocked"
    assert _review(_plan(51), max_affected_sources=invalid).disposition == "blocked"


@pytest.mark.parametrize("key", LIMITS)
def test_missing_repository_or_host_ceiling_never_grants_a_draft(key):
    partial = {k: v for k, v in LIMITS.items() if k != key}
    assert _review(_plan(51), json.dumps({**POLICY, "size_only": {"mode": "draft", **partial}}).encode()).disposition == "blocked"
    assert _assess(_plan(51), DRAFT, partial, bookkeeping_only=False).disposition == "blocked"


def test_policy_is_closed_and_cannot_change_semantic_profile():
    for value in [
        DRAFT.replace(b"v1", b"v2"), DRAFT.replace(b'"mode":', b'"mode":"hold","mode":'),
        DRAFT.replace(b'"draft"', b'"force"'), DRAFT.replace(b'"mode":', b'"writer":"me","mode":'),
        json.dumps({**POLICY, "flows": {"profile": "deep"}}).encode(), b"[]", b"\xff", b"{}",
    ]:
        assert _review(_plan(51), value).disposition == "blocked"
    standard = {"profile": "standard", "max_hops": 6, "max_data_steps": 12}
    assert _review(_plan(51), json.dumps({**POLICY, "flows": standard}).encode()).disposition == "draft-review"
    hold = json.dumps({**POLICY, "size_only": {"mode": "hold"}}).encode()
    assert _review(_plan(51), hold).disposition == "hold"


@pytest.mark.parametrize("guard,category", [
    ("authored-behavior", "protected"), ("source-removal", "destructive"),
    ("generator-change", "migration"), ("generation-profile", "migration"),
    ("source-selection", "policy"), ("unverified-owner", "ownership"),
    ("wiki-limit", "storage"), ("manifest-repair", "invalid"),
])
def test_size_excesses_never_cover_an_independent_obligation(guard, category):
    plan = _plan(51, pages=24, extra=(SyncGuard("wiki", guard, category, 1),))
    assessment = _review(plan)
    assert assessment.disposition == ("blocked" if category in {"ownership", "storage", "invalid"} else "hold")
    assert {reason.guard for reason in assessment.plan.reasons} == {"sources-count", "markdown", guard}


def test_missing_measurements_or_unknown_coverage_cannot_qualify():
    plan = _plan(51)
    for checks in (
        plan.checks[:-1], (*plan.checks, plan.checks[0]),
        (*plan.checks[:-1], replace(plan.checks[-1], numerator=None)),
        (*plan.checks, SyncGuard("wiki", "uncertain", "protected", 0, unknown="generated-body")),
    ):
        assert _review(replace(plan, checks=checks)).disposition == "blocked"
    assert _assess(plan, DRAFT, LIMITS, bookkeeping_only=True).disposition == "skip"


@pytest.mark.parametrize("index,change", [
    (0, {"numerator": True}), (1, {"denominator": 300.0}), (1, {"denominator": -1}),
    (1, {"applicable": False}), (0, {"threshold": 51}), (1, {"numerator": 0}),
    (1, {"applicable": 1}), (2, {"applicable": False}), (6, {"threshold": 20.0}),
    (7, {"threshold": True}), (7, {"denominator": 2}),
])
def test_untrusted_or_incomplete_guard_shapes_are_rejected(index, change):
    plan = _plan(51)
    checks = list(plan.checks)
    checks[index] = replace(checks[index], **change)
    assert _review(replace(plan, checks=tuple(checks))).disposition == "blocked"
