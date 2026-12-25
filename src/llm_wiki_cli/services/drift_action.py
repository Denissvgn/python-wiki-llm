"""Private installed provider for a read-only, revision-bound GitHub Action."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, fields
from pathlib import Path
import re
import sys

from llm_wiki_engine.knowledge_evidence import hash_json

from .change_selection import select_diff_range
from .drift_check import _gap, _trusted_helpers
from .drift_ownership import AcceptedPolicy, Change, evaluate_ownership
from .drift_render import render_drift_reports
from .drift_report import build_drift_report
from .drift_snapshots import DriftInputError, open_drift_snapshots

_MAX_REASON = 500


@dataclass(frozen=True)
class _Event:
    base_sha: str
    head_sha: str
    policy_sha: str
    src_dir: str
    wiki_dir: str
    repository: str
    base_ref: str
    head_repository: str
    head_ref: str
    event_kind: str


def delivery_id(**event: str) -> str:
    """Correlate the response with the caller's exact event, including the policy tip.

    This is transport metadata. Only a trusted caller can establish the inputs.
    The canonical policy digest is derived independently during capture.
    """
    return hash_json(["drift-action/v1", asdict(_Event(**event))])


def _compare(repo: Path, event: _Event, cache: Path | None) -> dict:
    selection = select_diff_range(repo, f"{event.base_sha}..{event.head_sha}", source_root=event.src_dir)
    if (selection.base_sha, selection.head_sha) != (event.base_sha, event.head_sha):
        raise ValueError("Unexpected Git endpoints")
    policy = AcceptedPolicy(event.repository, event.policy_sha, event.wiki_dir, source_root=event.src_dir)
    change = Change(
        event.repository, event.base_ref.removeprefix("refs/heads/"),
        event.head_repository, event.head_ref, event.head_sha, queued=event.event_kind == "merge-group",
    )
    # Neither a branch name nor a successful check is writer authentication.
    # No user's cache, checkout, plugin configuration or helper setup is needed.
    helpers = _trusted_helpers(repo, cache) if cache is not None else ()
    with open_drift_snapshots(
        repo, selection, policy_sha=event.policy_sha, trusted_helpers=helpers, allow_partial=True, allow_links=True,
    ) as snapshots:
        result = evaluate_ownership(snapshots, policy=policy, change=change)
    return result.report


def _unavailable(event: _Event, error: BaseException) -> dict:
    # Never copy a Git diagnostic, target contents or a failed helper's stderr
    # to the report. Only an input that a person can correct has a public text.
    # An interrupted capture cannot establish a trusted result.
    reason = "The committed comparison could not be verified"
    if isinstance(error, DriftInputError):
        reason += f". {str(error)[:_MAX_REASON]}"
    gap = _gap("snapshot-inputs", "capture", reason,
               "Verify complete history, accepted controls and prepared helpers, then retry")
    return build_drift_report(
        comparison={
            "mode": "range", "base_sha": event.base_sha, "head_sha": event.head_sha,
            "source_root": event.src_dir, "wiki_root": event.wiki_dir, "baseline": "unavailable",
            "provider": "unavailable", "helpers": {},
            "scope_digest": hash_json(["unavailable", event.src_dir, event.wiki_dir]),
            "policy_digest": hash_json(["unavailable", event.policy_sha]),
        },
        rules={gap.rule: gap.definition(required=True)}, coverage=list(gap.coverage),
        findings=[], limitations=[reason], fallbacks=[], display={}, runtime={},
        writer={"disposition": "blocked", "reasons": [reason]},
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--helper-cache-dir", type=Path)
    for field in fields(_Event):
        parser.add_argument("--" + field.name.replace("_", "-"), required=True)
    args = vars(parser.parse_args(argv))
    repo = args.pop("repo")
    cache = args.pop("helper_cache_dir")
    event = _Event(**args)
    if not event.base_ref.startswith("refs/heads/") or any(
        not re.fullmatch("[a-f0-9]{40}", sha) or not sha.strip("0")
        for sha in (event.base_sha, event.head_sha, event.policy_sha)
    ):
        return 2
    try:
        try:
            report = _compare(repo.resolve(strict=True), event, cache)
        except (ValueError, OSError, RuntimeError, TypeError, KeyError, MemoryError, OverflowError) as error:
            report = _unavailable(event, error)
        report["runtime"] = {"delivery_id": delivery_id(**args)}
        rendered = render_drift_reports(report)
    except ValueError:
        return 2
    sys.stdout.write(rendered.json)
    return rendered.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
