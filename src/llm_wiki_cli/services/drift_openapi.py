"""Compare the rendered HTTP surface of policy-owned OpenAPI exports."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, TypeGuard

import yaml

from llm_wiki_engine.canonical_json import compact_text

from .api_contracts import (
    _HTTP_METHODS,
    _OPENAPI_INPUT_LIMIT,
    ApiContractError,
    _dereference,
    _json_pointer,
    _path_contains_link_or_reparse,
    load_openapi_document,
)
from .api_diff import _UNCERTAIN_SCHEMA, _route, _wire_key
from .change_selection import _safe_diff_path
from .drift_evidence import Collector
from .drift_facts import FactChange, RuleFacts, SourceFact
from .drift_snapshots import DriftEndpoint, DriftSnapshots

_RECOVERY = "Restore a valid self-contained OpenAPI 3.0 or 3.1 export and repeat"
_PROJECTION = (
    "Compared fields are operation method and path, declared wire identities and requiredness, "
    "and whole-body presence and requiredness."
)
_STATIC = "Static FastAPI observations and runtime-only routes require separate review."
_NESTED = "Nested request schema requirements have no generated API contracts section."
_REVIEW_SCHEMA = "Review composed, recursive or unresolved request schemas in the source exports."
_PARAMETER_LOCATIONS = {"path", "query", "header", "cookie"}
_PATH_ITEM_METADATA = {"$ref", "description", "servers", "summary"}
_PATH_ITEM_FIELDS = _PATH_ITEM_METADATA | {"parameters", *_HTTP_METHODS}
_VERSION = re.compile(r"3\.[01]\.(?:0|[1-9][0-9]*)")
_SLOT = re.compile(r"\{([^{}]+)\}")
_UNSAFE_TOKEN = re.compile(r"[\s\x00-\x1f\x7f\ud800-\udfff]")
_OperationKey = tuple[str, str]
_WireKey = tuple[str, str]
_Document = Mapping[str, Any]


@dataclass(frozen=True)
class _WireParameters:
    values: Mapping[_WireKey, dict]
    unknown: set[_WireKey]


@dataclass(frozen=True)
class _Operation:
    path: str
    parameters: _WireParameters | None
    body_required: bool | None
    body_unavailable: bool
    nested: Mapping[str, list[str]] | None


@dataclass
class _Spec:
    operations: dict[_OperationKey, _Operation] = field(default_factory=dict)
    unknown_routes: set[str] = field(default_factory=set)
    unknown_operations: set[_OperationKey] = field(default_factory=set)
    unknown_method_rosters: set[str] = field(default_factory=set)
    gaps: set[str] = field(default_factory=set)

    def knows(self, key: _OperationKey) -> bool:
        if key[1] in self.unknown_routes or key in self.unknown_operations:
            return False
        return key in self.operations or (key[1] not in self.unknown_method_rosters
                                          and "path keys" not in self.gaps)


def _token(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value) and _UNSAFE_TOKEN.search(value) is None


def _extension(key: object) -> bool:
    return isinstance(key, str) and key.startswith("x-")


def _check_mapping_keys(candidate: Path, format_name: str) -> None:
    """Reject duplicate keys that the shared loader would silently collapse."""
    data = candidate.read_text(encoding="utf-8")
    if format_name == "json":
        def checked(pairs):
            result = dict(pairs)
            if len(result) != len(pairs):
                raise ApiContractError("Repeated OpenAPI mapping key")
            return result

        json.loads(data, object_pairs_hook=checked)
        return

    pending = [yaml.compose(data, Loader=yaml.SafeLoader)]
    visited = set()
    while pending:
        node = pending.pop()
        if id(node) in visited:
            continue
        visited.add(id(node))
        if isinstance(node, yaml.MappingNode):
            keys = {(key.tag, key.value) for key, _ in node.value if isinstance(key, yaml.ScalarNode)}
            if len(keys) != len(node.value):
                raise ApiContractError("Repeated or nonscalar OpenAPI mapping key")
            pending.extend(value for _, value in node.value)
        elif isinstance(node, yaml.SequenceNode):
            pending.extend(node.value)


def _parameters(
    inherited: Any, local: Any, document: _Document, path: str,
) -> _WireParameters | None:
    # Apply the same path-to-operation overrides as the contract inventory.
    # A case-insensitive header collision at different spellings would still
    # produce two rows in Markdown, so it has no unique wire observation.
    slots = _SLOT.findall(path)
    wires: dict[_WireKey, dict] = {}
    unknown: set[_WireKey] = set()
    for level in (inherited, local):
        if not isinstance(level, list):
            return None
        seen: set[_WireKey] = set()
        for raw in level:
            value = _dereference(raw, document, [], context="")
            if not isinstance(value, Mapping):
                return None
            name, location = value.get("name"), value.get("in")
            required = value.get("required", False)
            if not _token(name) or not isinstance(location, str) or location not in _PARAMETER_LOCATIONS:
                return None
            parameter = {"wire_name": name, "location": location, "required": required}
            key = _wire_key(parameter, path)
            if key is not None:
                previous = wires.get(key)
                if (key in seen or type(required) is not bool
                        or previous is not None and previous["wire_name"] != name
                        or location == "path" and (name not in slots or not required)):
                    unknown.add(key)
                seen.add(key)
                wires[key] = parameter
    unknown.update({("path", str(index)) for index in range(len(slots))} - wires.keys())
    return _WireParameters(wires, unknown)


def _nested_requirements(content: Mapping[str, Any], document: _Document) -> dict[str, list[str]] | None:
    """Observe plain property requirements without expanding recursive schemas."""
    pending = []
    for media, value in content.items():
        if not isinstance(value, Mapping):
            return None
        if "schema" in value:
            pending.append((media, "", value["schema"]))
    visited = set()
    result: dict[str, list[str]] = {}
    while pending:
        media, prefix, raw = pending.pop()
        schema = _dereference(raw, document, [], context="")
        if (not isinstance(schema, Mapping) or _UNCERTAIN_SCHEMA & schema.keys()
                or id(schema) in visited):
            return None
        visited.add(id(schema))
        if schema.get("readOnly") is True:
            continue
        required, properties = schema.get("required", []), schema.get("properties", {})
        if (not isinstance(required, list) or not all(_token(name) for name in required)
                or not isinstance(properties, Mapping) or not all(_token(name) for name in properties)):
            return None
        for name, value in properties.items():
            path = prefix + "/" + name.replace("~", "~0").replace("/", "~1")
            pending.append((media, path, value))
        if "items" in schema:
            pending.append((media, prefix + "/*", schema["items"]))
        if required:
            # Keep declarations advisory. Their request-time semantics may
            # depend on parent optionality and constraints outside this rule.
            result[compact_text([media, prefix])] = sorted(set(required))
    return result


def _path_item(raw: Any, document: _Document) -> Mapping | None:
    """Resolve local reference chains whose wrappers leave the HTTP facts unambiguous."""
    seen = set()
    while isinstance(raw, Mapping) and "$ref" in raw:
        ref = raw["$ref"]
        if (not isinstance(ref, str) or not ref.startswith("#/") or ref in seen
                or any(key not in _PATH_ITEM_METADATA and not _extension(key) for key in raw)):
            return None
        seen.add(ref)
        raw = _json_pointer(document, ref)
    return raw if isinstance(raw, Mapping) else None


def _qualify_path_fields(item: Mapping, shape: str, spec: _Spec) -> bool:
    """Keep known methods and qualify absences against a malformed method roster."""
    parameters_known = True
    for key in item:
        if key in _PATH_ITEM_FIELDS or _extension(key):
            continue
        spec.gaps.add("path item fields")
        spec.unknown_method_rosters.add(shape)
        spelling = key.strip().lower() if isinstance(key, str) else ""
        if spelling in _HTTP_METHODS:
            spec.unknown_operations.add((spelling.upper(), shape))
        elif spelling == "parameters" or spelling not in _PATH_ITEM_FIELDS:
            parameters_known = False
    return parameters_known


def _read_operations(document: _Document) -> _Spec:
    spec = _Spec()
    routes = {}
    for path, raw in document["paths"].items():
        if _extension(path):
            continue
        if (not _token(path) or not path.startswith("/") or "?" in path or "#" in path
                or any(c in _SLOT.sub("", path) for c in "{}")
                or len(set(_SLOT.findall(path))) != len(_SLOT.findall(path))):
            spec.gaps.add("path keys")
            # A malformed placeholder can still occupy a known wire route.
            if isinstance(path, str) and path.startswith("/"):
                spec.unknown_routes.add(_route(path))
            continue
        shape = _route(path)
        if shape in routes:
            spec.gaps.add("ambiguous path templates")
            spec.unknown_routes.add(shape)
        routes[shape] = (path, raw)
    for shape, (path, raw) in routes.items():
        if shape in spec.unknown_routes:
            continue
        item = _path_item(raw, document)
        if item is None:
            spec.gaps.add("path items or their references")
            spec.unknown_routes.add(shape)
            continue
        parameters_known = _qualify_path_fields(item, shape, spec)
        for method in _HTTP_METHODS:
            key = method.upper(), shape
            if method not in item or key in spec.unknown_operations:
                continue
            operation = item[method]
            if (not isinstance(operation, Mapping)
                    or not isinstance(operation.get("responses"), Mapping)
                    or not operation["responses"]):
                spec.gaps.add("operations")
                spec.unknown_operations.add(key)
                continue
            wires = (_parameters(item.get("parameters", []), operation.get("parameters", []), document, path)
                     if parameters_known else None)
            if wires is None or wires.unknown:
                spec.gaps.add("wire parameters or their references")
            required = None
            body_unavailable = False
            nested = {}
            if "requestBody" in operation:
                body = _dereference(operation["requestBody"], document, [], context="")
                if (not isinstance(body, Mapping) or type(body.get("required", False)) is not bool
                        or not isinstance(body.get("content"), Mapping) or not body["content"]
                        or not all(_token(media) and isinstance(value, Mapping)
                                   for media, value in body["content"].items())):
                    spec.gaps.add("request bodies or their references")
                    body_unavailable = True
                    nested = None
                else:
                    required = body.get("required", False)
                    nested = _nested_requirements(body["content"], document)
            spec.operations[key] = _Operation(path, wires, required, body_unavailable, nested)
    return spec


def _observe(endpoint: DriftEndpoint, path: str, collector: Collector, rule: str) -> tuple[_Spec | None, dict]:
    outcome = endpoint.specs.get(path)
    if outcome is None:
        return None, collector.unavailable(
            rule, "OpenAPI input was not admitted for this endpoint",
            "Capture this repository-relative path as a required policy input and repeat",
        )
    if not outcome.complete:
        return None, collector.unavailable(rule, outcome.reason or "OpenAPI input unavailable",
                                           outcome.recovery or _RECOVERY)
    try:
        candidate = endpoint.root / path
        if _path_contains_link_or_reparse(endpoint.root, path) or not candidate.is_file():
            raise ApiContractError("Unsupported OpenAPI file type")
        if candidate.stat().st_size > _OPENAPI_INPUT_LIMIT:
            return None, collector.unavailable(rule, "OpenAPI input exceeds the 16 MiB limit",
                                               "Reduce the required spec within the input limit and repeat")
        loaded = load_openapi_document(candidate, source_root=endpoint.root)
        version = loaded["document"].get("openapi")
        if not isinstance(version, str) or _VERSION.fullmatch(version) is None:
            raise ApiContractError("Unsupported OpenAPI version")
        _check_mapping_keys(candidate, loaded["format"])
        spec = _read_operations(loaded["document"])
    except (OSError, RecursionError, ValueError, yaml.YAMLError):
        # Parser messages can quote arbitrary document excerpts or reference URLs.
        return None, collector.unavailable(rule, "Invalid or unreadable required OpenAPI input", _RECOVERY)
    count = len(spec.operations)
    if spec.gaps:
        return spec, collector.row(
            rule, observed=None, emitted=count,
            reason="Malformed or unresolved OpenAPI " + ", ".join(sorted(spec.gaps)),
            recovery=_RECOVERY,
        )
    return spec, collector.row(rule, observed=count, emitted=count)


def _changes(path: str, base: _Spec, head: _Spec) -> list[FactChange]:
    changes = []
    for key in sorted(base.operations.keys() | head.operations.keys()):
        if not base.knows(key) or not head.knows(key):
            continue
        old, new = base.operations.get(key), head.operations.get(key)
        method, route = key

        def append(category, before, after, *, part=(), advisory=None):
            if before != after:
                changes.append(FactChange(
                    category, compact_text([path, method, route, *part]),
                    SourceFact(path, compact_text(before)) if before is not None else None,
                    SourceFact(path, compact_text(after)) if after is not None else None,
                    review_only=advisory is not None, reason=advisory,
                ))

        append("openapi-operation", {"path": old.path, "method": method} if old else None,
               {"path": new.path, "method": method} if new else None)
        if old is None or new is None:
            continue
        if old.parameters is not None and new.parameters is not None:
            wires = old.parameters.values.keys() | new.parameters.values.keys()
            for wire in sorted(wires - old.parameters.unknown - new.parameters.unknown):
                append("openapi-wire-parameter", old.parameters.values.get(wire), new.parameters.values.get(wire),
                       part=wire)
        if not old.body_unavailable and not new.body_unavailable:
            append("openapi-request-body", old.body_required, new.body_required)
        if old.nested is not None and new.nested is not None:
            append("openapi-request-schema", old.nested, new.nested, advisory=_NESTED)
    return changes


def compare_openapi(
    snapshots: DriftSnapshots, *, spec_paths: Iterable[str] | None = None, rule: str = "openapi",
) -> RuleFacts:
    """Compare explicit exports from inside an active, verified snapshot context.

    Paths are repository relative and admitted independently from source
    selection. Omit the option to use all policy paths pinned during capture.
    """
    endpoints = {"base": snapshots.base, "head": snapshots.head}
    pinned = snapshots.base.specs.keys() | snapshots.head.specs.keys()
    if isinstance(spec_paths, (str, bytes)):
        raise ValueError("Expected repository-relative OpenAPI paths as a collection")
    paths = sorted(pinned if spec_paths is None else {_safe_diff_path(path) for path in spec_paths})
    if not pinned.issubset(paths):
        raise ValueError("The OpenAPI rule must retain every admitted policy path")
    collectors = {
        (side, path): Collector("openapi", compact_text([side, path]), applicable=path is not None)
        for side in endpoints for path in (paths or [None])
    }
    rows = []
    observed = {}
    limitations = [_PROJECTION, _STATIC, _NESTED]
    for (side, path), collector in collectors.items():
        if path is None:
            rows.append(collector.row(rule, observed=0, emitted=0,
                                      reason="No explicit OpenAPI spec is configured by policy"))
            continue
        spec, row = _observe(endpoints[side], path, collector, rule)
        rows.append(row)
        if spec is not None:
            observed[side, path] = spec
            if any(operation.nested is None for operation in spec.operations.values()):
                limitations.append(_REVIEW_SCHEMA)
    changes = [
        change for path in paths if ("base", path) in observed and ("head", path) in observed
        for change in _changes(path, observed["base", path], observed["head", path])
    ]
    return RuleFacts(rule, "1", tuple(collectors.values()), tuple(rows), tuple(changes), tuple(limitations))
