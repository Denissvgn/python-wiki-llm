"""One ledger across the owner roster, selected captures and final recheck."""

from __future__ import annotations

import time
from dataclasses import replace
from pathlib import Path
from typing import Mapping

from llm_wiki_engine.knowledge_storage_io import StorageReadSession

from .drift_lookups import LookupBudgetError, LookupLimits


class SectionBudget:
    """Reserve work before a partition and carry actual charges into the next.

    Memory is a bound on live evidence bytes, independent of Python's heap.
    Keep the immutable read set, expanded owners and joined evidence. Reserve
    four equal working buffers for physical reads, decoded nodes, expanded
    values and delivered rows. A partition releases those buffers at the join.
    """

    def __init__(self, root: Path, limits: LookupLimits):
        self.limits = limits
        self.started = time.monotonic()
        self.session = StorageReadSession(
            root, max_bytes=limits.bytes, coalesce_rechecks=True, cancelled=self.check_time,
        )
        self.work = dict(
            records_read=0, bytes_read=0, read_operations=0, decoded_bytes=0, expanded_bytes=0,
            selectors=0, selector_batches=0, recheck_bytes=0, recheck_operations=0,
            recheck_bytes_required=0, fallback_records_required=0,
            partitions=0, attempts=0, owner_records=0, owner_expanded_bytes=0, records_denied=0,
            metadata_decoded_bytes=0, metadata_expanded_bytes=0,
            decoded_bytes_denied=0, expanded_bytes_denied=0,
            result_records=0, result_pages=0, result_bytes=0, join_records=0,
            joined_bytes=0, peak_bytes=0, largest_capture=0,
        )
        self.start_bytes = self.retained = self.window = 0

    def check_time(self) -> bool:
        if time.monotonic() - self.started >= self.limits.milliseconds / 1000:
            raise LookupBudgetError("milliseconds")
        return False

    def fork(self) -> SectionBudget:
        """Reuse only an independently rechecked owner capture. Keep its charges."""
        fresh = SectionBudget(self.session.root, self.limits)
        fresh.started = self.started
        fresh.work.update(self.work)
        fresh.session.observations.update(self.session.observations)
        for key, observation in self.session.range_observations.items():
            fresh.session._remember_range(key, observation)
        fresh.session.bytes_read = self.session.bytes_read
        fresh.session.reads = self.session.reads
        return fresh

    def _remaining(self, dimension: str, used: str) -> int:
        remaining = getattr(self.limits, dimension) - self.work[used]
        if remaining <= 0:
            raise LookupBudgetError(dimension)
        return remaining

    def begin(self, *, flat: bool = False) -> tuple[LookupLimits, int]:
        self.check_time()
        self._remaining("partitions", "attempts")
        limits = self.limits
        self.retained = (self.work["recheck_bytes_required"] + self.work["owner_expanded_bytes"]
                         + self.work["joined_bytes"])
        self.window = (limits.memory_bytes - self.retained) // 4
        if self.window <= 0:
            raise LookupBudgetError("memory_bytes")
        self.start_bytes = self.session.bytes_read
        size = min(limits.bytes, self.window)
        self.session.maximum = self.start_bytes + min(size, self._remaining("total_bytes", "bytes_read"))
        self.session.reserve_new_rechecks(True)
        # Flat storage validates a single, indivisible generation. It has no
        # additional capture allowance after the initial ownership read.
        records = limits.records - (self.work["owner_records"] if flat else 0)
        if records <= 0:
            raise LookupBudgetError("records")
        remaining_pages = limits.pages - self.work["result_pages"]
        if remaining_pages <= 0:
            raise LookupBudgetError("result_pages")
        return replace(
            limits, bytes=size, records=min(records, self._remaining("total_records", "records_read"),
                                           self._remaining("total_records", "result_records")),
            pages=remaining_pages, selectors=self._remaining("selectors", "selectors"),
            expanded_bytes=min(self.window, limits.expanded_bytes,
                               self._remaining("total_expanded_bytes", "expanded_bytes")),
        ), self._remaining("total_decoded_bytes", "decoded_bytes")

    def dimension(self, field: str, allowance: LookupLimits) -> str:
        name = {"read": "bytes", "value": "expanded_bytes"}.get(field, field)
        if name == "bytes" and self.session.maximum - self.start_bytes < allowance.bytes:
            return "total_bytes"
        if name in {"bytes", "decoded_bytes", "expanded_bytes", "result_bytes"}:
            size = allowance.expanded_bytes if name == "expanded_bytes" else allowance.bytes
            if name == "decoded_bytes" and self.limits.total_decoded_bytes - self.work["decoded_bytes"] <= size:
                return "total_decoded_bytes"
            if size == self.window and size < getattr(
                self.limits, "expanded_bytes" if name == "expanded_bytes" else "bytes"
            ):
                return "memory_bytes"
            if size < getattr(self.limits, "expanded_bytes" if name == "expanded_bytes" else "bytes"):
                return "total_expanded_bytes" if name == "expanded_bytes" else "total_bytes"
        if name in {"records", "result_records"} and allowance.records < self.limits.records:
            if allowance.records == self.limits.total_records - max(self.work["records_read"],
                                                                    self.work["result_records"]):
                return "total_records"
        return name

    def account(self, part: Mapping[str, int]) -> None:
        for key in ("records_read", "records_denied", "selectors", "selector_batches", "expanded_bytes",
                    "metadata_decoded_bytes", "metadata_expanded_bytes", "expanded_bytes_denied", "decoded_bytes_denied",
                    "decoded_bytes", "result_records", "result_pages", "result_bytes",
                    "fallback_records_required", "join_records"):
            self.work[key] += part.get(key, 0)
        self.work["largest_capture"] = max(self.work["largest_capture"], part.get("records_read", 0))
        prior = self.work["recheck_bytes_required"]
        self._update_reads()
        size = max(self.session.bytes_read - self.start_bytes, part.get("decoded_bytes", 0),
                   part.get("expanded_bytes", 0), part.get("result_bytes", 0))
        self.work["peak_bytes"] = max(self.work["peak_bytes"], self.retained + 4 * size)
        # Charge new recheck obligations against this capture even though
        # the reads themselves are coalesced at finalization.
        if (self.session.bytes_read - self.start_bytes
                + self.work["recheck_bytes_required"] - prior > self.limits.bytes):
            raise LookupBudgetError("bytes")
        self.check_time()

    def _update_reads(self) -> None:
        self.work.update(bytes_read=self.session.bytes_read, read_operations=self.session.reads,
                         recheck_bytes_required=self.session.recheck_work()["bytes"])

    def recheck(self, *, owner: bool = False) -> None:
        """Reserve the entire recheck. Interrupted reads still count."""
        self.check_time()
        needed = self.session.recheck_work()
        for field in ("recheck_bytes", "recheck_operations"):
            if self.work[field] + needed[field.removeprefix("recheck_")] > getattr(self.limits, field):
                raise LookupBudgetError(field)
        if owner and self.session.bytes_read + needed["bytes"] > self.limits.bytes:
            raise LookupBudgetError("bytes")
        if self.session.bytes_read + needed["bytes"] > self.limits.total_bytes:
            raise LookupBudgetError("total_bytes")
        size = needed["bytes"] * 2 + self.work["owner_expanded_bytes"] + self.work["joined_bytes"]
        if size > self.limits.memory_bytes:
            raise LookupBudgetError("memory_bytes")
        self.work["peak_bytes"] = max(self.work["peak_bytes"], size)
        self.session.maximum = self.session.bytes_read + needed["bytes"]
        self.session.reserve_new_rechecks(False)
        start, reads = self.session.bytes_read, self.session.reads
        try:
            self.session.recheck()
        finally:
            self.work["recheck_bytes"] += self.session.bytes_read - start
            self.work["recheck_operations"] += self.session.reads - reads
            self._update_reads()
        self.check_time()
