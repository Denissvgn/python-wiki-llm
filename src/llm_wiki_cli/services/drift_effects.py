"""Private, source-bound Python effect evidence for drift traversal.

Use once per endpoint inside open_drift_snapshots. The legacy inventory stores
display prefixes only. Repeat the same static extraction from committed bytes,
checking each prefix and total before accepting any additional observations.
"""

from __future__ import annotations

import ast
import json
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from types import MappingProxyType

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest

from ..extractors import python_extractor as extractor
from .data_flow import _iter_callables
from .drift_snapshots import DriftEndpoint
from .python_observations import DATA_EFFECT_OBSERVATIONS_SCHEMA

Owner = tuple[str, str]
_SCHEMA = "python-drift-effects/v1"
_MAX_PAGE = 64
_MAX_RECORD_BYTES = 64 * 1024
_MAX_FILE_BYTES = 4 * 1024 * 1024


@dataclass(frozen=True)
class EffectLimits:
    """Endpoint-wide ceilings for source reads and retained observations."""

    declarations: int = 100_000
    records: int = 250_000
    bytes: int = 64 * 1024 * 1024
    source_bytes: int = 128 * 1024 * 1024

    def __post_init__(self):
        for name, value in asdict(self).items():
            maximum = getattr(EffectLimits, name)
            if type(value) is not int or not 1 <= value <= maximum:
                raise ValueError(f"Expected {name} from 1 to {maximum}")


@dataclass(frozen=True)
class EffectPage:
    records: tuple[dict, ...]
    cursor: str | None


@dataclass(frozen=True)
class EffectKind:
    observed: int
    digest: str
    _binding: str
    _values: tuple[bytes, ...] = field(repr=False)

    @property
    def emitted(self) -> int:
        return len(self._values)

    @property
    def omitted(self) -> int:
        return self.observed - self.emitted

    def _cursor(self, offset: int) -> str:
        return f"{offset}." + sha256_digest(compact_bytes([self._binding, self.digest, offset]))

    def page(self, cursor: str | None = None, *, limit: int = 8) -> EffectPage:
        """Continue over the captured prefix. A last page cannot close a capture gap."""
        if type(limit) is not int or not 1 <= limit <= _MAX_PAGE:
            raise ValueError("Invalid effect page size")
        start = 0
        if cursor is not None:
            if not isinstance(cursor, str) or len(cursor) > 100:
                raise ValueError("Invalid effect continuation")
            start = int(cursor.partition(".")[0])
            if not 0 < start < self.emitted or cursor != self._cursor(start):
                raise ValueError("Stale or invalid effect continuation")
        end = min(start + limit, self.emitted)
        return EffectPage(tuple(json.loads(row) for row in self._values[start:end]),
                          self._cursor(end) if end < self.emitted else None)


@dataclass(frozen=True)
class CallableEffects:
    line: int
    digest: str
    kinds: Mapping[str, EffectKind]
    reason: str

    @property
    def complete(self) -> bool:
        return not self.reason


@dataclass(frozen=True)
class EffectEvidence:
    binding: str
    declarations: Mapping[Owner, Mapping[int, CallableEffects]]
    ambiguous: frozenset[Owner]
    issues: Mapping[str, str]

    def get(self, owner: Owner, *, line: int | None = None) -> CallableEffects | None:
        candidates = self.declarations.get(owner, {})
        if line is not None:
            return candidates.get(line) if type(line) is int else None
        if owner in self.ambiguous or len(candidates) != 1:
            return None
        return next(iter(candidates.values()))


@dataclass
class _Budget:
    limits: EffectLimits
    declarations: int = 0
    records: int = 0
    bytes: int = 0
    source_bytes: int = 0

    def admit(self, row: bytes) -> str:
        if self.records >= self.limits.records:
            return "effect records exhausted"
        if len(row) > _MAX_RECORD_BYTES or self.bytes + len(row) > self.limits.bytes:
            return "effect bytes exhausted"
        self.records += 1
        self.bytes += len(row)
        return ""


def _collect(path: str, data: dict, source: str, budget: _Budget):
    """Repeat the declaration walk, including methods and proven lexical helpers."""
    tree = ast.parse(source, filename=path)
    values = defaultdict(list)
    gaps = {}

    def observe(symbol, line, kind, value):
        key = symbol, line, kind
        if key in gaps:
            return
        row = compact_bytes(value)
        reason = budget.admit(row)
        if reason:
            gaps[key] = reason
        else:
            values[key].append(row)

    coverage = []
    visitor = extractor.ComponentVisitor(
        deep=True, module_globals=extractor._extract_module_globals(tree),
        module_import_aliases=extractor._extract_import_aliases(tree),
        data_effect_observations=coverage, observe_effect=observe,
    )
    visitor.visit(tree)
    if any(".<locals>." in fn["name"] for fn in data.get("nested_functions", [])):
        extractor._closed_lexical_functions(
            tree, source, path, visitor, extractor.analyze_python_bindings(tree), coverage,
        )
    fresh = {"functions": visitor.functions, "classes": visitor.classes,
             "nested_functions": visitor.nested_functions}

    counts = {(row["symbol"], row["line"]): row["coverage"] for row in coverage}
    return _declarations(path, fresh), counts, values, gaps


