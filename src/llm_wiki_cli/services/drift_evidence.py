"""Translate static observations into per-rule drift evidence.

Plan the collectors from the trusted selection and effective profile, before
reading their responses. Each observation has one owner. In particular a
callable's effect counts are independent of how often its callers visit it.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from llm_wiki_engine.canonical_json import compact_bytes

from . import data_flow
from .entrypoints import FLOW_OBSERVATIONS_SCHEMA
from .flow_overview import FlowOverview
from .python_observations import DATA_EFFECT_OBSERVATIONS_SCHEMA


@dataclass(frozen=True)
class Collector:
    """One expected stage and stable input within a rule, including its bounds."""

    origin: str
    source: str
    requested: int | None = None
    effective: int | None = None
    applicable: bool = True

    def plan(self) -> dict:
        limit = None
        if self.requested is not None or self.effective is not None:
            limit = {"requested": self.requested, "effective": self.effective}
        return {"origin": self.origin, "source": self.source,
                "limit": limit, "applicable": self.applicable}

    def row(
        self, rule: str, *, observed: int | None, emitted: int,
        reason: str | None = None, recovery: str | None = None,
        continuation: str | None = None,
    ) -> dict:
        """Count only this stage's input and output, including interrupted work."""
        omitted = None if observed is None else observed - emitted
        if not self.applicable:
            status = "inapplicable"
        elif observed is None or omitted or reason or continuation:
            status = "partial"
        else:
            status = "complete"
        return {
            "rule": rule, "origin": self.origin, "source": self.source, "status": status,
            "observed": observed, "emitted": emitted, "omitted": omitted,
            "unknown": observed is None, "limit": self.plan()["limit"],
            "reason": reason, "recovery": recovery, "continuation": continuation,
        }

    def unavailable(self, rule: str, reason: str, recovery: str) -> dict:
        row = self.row(rule, observed=None, emitted=0, reason=reason, recovery=recovery)
        return dict(row, status="unavailable")

    def exhausted(
        self, rule: str, *, emitted: int, observed: int | None = None,
        continuation: str | None = None,
    ) -> dict:
        """Report interruption on the affected stage, even without a known tail size."""
        return self.row(
            rule, observed=observed, emitted=emitted, continuation=continuation,
            reason="Work budget exhausted", recovery="Resume or repeat within an approved budget",
        )


def discovery_evidence(rule: str, request: Collector, detailed: Mapping) -> dict:
    """Use detector observations before deduplication or extract display limits."""
    if detailed.get("schema_version") != "llm-wiki-entrypoint-observations/v1":
        return request.unavailable(rule, "Missing entry point observations", "Repeat discovery")
    counts = detailed["coverage"]
    emitted = len(detailed["observations"])
    if (counts["emitted"] != emitted or counts["observed"] != emitted + counts["omitted"]
            or counts["truncated"] is not (counts["omitted"] > 0)
            or counts["limit"] != request.effective):
        raise ValueError("Inconsistent discovery coverage")
    if "plugin-entrypoint-detectors-failed" in counts["limitations"]:
        return request.row(rule, observed=None, emitted=emitted,
                           reason="Entry point detector failed", recovery="Repeat discovery")
    gap = counts["omitted"] > 0
    return request.row(rule, observed=counts["observed"], emitted=emitted,
                       reason="Entry point records omitted" if gap else None,
                       recovery="Repair detector output and repeat discovery" if gap else None)


def call_evidence(rule: str, request: Collector, flow: Mapping) -> dict:
    """Use exact reachable rows and edge qualifications, never the legacy flag."""
    if flow.get("schema_version") != FLOW_OBSERVATIONS_SCHEMA:
        return request.unavailable(rule, "Missing detailed call trace", "Repeat call traversal")
    steps = flow["steps"]
    observed = data_flow._flow_step_observed_count(flow, len(steps))
    if flow["coverage"]["steps"]["depth_limit"] != request.effective:
        raise ValueError("Inconsistent call traversal depth")
    reasons = []
    if observed > len(steps):
        reasons.append("Call depth exhausted")
    if any(step["kind"] not in ("entry", "internal", "external")
           or (step["kind"] != "external" and not step.get("file")) for step in steps):
        reasons.append("Unresolved call owner")
    return request.row(rule, observed=observed, emitted=len(steps),
                       reason=", ".join(reasons) or None,
                       recovery="Resolve owners and repeat traversal within budget" if reasons else None)


