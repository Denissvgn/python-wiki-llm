"""Read authenticated GitHub artifacts for the separate advisory shadow workflow."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import io
import os
import platform
import time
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
SHADOW_WORKFLOW = ".github/workflows/test-impact-shadow.yml"
RECORD_PROFILES = {"dev,tokens", "dev,mcp,tokens"}


class MissingArtifact(ci.SelectionError):
    pass


def artifact_member(client, run: dict, name: str, member: str, bound: int) -> bytes:
    artifacts = ci.api_list(client, f"/actions/runs/{run['id']}/artifacts", "artifacts")
    matches = [
        row for row in artifacts if row["name"] == name and row["expired"] is False
    ]
    if not matches:
        raise MissingArtifact(f"artifact {name} is absent")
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


def main_base(root: Path, revision: str, tip: str = "HEAD") -> bool:
    return (
        bool(ci.SHA.fullmatch(revision))
        and revision.encode()
        in ci.git(root, "rev-list", "--first-parent", tip).splitlines()
    )


def find_map(
    client,
    root: Path,
    repo_id: int,
    base: str,
    profile: str,
    cutoff: float,
    *,
    reuse: bool = False,
) -> dict | None:
    """Use only trusted producers. Later uploads may suppress work, never backdate a replay."""
    if profile not in RECORD_PROFILES:
        return None
    since = datetime.fromtimestamp(cutoff - shadow.MAX_AGE - 86400, timezone.utc).date()
    recorder = ci.digest((root / "release/test_impact_shadow.py").read_bytes())
    producer_digests = {}
    for workflow, events in (
        (SHADOW_WORKFLOW, {"workflow_run"}),
        (MAP_WORKFLOW, {"schedule", "workflow_dispatch"}),
    ):
        rows = ci.api_list(
            client,
            f"/actions/workflows/{Path(workflow).name}/runs?branch=main&created=%3E%3D{since}",
            "workflow_runs",
        )
        for row in rows:
            completed = row["status"] == "completed" and row["conclusion"] == "success"
            if (
                not (completed or (reuse and row["status"] == "in_progress"))
                or row["head_branch"] != "main"
                or row["event"] not in events
                or row["path"].partition("@")[0] != workflow
                or row["repository"]["id"] != repo_id
                or row["head_repository"]["id"] != repo_id
                or not ci.SHA.fullmatch(row["head_sha"])
                or (completed and stamp(row["updated_at"]) > cutoff)
                or stamp(row["created_at"]) > cutoff
            ):
                continue
            producer = row["head_sha"]
            if producer not in producer_digests:
                try:
                    producer_digests[producer] = ci.digest(
                        shadow.read_blob(
                            root, producer, "release/test_impact_shadow.py"
                        )
                    )
                except ci.SelectionError:
                    # This checkout may predate a concurrent deployment.
                    producer_digests[producer] = None
            if producer_digests[producer] != recorder:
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
            except MissingArtifact:
                continue
            if not isinstance(evidence, dict):
                continue
            revision = evidence.get("revision")
            end = stamp(row["updated_at"]) if completed else cutoff
            if (
                evidence.get("evidence_authority") == "advisory"
                and evidence.get("runtime", {}).get("machine") == "x86_64"
                and evidence.get("runtime", {}).get("python")
                == platform.python_version()
                and evidence.get("recorder_sha256") == recorder
                and isinstance(revision, str)
                and (
                    revision == row["head_sha"]
                    or (
                        workflow == SHADOW_WORKFLOW
                        and main_base(root, revision, row["head_sha"])
                    )
                )
                and stamp(row["created_at"]) <= evidence["recorded_at"] <= end
                and not shadow.map_inputs(root, evidence, base, profile, int(cutoff))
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


def compare_or_request(client, root: Path, run: dict, plan: dict, full: bool) -> dict:
    report = shadow.shadow(root, plan, None, full_closure=full)
    profile = plan.get("lanes", {}).get("ubuntu", {}).get("profile")
    if report["reason"] == "execution-map-unavailable" and profile in RECORD_PROFILES:
        ci.require(
            main_base(root, plan["base_sha"]), "recording base is outside main history"
        )
        execution = find_map(
            client,
            root,
            run["repository"]["id"],
            plan["base_sha"],
            profile,
            stamp(run["created_at"]),
        )
        if execution is None:
            report["recording_request"] = {"base": plan["base_sha"], "profile": profile}
        else:
            report = shadow.shadow(
                root, plan, execution, now=int(stamp(run["created_at"]))
            )
    return report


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
    ci.require(
        plan["changes"] == ci.changes(root, plan["base_sha"], plan["candidate_tree"]),
        "recording demand differs from the tested change list",
    )
    full = any(label["name"] == "full-closure" for label in pr["labels"])
    report = compare_or_request(client, root, run, plan, full)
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
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--check-reuse", metavar="BASE")
    parser.add_argument("--profile", choices=sorted(RECORD_PROFILES))
    args = parser.parse_args()
    if args.check_reuse:
        ci.require(
            main_base(args.root, args.check_reuse) and args.profile in RECORD_PROFILES,
            "invalid demand recording request",
        )
        client = hosted.GitHub(os.environ["GITHUB_REPOSITORY"])
        existing = find_map(
            client,
            args.root,
            int(os.environ["GITHUB_REPOSITORY_ID"]),
            args.check_reuse,
            args.profile,
            time.time(),
            reuse=True,
        )
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as outputs:
            print(f"reuse={'true' if existing is not None else 'false'}", file=outputs)
        return 0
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
    if (request := report.get("recording_request")) and (
        out := os.environ.get("GITHUB_OUTPUT")
    ):
        with Path(out).open("a", encoding="utf-8") as outputs:
            print(
                f"base={request['base']}",
                f"profile={request['profile']}",
                sep="\n",
                file=outputs,
            )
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
