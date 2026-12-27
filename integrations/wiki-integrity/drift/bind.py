"""Resolve the protected caller's event in disposable, checkout-free Git storage."""

import base64
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
from time import monotonic


PROVIDER = Path(__file__).resolve().parents[3]
EVENT_BYTES = 16 * 1024 * 1024
JOB_SECONDS = 40 * 60  # Leave time for the caller's 45-minute job to deliver evidence.
SUMMARY_BYTES = 64 * 1024
REPORT_BYTES = 16 * 1024 * 1024
COUNT_OUTPUTS = (
    "required-coverage-gaps", "advisory-coverage-gaps", "findings-count", "annotations-omitted",
    "structural-findings", "policy-findings", "review-findings", "base-debt-findings",
)
INVALID_DELIVERY = {"decision": "incomplete", "reason": "invalid-report", "required-coverage-complete": "false",
                    "report-path": ""}


class Incomplete(Exception):
    """Only fixed diagnostics are safe to send to the Actions log."""

    def __init__(self, message: str, code: str = "invalid-input"):
        super().__init__(message)
        self.code = code


def _require(condition: object, reason: str, code: str = "invalid-input") -> None:
    if not condition:
        raise Incomplete(reason, code)


def _run(command: list[str], *, timeout: float, check: bool, **options) -> subprocess.CompletedProcess:
    """Cancel the isolated process group and reap its leader on timeout or cancellation."""
    with subprocess.Popen(command, start_new_session=True, **options) as process:
        try:
            stdout, stderr = process.communicate(timeout=timeout)
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            finally:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            raise
    result = subprocess.CompletedProcess(command, process.returncode, stdout, stderr)
    if check:
        result.check_returncode()
    return result


def _sha(value: str) -> str:
    _require(isinstance(value, str) and re.fullmatch("[0-9a-f]{40}", value)
             and value.strip("0"), "Invalid commit identity.")
    return value


def _repository(value: str) -> str:
    _require(isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+", value)
             and value.split("/")[1] not in {".", ".."}, "Invalid GitHub repository identity.")
    return value


def _event_document(raw: bytes) -> dict:
    def unique_fields(items):
        value = {}
        for key, child in items:
            _require(key not in value, "Invalid event fields.")
            value[key] = child
        return value

    def invalid_constant(_):
        raise Incomplete("Invalid event value.")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields, parse_constant=invalid_constant)


@dataclass(frozen=True)
class Request:
    repository: str
    policy_ref: str
    base_sha: str  # An earlier tip of the target, or the parent of a merge group.
    head_ref: str
    head_sha: str
    kind: str
    head_repository: str
    source_ref: str


def _request() -> Request:
    env = os.environ
    _require(
        env["ACTION_REPOSITORY"] == "Denissvgn/python-wiki-llm"
        and env["ACTION_REF"] == _sha(env["PROVIDER_SHA"]),
        "Use the reviewed provider at its full commit SHA.", "untrusted-provider",
    )
    _require(env["ENFORCEMENT"] == "advisory", "Only advisory mode is supported.")
    # -I -S excludes the working directory, PYTHONPATH and site packages.
    sys.path.insert(0, str(PROVIDER / "src"))
    from llm_wiki_engine.validation import require_portable_relative_path

    for key in ("SRC_DIR", "WIKI_DIR"):
        root = env[key]
        if key == "SRC_DIR" and root == ".":
            continue
        require_portable_relative_path(root)
        _require(".git" not in root.lower().split("/") and "${{" not in root, "Unsafe root.")

    repo = _repository(env["GITHUB_REPOSITORY"])
    with Path(env["GITHUB_EVENT_PATH"]).open("rb") as stream:
        raw = stream.read(EVENT_BYTES + 1)
    _require(len(raw) <= EVENT_BYTES, "Event exceeds the accepted input size.")
    event = _event_document(raw)
    _require(
        env["GITHUB_SERVER_URL"] == "https://github.com"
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
        head_repo = _repository(pr["head"]["repo"]["full_name"])
        source_ref = pr["head"]["ref"]
        _require(isinstance(source_ref, str) and source_ref, "Invalid source branch.")
        kind = "pr" if head_repo == repo else "fork"
        if pr["draft"]:
            kind += "-draft"
        return Request(repo, policy_ref, _sha(pr["base"]["sha"]),
                       f"refs/pull/{number}/head", _sha(pr["head"]["sha"]), kind, head_repo, source_ref)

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
                   group["head_ref"], _sha(group["head_sha"]), "merge-group", repo, group["head_ref"])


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
    result = _run(
        ["/usr/bin/git", "-c", "core.hooksPath=/dev/null", "-c", "http.followRedirects=false", *args],
        cwd=directory, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, check=True, timeout=300 if args[0] == "fetch" else 30,
    )
    return result.stdout.decode("ascii").strip()


