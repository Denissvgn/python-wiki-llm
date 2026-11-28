"""Read authenticated GitHub artifacts for the separate advisory shadow workflow."""

from __future__ import annotations

import argparse
from datetime import datetime
import io
import os
from pathlib import Path
import sys
import zipfile

if __package__:
    from . import hosted_evidence as hosted, pr_ci as ci, test_impact_shadow as shadow
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import hosted_evidence as hosted
    import pr_ci as ci
    import test_impact_shadow as shadow

MAP_WORKFLOW = ".github/workflows/test-impact-map.yml"


def artifact_member(client, run: dict, name: str, member: str, bound: int) -> bytes:
    artifacts = ci.api_list(client, f"/actions/runs/{run['id']}/artifacts", "artifacts")
    matches = [
        row for row in artifacts if row["name"] == name and row["expired"] is False
    ]
    ci.require(len(matches) == 1, f"artifact {name} is absent or ambiguous")
    artifact = matches[0]
    binding = artifact["workflow_run"]
    ci.require(
        binding["id"] == run["id"]
        and binding["head_sha"] == run["head_sha"]
        and binding["repository_id"] == run["repository"]["id"]
        and binding["head_repository_id"] == run["head_repository"]["id"],
        "artifact run identity differs",
    )
    size = artifact["size_in_bytes"]
    ci.require(
        type(size) is int and 0 < size <= hosted.MAX_ARCHIVE, "artifact size is invalid"
    )
    raw = client.archive(artifact["id"])
    ci.require(
        len(raw) == size and artifact["digest"] == "sha256:" + ci.digest(raw),
        "artifact bytes differ",
    )
    inventory = hosted.zip_inventory(raw)
    ci.require(member in inventory, "artifact member is missing")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        ci.require(
            archive.getinfo(member).file_size <= bound,
            "artifact member exceeds its bound",
        )
        return archive.read(member)


