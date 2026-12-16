"""Build and verify deterministic read-only drift reports from supplied evidence.

The producer supplies normalized facts and the complete trusted rule roster.
This contract checks internal consistency. A digest neither authenticates the
producer nor authorizes a write.
"""

from __future__ import annotations

from copy import deepcopy
import re
from typing import Any

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest
from llm_wiki_engine.validation import (
    require_exact_fields, require_nonnegative_int, require_portable_relative_path,
    require_sha256, require_trimmed_text,
)

DRIFT_SCHEMA_VERSION = "llm-wiki-drift/v1"
_INPUTS = ("comparison", "rules", "coverage", "findings", "limitations",
           "fallbacks", "writer", "display", "runtime")
_OUTPUTS = ("schema_version", "decision", "exit_code", "decision_digest")
_SHA = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")


def _require(condition: object, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _fields(value: Any, name: str, *keys: str) -> None:
    _require(type(value) is dict, f"Expected {name} object")
    require_exact_fields(
        value, allowed=keys, required=keys, mapping_error=ValueError(f"Invalid {name}"),
        missing_error=lambda fields: ValueError(f"Missing {name} fields {fields}"),
        unknown_error=lambda fields: ValueError(f"Unexpected {name} fields {fields}"),
    )


def _text(value: Any, name: str) -> None:
    require_trimmed_text(value, error=ValueError(f"Invalid {name}"),
                         reject_control_characters=False).encode("utf-8")


def _count(value: Any, name: str) -> None:
    require_nonnegative_int(value, error=ValueError(f"Invalid {name} count"))


def _fingerprint(value: Any, name: str) -> None:
    require_sha256(value, digest_error=ValueError(f"Invalid {name}"))


def _path(value: Any, name: str) -> None:
    _text(value, name)
    require_portable_relative_path(value)


def _digest(value: object) -> str:
    return sha256_digest(compact_bytes(value))


def _labels(values: list[str], name: str) -> list[str]:
    _require(type(values) is list, f"Invalid {name}")
    for value in values:
        _text(value, name)
    _require(len(values) == len(set(values)), f"Duplicate {name}")
    return sorted(values)


def _comparison(inputs: dict) -> None:
    _fields(inputs, "comparison", "mode", "base_sha", "head_sha", "source_root",
            "wiki_root", "baseline", "scope_digest", "policy_digest", "provider", "helpers")
    mode = inputs["mode"]
    _require(mode in ("range", "snapshot", "source-only"), "Invalid comparison mode")
    _require(inputs["baseline"] in ("verified", "missing", "stale", "unavailable",
                                   "unsafe", "incompatible"), "Invalid baseline")
    for field in ("head_sha", "base_sha"):
        sha = inputs[field]
        if field == "base_sha" and mode == "snapshot":
            _require(sha is None, "A snapshot has no base")
        else:
            _require(type(sha) is str and _SHA.fullmatch(sha) and sha.strip("0"),
                     f"Invalid resolved {field}")
    if mode != "snapshot":
        _require(len(inputs["base_sha"]) == len(inputs["head_sha"]), "Mixed Git hash formats")
    for key in ("source_root", "wiki_root"):
        if inputs[key] != ".":
            _path(inputs[key], key)
    for key in ("scope_digest", "policy_digest"):
        _fingerprint(inputs[key], key)
    _text(inputs["provider"], "provider identity")
    _require(type(inputs["helpers"]) is dict, "Invalid helper identities")
    for name, fingerprint in inputs["helpers"].items():
        _text(name, "helper name")
        _fingerprint(fingerprint, "helper fingerprint")


def _limit(value: Any) -> None:
    if value is not None:
        _fields(value, "limit", "requested", "effective")
        for bound in value.values():
            _count(bound, "limit")


def _rules(rules: dict, *, require_collectors: bool = False) -> dict:
    """Canonicalize the trusted plan independently of collector responses."""
    _require(type(rules) is dict and rules, "Expected a nonempty rule roster")
    require_collectors = require_collectors or any(
        type(rule) is dict and "collectors" in rule for rule in rules.values()
    )
    rules = deepcopy(rules)
    for name, rule in rules.items():
        _text(name, "rule name")
        if require_collectors:
            _fields(rule, "rule", "version", "required", "collectors")
        else:
            _fields(rule, "rule", "version", "required")
        _text(rule["version"], "rule version")
        _require(type(rule["required"]) is bool, "Invalid required flag")
        if not require_collectors:  # Existing v1 reports have no finer-grained plan.
            continue
        collectors = rule["collectors"]
        if type(collectors) is not list or not collectors:
            raise ValueError("Expected nonempty collectors")
        indexed = {}
        for item in collectors:
            if type(item) is not dict:
                raise ValueError("Expected collector object")
            _fields(item, "collector", "origin", "source", "limit", "applicable")
            _text(item["origin"], "collector origin")
            _text(item["source"], "collector source")
            _limit(item["limit"])
            _require(type(item["applicable"]) is bool, "Invalid applicability")
            key = item["origin"], item["source"]
            _require(key not in indexed, "Duplicate collector")
            indexed[key] = item
        rule["collectors"] = [indexed[key] for key in sorted(indexed)]
    return rules


def _coverage(rows: list[dict], rules: dict) -> list[dict]:
    _require(type(rows) is list, "Invalid coverage")
    indexed = {}
    expected = {
        (name, item["origin"], item["source"]): item
        for name, rule in rules.items() for item in rule.get("collectors", ())
    }
    seen = set()
    for row in rows:
        _fields(row, "coverage", "rule", "origin", "source", "status", "observed",
                "emitted", "omitted", "unknown", "limit", "reason", "recovery", "continuation")
        for field in ("rule", "origin", "source"):
            _text(row[field], field)
        key = (row["rule"], row["origin"], row["source"])
        _require(row["rule"] in rules and key not in indexed, "Unknown or duplicate coverage")
        indexed[key] = row
        seen.add(row["rule"])
        status = row["status"]
        _require(status in ("complete", "partial", "unavailable", "inapplicable"),
                 "Invalid coverage status")
        _count(row["emitted"], "emitted")
        _require(type(row["unknown"]) is bool, "Invalid unknown flag")
        if row["unknown"]:
            _require(row["observed"] is None and row["omitted"] is None,
                     "Unknown totals must be null")
        else:
            _count(row["observed"], "observed")
            _count(row["omitted"], "omitted")
            _require(row["observed"] == row["emitted"] + row["omitted"],
                     "Inconsistent coverage counts")
        if status in ("complete", "inapplicable"):
            _require(row["omitted"] == 0, "Complete evidence cannot have gaps")
        else:
            _text(row["reason"], "gap reason")
            _text(row["recovery"], "gap recovery")
        if status == "unavailable":
            _require(row["unknown"] and not row["emitted"], "Unavailable evidence has no counts")
        if status == "inapplicable":
            _require(not row["emitted"], "Inapplicable evidence has no observations")
            _text(row["reason"], "inapplicability reason")
        for field in ("reason", "recovery", "continuation"):
            if row[field] is not None:
                _text(row[field], field)
        _limit(row["limit"])
        if "collectors" in rules[row["rule"]]:
            _require(key in expected, "Unexpected collector response")
            item = expected[key]
            _require(item["limit"] == row["limit"], "Collector bounds changed")
            if status != "unavailable":
                _require(item["applicable"] == (status != "inapplicable"),
                         "Collector applicability changed")
            _require(not row["continuation"] or status in ("partial", "unavailable"),
                     "Incomplete collector continuation")
    for key in expected.keys() - indexed.keys():
        name, origin, source = key
        indexed[key] = {
            "rule": name, "origin": origin, "source": source, "status": "unavailable",
            "observed": None, "emitted": 0, "omitted": None, "unknown": True,
            "limit": deepcopy(expected[key]["limit"]), "reason": "Missing collector response",
            "recovery": "Repeat collection for this source", "continuation": None,
        }
        seen.add(name)
    # A missing collector response cannot silently narrow the requested scope.
    for name in rules.keys() - seen:
        indexed[name, "analysis", "scope"] = {
            "rule": name, "origin": "analysis", "source": "scope", "status": "unavailable",
            "observed": None, "emitted": 0, "omitted": None, "unknown": True, "limit": None,
            "reason": "Missing rule evidence", "recovery": "Repeat the rule analysis",
            "continuation": None,
        }
    return [indexed[key] for key in sorted(indexed)]


def _findings(rows: list[dict], rules: dict, coverage: list[dict]) -> list[dict]:
    _require(type(rows) is list, "Invalid findings")
    # Missing evidence can coexist with proven findings. An explicit exclusion
    # of the whole rule or this source's projection contradicts the finding.
    excluded = {
        (name, item["origin"], item["source"])
        for name, rule in rules.items() for item in rule.get("collectors", ())
        if not item["applicable"]
    }
    excluded.update((row["rule"], row["origin"], row["source"]) for row in coverage
                    if row["status"] == "inapplicable")
    applicable = {
        row["rule"] for row in coverage
        if (row["rule"], row["origin"], row["source"]) not in excluded
    }
    excluded_projections = {
        (name, source) for name, origin, source in excluded if origin == "projection"
    }
    indexed = {}
    for row in rows:
        _fields(row, "finding", "rule", "entity", "kind", "before", "after", "source",
                "target", "ownership", "expected_digest", "actual_digest", "reason", "repair")
        for field in ("rule", "entity", "ownership", "reason", "repair"):
            _text(row[field], field)
        _require(row["rule"] in rules, "Unknown finding rule")
        _require(row["kind"] in ("structural", "policy", "review", "base-debt"),
                 "Invalid finding kind")
        target = row["target"]
        _fields(target, "target", "path", "section")
        _path(target["path"], "target path")
        _text(target["section"], "target section")
        _path(row["source"], "source path")
        _require(row["rule"] in applicable, "Finding for an inapplicable rule")
        _require((row["rule"], row["source"]) not in excluded_projections,
                 "Finding for an inapplicable source projection")
        for side in ("before", "after"):
            if row[side] is not None:
                _text(row[side], side)
        _require(row["before"] is not None or row["after"] is not None, "Missing facts")
        for key in ("expected_digest", "actual_digest"):
            if row[key] is not None:
                _fingerprint(row[key], key)
        if row["kind"] == "structural":
            _require(row["expected_digest"] != row["actual_digest"], "No projection mismatch")
        identity = _digest({key: row[key] for key in ("rule", "entity", "before", "after", "target")})
        key = (row["rule"], row["entity"], target["path"], target["section"], identity)
        _require(key not in indexed, "Duplicate finding")
        indexed[key] = {**row, "id": identity}
    return [indexed[key] for key in sorted(indexed)]


def _outcome(comparison: dict, rules: dict, coverage: list[dict],
             findings: list[dict]) -> tuple[str, int]:
    if comparison["baseline"] != "verified" or comparison["mode"] == "source-only":
        return "incomplete", 2
    if any(rules[row["rule"]]["required"] and row["status"] in ("partial", "unavailable")
           for row in coverage):
        return "incomplete", 2
    if any(rules[row["rule"]]["required"] and row["kind"] in ("structural", "policy")
           for row in findings):
        return "drift", 1
    return "clean", 0


def _supplementary(writer: dict, display: dict, runtime: dict, exit_code: int) -> None:
    _fields(writer, "writer", "disposition", "reasons")
    action = writer["disposition"]
    _require(action in ("not-evaluated", "skip", "eligible", "draft", "hold", "blocked"),
             "Invalid proposed writer disposition")
    _require(exit_code != 2 or action not in ("eligible", "draft"), "Incomplete write evidence")
    writer["reasons"] = _labels(writer["reasons"], "writer reasons")
    if action in ("hold", "blocked", "draft"):
        _require(writer["reasons"], "Missing writer reasons")
    _require(type(display) is dict, "Invalid display")
    for surface, counts in display.items():
        _text(surface, "display surface")
        requested = type(counts) is dict and "requested" in counts
        _fields(counts, "display", "observed", "emitted", "omitted", "limit",
                *(["requested"] if requested else []))
        for name, value in counts.items():
            _count(value, name)
        _require(counts["emitted"] <= counts["limit"] and
                 counts["observed"] == counts["emitted"] + counts["omitted"],
                 "Inconsistent display counts")
    _require(type(runtime) is dict and runtime.keys() <= {"elapsed_ms", "cache_hits", "delivery_id"},
             "Invalid runtime")
    for name, value in runtime.items():
        if name == "delivery_id":
            _text(value, name)
        else:
            _count(value, name)


def build_drift_report(
    *, comparison: dict, rules: dict, coverage: list[dict], findings: list[dict],
    limitations: list[str], fallbacks: list[str], writer: dict, display: dict, runtime: dict,
) -> dict[str, Any]:
    """Derive stable IDs, ordering and the decision. Supply findings without IDs."""
    _comparison(comparison)
    rules = _rules(rules)
    coverage = _coverage(coverage, rules)
    findings = _findings(findings, rules, coverage)
    decision, exit_code = _outcome(comparison, rules, coverage, findings)
    writer = deepcopy(writer)
    _supplementary(writer, display, runtime, exit_code)
    core = {
        "schema_version": DRIFT_SCHEMA_VERSION, "comparison": comparison,
        "rules": rules, "coverage": coverage, "findings": findings,
        "limitations": _labels(limitations, "limitations"),
        "decision": decision, "exit_code": exit_code,
    }
    return deepcopy({
        **core, "decision_digest": _digest(core),
        "fallbacks": _labels(fallbacks, "fallbacks"), "writer": writer,
        "display": display, "runtime": runtime,
    })


def validate_drift_report(document: object, *, trusted_rules: dict | None = None) -> None:
    """Check internal consistency and optionally bind every rule to an external plan.

    A consumer relying on per-source completeness must supply its own trusted
    rules. The embedded roster and digest alone cannot establish that scope.
    """
    if type(document) is not dict:
        raise ValueError("Expected a drift report object")
    _fields(document, "report", *_INPUTS, *_OUTPUTS)
    if trusted_rules is not None:
        _require(document["rules"] == _rules(trusted_rules, require_collectors=True),
                 "Report does not match trusted collectors")
    _count(document["exit_code"], "exit code")
    inputs = {name: document[name] for name in _INPUTS}
    findings = inputs["findings"]
    if type(findings) is not list:
        raise ValueError("Invalid findings")
    rows = []
    for row in findings:
        if type(row) is not dict:
            raise ValueError("Invalid finding")
        rows.append({k: v for k, v in row.items() if k != "id"})
    inputs["findings"] = rows
    _require(document == build_drift_report(**inputs), "Inconsistent drift report")