def _contains(directory: Path, commit: str, ancestor: str) -> bool:
    """A commit outside the fetched history is no ancestor either."""
    try:
        _git(directory, "merge-base", "--is-ancestor", ancestor, commit)
    except subprocess.CalledProcessError:
        return False
    return True


def _resolve(directory: Path, request: Request, token: str) -> dict[str, str]:
    _git(directory, "init", "--quiet", "--bare", "--template=")
    for ref in (request.policy_ref, request.head_ref):
        _git(directory, "check-ref-format", ref)
    if request.kind != "merge-group":
        _git(directory, "check-ref-format", "refs/heads/" + request.source_ref)
    # Fetch only from the event repository, including GitHub's numbered fork ref.
    _git(directory, "fetch", "--quiet", "--atomic", "--no-tags", "--no-recurse-submodules",
         "--no-write-fetch-head", "--no-auto-maintenance",
         f"https://github.com/{request.repository}.git",
         f"{request.policy_ref}:refs/drift/policy", f"{request.head_ref}:refs/drift/candidate",
         token=token)
    _require(_git(directory, "rev-parse", "--is-shallow-repository") == "false",
             "Full history is required.", "shallow-history")
    policy, head = (_sha(_git(directory, "rev-parse", "--verify", f"refs/drift/{ref}^{{commit}}"))
                    for ref in ("policy", "candidate"))
    _require(head == request.head_sha, "A newer revision has replaced this one. See its own run.", "revision-moved")
    bases = _git(directory, "merge-base", "--all", policy, head).splitlines()
    _require(len(bases) == 1, "A unique merge base is required.", "ambiguous-history")
    base = _sha(bases[0])
    _require(base != head, "The target branch already contains this change.", "already-merged")
    # GitHub keeps the base a pull request was opened with while the target moves
    # on. Take the policy from the target as fetched. The event can only show that
    # the target was rewritten, never select an older policy.
    if request.kind == "merge-group":
        # A group can wait behind another one. Its parent is the base of its own
        # changes, and supplies no policy before it reaches the target.
        _require(request.base_sha != head and _contains(directory, request.base_sha, policy)
                 and _contains(directory, head, request.base_sha),
                 "Queue commit does not integrate this base.", "invalid-integration")
        base = request.base_sha
    else:
        _require(_contains(directory, policy, request.base_sha),
                 "The target branch does not contain the event's base. Run again, or update the "
                 "pull request if that branch was rewritten.", "revision-moved")
    return {
        "base-sha": base, "head-sha": head, "policy-sha": policy,
        "head-tree": _sha(_git(directory, "rev-parse", "--verify", f"{head}^{{tree}}")),
        "policy-tree": _sha(_git(directory, "rev-parse", "--verify", f"{policy}^{{tree}}")),
    }


def child_environment(directory: Path) -> dict[str, str]:
    """Use a private HOME and never forward caller credentials, config or Python paths."""
    home = directory / "home"
    home.mkdir(exist_ok=True)
    return {
        "PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": str(home), "TMPDIR": str(directory),
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1",
        "GIT_ALLOW_PROTOCOL": "", "CI": "true", "PYTHONUTF8": "1", "PIP_CONFIG_FILE": os.devnull,
    }