def stamp(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def optional_map(client, root: Path, run: dict, plan: dict) -> dict | None:
    profile = plan.get("lanes", {}).get("ubuntu", {}).get("profile")
    if profile not in shadow.RUNTIMES:
        return None
    evidence_repository = run["repository"]
    revision = plan["base_sha"]
    if not ci.SHA.fullmatch(revision):
        return None
    rows = client.get(
        "/actions/workflows/test-impact-map.yml/runs?branch=main&status=success&per_page=20"
    )["workflow_runs"]
    for row in rows:
        if (
            row.get("head_branch") != "main"
            or row.get("conclusion") != "success"
            or row.get("status") != "completed"
            or row.get("path", "").partition("@")[0] != MAP_WORKFLOW
            or row.get("event") not in {"schedule", "workflow_dispatch"}
            or row["repository"]["id"] != evidence_repository["id"]
            or row["head_repository"]["id"] != evidence_repository["id"]
            or stamp(row["updated_at"]) > stamp(run["created_at"])
            or stamp(row["updated_at"]) < stamp(run["created_at"]) - shadow.MAX_AGE
            or not ci.SHA.fullmatch(row["head_sha"])
        ):
            continue
        if row["head_sha"] != revision:
            try:
                ci.git(root, "merge-base", "--is-ancestor", row["head_sha"], revision)
            except ci.SelectionError:
                continue
        try:
            evidence = ci.strict_json(
                artifact_member(
                    client,
                    row,
                    f"test-impact-map-{profile.replace(',', '-')}-{row['run_attempt']}",
                    "map.json",
                    ci.MAX_JSON,
                )
            )
        except (ValueError, KeyError, hosted.EvidenceError):
            continue
        if (
            isinstance(evidence, dict)
            and evidence.get("revision") == row["head_sha"]
            and evidence.get("profile") == profile
            and evidence.get("runtime", {}).get("machine") == "x86_64"
            and evidence.get("recorder_sha256")
            == ci.digest(
                shadow.read_blob(root, row["head_sha"], "release/test_impact_shadow.py")
            )
            and stamp(row["created_at"])
            <= evidence["recorded_at"]
            <= stamp(row["updated_at"])
        ):
            return evidence
    return None


def job_timing(jobs: list[dict], plan: dict) -> dict | None:
    ubuntu = next((j for j in jobs if j["name"] == "Selected tests (ubuntu)"), None)
    if not ubuntu or not ubuntu["completed_at"]:
        return None
    step = next(
        (
            s
            for s in ubuntu["steps"]
            if s["name"] == "Run and account for every selected case"
        ),
        None,
    )
    if not step or not step["started_at"] or not step["completed_at"]:
        return None
    jobs = [
        j
        for j in jobs
        if j["name"] not in {"CI complete", "Selected tests (ubuntu)"}
        and j["started_at"]
        and j["completed_at"]
        and j["conclusion"] != "skipped"
    ]
    origin = min(stamp(job["started_at"]) for job in [*jobs, ubuntu])
    files = {s.partition("::")[0] for s in plan["lanes"]["ubuntu"]["selectors"]}
    return {
        "workers": 3 if len(files) >= 100 else 1,
        "ubuntu_test_wall_seconds": stamp(step["completed_at"])
        - stamp(step["started_at"]),
        "ubuntu_finish_seconds": stamp(ubuntu["completed_at"]) - origin,
        "other_finish_seconds": max(
            (stamp(j["completed_at"]) - origin for j in jobs), default=0
        ),
    }


def evaluate(root: Path, repository: str, event: dict) -> dict:
    run_id = event["workflow_run"]["id"]
    client = hosted.GitHub(repository)
    run = client.get(f"/actions/runs/{run_id}")
    ci.require(
        run["id"] == run_id
        and run["event"] == "pull_request"
        and run["status"] == "completed"
        and run["name"] == "CI"
        and run["path"].partition("@")[0] == ci.WORKFLOW
        and run["repository"]["full_name"] == repository
        and run["run_attempt"] == event["workflow_run"]["run_attempt"]
        and run["head_sha"] == event["workflow_run"]["head_sha"],
        "shadow source run identity differs",
    )
    attempt = run["run_attempt"]
    plan = ci.strict_json(
        artifact_member(client, run, f"pr-ci-plan-{attempt}", "plan.json", ci.MAX_JSON)
    )
    ci.require(
        plan["schema"] == ci.SCHEMA
        and plan["mode"] == "pull-request"
        and plan["qualification"] is False
        and plan["repository"] == repository
        and plan["run_id"] == run_id
        and plan["run_attempt"] == attempt
        and plan["head_sha"] == run["head_sha"]
        and all(
            ci.SHA.fullmatch(plan[key])
            for key in ("candidate_sha", "candidate_tree", "base_sha")
        )
        and type(plan["pull_request"]) is int,
        "shadow selection receipt identity differs",
    )
    pr = client.get(f"/pulls/{plan['pull_request']}")
    ci.require(
        pr["base"]["ref"] == "main" and pr["base"]["repo"]["full_name"] == repository,
        "shadow requires a PR targeting the repository's main branch",
    )
    try:
        tree = ci.git(root, "rev-parse", plan["candidate_sha"] + "^{tree}")
    except ci.SelectionError:
        ci.git(root, "fetch", "--no-tags", "origin", plan["candidate_sha"])
        tree = ci.git(root, "rev-parse", plan["candidate_sha"] + "^{tree}")
    ci.require(
        tree.decode().strip() == plan["candidate_tree"], "candidate tree differs"
    )
    ci.require(
        ci.git(root, "show", "-s", "--format=%P", plan["candidate_sha"])
        .decode()
        .split()
        == [plan["base_sha"], plan["head_sha"]],
        "PR test merge parents differ",
    )
    try:
        execution = optional_map(client, root, run, plan)
    except (ValueError, KeyError, TypeError, hosted.EvidenceError):
        execution = None
    report = shadow.shadow(
        root,
        plan,
        execution,
        full_closure=any(label["name"] == "full-closure" for label in pr["labels"]),
    )
    try:
        junit = artifact_member(
            client, run, f"pr-ci-tests-ubuntu-{attempt}", "junit.xml", ci.MAX_SOURCE
        )
    except (ValueError, KeyError, hosted.EvidenceError):
        junit = None
    jobs = ci.api_list(
        client, f"/actions/runs/{run_id}/attempts/{attempt}/jobs", "jobs"
    )
    report.update(
        run_id=run_id,
        run_attempt=attempt,
        pull_request=plan["pull_request"],
        metrics=shadow.metrics(report, junit, job_timing(jobs, plan)),
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = evaluate(
            args.root,
            os.environ["GITHUB_REPOSITORY"],
            ci.read_json(Path(os.environ["GITHUB_EVENT_PATH"])),
        )
    except (ValueError, KeyError, OSError, TypeError, hosted.EvidenceError) as error:
        report = {
            "schema": shadow.SCHEMA,
            "mode": "shadow",
            "qualification": False,
            "reason": "hosted-evidence-unavailable",
            "detail": str(error)[:512],
            "metrics": {"observed_failures": None, "measured_ci_savings_seconds": 0},
        }
    ci.write_json(args.output, report)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary).open("a", encoding="utf-8") as stream:
            stream.write(
                "## Execution-based test selection (shadow)\n\n"
                f"Decision `{report['reason']}`. "
                f"Would defer {len(report.get('would_defer', []))} selectors. "
                f"Observed missed cases {len(report['metrics'].get('missed_failures', [])) if report['metrics'].get('observed_failures') is not None else 'unavailable'}. "
                f"Modeled CI critical-path seconds saved {report['metrics'].get('modeled_ci_critical_path_savings_seconds', 'unavailable')}. "
                "The authoritative CI selection was used.\n"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
