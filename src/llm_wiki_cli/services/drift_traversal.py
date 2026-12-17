"""Private, bounded verification of captured call occurrences and Python effects.

The existing generated trace selects one scope. A separate breadth-first walk
expands each reachable declaration once, retaining every call site. Both scopes
count a declaration's effects once, even in a cycle or at repeated call sites.
No runtime execution or effect coverage of unresolved leaves is implied.
"""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict, deque
from dataclasses import asdict, dataclass, field

from llm_wiki_engine.canonical_json import CHUNK_BYTES, canonical_chunks, compact_bytes, sha256_digest

from .drift_callables import build_callable_owners
from .drift_dispatch import build_dispatch
from .drift_effects import build_effect_evidence
from .drift_owners import _generator_inventory
from .drift_reachability import _declarations
from .drift_snapshots import DriftEndpoint
from .extraction_service import resolve_call_edges

Owner = tuple[str, str]
_Declaration = tuple[Owner, int]  # 0 when a unique owner needs no line disambiguation
_SCHEMA = "drift-static-closure/v3"


class TraversalBudgetError(ValueError):
    """The endpoint graph cannot fit a required traversal admission dimension."""


@dataclass(frozen=True)
class TraversalLimits:
    """Fixed upper bounds per index, per continuation and across all roots."""

    declarations: int = 100_000
    edges: int = 250_000
    bytes: int = 64 << 20
    page: int = 4096
    work: int = 10_000_000

    def __post_init__(self):
        for name, value in asdict(self).items():
            maximum = getattr(TraversalLimits, name)
            if type(value) is not int or not 1 <= value <= maximum:
                raise ValueError(f"Expected {name} from 1 to {maximum}")


@dataclass(frozen=True)
class EffectCoverage:
    observed: int | None
    emitted: int
    reason: str | None
    missing: int
    clipped: int
    continuation: str | None = None


@dataclass(frozen=True)
class TraversalCoverage:
    observed: int | None
    emitted: int
    reason: str | None
    external: int
    unresolved: int
    unverified: int
    continuation: str | None = None


@dataclass(frozen=True)
class FlowVerification:
    scoped: EffectCoverage
    traversal: TraversalCoverage
    reachable: EffectCoverage
    digest: str
    depth_truncated: bool


@dataclass(frozen=True)
class _Effect:
    emitted: int
    omitted: int
    digest: bytes
    issue: str = ""
    missing: bool = False


@dataclass
class _Totals:
    emitted: int = 0
    omitted: int = 0
    missing: int = 0
    issues: Counter[str] = field(default_factory=Counter)

    def add(self, item: _Effect):
        self.emitted += item.emitted
        self.omitted += item.omitted
        self.missing += item.missing
        if item.issue:
            self.issues[item.issue] += 1

    def result(self, interruption: str = "") -> EffectCoverage:
        reasons = [f"{n} {reason}" for reason, n in sorted(self.issues.items())]
        if interruption:
            reasons.append(interruption)
        total = None if self.missing or interruption else self.emitted + self.omitted
        return EffectCoverage(total, self.emitted, ", ".join(reasons) or None, self.missing, self.omitted)


@dataclass(frozen=True)
class _Site:
    digest: bytes
    target: _Declaration | None
    kind: str


@dataclass
class _Graph:
    keys: dict[Owner, _Declaration]
    effects: dict[_Declaration, _Effect]
    sites: dict[_Declaration, list[_Site]]
    delegates: dict[_Declaration, list[_Declaration]]
    uncertain: set[_Declaration]
    gaps: dict[Owner, tuple[str, ...]]
    binding: str


def _owner(record: dict) -> Owner:
    return record["file"], record["symbol"]


_UNKNOWN = _Effect(0, 0, hashlib.sha256(b"unknown").digest(), "unverified callable declarations", True)


@dataclass
class _GraphBudget:
    """Admit canonical JSON lines before retaining graph records or their digests."""

    remaining: int

    def encode(self, value) -> bytes:
        digest = hashlib.sha256()
        size = min(CHUNK_BYTES, max(64, self.remaining + 1))
        for chunk in canonical_chunks(value, chunk_bytes=size):
            self.remaining -= len(chunk)
            if self.remaining < 0:
                raise TraversalBudgetError("Call graph bytes exhausted")
            digest.update(chunk)
        return digest.digest()


