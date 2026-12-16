"""Source changes awaiting comparison with their owned wiki sections.

A change qualifies a section for inspection. Only a separate comparison with
the actual wiki can establish that a generated section is missing or stale.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass

from llm_wiki_engine.validation import require_portable_relative_path

from .drift_evidence import Collector
from .drift_report import _coverage, _rules


def _require_source(path: str) -> None:
    if not isinstance(path, str):
        raise ValueError("Expected a source path string")
    require_portable_relative_path(path)


@dataclass(frozen=True, order=True)
class SourceFact:
    """A normalized value and its location on one side of the Git range."""

    source: str
    value: str

    def __post_init__(self) -> None:
        _require_source(self.source)
        if not isinstance(self.value, str) or not self.value.strip() or self.value.strip() != self.value:
            raise ValueError("Expected a nonempty normalized source fact")


@dataclass(frozen=True)
class FactChange:
    """Both locations survive moves. An absent side means proven absence."""

    category: str
    entity: str
    before: SourceFact | None
    after: SourceFact | None
    review_only: bool = False
    reason: str | None = None

    def __post_init__(self) -> None:
        if not self.category.strip() or not self.entity.strip() or self.before == self.after:
            raise ValueError("Expected an identified change between distinct facts")
        if self.review_only and not (self.reason and self.reason.strip()):
            raise ValueError("Advisory changes require a reason")

    def sort_key(self) -> tuple:
        def side(fact: SourceFact | None) -> tuple[str, str]:
            return (fact.source, fact.value) if fact else ("", "")

        return (self.category, self.entity, side(self.before), side(self.after),
                self.review_only, self.reason or "")


@dataclass(frozen=True)
class RuleFacts:
    """Keep the expected collector roster independent of the returned rows."""

    rule: str
    version: str
    collectors: tuple[Collector, ...]
    coverage: tuple[dict, ...]
    changes: tuple[FactChange, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        ordered = tuple(sorted(self.collectors, key=lambda item: (item.origin, item.source)))
        object.__setattr__(self, "collectors", ordered)
        # Use the report contract's own missing-response and count checks.
        # Requiredness is an independent policy decision at report assembly.
        plan = _rules({self.rule: self.definition(required=False)}, require_collectors=True)
        rows = _coverage(deepcopy(list(self.coverage)), plan)
        object.__setattr__(self, "coverage", tuple(rows))
        object.__setattr__(self, "changes", tuple(sorted(self.changes, key=FactChange.sort_key)))
        object.__setattr__(self, "limitations", tuple(sorted(set(self.limitations))))

    def definition(self, *, required: bool) -> dict:
        return {"version": self.version, "required": required,
                "collectors": [collector.plan() for collector in self.collectors]}

    @property
    def complete(self) -> bool:
        return all(row["status"] in {"complete", "inapplicable"} for row in self.coverage)