def _declarations(path: str, module: dict) -> dict[str, list[dict]]:
    result = defaultdict(list)
    for _, name, record in _iter_callables({path: module}):
        result[name].append(record)
    return result


def _verify(path, captured, collected, totals, binding, ambiguous):
    """Admit only matching declaration identities, bounded values and collector totals."""
    current, counts, values, gaps = collected
    result = {}
    for symbol, records in captured.items():
        owner = path, symbol
        lines = [record["line"] for record in records]
        if len(lines) > 1:
            ambiguous.add(owner)
        if (len(set(lines)) != len(lines)
                or lines != [record["line"] for record in current[symbol]]
                or any(type(item["line"]) is not int for item in totals[owner])
                or sorted(lines) != sorted(item["line"] for item in totals[owner])):
            continue
        by_line = {item["line"]: item["coverage"] for item in totals[owner]}
        accepted = {}
        for record, checked in zip(records, current[symbol], strict=True):
            line = record["line"]
            expected = counts[symbol, line]
            if (type(line) is not int or compact_bytes(by_line[line]) != compact_bytes(expected)
                    or compact_bytes(record.get("data_effects")) != compact_bytes(checked.get("data_effects"))
                    or record.get("params") != checked.get("params")):
                continue
            kinds, reasons = {}, set()
            for kind, details in expected.items():
                key = symbol, line, kind
                rows = tuple(values.get(key, ()))
                observed = details["observed"]
                if key in gaps:
                    reasons.add(gaps[key])
                elif len(rows) != observed:
                    reasons.add("effect stream disagrees with collector totals")
                digest = sha256_digest(compact_bytes([path, *key, observed]) + b"\n" + b"\n".join(rows))
                kinds[kind] = EffectKind(observed, digest, binding, rows)
            digest = sha256_digest(compact_bytes({k: v.digest for k, v in kinds.items()}))
            accepted[line] = CallableEffects(line, digest, MappingProxyType(kinds), ", ".join(sorted(reasons)))
        if accepted:
            result[owner] = MappingProxyType(accepted)
    return result


def build_effect_evidence(
    endpoint: DriftEndpoint, inventory: dict, *, profile: str | None = None,
    helpers: Mapping[str, str] | None = None, limits: EffectLimits = EffectLimits(),
) -> EffectEvidence:
    """Bind all continuations to this endpoint, analysis and collection profile."""
    if ((profile is not None and profile != endpoint.profile)
            or (helpers is not None and helpers != endpoint.helpers)):
        raise ValueError("Effect analysis profile does not match the endpoint")
    accepted = endpoint.accepted
    snapshot = accepted.snapshot
    legacy = accepted.inventory
    binding = sha256_digest(compact_bytes([
        _SCHEMA, DATA_EFFECT_OBSERVATIONS_SCHEMA, endpoint.sha, snapshot.captured_content_hashes,
        snapshot.source_selection_identity, endpoint.profile, dict(endpoint.helpers), asdict(limits),
    ]))
    declarations, issues, ambiguous = {}, {}, set()
    budget = _Budget(limits)
    sidecar = legacy.data_effect_observations
    totals = defaultdict(list)
    if (sidecar and sidecar.get("schema_version") == DATA_EFFECT_OBSERVATIONS_SCHEMA
            and isinstance(sidecar.get("callables"), list)):
        for record in sidecar["callables"]:
            if (isinstance(record, dict) and isinstance(record.get("file"), str)
                    and isinstance(record.get("symbol"), str)):
                totals[record["file"], record["symbol"]].append(record)

    selected = set(snapshot.language_paths("python"))
    for path, data in sorted(inventory.items()):
        if data.get("language") != "python":
            continue
        if (legacy.source_snapshot is not snapshot or path not in selected
                or path not in accepted.admission.paths or not accepted.admission.paths[path].complete
                or data != legacy.inventory.get(path)):
            issues[path] = "unbound Python effect source"
            continue
        remaining = min(_MAX_FILE_BYTES, limits.source_bytes - budget.source_bytes)
        try:
            captured = _declarations(path, data)
            number = sum(map(len, captured.values()))
            if budget.declarations + number > limits.declarations:
                issues[path] = "effect declaration budget exhausted"
                continue
            budget.declarations += number
            target = snapshot.root / path
            size = target.stat().st_size
            if size > remaining:
                issues[path] = "effect source bytes exhausted"
                continue
            with target.open("rb") as file:
                raw = file.read(size)
            budget.source_bytes += len(raw)
            if sha256_digest(raw) != snapshot.captured_content_hashes.get(path):
                issues[path] = "effect source changed"
                continue
            try:
                source = raw.decode("utf-8")
            except UnicodeDecodeError:
                source = raw.decode("cp1252")
            collected = _collect(path, data, source, budget)
            declarations.update(_verify(path, captured, collected, totals, binding, ambiguous))
        except (OSError, KeyError, ValueError, TypeError, RecursionError, SyntaxError):
            issues[path] = "cannot verify Python effect source"
    return EffectEvidence(binding, MappingProxyType(declarations), frozenset(ambiguous),
                          MappingProxyType(issues))
