"""Sync planning evidence. A plan confers no authority to write or delete."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Literal


GuardCategory = Literal[
    "size", "protected", "destructive", "migration", "policy", "ownership", "storage", "invalid",
]


@dataclass(frozen=True)
class SyncGuard:
    """One measurement. Ratio thresholds are whole percentages of the prior count."""

    dimension: str
    guard: str
    category: GuardCategory
    numerator: int | None
    denominator: int | None = None
    threshold: int = 0
    applicable: bool = True
    unknown: str | None = None
    next_action: str = "review-transition"

    def exceeds(self, limit: int) -> bool:
        if self.unknown is not None or self.numerator is None:
            return True
        if self.denominator is None:
            return self.numerator > limit
        return self.numerator * 100 > self.denominator * limit

    @property
    def triggered(self) -> bool:
        return self.applicable and self.exceeds(self.threshold)


def size_guards(
    dimension: str, affected: int, prior: int, *,
    maximum: int, ratio: float, minimum_prior: int, applicable: bool = True,
) -> tuple[SyncGuard, SyncGuard]:
    """Keep both observations even when the absolute limit alone would stop sync."""
    return (
        SyncGuard(dimension, f"{dimension}-count", "size", affected, threshold=maximum,
                  applicable=applicable, next_action="review-size"),
        SyncGuard(dimension, f"{dimension}-ratio", "size", affected, prior, int(ratio * 100),
                  applicable=applicable and prior >= minimum_prior, next_action="review-size"),
    )


@dataclass(frozen=True)
class SyncGuardPlan:
    """All evaluated guards, including inactive guards and the two surface counts.

    The CLI can keep its historical manual approval path. Consumers considering
    a numeric exception still need independent policy and candidate validation.
    """

    checks: tuple[SyncGuard, ...]
    surface_creations: int | None = None
    surface_removals: int | None = None
    unchanged: bool = False

    @property
    def reasons(self) -> tuple[SyncGuard, ...]:
        return tuple(check for check in self.checks if check.triggered)

    @property
    def size_only(self) -> bool:
        reasons = self.reasons
        return bool(reasons) and all(
            reason.category == "size" and reason.numerator is not None and reason.unknown is None
            for reason in reasons
        )

    @property
    def requires_force(self) -> bool:
        """Whether the complete CLI preview includes actions needing manual force."""
        return any(reason.category == "size" or reason.guard in {"authored-behavior", "module-retirement"}
                   for reason in self.reasons)

    def uncovered_reasons(self, size_limits: Mapping[str, int]) -> tuple[SyncGuard, ...]:
        """Compare reviewed numeric ceilings only. Never remove non-size reasons."""
        remaining = []
        for reason in self.reasons:
            limit = size_limits.get(reason.guard)
            if reason.category != "size" or type(limit) is not int or limit < 0 or reason.exceeds(limit):
                remaining.append(reason)
        return tuple(remaining)

    def disposition(self, *, size_limits: Mapping[str, int] | None = None) -> str:
        """A cleared size guard cannot certify policy, storage or a future output tree."""
        remaining = self.reasons if size_limits is None else self.uncovered_reasons(size_limits)
        if any(reason.unknown is not None or reason.numerator is None
               or reason.category in {"invalid", "ownership", "storage"} for reason in remaining):
            return "blocked"
        if remaining:
            return "hold"
        return "skip" if self.unchanged else "not-evaluated"

    def failed(self, category: GuardCategory, guard: str, unknown: str, action: str) -> SyncGuardPlan:
        failure = SyncGuard(category, guard, category, 1, unknown=unknown, next_action=action)
        return replace(self, checks=(*self.checks, failure), unchanged=False)
