"""Offline format checks for v3 and v4 budgeted context responses.

A response is a budgeted context envelope, a request or knowledge error, or
a cannot-fit refusal. These checks read no repository, wiki, knowledge state or
token counter. A compact envelope additionally binds its changes and
accounting to the normalized request and basis in its v3 packet. Comparing
with the caller's request and recounting emitted text require the caller's
request and the named counter.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from typing import Any

from . import context_packet, context_response_format
from llm_wiki_engine import context_request_format
from llm_wiki_engine.contracts import (
    CONTEXT_BUDGET_PROTOCOL_VERSION,
    CONTEXT_COMPACT_PROTOCOL_VERSION,
    CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION,
    CONTEXT_KNOWLEDGE_PROTOCOL_VERSION,
)
from llm_wiki_engine.source_metadata import SOURCE_METADATA_MAX_BYTES, changes_digest

#: Preserve the original v3 name for existing clients.
CONTEXT_BUDGET_RESPONSE_PROTOCOL = CONTEXT_BUDGET_PROTOCOL_VERSION
CONTEXT_COMPACT_RESPONSE_PROTOCOL = CONTEXT_COMPACT_PROTOCOL_VERSION
CONTEXT_BUDGET_RESPONSE_PROTOCOLS = (CONTEXT_BUDGET_RESPONSE_PROTOCOL, CONTEXT_COMPACT_RESPONSE_PROTOCOL)
#: Version of the diagnostics a cannot-fit refusal carries.
CONTEXT_BUDGET_REFUSAL_SCHEMA_VERSION = "llm-wiki-context-budget-refusal/v1"

_COMMON_FIELDS = frozenset({"protocol", "ok", "format", "request_id", "changes", "accounting"})
_FORMAT_FIELDS = {
    "json": frozenset({"context"}),
    "packet": frozenset({"packet"}),
    "markdown": frozenset({"metadata", "warnings"}),
}
_ACCOUNTING_FIELDS = frozenset({
    "budget_tokens", "used_tokens", "counter_id", "mode", "exact_compliance",
    "usage_kind", "scope",
})
_USAGE_KIND = "upper-bound-including-accounting"
_SCOPE = "emitted-text-without-host-chat-framing"
_BUDGET_MODES = frozenset({"exact", "estimated"})
_METADATA_REQUIRED = frozenset({
    "bounds", "budget", "downgraded_files", "knowledge", "omitted_files",
    "source_priorities", "truncated", "used",
})
_METADATA_OPTIONAL = frozenset({"graphs", "ranking_policy", "surface", "typed_graph"})
_LEGACY_CHANGES = {"request": {"mode": "legacy-last-commit"}}
_CHANGE_FIELDS = frozenset({
    "request", "paths", "path_basis", "selection_boundary_changed", "paths_id",
    "affected_pages",
})
_CHANGE_REQUEST_FIELDS = {
    "paths": frozenset({"mode", "paths"}),
    "range": frozenset({"mode", "base", "head", "commits"}),
    "staged": frozenset({"mode", "index_id"}),
}
_SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
_COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
_REFUSAL_FIELDS = frozenset({
    "schema_version", "request_id", "selection_policy", "reason", "accounting_meaning",
    "counter_id", "budget_mode", "emitted_context_bytes", "source", "native",
    "component_bytes", "recovery",
})
_SELECTION_POLICIES = frozenset({"joint-native-source/v1", "source-tail-reduction/v1"})
_REFUSAL_CONSTANTS = {
    "reason": "permitted-selection-reductions-exhausted",
    "accounting_meaning": "rejected-candidate-not-emitted-context-or-global-minimum",
}
_NATIVE_MODES = frozenset({"off", "auto", "required"})
_NATIVE_STATUSES = frozenset({"disabled", "selected", "fallback"})
_NATIVE_AVAILABILITY = frozenset({"not-evaluated", "ready", "absent", "degraded", "unsupported"})
_NATIVE_COLLECTIONS = frozenset({"concepts", "pages", "relationships"})
_COMPONENT_FIELDS = frozenset({
    "measurement", "source_entries", "native_knowledge", "omitted_files", "source_priorities",
})
_COMPACT_COMPONENT_FIELDS = frozenset({
    "measurement", "source_entries", "native_knowledge", "source_metadata",
})
_COMPONENT_MEASUREMENT = "canonical-json-fragments-not-additive-token-costs"
_RECOVERY_ROUTES = ("scoped-evidence", "explicit-larger-budget")


class BudgetedContextResponseError(ValueError):
    """A budgeted context response does not follow its declared format."""


def validate_budgeted_context_response(document: object) -> None:
    """Raise ``BudgetedContextResponseError`` unless *document* is a valid v3 or v4 response."""
    try:
        _validate(document)
    except BudgetedContextResponseError:
        raise
    except (context_packet.ContextPacketError, context_response_format.ContextResponseError) as exc:
        raise BudgetedContextResponseError(str(exc)) from exc


def _validate(document: object) -> None:
    data = _object(document, "response")
    if data.get("protocol") not in CONTEXT_BUDGET_RESPONSE_PROTOCOLS:
        raise BudgetedContextResponseError(
            f"response.protocol: unsupported protocol {data.get('protocol')!r}"
        )
    ok = data.get("ok")
    if ok is True:
        _validate_success(data)
    elif ok is False:
        if isinstance(data.get("error"), Mapping):
            _validate_error(data)
        else:
            _validate_refusal(data)
    else:
        raise BudgetedContextResponseError("response.ok: must be a boolean")


def _validate_success(data: Mapping[str, Any]) -> None:
    fmt = data.get("format")
    compact = data["protocol"] == CONTEXT_COMPACT_PROTOCOL_VERSION
    if not isinstance(fmt, str) or fmt not in _FORMAT_FIELDS or compact and fmt != "packet":
        raise BudgetedContextResponseError(f"response.format: unsupported format {fmt!r}")
    _exact(data, _COMMON_FIELDS | _FORMAT_FIELDS[fmt], frozenset(), "response")
    _sha256(data["request_id"], "response.request_id")
    accounting = _accounting(data["accounting"], "response.accounting")
    if accounting["used_tokens"] > accounting["budget_tokens"]:
        raise BudgetedContextResponseError("response.accounting.used_tokens: exceeds budget_tokens")
    if accounting["exact_compliance"] is not (accounting["mode"] == "exact"):
        raise BudgetedContextResponseError(
            "response.accounting.exact_compliance: exact mode output is counted exactly"
        )
    requested = _validate_changes(data["changes"], compact=compact)
    if fmt == "json":
        _validate_context(data["context"])
    elif fmt == "packet":
        packet = _validate_packet(data["packet"], compact=compact)
        if compact:
            _validate_compact_bindings(data, packet, requested)
    else:
        context_packet._string_list(data["warnings"], "response.warnings")
        _validate_metadata(data["metadata"])


def _accounting(value: object, field: str) -> Mapping[str, Any]:
    accounting = _object(value, field)
    _exact(accounting, _ACCOUNTING_FIELDS, frozenset(), field)
    for name in ("budget_tokens", "used_tokens"):
        context_packet._nonnegative_integer(accounting[name], f"{field}.{name}")
    _text(accounting["counter_id"], f"{field}.counter_id")
    if not isinstance(accounting["mode"], str) or accounting["mode"] not in _BUDGET_MODES:
        raise BudgetedContextResponseError(f"{field}.mode: must be exact or estimated")
    if not isinstance(accounting["exact_compliance"], bool):
        raise BudgetedContextResponseError(f"{field}.exact_compliance: must be a boolean")
    if accounting["exact_compliance"] and accounting["mode"] != "exact":
        raise BudgetedContextResponseError(
            f"{field}.exact_compliance: only exact mode can claim exact compliance"
        )
    if accounting["usage_kind"] != _USAGE_KIND:
        raise BudgetedContextResponseError(f"{field}.usage_kind: must be {_USAGE_KIND}")
    if accounting["scope"] != _SCOPE:
        raise BudgetedContextResponseError(f"{field}.scope: must be {_SCOPE}")
    return accounting


def _validate_changes(value: object, *, compact: bool) -> Mapping[str, Any] | None:
    changes = _object(value, "response.changes")
    if not compact and changes == _LEGACY_CHANGES:
        return None
    if compact and changes.get("request") == _LEGACY_CHANGES["request"]:
        _exact(changes, {"request", "status", "paths_id"}, frozenset(), "response.changes")
        if changes["status"] == "available":
            _sha256(changes["paths_id"], "response.changes.paths_id")
        elif changes["status"] != "unavailable" or changes["paths_id"] is not None:
            raise BudgetedContextResponseError(
                "response.changes: unavailable last-commit evidence requires a null paths_id"
            )
        return None
    _exact(changes, _CHANGE_FIELDS, frozenset(), "response.changes")
    request = _object(changes["request"], "response.changes.request")
    mode = request.get("mode")
    if not isinstance(mode, str) or mode not in _CHANGE_REQUEST_FIELDS:
        raise BudgetedContextResponseError(
            f"response.changes.request.mode: unsupported change mode {mode!r}"
        )
    _exact(request, _CHANGE_REQUEST_FIELDS[mode], frozenset(), "response.changes.request")
    if mode == "staged":
        _sha256(request["index_id"], "response.changes.request.index_id")
        requested = {"mode": mode}
    elif mode == "range":
        commits = _object(request["commits"], "response.changes.request.commits")
        _exact(commits, {"base", "head"}, frozenset(), "response.changes.request.commits")
        for side in ("base", "head"):
            if not isinstance(commits[side], str) or _COMMIT.fullmatch(commits[side]) is None:
                raise BudgetedContextResponseError(
                    f"response.changes.request.commits.{side}: must be a full commit id"
                )
        requested = {"mode": mode, "base": request["base"], "head": request["head"]}
    else:
        requested = {"mode": mode, "paths": request["paths"]}
    try:
        normalized = context_request_format.validate_changes(requested)
    except ValueError as exc:
        raise BudgetedContextResponseError(f"response.changes.request: {exc}") from exc
    if normalized != requested:
        raise BudgetedContextResponseError(
            "response.changes.request.paths: must be sorted, unique and normalized"
        )
    paths = _portable_paths(changes["paths"], "response.changes.paths")
    if changes["path_basis"] != "source-root":
        raise BudgetedContextResponseError("response.changes.path_basis: must be source-root")
    if not isinstance(changes["selection_boundary_changed"], bool):
        raise BudgetedContextResponseError(
            "response.changes.selection_boundary_changed: must be a boolean"
        )
    if compact:
        for path in paths:
            context_packet._repository_path(path, "response.changes.paths")
        if (
            mode == "paths" and not changes["selection_boundary_changed"]
            and not set(paths).issubset(requested["paths"])
        ):
            raise BudgetedContextResponseError(
                "response.changes.paths: cannot add unrequested paths without a boundary change"
            )
    expected_id = "sha256:" + hashlib.sha256(
        json.dumps(paths, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if changes["paths_id"] != expected_id:
        raise BudgetedContextResponseError("response.changes.paths_id: does not hash paths")
    affected = _object(changes["affected_pages"], "response.changes.affected_pages")
    if set(affected) != set(paths):
        raise BudgetedContextResponseError(
            "response.changes.affected_pages: must map exactly the changed paths"
        )
    for path, pages in affected.items():
        field = f"response.changes.affected_pages.{path}"
        pages = _portable_paths(pages, field)
        if any(not page.endswith(".md") for page in pages):
            raise BudgetedContextResponseError(f"{field}: must name Markdown pages")
        if compact:
            for page in pages:
                context_packet._repository_path(page, field)
    return requested


def _portable_paths(value: object, field: str) -> list[str]:
    paths = context_packet._string_list(value, field)
    for path in paths:
        try:
            normalized = context_request_format.portable_path(path)
        except ValueError as exc:
            raise BudgetedContextResponseError(f"{field}: {exc}") from exc
        if normalized != path:
            raise BudgetedContextResponseError(f"{field}: paths must be normalized")
    if paths != sorted(set(paths)):
        raise BudgetedContextResponseError(f"{field}: must be sorted and unique")
    return paths


def _validate_context(value: object) -> None:
    context = _object(value, "response.context")
    if context.get("protocol") != CONTEXT_KNOWLEDGE_PROTOCOL_VERSION:
        raise BudgetedContextResponseError(
            f"response.context.protocol: must be {CONTEXT_KNOWLEDGE_PROTOCOL_VERSION}"
        )
    if context.get("ok") is not True or context.get("format") != "json":
        raise BudgetedContextResponseError("response.context: must be a successful JSON context")
    if "source_priorities" not in context:
        raise BudgetedContextResponseError("response.context.source_priorities: is required")
    context_response_format.validate_context_response(context)


def _validate_packet(value: object, *, compact: bool) -> Mapping[str, Any]:
    packet = _object(value, "response.packet")
    schema = (
        context_packet.CONTEXT_PACKET_COMPACT_SCHEMA_VERSION if compact
        else context_packet.CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION
    )
    if packet.get("schema_version") != schema:
        raise BudgetedContextResponseError(
            f"response.packet.schema_version: must be {schema}"
        )
    context_packet.validate_context_packet(context_packet._encode_packet_payload(packet))
    return packet


def _validate_compact_bindings(
    envelope: Mapping[str, Any], packet: Mapping[str, Any], requested: Mapping[str, Any] | None,
) -> None:
    request = packet["request"]
    budget = packet["basis"]["budget"]
    accounting = envelope["accounting"]
    if envelope["request_id"] != budget["request_id"]:
        raise BudgetedContextResponseError("response.request_id: must bind the packet request")
    if requested != request.get("changes"):
        raise BudgetedContextResponseError("response.changes.request: must match the packet request")
    if changes_digest(envelope["changes"]) != budget["changes_digest"]:
        raise BudgetedContextResponseError("response.changes: digest does not match the packet basis")
    if (
        accounting["budget_tokens"] != request["budget_tokens"]
        or accounting["mode"] != request["budget_mode"]
        or accounting["counter_id"] != budget["counter_id"]
    ):
        raise BudgetedContextResponseError("response.accounting: must match the packet budget and counter")


def _validate_metadata(value: object) -> None:
    metadata = _object(value, "response.metadata")
    _exact(metadata, _METADATA_REQUIRED, _METADATA_OPTIONAL, "response.metadata")
    budget = context_packet._nonnegative_integer(metadata["budget"], "response.metadata.budget")
    used = context_packet._nonnegative_integer(metadata["used"], "response.metadata.used")
    if used > budget:
        raise BudgetedContextResponseError("response.metadata.used: exceeds budget")
    if not isinstance(metadata["truncated"], bool):
        raise BudgetedContextResponseError("response.metadata.truncated: must be a boolean")
    context_packet._string_list(metadata["omitted_files"], "response.metadata.omitted_files")
    _object(metadata["downgraded_files"], "response.metadata.downgraded_files")
    context_packet._validate_explicit_source_bounds(metadata)
    knowledge = _object(metadata["knowledge"], "response.metadata.knowledge")
    context_packet._validate_explicit_knowledge_response(
        knowledge,
        {"knowledge_mode": knowledge.get("mode")},
        source_priorities=context_packet._explicit_response_source_priorities(metadata),
    )
    if "ranking_policy" in metadata:
        context_packet._validate_explicit_ranking_policy(
            metadata["ranking_policy"], knowledge, response_truncated=metadata["truncated"]
        )


def _validate_error(data: Mapping[str, Any]) -> None:
    _exact(data, {"protocol", "ok", "error"}, frozenset(), "response")
    error = _object(data["error"], "response.error")
    if (
        data["protocol"] == CONTEXT_COMPACT_PROTOCOL_VERSION
        and error.get("code") == context_response_format._KNOWLEDGE_REQUIRED_UNAVAILABLE
    ):
        _exact(
            error, {"code", "field", "mode", "availability", "reason", "mutation_permitted"},
            frozenset(), "response.error",
        )
        if error["field"] != "knowledge_mode" or error["mode"] != "required":
            raise BudgetedContextResponseError("response.error: only required knowledge can be unavailable")
        availability = error["availability"]
        if not isinstance(availability, str) or availability not in context_response_format._AVAILABILITY:
            raise BudgetedContextResponseError("response.error.availability: unsupported availability")
        context_packet._stable_code(error["reason"], "response.error.reason")
        if error["mutation_permitted"] is not False:
            raise BudgetedContextResponseError("response.error.mutation_permitted: must be false")
        return
    if error.get("code") != "invalid_request":
        raise BudgetedContextResponseError(
            f"response.error.code: unsupported error code {error.get('code')!r}"
        )
    _exact(error, {"code", "message"}, {"field"}, "response.error")
    _text(error["message"], "response.error.message")
    if "field" in error:
        _text(error["field"], "response.error.field")


def _validate_refusal(data: Mapping[str, Any]) -> None:
    compact = data["protocol"] == CONTEXT_COMPACT_PROTOCOL_VERSION
    _exact(data, {"protocol", "ok", "error", "accounting", "diagnostics"}, frozenset(), "response")
    if data["error"] != "cannot-fit":
        raise BudgetedContextResponseError(f"response.error: unsupported error {data['error']!r}")
    accounting = _accounting(data["accounting"], "response.accounting")
    if compact and accounting["budget_tokens"] < 1:
        raise BudgetedContextResponseError("response.accounting.budget_tokens: must be positive")
    if accounting["exact_compliance"]:
        raise BudgetedContextResponseError(
            "response.accounting.exact_compliance: a refusal claims no compliance"
        )
    if accounting["used_tokens"] <= accounting["budget_tokens"]:
        raise BudgetedContextResponseError(
            "response.accounting.used_tokens: a refused candidate must exceed the budget"
        )
    diagnostics = _object(data["diagnostics"], "response.diagnostics")
    field = "response.diagnostics"
    _exact(diagnostics, _REFUSAL_FIELDS, frozenset(), field)
    schema = CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION if compact else CONTEXT_BUDGET_REFUSAL_SCHEMA_VERSION
    if diagnostics["schema_version"] != schema:
        raise BudgetedContextResponseError(
            f"{field}.schema_version: must be {schema}"
        )
    _sha256(diagnostics["request_id"], f"{field}.request_id")
    policy = diagnostics["selection_policy"]
    if not isinstance(policy, str) or policy not in _SELECTION_POLICIES or compact and policy != "joint-native-source/v1":
        raise BudgetedContextResponseError(f"{field}.selection_policy: unsupported policy")
    for name, expected in _REFUSAL_CONSTANTS.items():
        if diagnostics[name] != expected:
            raise BudgetedContextResponseError(f"{field}.{name}: must be {expected}")
    if diagnostics["counter_id"] != accounting["counter_id"]:
        raise BudgetedContextResponseError(f"{field}.counter_id: must match the accounting counter")
    if diagnostics["budget_mode"] != accounting["mode"]:
        raise BudgetedContextResponseError(f"{field}.budget_mode: must match the accounting mode")
    if diagnostics["emitted_context_bytes"] != 0 or isinstance(diagnostics["emitted_context_bytes"], bool):
        raise BudgetedContextResponseError(f"{field}.emitted_context_bytes: a refusal emits nothing")
    if compact:
        context_packet._nonnegative_integer(diagnostics["emitted_context_bytes"], f"{field}.emitted_context_bytes")
    source = _object(diagnostics["source"], f"{field}.source")
    _exact(source, {"total", "returned", "omitted"}, frozenset(), f"{field}.source")
    counts = {
        name: context_packet._nonnegative_integer(source[name], f"{field}.source.{name}")
        for name in ("total", "returned", "omitted")
    }
    if counts["total"] != counts["returned"] + counts["omitted"]:
        raise BudgetedContextResponseError(
            f"{field}.source.total: must equal returned plus omitted"
        )
    if compact and counts["total"] >= 2**64:
        raise BudgetedContextResponseError(f"{field}.source.total: exceeds the compact count limit")
    _validate_native(diagnostics["native"], f"{field}.native", compact=compact)
    components = _object(diagnostics["component_bytes"], f"{field}.component_bytes")
    component_fields = _COMPACT_COMPONENT_FIELDS if compact else _COMPONENT_FIELDS
    _exact(components, component_fields, frozenset(), f"{field}.component_bytes")
    if components["measurement"] != _COMPONENT_MEASUREMENT:
        raise BudgetedContextResponseError(
            f"{field}.component_bytes.measurement: must be {_COMPONENT_MEASUREMENT}"
        )
    for name in sorted(component_fields - {"measurement"}):
        size = context_packet._nonnegative_integer(components[name], f"{field}.component_bytes.{name}")
        if compact and (size < 2 or name == "source_metadata" and size > SOURCE_METADATA_MAX_BYTES):
            raise BudgetedContextResponseError(f"{field}.component_bytes.{name}: invalid fragment size")
    recovery = diagnostics["recovery"]
    if not isinstance(recovery, list) or len(recovery) != len(_RECOVERY_ROUTES):
        raise BudgetedContextResponseError(f"{field}.recovery: must list both recovery routes")
    for index, (route, expected) in enumerate(zip(recovery, _RECOVERY_ROUTES)):
        route_field = f"{field}.recovery[{index}]"
        route = _object(route, route_field)
        _exact(route, {"id", "automatic", "new_request_binding_required", "description"},
               frozenset(), route_field)
        if route["id"] != expected:
            raise BudgetedContextResponseError(f"{route_field}.id: must be {expected}")
        if route["automatic"] is not False or route["new_request_binding_required"] is not True:
            raise BudgetedContextResponseError(
                f"{route_field}: recovery is never automatic and needs a new request"
            )
        _text(route["description"], f"{route_field}.description")


def _validate_native(value: object, field: str, *, compact: bool) -> None:
    native = _object(value, field)
    _exact(native, {"mode", "status", "availability", "bounds"}, frozenset(), field)
    if not isinstance(native["mode"], str) or native["mode"] not in _NATIVE_MODES:
        raise BudgetedContextResponseError(f"{field}.mode: unsupported knowledge mode")
    if not isinstance(native["status"], str) or native["status"] not in _NATIVE_STATUSES:
        raise BudgetedContextResponseError(f"{field}.status: unsupported knowledge status")
    if not isinstance(native["availability"], str) or native["availability"] not in _NATIVE_AVAILABILITY:
        raise BudgetedContextResponseError(f"{field}.availability: unsupported availability")
    bounds = _object(native["bounds"], f"{field}.bounds")
    if compact:
        checked = context_packet._validate_explicit_knowledge_bounds(bounds)
        if native["mode"] == "off":
            valid = (
                native["status"] == "disabled" and native["availability"] == "not-evaluated"
                and all(item["total"] == 0 for item in checked.values())
            )
        elif native["status"] == "selected":
            valid = native["availability"] == "ready" and checked["concepts"]["returned"] > 0
        else:
            valid = (
                native["status"] == "fallback" and native["availability"] != "not-evaluated"
                and (native["mode"] == "auto" or native["availability"] == "ready")
                and all(item["returned"] == 0 for item in checked.values())
            )
        if not valid:
            raise BudgetedContextResponseError(f"{field}: inconsistent native selection disclosure")
        return
    for name, bound in bounds.items():
        if name not in _NATIVE_COLLECTIONS:
            raise BudgetedContextResponseError(f"{field}.bounds.{name}: is not supported")
        context_packet._validate_collection_bound(bound, f"{field}.bounds.{name}")


def _object(value: object, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or any(not isinstance(key, str) for key in value):
        raise BudgetedContextResponseError(f"{field}: must be a JSON object")
    return value


def _exact(
    value: Mapping[str, Any], required: set[str] | frozenset[str],
    optional: set[str] | frozenset[str], field: str,
) -> None:
    missing = sorted(set(required) - set(value))
    if missing:
        raise BudgetedContextResponseError(f"{field}.{missing[0]}: is required")
    unknown = sorted(set(value) - set(required) - set(optional))
    if unknown:
        raise BudgetedContextResponseError(f"{field}.{unknown[0]}: is not supported")


def _text(value: object, field: str) -> None:
    if not isinstance(value, str) or not value:
        raise BudgetedContextResponseError(f"{field}: must be a non-empty string")


def _sha256(value: object, field: str) -> None:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise BudgetedContextResponseError(f"{field}: must be a sha256 digest")
