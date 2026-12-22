"""Private size policy for review. No result grants authority to write."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal

from llm_wiki_engine.request_json import parse_request

from .sync_guards import SyncGuard, SyncGuardPlan, size_guards

POLICY_PATH = ".llm-wiki/automation.json"
MARKDOWN_LIMIT = 20
BLOB_LIMIT = 5 << 20

# Guard names are the actual measurements from sync and the outgoing tree.
_FIELDS = {
    "sources-count": "max_affected_sources",
    "sources-ratio": "max_source_ratio_percent",
    "infrastructure-count": "max_affected_infrastructure",
    "infrastructure-ratio": "max_infrastructure_ratio_percent",
    "surfaces-count": "max_surface_changes",
    "surfaces-ratio": "max_surface_ratio_percent",
    "markdown": "max_changed_markdown_paths",
    "blob-bytes": "max_changed_blob_bytes",
}


def _ceilings(fields: dict) -> dict[str, int]:
    if type(fields) is not dict or fields.keys() != set(_FIELDS.values()):
        raise ValueError("Expected a complete set of size ceilings")
    for field, value in fields.items():
        maximum = 100 if field.endswith("_percent") else (1 << 63) - 1
        if type(value) is not int or not 0 <= value <= maximum:
            raise ValueError(f"Invalid ceiling for {field}")
    return {guard: fields[name] for guard, name in _FIELDS.items()}


def parse_size_policy(raw: bytes | None) -> dict[str, int] | None:
    """Return reviewed limits keyed by guard, or None for the default hold."""
    if raw is None:
        return None
    data = parse_request(raw)
    if data.keys() - {"schema_version", "size_only", "flows"} or data.get("schema_version") != "llm-wiki-automation/v1":
        raise ValueError("Unknown automation policy")
    # Only the existing standard profile is supported here. A size enrollment
    # cannot select a different generation or analysis profile.
    if "flows" in data:
        profile = data["flows"]
        if (profile != {"profile": "standard", "max_hops": 6, "max_data_steps": 12}
                or type(profile["max_hops"]) is not int or type(profile["max_data_steps"]) is not int):
            raise ValueError("Unsupported automation profile")
    rule = data.get("size_only")
    if rule == {"mode": "hold"}:
        return None
    if type(rule) is not dict or rule.pop("mode", None) != "draft":
        raise ValueError("Unknown size policy")
    return _ceilings(rule)


def _output_guards(markdown: int, size: int) -> tuple[SyncGuard, SyncGuard]:
    return (
        SyncGuard("output", "markdown", "size", markdown, threshold=MARKDOWN_LIMIT, next_action="review-size"),
        SyncGuard("output", "blob-bytes", "size", size, threshold=BLOB_LIMIT, next_action="review-size"),
    )


@dataclass(frozen=True)
class SizeAssessment:
    """A draft-review outcome still needs independent validation and merge review."""

    disposition: Literal["ordinary", "draft-review", "hold", "blocked", "skip"]
    plan: SyncGuardPlan
    effective_limits: tuple[tuple[str, int], ...] = ()


def _known_measurements(plan: SyncGuardPlan) -> bool:
    """Only a complete ordinary sync has a supported v1 numeric exception."""
    measurements = {}
    for item in plan.checks:
        if (item.unknown is not None or type(item.numerator) is not int or item.numerator < 0
                or type(item.threshold) is not int or type(item.applicable) is not bool):
            return False
        if item.category == "size":
            if item.guard in measurements:
                return False
            measurements[item.guard] = item
        elif not item.applicable or item.threshold != 0 or item.denominator is not None:
            return False
    if measurements.keys() != _FIELDS.keys():
        return False
    for dimension in ("sources", "infrastructure", "surfaces"):
        absolute = measurements[dimension + "-count"]
        ratio = measurements[dimension + "-ratio"]
        if type(ratio.denominator) is not int or ratio.denominator < 0:
            return False
        if (absolute, ratio) != size_guards(
            dimension, absolute.numerator, ratio.denominator, maximum=50, ratio=0.30, minimum_prior=10,
        ):
            return False
    pages, size = measurements["markdown"], measurements["blob-bytes"]
    return (pages, size) == _output_guards(pages.numerator, size.numerator)


def _assess(
    plan: SyncGuardPlan, policy: bytes | None, host_limits: dict[str, int], *, bookkeeping_only: bool,
) -> SizeAssessment:
    """Classify fresh internal measurements. Preserve simultaneous reasons."""
    try:
        customer = parse_size_policy(policy)
        host = _ceilings(host_limits)
    except ValueError:
        return SizeAssessment("blocked", plan.failed("policy", "invalid-policy", "ceilings", "review-policy"))

    effective = {key: min(value, customer[key]) if customer else value for key, value in host.items()}
    limits = tuple(effective.items())
    if not _known_measurements(plan):
        return SizeAssessment("blocked", plan.failed("invalid", "unknown-guard", "coverage", "replan"), limits)

    # A ceiling also applies below a pilot trigger. Keep the original CLI
    # observations, including the independent prior denominators, unchanged.
    over = tuple(
        replace(item, guard="ceiling-" + item.guard, threshold=effective[item.guard], category="policy")
        for item in plan.checks
        if item.category == "size" and item.applicable and item.exceeds(effective[item.guard])
    )
    plan = replace(plan, checks=(*plan.checks, *over))
    if any(item.category in {"invalid", "ownership", "storage"} for item in plan.reasons):
        return SizeAssessment("blocked", plan, limits)
    if any(item.category != "size" and item not in over for item in plan.reasons):
        return SizeAssessment("hold", plan, limits)
    if bookkeeping_only:
        return SizeAssessment("skip", plan, limits)
    if over or (customer is None and plan.reasons):
        return SizeAssessment("hold", plan, limits)
    return SizeAssessment("draft-review" if plan.reasons else "ordinary", plan, limits)