def _accepted_graph(
    endpoint: DriftEndpoint, inventory: dict, edges: list[dict], limits: TraversalLimits, budget: _GraphBudget,
):
    """Only generator-approved empty files may be omitted from the display."""
    source = endpoint.accepted
    full = source.inventory.inventory
    inputs = [budget.encode(["source", path]) for path in full]
    if (source.inventory.source_snapshot is not source.snapshot or not source.admission.complete
            or not set(source.snapshot.all_source_paths) <= source.admission.paths.keys()
            or full.keys() != {path for path, row in source.admission.paths.items() if row.state == "extracted"}
            or inventory != _generator_inventory(source, frozenset(inventory))):
        raise ValueError("Unbound or altered flow inventory")
    declarations = defaultdict(list)
    calls = 0
    for count, (owner, record) in enumerate(_declarations(full), 1):
        if count > limits.declarations:
            raise TraversalBudgetError("Call declaration budget exhausted")
        calls += len(record.get("calls", []))
        if calls > limits.edges:
            raise TraversalBudgetError("Call edge budget exhausted")
        # A group can have an implementation plus many signatures, or no
        # proven implementation at all. Charge every accepted declaration.
        inputs.append(budget.encode(["declaration", owner, record.get("line"), record.get("kind")]))
        declarations[owner].append(record)
    if calls != len(edges):
        raise ValueError("Incomplete captured call edges")
    # A name and source line alone cannot authenticate a target. Preserve
    # duplicate sites and permit benign changes in enumeration order.
    before = budget.remaining
    edge_digests = [budget.encode(edge) for edge in edges]
    # Compare canonical digests even when Python equality would accept a
    # boolean in place of a line number. The replay has exactly the admitted
    # bytes and cannot increase the remaining graph budget.
    recheck = _GraphBudget(before - budget.remaining)
    if Counter(recheck.encode(edge) for edge in resolve_call_edges(full)) != Counter(edge_digests):
        raise ValueError("Captured call targets differ from the accepted inventory")
    identity = hashlib.sha256()
    for digest in sorted(inputs):
        identity.update(digest)
    return full, declarations, edge_digests, identity


