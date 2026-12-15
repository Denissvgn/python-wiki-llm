"""Resolve the protected caller's event in disposable, checkout-free Git storage."""

import base64
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


class Incomplete(Exception):
    """Only fixed diagnostics are safe to send to the Actions log."""

    def __init__(self, message: str, code: str = "invalid-input"):
        super().__init__(message)
        self.code = code


def _require(condition: object, reason: str, code: str = "invalid-input") -> None:
    if not condition:
        raise Incomplete(reason, code)


def _sha(value: str) -> str:
    _require(re.fullmatch("[0-9a-f]{40}", value) and value.strip("0"), "Invalid commit identity.")
    return value


@dataclass(frozen=True)
class Request:
    repository: str
    policy_ref: str
    policy_sha: str
    head_ref: str
    head_sha: str
    kind: str


def _request() -> Request:
    env = os.environ
    _require(
        env["ACTION_REPOSITORY"] == "Denissvgn/python-wiki-llm"
        and env["ACTION_REF"] == _sha(env["PROVIDER_SHA"]),
        "Use the reviewed provider at its full commit SHA.", "untrusted-provider",
    )
    _require(env["ENFORCEMENT"] == "advisory", "Only advisory mode is supported.")
    # -I -S excludes the working directory, PYTHONPATH and site packages.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
    from llm_wiki_engine.validation import require_portable_relative_path

    for key in ("SRC_DIR", "WIKI_DIR"):
        root = env[key]
        if key == "SRC_DIR" and root == ".":
            continue
        require_portable_relative_path(root)
        _require(".git" not in root.lower().split("/") and "${{" not in root, "Unsafe root.")

    repo = env["GITHUB_REPOSITORY"]
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    _require(
        env["GITHUB_SERVER_URL"] == "https://github.com"
        and re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+", repo)
        and repo.split("/")[1] not in {".", ".."}
        and event["repository"]["full_name"] == repo,
        "Invalid GitHub repository identity.",
    )
    policy_ref = env["TRUSTED_BASE_REF"]
    _require(policy_ref.startswith("refs/heads/"), "Expected a protected branch.")
    if env["GITHUB_EVENT_NAME"] == "pull_request":
        pr = event["pull_request"]
        number = event["number"]
        _require(
            event["action"] in {"opened", "reopened", "synchronize", "edited",
                                "converted_to_draft", "ready_for_review"}
            and type(number) is int and number > 0
            and type(pr["draft"]) is bool
            and env["GITHUB_REF"] == f"refs/pull/{number}/merge"
            and pr["base"]["repo"]["full_name"] == repo
            and "refs/heads/" + pr["base"]["ref"] == policy_ref,
            "Unexpected pull request or target.",
        )
        # These labels are informational. Neither a fork's branch name nor
        # the synthetic merge SHA is an input to attribution or policy.
        kind = "pr" if pr["head"]["repo"]["full_name"] == repo else "fork"
        if pr["draft"]:
            kind += "-draft"
        return Request(repo, policy_ref, _sha(pr["base"]["sha"]),
                       f"refs/pull/{number}/head", _sha(pr["head"]["sha"]), kind)

    _require(env["GITHUB_EVENT_NAME"] == "merge_group", "Unsupported event.")
    group = event["merge_group"]
    _require(
        event["action"] == "checks_requested" and group["base_ref"] == policy_ref
        and group["head_ref"] == env["GITHUB_REF"]
        and group["head_ref"].startswith("refs/heads/gh-readonly-queue/")
        and group["head_sha"] == env["GITHUB_SHA"],
        "Unexpected merge group or target.",
    )
    return Request(repo, policy_ref, _sha(group["base_sha"]),
                   group["head_ref"], _sha(group["head_sha"]), "merge-group")


def _git(directory: Path, *args: str, token: str = "") -> str:
    # No inherited Git config, helpers, alternate object stores, tracing or writer credentials.
    env = {
        "PATH": "/usr/bin:/bin", "HOME": str(directory),
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0",
        "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "https" if args[0] == "fetch" else "",
    }
    if token:
        basic = base64.b64encode(f"x-access-token:{token}".encode()).decode("ascii")
        env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
                   GIT_CONFIG_VALUE_0=f"AUTHORIZATION: basic {basic}")
    result = subprocess.run(
        ["/usr/bin/git", "-c", "core.hooksPath=/dev/null", "-c", "http.followRedirects=false", *args],
        cwd=directory, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, check=True, timeout=300 if args[0] == "fetch" else 30,
    )
    return result.stdout.decode("ascii").strip()


def _resolve(directory: Path, request: Request, token: str) -> dict[str, str]:
    _git(directory, "init", "--quiet", "--bare", "--template=")
    for ref in (request.policy_ref, request.head_ref):
        _git(directory, "check-ref-format", ref)
    # Fetch only from the event repository, including GitHub's numbered fork ref.
    # Comparing both advertised tips rejects superseded events and rebases.
    _git(directory, "fetch", "--quiet", "--atomic", "--no-tags", "--no-recurse-submodules",
         "--no-write-fetch-head", "--no-auto-maintenance", "--filter=blob:none",
         f"https://github.com/{request.repository}.git",
         f"{request.policy_ref}:refs/drift/policy", f"{request.head_ref}:refs/drift/candidate",
         token=token)
    _require(_git(directory, "rev-parse", "--is-shallow-repository") == "false",
             "Full history is required.", "shallow-history")
    for ref, expected in (("policy", request.policy_sha), ("candidate", request.head_sha)):
        _require(_git(directory, "rev-parse", "--verify", f"refs/drift/{ref}^{{commit}}") == expected,
                 "A revision moved. Run again on the current event.", "revision-moved")

    policy, head = request.policy_sha, request.head_sha
    bases = _git(directory, "merge-base", "--all", policy, head).splitlines()
    _require(len(bases) == 1, "A unique merge base is required.", "ambiguous-history")
    if request.kind == "merge-group":
        _require(bases[0] == policy and policy != head,
                 "Queue commit does not integrate this base.", "invalid-integration")
    return {
        "base-sha": _sha(bases[0]), "head-sha": head, "policy-sha": policy,
        "head-tree": _sha(_git(directory, "rev-parse", "--verify", f"{head}^{{tree}}")),
        "policy-tree": _sha(_git(directory, "rev-parse", "--verify", f"{policy}^{{tree}}")),
    }


def main() -> int:
    token = os.environ.pop("FETCH_TOKEN", "")
    outputs = {"decision": "incomplete"}
    try:
        request = _request()
        outputs["event-kind"] = request.kind
        with tempfile.TemporaryDirectory(dir=os.environ["RUNNER_TEMP"]) as scratch:
            outputs.update(_resolve(Path(scratch), request, token))
        # Only the installed checker can supply a live verdict. Never substitute examples.
        outputs["reason"] = "analysis-unavailable"
        reason = "Revisions verified. The provider does not yet support drift analysis."
    except Incomplete as exc:
        outputs["reason"] = exc.code
        reason = str(exc)
    except subprocess.SubprocessError:
        outputs["reason"] = "history-unavailable"
        reason = "Cannot verify Git history. Check access, revisions and ancestry."
    except (ImportError, KeyError, OSError, TypeError, ValueError):
        outputs["reason"] = "invalid-input"
        reason = "Cannot validate the provider, inputs or event."
    print(f"::error::LLM Wiki drift incomplete. {reason}")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        for key, value in outputs.items():
            print(f"{key}={value}", file=output)
    return 2


if __name__ == "__main__":
    sys.exit(main())
