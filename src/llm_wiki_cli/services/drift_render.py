"""Render a validated read-only drift report for machines, people and CI."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import islice
from string import punctuation
from unicodedata import category
from urllib.parse import quote

from llm_wiki_engine.canonical_json import indented_line_text
from llm_wiki_engine.redaction import REDACTED_CREDENTIAL, redact_credentials
from llm_wiki_engine.validation import require_portable_relative_path

from .drift_report import build_drift_report, validate_drift_report
from .impact import ANNOTATION_LIMIT, SUMMARY_BYTES, _escape_command

_GAP_STATES = {"partial", "unavailable"}
_VIOLATIONS = {"structural", "policy"}
_REDACTED_PATH = "[REDACTED]"
_MARKDOWN_ENTITIES = {ord(char): f"&#{ord(char)};" for char in punctuation}
_BASELINE_REMEDIES = {
    "missing": "Bootstrap the wiki and verify its baseline against the source.",
    "stale": "Refresh the wiki from the accepted source and verify the baseline again.",
    "unavailable": "Restore access to the accepted wiki baseline and rerun the check.",
    "unsafe": "Verify or restore the wiki baseline from a trusted source.",
    "incompatible": "Restore or regenerate the baseline with a compatible provider.",
}
_FIELD_BYTES = 640
_MESSAGE_BYTES = 2048
_ANNOTATION_COUNTS = "drift-annotations"
_MARKDOWN_COUNTS_PREFIX = "drift-markdown-"
_SUPPLEMENTARY_FIELDS = ("fallbacks", "writer", "display", "runtime")
_DERIVED_FIELDS = ("schema_version", "decision", "exit_code", "decision_digest")


@dataclass(frozen=True)
class DriftRenderings:
    """Delivery formats and the exit to use after writing the selected output."""

    json: str
    markdown: str
    annotations: str
    decision: str
    exit_code: int


def _strings(value: object) -> Iterator[str]:
    if isinstance(value, dict):
        yield from value
        for child in value.values():
            yield from _strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from _strings(child)
    elif isinstance(value, str):
        yield value


def _replace_fields(fields: dict, replacements: dict[str, str]) -> dict:
    return {replacements.get(key, key): _replace(child, replacements)
            for key, child in fields.items()}


def _replace(value: object, replacements: dict[str, str]) -> object:
    if isinstance(value, dict):
        return _replace_fields(value, replacements)
    if isinstance(value, list):
        return [_replace(child, replacements) for child in value]
    if isinstance(value, str):
        return replacements.get(value, value)
    return value


def _redact_fields(fields: dict, paths: set[str]) -> tuple[dict, bool]:
    strings = set(_strings(fields))
    replacements = {}
    for value in strings:
        redacted, count = redact_credentials(value)
        if count:
            if value in paths:
                redacted = redacted.replace(REDACTED_CREDENTIAL, _REDACTED_PATH)
                if redact_credentials(redacted)[1]:
                    redacted = _REDACTED_PATH
            replacements[value] = redacted
    if not replacements:
        redacted = any(REDACTED_CREDENTIAL in value or _REDACTED_PATH in value
                       for value in strings)
        return fields, redacted

    # Reserve unchanged spellings first. A local ordinal distinguishes two
    # credentials that share a redacted spelling without hashing their values.
    used = strings - replacements.keys()
    variants: Counter[str] = Counter()
    for value, redacted in sorted(replacements.items()):
        unique = redacted
        while unique in used:
            variants[redacted] += 1
            unique = f"{redacted} [{variants[redacted] + 1}]"
        replacements[value] = unique
        used.add(unique)

    return _replace_fields(fields, replacements), True


def _redacted_report(report: dict) -> tuple[dict, bool]:
    """Redact credential patterns without merging distinct evidence identities."""
    try:
        validate_drift_report(report)
    except ValueError:
        raise ValueError("Invalid drift report") from None

    paths = {report["comparison"]["source_root"], report["comparison"]["wiki_root"]}
    paths.update(row["source"] for row in report["findings"])
    paths.update(row["target"]["path"] for row in report["findings"])
    decision_inputs = {key: value for key, value in report.items()
                       if key not in _DERIVED_FIELDS and key not in _SUPPLEMENTARY_FIELDS}
    supplementary = {key: report[key] for key in _SUPPLEMENTARY_FIELDS}

    # Assign evidence aliases before considering runtime and display text.
    # Only the decision inputs determine v1 identities.
    inputs, inputs_marked = _redact_fields(decision_inputs, paths)
    metadata, metadata_marked = _redact_fields(supplementary, set())
    if inputs is decision_inputs and metadata is supplementary:
        return {**report, "display": dict(report["display"])}, inputs_marked or metadata_marked

    # Canonicalize aliases after redaction, including reordered metadata.
    findings = [{key: value for key, value in row.items() if key != "id"}
                for row in inputs["findings"]]
    return build_drift_report(**{**inputs, "findings": findings}, **metadata), True


def _clip(text: str, limit: int, suffix: str = "…") -> str:
    raw = text.encode("utf-8")
    if len(raw) <= limit:
        return text
    return raw[:limit - len(suffix.encode("utf-8"))].decode("utf-8", "ignore") + suffix


def _printable(value: str, *, command: bool = False) -> str:
    return "".join(
        char if (command and char in "\r\n") or category(char) not in {"Cc", "Cf", "Zl", "Zp"}
        else f"\\u{ord(char):04x}"
        for char in value
    )


def _md(value) -> str:
    text = "unknown" if value is None else str(value)
    return _clip(_printable(text), _FIELD_BYTES).translate(_MARKDOWN_ENTITIES)


def _gap(row: dict, text) -> str:
    limit = row["limit"]
    bounds = (f" Requested {limit['requested']}, effective {limit['effective']}."
              if limit is not None else "")
    continuation = " Continuation available in the JSON report." if row["continuation"] else ""
    return (
        f"{text(row['recovery'])}. {text(row['rule'])} / {text(row['origin'])} / "
        f"{text(row['source'])} ({row['status']}). {text(row['reason'])}. "
        f"Observed {text(row['observed'])}, emitted {row['emitted']}, "
        f"omitted {text(row['omitted'])}.{bounds}{continuation}"
    )


def _finding(row: dict, text) -> str:
    before = "absent" if row["before"] is None else text(row["before"])
    after = "absent" if row["after"] is None else text(row["after"])
    return (
        f"{text(row['source'])} → {text(row['target']['path'])} § {text(row['target']['section'])} "
        f"({row['kind']}, {text(row['rule'])}). "
        f"{text(row['repair'])}. Before {before}. After {after}. {text(row['reason'])}."
    )


def _counts(total: int, shown: int, limit: int) -> dict:
    return {"observed": total, "emitted": shown, "omitted": total - shown, "limit": limit}


def _status(report: dict) -> str:
    comparison = report["comparison"]
    return (
        f"Decision: {report['decision']}. Exit: {report['exit_code']}. "
        f"Mode: {comparison['mode']}. Baseline: {comparison['baseline']}."
    )


def _baseline_gap(report: dict) -> str | None:
    comparison = report["comparison"]
    baseline = comparison["baseline"]
    if comparison["mode"] == "source-only":
        if baseline == "missing":
            return (
                "Bootstrap the wiki only if it has not been initialized. Otherwise, "
                "choose a base commit with a verified wiki baseline."
            )
        if baseline in {"verified", "unavailable"}:
            return "This preview covers source changes only. Run sync --check against the committed wiki."
    if baseline == "missing" and comparison["mode"] == "range":
        return (
            "Choose a base commit with a verified wiki baseline, or check the "
            "intended head commit on its own with sync --check."
        )
    if baseline in _BASELINE_REMEDIES:
        return f"{_BASELINE_REMEDIES[baseline]} Wiki baseline {baseline}."
    return None


def _events(report: dict):
    rules = report["rules"]
    required_gaps = []
    optional_gaps = []
    for row in report["coverage"]:
        if row["status"] in _GAP_STATES:
            (required_gaps if rules[row["rule"]]["required"] else optional_gaps).append(row)
    blocking = []
    other = []
    for row in report["findings"]:
        (blocking if rules[row["rule"]]["required"] and row["kind"] in _VIOLATIONS
         else other).append(row)
    return required_gaps, optional_gaps, blocking, other


def _annotation(severity: str, title: str, message: str, path: str | None = None) -> str:
    location = f"file={_escape_command(path, property=True)}," if path else ""
    payload = _escape_command(_printable(message, command=True))
    payload = _clip_escaped(payload, _MESSAGE_BYTES)
    return f"::{severity} {location}title=LLM Wiki drift {title}::{payload}"


def _clip_escaped(text: str, limit: int) -> str:
    suffix = "… [see full drift JSON]"
    clipped = _clip(text, limit, suffix)
    if clipped == text:
        return text
    prefix = clipped[:-len(suffix)]
    # An Actions escape occupies three ASCII bytes. Avoid exposing a fragment.
    if "%" in prefix[-2:]:
        prefix = prefix[:prefix.rindex("%")]
    return prefix + suffix


def _annotation_field(value) -> str:
    return _clip(str(value) if value is not None else "unknown", _FIELD_BYTES)


def _annotations(report: dict, required_gaps: list[dict], optional_gaps: list[dict],
                 blocking: list[dict], other: list[dict], baseline_gap: str | None,
                 json_link: str | None) -> tuple[str, dict]:
    def entries() -> Iterator[str]:
        if baseline_gap:
            yield _annotation("warning", "baseline", baseline_gap)
        for row in required_gaps:
            yield _annotation("warning", "required coverage", _gap(row, _annotation_field))
        for kind, findings in (("error", blocking), ("notice", other)):
            for row in findings:
                # A page without a single source owner uses its wiki-relative
                # path as the location. Team policy is repository-relative.
                root = report["comparison"]["source_root"]
                if row["ownership"] == "team":
                    root = "."
                elif row["ownership"] == "generated" and row["source"] == row["target"]["path"]:
                    root = report["comparison"]["wiki_root"]
                path = row["source"] if root == "." else f"{root}/{row['source']}"
                # A redacted location cannot be matched to a real file.
                visible = _printable(path, command=True)
                location = (visible if visible == path and _REDACTED_PATH not in path
                            and len(_escape_command(path, property=True).encode("utf-8")) <= 1024
                            else None)
                yield _annotation(kind, "finding", _finding(row, _annotation_field), location)
        for row in optional_gaps:
            yield _annotation("notice", "advisory coverage", _gap(row, _annotation_field))

    lines = list(islice(entries(), ANNOTATION_LIMIT))
    total_findings = len(blocking) + len(other)
    total = bool(baseline_gap) + len(required_gaps) + len(optional_gaps) + total_findings
    count = _counts(total, len(lines), ANNOTATION_LIMIT)
    lines.append(
        f"LLM Wiki drift. {_status(report)} Findings: {total_findings}. "
        f"Required coverage gaps: {len(required_gaps)}. Advisory coverage gaps: {len(optional_gaps)}. "
        f"Annotations shown: {count['emitted']}, omitted: {count['omitted']}."
    )
    if json_link:
        lines.append(f"Full drift JSON: {json_link}")
    return "\n".join(lines) + "\n", count


def _detail_rows(report: dict) -> Iterator[str]:
    comparison = report["comparison"]
    if comparison["base_sha"]:
        yield f"Base: {comparison['base_sha']}."
    yield f"Head: {comparison['head_sha']}."
    yield f"Source root: {_md(comparison['source_root'])}. Wiki root: {_md(comparison['wiki_root'])}."
    yield f"Provider: {_md(comparison['provider'])}."
    yield f"Writer disposition: {report['writer']['disposition']}."
    for field, label in (("limitations", "Limitation"), ("fallbacks", "Fallback")):
        for value in report[field]:
            yield f"{label}: {_md(value)}"
    for reason in report["writer"]["reasons"]:
        yield f"Writer reason: {_md(reason)}"
    for name, counts in sorted(report["display"].items()):
        rendered_here = name == _ANNOTATION_COUNTS or name.startswith(_MARKDOWN_COUNTS_PREFIX)
        if counts["omitted"] and not rendered_here:
            yield f"Presentation omissions ({_md(name)}): {counts['omitted']}."


def _markdown(report: dict, required_gaps: list[dict], optional_gaps: list[dict],
              findings: list[dict], baseline_gap: str | None, annotation_counts: dict,
              json_link: str | None, redacted: bool) -> tuple[str, dict]:
    lines = ["# LLM Wiki drift\n\n", _status(report) + "\n\n"]
    if baseline_gap:
        lines.append(baseline_gap + "\n\n")
    details = list(_detail_rows(report))
    sections = (
        ("required-gaps", "Required coverage gaps", len(required_gaps),
         (_gap(row, _md) for row in required_gaps)),
        ("findings", "Findings", len(findings), (_finding(row, _md) for row in findings)),
        ("advisory-gaps", "Advisory coverage gaps", len(optional_gaps),
         (_gap(row, _md) for row in optional_gaps)),
        ("details", "Comparison details", len(details), iter(details)),
    )

    def footer(shown: dict[str, int]) -> str:
        totals = [
            f"{title} shown: {shown[key]}, omitted: {total - shown[key]}."
            for key, title, total, _ in sections
        ]
        totals.append(
            f"Annotations shown: {annotation_counts['emitted']}, "
            f"omitted: {annotation_counts['omitted']}."
        )
        if redacted:
            totals.append("Credential-like values were redacted.")
        totals.append(f"[Full drift JSON]({json_link})." if json_link
                      else "Full details are in the drift JSON.")
        return "\n\n".join(totals) + "\n"

    shown = dict.fromkeys((key for key, _, _, _ in sections), 0)
    # Reserve enough footer bytes for both displayed counters even when both
    # have as many digits as the total.
    footer_slack = sum(len(str(total)) - 1 for _, _, total, _ in sections)
    remaining = (SUMMARY_BYTES - len("".join(lines).encode("utf-8"))
                 - len(footer(shown).encode("utf-8")) - footer_slack)
    counts = {}
    for key, title, total, rows in sections:
        if total:
            heading = f"## {title}\n\n"
            for row in rows:
                line = f"- {row}\n"
                prefix = heading if shown[key] == 0 else ""
                size = len((prefix + line).encode("utf-8"))
                if size + 1 > remaining:
                    break
                lines.append(prefix + line)
                remaining -= size
                shown[key] += 1
            if shown[key]:
                lines.append("\n")
                remaining -= 1
        counts[f"{_MARKDOWN_COUNTS_PREFIX}{key}"] = _counts(total, shown[key], shown[key])
    lines.append(footer(shown))
    return "".join(lines), counts


def _portable_path(path: str) -> str:
    return require_portable_relative_path(path)


def render_drift_reports(report: dict, *, json_report_path: str | None = None) -> DriftRenderings:
    """Return all delivery formats without touching the checkout.

    Supply a relative artifact path when the renderer can link to the JSON.
    Callers should provide structural facts and reviewed diagnostic text without
    raw secrets. The credential matcher is a second layer of redaction.
    """
    document, redacted = _redacted_report(report)
    link = None
    if json_report_path is not None:
        if not isinstance(json_report_path, str) or redact_credentials(json_report_path)[1]:
            raise ValueError("Invalid drift JSON artifact path")
        path = _portable_path(json_report_path)
        if len(path.encode("utf-8")) > 1024:
            raise ValueError("Invalid drift JSON artifact path")
        link = "./" + quote(path, safe="/")

    required_gaps, optional_gaps, blocking, other = _events(document)
    baseline_gap = _baseline_gap(document)
    annotations, annotation_counts = _annotations(
        document, required_gaps, optional_gaps, blocking, other, baseline_gap, link
    )
    markdown, markdown_counts = _markdown(
        document, required_gaps, optional_gaps, [*blocking, *other], baseline_gap,
        annotation_counts, link, redacted,
    )
    document["display"].update(markdown_counts)
    document["display"][_ANNOTATION_COUNTS] = annotation_counts
    return DriftRenderings(
        json=indented_line_text(document),
        markdown=markdown,
        annotations=annotations,
        decision=document["decision"],
        exit_code=document["exit_code"],
    )