def effect_collectors(
    flows: Iterable[Mapping], *, scope: str, kinds: Iterable[str],
    requested: int, effective: int,
) -> dict[tuple[str, str, str], Collector]:
    """Plan a rule's effect reads from all captured trace rows, before summary clipping."""
    selected = set(kinds)
    if not selected or not selected.issubset(data_flow._EFFECT_KEYS):
        raise ValueError("Expected known effect kinds")
    owners = {
        (step["file"], step["symbol"]) for flow in flows for step in flow["steps"]
        if step["kind"] in ("entry", "internal") and step.get("file")
    }
    # The same symbol can occur on both endpoints or in several files.
    return {
        (path, symbol, kind): Collector(
            "effects", compact_bytes([scope, path, symbol, kind]).decode(), requested, effective,
        )
        for path, symbol in sorted(owners) for kind in sorted(selected)
    }


def effect_evidence(
    rule: str, requests: Mapping[tuple[str, str, str], Collector],
    inventory: dict, observations: Mapping | None,
) -> list[dict]:
    """Join original effect values and totals. Never infer zero from an absent sidecar."""
    records: dict[tuple[str, str], list] = defaultdict(list)
    for path, symbol, record in data_flow._iter_callables(inventory):
        records[path, symbol].append(record)
    totals: dict[tuple[str, str], list] = defaultdict(list)
    if observations is not None and observations.get("schema_version") == DATA_EFFECT_OBSERVATIONS_SCHEMA:
        for item in observations["callables"]:
            totals[item["file"], item["symbol"]].append(item["coverage"])

    rows = []
    retry = "Recollect callable effects from the selected source"
    for (path, symbol, kind), request in requests.items():
        owners = records[path, symbol]
        matches = totals[path, symbol]
        if len(owners) != 1 or len(matches) > 1:
            rows.append(request.unavailable(rule, "Missing or ambiguous effect owner", retry))
            continue
        values = owners[0].get("data_effects", {}).get(kind, [])
        if not isinstance(values, list) or not all(isinstance(value, Mapping) for value in values):
            raise ValueError("Invalid callable effects")
        if not matches or kind not in matches[0]:
            if values:
                rows.append(request.row(rule, observed=None, emitted=len(values),
                                        reason="Missing collector totals", recovery=retry))
            else:
                rows.append(request.unavailable(rule, "Missing effect collector response", retry))
            continue
        counts = data_flow._effect_counts(matches[0][kind], kind)
        if counts["limit"] != request.effective or counts["emitted"] != len(values):
            rows.append(request.unavailable(rule, "Effect values and collector totals disagree", retry))
            continue
        gap = counts["omitted"] > 0
        rows.append(request.row(rule, observed=counts["observed"], emitted=len(values),
                                reason="Effect collector limit reached" if gap else None,
                                recovery=retry if gap else None))
    return rows


def lookup_evidence(
    rule: str, request: Collector, records: list, bound: Mapping,
    *, continuation: str | None = None,
) -> dict:
    """Describe one bounded impact collection. A later page alone is still partial."""
    total = bound["total"]
    returned = len(records)
    gap = returned < total
    if (returned != bound["returned"] or returned > total or bound["truncated"] is not gap
            or (request.effective is not None and returned > request.effective)):
        raise ValueError("Inconsistent lookup bounds")
    return request.row(rule, observed=total, emitted=returned, continuation=continuation,
                       reason="Lookup rows outstanding" if gap else None,
                       recovery="Read all pages from the same snapshot" if gap else None)


def display_counts(*, observed: int, emitted: int, requested: int, effective: int) -> dict:
    """Presentation counts, excluded from the canonical decision."""
    return {"observed": observed, "emitted": emitted, "omitted": observed - emitted,
            "requested": requested, "limit": effective}


def flow_display(
    flow: Mapping, summary: Mapping, overview: FlowOverview, *,
    requested_steps: int, requested_interactions: int,
) -> dict:
    """Count only rows available to each view, excluding upstream omissions."""
    counts = overview.counts
    return {
        "steps": display_counts(observed=len(flow["steps"]), emitted=len(summary["steps"]),
                                requested=requested_steps, effective=summary["coverage"]["steps"]["limit"]),
        "diagram": display_counts(observed=counts["captured"], emitted=counts["displayed"],
                                  requested=requested_interactions, effective=overview.limit),
    }