def _index(
    endpoint: DriftEndpoint, inventory: dict, edges: list[dict], limits: TraversalLimits,
    uncertain_providers: frozenset[Owner],
) -> _Graph:
    if len(edges) > limits.edges:
        raise TraversalBudgetError("Call edge budget exhausted")
    budget = _GraphBudget(limits.bytes)
    inventory, declarations, edge_digests, identity = _accepted_graph(endpoint, inventory, edges, limits, budget)
    dispatch = build_dispatch(endpoint.accepted, inventory)
    synthetic = build_callable_owners(endpoint, inventory)
    evidence = build_effect_evidence(endpoint, inventory)
    encode = budget.encode
    identity.update(encode([_SCHEMA, evidence.binding, asdict(limits)]))
    keys = {}
    effects = {}
    uncertain = set()
    gaps = {}
    sites = defaultdict(list)
    delegates = defaultdict(list)
    caller_lines = {}
    remaining = limits.edges

    def add(key, kind, target, edge_digest):
        nonlocal remaining
        remaining -= 1
        if remaining < 0:
            raise TraversalBudgetError("Call edge budget exhausted")
        digest = hashlib.sha256(encode([key, kind, target]) + edge_digest).digest()
        sites[key].append(_Site(digest, target, kind))

    for owner in sorted(declarations):
        key = owner, dispatch.implementations.get(owner, 0)
        causes = []
        if owner in dispatch.uncertain_owners or owner[0] in dispatch.uncertain_paths:
            causes.append("unverified descriptor or dispatch source")
        if owner in uncertain_providers:
            causes.append("lost selected provider")
        identity.update(encode([key, causes]))
        keys[owner] = key
        if causes:
            gaps[owner] = tuple(causes)

    remaining_delegates = limits.edges

    def delegate(key, target):
        nonlocal remaining_delegates
        remaining_delegates -= 1
        if remaining_delegates < 0:
            raise TraversalBudgetError("Call edge budget exhausted")
        identity.update(encode(["delegate", key, target]))
        delegates[key].append(target)

    def missing(key, reason):
        return _Effect(0, 0, encode([key, "missing", reason, key in uncertain]), reason, True)

    for owner, key in keys.items():
        records = declarations[owner]
        if owner in dispatch.properties:
            for record in records:
                for call in record.get("calls", []):
                    site = owner, call.get("line", 0), call.get("attr") or call["name"]
                    source = (owner, record["line"])
                    if caller_lines.setdefault(site, source) != source:
                        raise ValueError("Ambiguous property caller")
        if owner in synthetic and len(records) == 1:
            proof = synthetic[owner]
            effects[key] = _Effect(sum(map(len, proof.effects.values())), 0,
                                   encode([key, proof.kind, proof.line, proof.effects]))
            for target in proof.delegates:
                delegate(key, keys.get(target, (target, 0)))
            continue
        if len(records) != 1 and owner not in dispatch.implementations and owner not in dispatch.properties:
            uncertain.add(key)
            effects[key] = missing(key, "ambiguous callable owners")
            continue
        if (records[0].get("kind") == "class"
                or owner[1] == "__main__" and inventory[owner[0]].get("main_block")):
            # A missing class/guard proof can conceal delegates as well as local
            # observations. A missing effect sidecar alone cannot hide an edge.
            uncertain.add(key)
        for line in dispatch.properties.get(owner, (key[1],)):
            current = owner, line
            facts = evidence.get(owner, line=line or None)
            if facts is None:
                effects[current] = missing(current, evidence.issues.get(owner[0], _UNKNOWN.issue))
            else:
                effects[current] = _Effect(
                    sum(kind.emitted for kind in facts.kinds.values()),
                    sum(kind.omitted for kind in facts.kinds.values()),
                    encode([current, facts.digest, facts.reason, current in uncertain]), facts.reason,
                )
            for target, target_line in dispatch.accesses.get((owner, line or records[0].get("line")), ()):
                delegate(current, (target, target_line))

    for edge, edge_digest in zip(edges, edge_digests, strict=True):
        caller = _owner(edge["from"])
        site = caller, edge["line"], edge["name"]
        key = caller_lines.get(site, keys[caller])
        resolved = dispatch.resolve(edge)
        kind = edge["kind"]
        if resolved:
            kind = "internal"
        elif kind == "internal":
            target = _owner(edge["to"])
            resolved = keys.get(target, (target, 0))
        add(key, kind, resolved, edge_digest)
    for key, targets in delegates.items():
        # A guard's calls already appear in the captured graph. Keep their
        # occurrences, without charging an extra synthetic site for each one.
        if key[0] in synthetic and synthetic[key[0]].kind == "guard":
            existing = Counter(site.target for site in sites[key])
        else:
            existing = Counter()
        for target in targets:
            if existing[target]:
                existing[target] -= 1
            else:
                add(key, "delegate", target, b"")
    for outgoing in sites.values():
        outgoing.sort(key=lambda site: site.digest)
    for key in sorted(effects):
        identity.update(effects[key].digest)
    for key in sorted(sites):
        for site in sites[key]:
            identity.update(site.digest)
    binding = identity.hexdigest()
    return _Graph(keys, effects, dict(sites), dict(delegates), uncertain, gaps, binding)


@dataclass
class _Walk:
    trace: str
    root: _Declaration
    scoped: EffectCoverage
    pending: deque[tuple[list[_Site], int]]
    seen: set[_Declaration] = field(default_factory=set)
    totals: _Totals = field(default_factory=_Totals)
    digest: hashlib._Hash = field(default_factory=hashlib.sha256)
    emitted: int = 0
    external: int = 0
    unresolved: int = 0
    unverified: int = 0
    gaps: Counter[str] = field(default_factory=Counter)
    cursor: str | None = None