def _install(directory: Path, env: dict[str, str], deadline: float) -> Path:
    venv = directory / ".venv"
    python = venv / "bin/python"
    commands = (
        [sys.executable, "-I", "-m", "venv", str(venv)],
        [str(python), "-I", "-m", "pip", "--isolated", "install", "--no-cache-dir", "--no-input",
         "--disable-pip-version-check", "--require-hashes", "--only-binary=:all:",
         "-r", str(PROVIDER / "release/build-requirements.txt"),
         "-r", str(PROVIDER / "integrations/wiki-integrity/requirements.txt")],
        [str(python), "-I", "-m", "pip", "--isolated", "install", "--no-cache-dir", "--no-input",
         "--disable-pip-version-check", "--no-deps", "--no-build-isolation", str(PROVIDER / "src"),
         str(PROVIDER)],
        [str(python), "-I", "-m", "pip", "--isolated", "check"],
    )
    for command in commands:
        remaining = deadline - monotonic()
        _require(remaining > 0, "The provider installation exceeded the job budget.", "provider-unavailable")
        _run(command, cwd=directory, env=env, stdin=subprocess.DEVNULL,
             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
             timeout=min(300, remaining))
    return python


def _outputs(values: dict[str, str]) -> None:
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8", newline="\n") as output:
        for key, value in values.items():
            print(f"{key}={value}", file=output)


def _read_bounded(path: Path, limit: int) -> str:
    _require(path.is_file() and not path.is_symlink(), "Invalid delivery evidence.", "invalid-report")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    _require(0 < len(raw) <= limit, "Invalid delivery evidence size.", "invalid-report")
    return raw.decode("utf-8")


def _delivery_receipt(directory: Path, status: int, output: Path, summary: Path) -> tuple[dict[str, str], str]:
    values = {}
    for line in _read_bounded(output, 16 * 1024).splitlines():
        key, separator, value = line.partition("=")
        _require(separator and key not in values, "Invalid delivery output.", "invalid-report")
        values[key] = value
    markdown = _read_bounded(summary, SUMMARY_BYTES)
    if status == 2 and values == INVALID_DELIVERY:
        return values, "# LLM Wiki drift\n\nDecision: incomplete. No valid bound report was produced.\n"

    required = {"decision", "exit-code", "decision-digest", "reason", "required-coverage-complete",
                "writer-disposition", "presentation-omitted", "report-path", *COUNT_OUTPUTS}
    codes = {"clean": "0", "drift": "1", "incomplete": "2"}
    decision = values.get("decision", "")
    incomplete = status == 2
    _require(set(values) == required and decision in codes and (decision == "incomplete") == incomplete
             and values["exit-code"] == codes[decision]
             and values["reason"] == ("required-evidence-incomplete" if incomplete else "verified")
             and values["required-coverage-complete"] == str(not incomplete).lower()
             and re.fullmatch(r"sha256:[0-9a-f]{64}", values["decision-digest"])
             and values["writer-disposition"] in {"not-evaluated", "skip", "eligible", "draft", "hold", "blocked"}
             and values["presentation-omitted"] in {"true", "false"}
             and all(re.fullmatch(r"[0-9]{1,16}", values[key]) for key in COUNT_OUTPUTS),
             "Invalid delivery outputs.", "invalid-report")

    report = Path(values["report-path"])
    root = directory.resolve()
    _require(report.parent.parent == root and report.parent.name.startswith("llm-wiki-drift-report-")
             and report.name == "drift-report.json" and not report.is_symlink() and report.is_file()
             and not report.parent.is_symlink() and list(report.parent.iterdir()) == [report]
             and 0 < report.stat().st_size <= REPORT_BYTES,
             "Invalid delivery artifact.", "invalid-report")
    document = _event_document(_read_bounded(report, REPORT_BYTES).encode("utf-8"))
    _require(document.get("decision") == decision and document.get("exit_code") == int(values["exit-code"])
             and document.get("decision_digest") == values["decision-digest"],
             "Delivery artifact disagrees with the verified decision.", "invalid-report")
    # Transfer the one checked report from private scratch. Nothing else can
    # supply a path for the upload step, even if delivery was interrupted.
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    destination = Path(tempfile.mkdtemp(prefix="llm-wiki-drift-report-", dir=runner)) / "drift-report.json"
    try:
        report.replace(destination)
    except BaseException:
        destination.parent.rmdir()
        raise
    values["report-path"] = str(destination)
    return values, markdown


def _analyze(directory: Path, request: Request, bindings: dict[str, str], deadline: float
             ) -> tuple[int, dict[str, str], str]:
    env = child_environment(directory)
    try:
        python = _install(directory, env, deadline)
    except (OSError, subprocess.SubprocessError) as exc:
        raise Incomplete("The pinned provider could not be installed.", "provider-unavailable") from exc
    options = {
        "repo": str(directory / "repository"), "base-sha": bindings["base-sha"],
        "head-sha": bindings["head-sha"], "policy-sha": bindings["policy-sha"],
        "src-dir": os.environ["SRC_DIR"], "wiki-dir": os.environ["WIKI_DIR"],
        "repository": request.repository, "base-ref": request.policy_ref,
        "head-repository": request.head_repository, "head-ref": request.source_ref,
        "event-kind": request.kind,
    }
    # Even delivery's runner destinations are private until its receipt passes.
    # The provider process itself never receives the event file or credentials.
    output = directory / "delivery-output"
    summary = directory / "delivery-summary"
    output.touch(exist_ok=False)
    summary.touch(exist_ok=False)
    env.update(GITHUB_OUTPUT=str(output), GITHUB_STEP_SUMMARY=str(summary), RUNNER_TEMP=str(directory))
    remaining = deadline - monotonic()
    _require(remaining > 10, "The analysis exceeded the job budget.", "analysis-unavailable")
    try:
        result = _run(
            [str(python), "-I", "-B", str(Path(__file__).with_name("deliver.py")),
             f"--deadline={deadline}", *(f"--{name}={value}" for name, value in options.items())],
            cwd=directory, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=remaining, check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise Incomplete("The read-only analysis could not finish.", "analysis-unavailable") from exc
    _require(result.returncode in (0, 2), "The read-only report could not be delivered.", "analysis-unavailable")
    _require(len(result.stdout) <= 256 * 1024, "Invalid delivery log size.", "invalid-report")
    logs = result.stdout.decode("utf-8")
    values, markdown = _delivery_receipt(directory, result.returncode, output, summary)
    if values == INVALID_DELIVERY:
        print("::error::LLM Wiki drift incomplete. No valid bound report was produced within the delivery budget.")
    else:
        print(logs, end="")
    return result.returncode, values, markdown


def main() -> int:
    token = os.environ.pop("FETCH_TOKEN", "")
    outputs = {}
    delivery = {}
    deadline = monotonic() + JOB_SECONDS
    try:
        request = _request()
        outputs["event-kind"] = request.kind
        with tempfile.TemporaryDirectory(dir=os.environ["RUNNER_TEMP"]) as scratch:
            repository = Path(scratch) / "repository"
            repository.mkdir()
            outputs.update(_resolve(repository, request, token))
            del token
            status, delivery, markdown = _analyze(Path(scratch), request, outputs, deadline)
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8", newline="\n") as summary:
            summary.write(markdown)
        _outputs({**delivery, **outputs})
        return status
    except Incomplete as exc:
        outputs["reason"] = exc.code
        reason = str(exc)
    except subprocess.SubprocessError:
        outputs["reason"] = "history-unavailable"
        reason = "Cannot verify Git history. Check access, revisions and ancestry."
    except (ImportError, KeyError, OSError, TypeError, ValueError, RecursionError):
        outputs["reason"] = "invalid-input"
        reason = "Cannot validate the provider, inputs or event."
    if delivery.get("report-path"):
        path = Path(delivery["report-path"])
        path.unlink(missing_ok=True)
        path.parent.rmdir()
    print(f"::error::LLM Wiki drift incomplete. {reason}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8", newline="\n") as output:
            output.write(f"# LLM Wiki drift\n\nDecision: incomplete. {reason}\n")
    _outputs({"decision": "incomplete", "required-coverage-complete": "false", "report-path": "", **outputs})
    return 2


if __name__ == "__main__":
    def cancelled(_signal, _frame):
        raise Incomplete("The drift job was cancelled.", "cancelled")

    signal.signal(signal.SIGTERM, cancelled)
    signal.signal(signal.SIGINT, cancelled)
    sys.exit(main())