class FlowVerifier:
    """One indexed endpoint. A continuation resumes only the active root walk."""

    def __init__(self, graph: _Graph, limits: TraversalLimits):
        self._graph = graph
        self._limits = limits
        self._work = limits.work
        self._walk: _Walk | None = None
        self._generation = 0

    def _scope(self, flow: dict) -> EffectCoverage:
        """Inspect the original trace before any data-summary or diagram clipping."""
        totals = _Totals()
        pending = []
        seen = set()
        for step in flow["steps"]:
            if not self._work:
                return totals.result("Scoped work budget exhausted")
            self._work -= 1
            if step["kind"] in ("entry", "internal"):
                owner = _owner(step)
                pending.append(self._graph.keys.get(owner, (owner, 0)))
        while pending:
            key = pending.pop()
            if key in seen:
                continue
            seen.add(key)
            totals.add(self._graph.effects.get(key, _UNKNOWN))
            targets = self._graph.delegates.get(key, ())
            if self._work < len(targets):
                self._work = 0
                return totals.result("Scoped delegate budget exhausted")
            self._work -= len(targets)
            pending.extend(targets)
        return totals.result()

    def _begin(self, flow: dict, trace: str) -> _Walk:
        owner = _owner(flow["entry"])
        root = self._graph.keys.get(owner, (owner, 0))
        if not flow["steps"] or _owner(flow["steps"][0]) != owner or flow["steps"][0]["kind"] != "entry":
            raise ValueError("Unexpected root for flow trace")
        entry = _Site(hashlib.sha256(compact_bytes([_SCHEMA, root])).digest(), root, "entry")
        self._generation += 1
        self._walk = None
        return _Walk(trace, root, self._scope(flow), deque([([entry], 0)]))

    def _advance(self, walk: _Walk, depth_truncated: bool, *, recheck: int = 0) -> FlowVerification:
        # Queue adjacency slices by reference. One call to a high fan-out
        # function must not enqueue uncharged work at a page boundary.
        for _ in range(min(self._limits.page, self._work)):
            if not walk.pending:
                break
            self._work -= 1
            sites, offset = walk.pending[0]
            site = sites[offset]
            if offset + 1 == len(sites):
                walk.pending.popleft()
            else:
                walk.pending[0] = sites, offset + 1
            walk.emitted += 1
            walk.digest.update(site.digest)
            key = site.target
            if key is None:
                if site.kind == "external":
                    walk.external += 1
                else:
                    walk.unresolved += 1
            elif key not in walk.seen:
                walk.seen.add(key)
                causes = self._graph.gaps.get(key[0])
                if causes:
                    walk.gaps.update(causes)
                    walk.digest.update(compact_bytes([key, causes]))
                if causes or key not in self._graph.effects or key in self._graph.uncertain:
                    walk.unverified += 1
                effect = self._graph.effects.get(key, _UNKNOWN)
                walk.totals.add(effect)
                walk.digest.update(effect.digest)
                if outgoing := self._graph.sites.get(key):
                    walk.pending.append((outgoing, 0))

        partial = ""
        if walk.pending and self._work > recheck:
            partial = "Traversal continuation required"
            walk.cursor = sha256_digest(compact_bytes([
                self._graph.binding, self._generation, walk.trace, walk.root, walk.emitted, walk.digest.hexdigest(),
            ]))
            self._walk = walk
        else:
            if walk.pending:
                partial = "Traversal work budget exhausted"
            walk.cursor = None
            self._walk = None
        # A missing implicit edge is not a trace or collector omission. Count
        # the captured rows exactly while leaving the effect tail unknown.
        reasons = [partial] if partial else []
        reasons.extend(f"{count} {reason}" for reason, count in sorted(walk.gaps.items()))
        reachable = walk.totals.result(", ".join(reasons))
        if walk.unresolved:
            reasons.append(f"{walk.unresolved} unresolved call sites")
        if walk.unverified:
            reasons.append(f"{walk.unverified} unverified dispatch owners")
        coverage = TraversalCoverage(None if partial else walk.emitted, walk.emitted, ", ".join(reasons) or None,
                                     walk.external, walk.unresolved, walk.unverified, walk.cursor)
        return FlowVerification(walk.scoped, coverage, reachable,
                                "sha256:" + walk.digest.hexdigest(), depth_truncated)

    def page(self, flow: dict, continuation: str | None = None) -> FlowVerification:
        """Resume the active walk only on an identical, unmodified trace."""
        walk = self._walk
        if continuation is not None and (walk is None or type(continuation) is not str
                                         or continuation != walk.cursor):
            raise ValueError("Stale or invalid traversal continuation")
        if len(flow["steps"]) > self._work:
            raise ValueError("Traversal recheck budget exhausted")
        self._work -= len(flow["steps"])
        trace = sha256_digest(compact_bytes([flow["entry"], flow["steps"], flow["truncated"]]))
        if continuation is None:
            walk = self._begin(flow, trace)
        elif walk is None or trace != walk.trace:
            raise ValueError("Traversal source changed")
        return self._advance(walk, flow["truncated"], recheck=len(flow["steps"]))

    def inspect(self, flow: dict) -> FlowVerification:
        # No caller can replace the trace between internal pages.
        walk = self._begin(flow, "")
        result = self._advance(walk, flow["truncated"])
        while result.traversal.continuation:
            result = self._advance(walk, flow["truncated"])
        return result


def build_flow_verifier(
    endpoint: DriftEndpoint, inventory: dict, edges: list[dict], *, limits: TraversalLimits = TraversalLimits(),
    uncertain_providers: frozenset[Owner] = frozenset(),
) -> FlowVerifier:
    """Capture once per bound snapshot. Never consult a generated display or a disk cache."""
    return FlowVerifier(_index(endpoint, inventory, edges, limits, uncertain_providers), limits)
