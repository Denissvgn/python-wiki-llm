"""Run the installed drift provider and deliver only its checked, redacted report."""

import argparse
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile
from time import monotonic


MAX_REPORT_BYTES = 16 * 1024 * 1024
MAX_TREE_BYTES = 16 * 1024 * 1024
SUMMARY_BYTES = 64 * 1024
# Reserve space for the actual GitHub artifact URL. It is returned only after
# the subsequent upload step, while the D10 renderer computes display counts here.
LINK_RESERVATION = ("reserved-artifact-link/" * 24) + "drift-report.json"
HELPER_BUDGET_SECONDS = 12 * 60
HELPERS = {
    "typescript": ("routine", {b"ts", b"tsx", b"js", b"jsx", b"mts", b"cts", b"mjs", b"cjs"}),
    "go": ("extractor-go", {b"go"}),
    "rust": ("extractor-rust", {b"rs"}),
    "haskell": ("extractor-haskell", {b"hs", b"lhs"}),
}
PROVIDER = Path(__file__).resolve().parents[3]


class DriftDeliveryError(Exception):
    """Fixed errors safe to report without exposing provider output or caller data."""


def _remaining(deadline: float) -> float:
    seconds = deadline - monotonic()
    if seconds <= 0:
        raise DriftDeliveryError("the analysis time budget was exhausted")
    return seconds


def _stop(process: subprocess.Popen) -> None:
    # The provider may have launched Git or a pinned helper. Stop the group.
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def _capture(command: list[str], *, cwd: Path, env: dict[str, str], deadline: float,
             limit: int) -> tuple[int, bytes]:
    """Bound the live bytes and time before allocating or decoding an envelope."""
    with subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          start_new_session=True) as process:
        try:
            data = bytearray()
            pipe = process.stdout
            if pipe is None:
                raise DriftDeliveryError("the provider output pipe is unavailable")
            with selectors.DefaultSelector() as selector:
                selector.register(pipe, selectors.EVENT_READ)
                while True:
                    if not selector.select(_remaining(deadline)):
                        raise DriftDeliveryError("the analysis time budget was exhausted")
                    block = os.read(pipe.fileno(), min(65536, limit + 1 - len(data)))
                    if not block:
                        break
                    data.extend(block)
                    if len(data) > limit:
                        raise DriftDeliveryError("the provider output exceeded its byte limit")
            return process.wait(timeout=_remaining(deadline)), bytes(data)
        except BaseException:
            _stop(process)
            raise


def _quiet(command: list[str], *, cwd: Path, env: dict[str, str], deadline: float) -> None:
    with subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                          start_new_session=True) as process:
        try:
            result = process.wait(timeout=_remaining(deadline))
        except BaseException:
            _stop(process)
            raise
        if result:
            raise DriftDeliveryError("trusted helper preparation failed")


def _helper_languages(binding: dict[str, str], repo: Path, env: dict[str, str],
                      deadline: float) -> list[str]:
    suffixes = set()
    for key in ("base_sha", "head_sha"):
        command = ["/usr/bin/git", "--literal-pathspecs", f"--git-dir={repo}", "ls-tree", "-r",
                   "--full-tree", "--name-only", "-z", binding[key]]
        if binding["src_dir"] != ".":
            command.extend(("--", binding["src_dir"]))
        code, raw = _capture(command, cwd=repo.parent, env=env, deadline=deadline, limit=MAX_TREE_BYTES)
        if code:
            raise DriftDeliveryError("cannot enumerate helper candidates")
        suffixes.update(path.rsplit(b".", 1)[-1].lower() for path in raw.split(b"\0") if b"." in path)
    # This is only a conservative provisioning hint. The analyzer makes the
    # actual source-selection decision for both endpoints and reports any gaps.
    return [language for language, (_, extensions) in HELPERS.items() if suffixes & extensions]


def _toolchain_paths(directory: Path, toolchain: Path, program_env: dict[str, str]) -> None:
    def within(value: str) -> Path:
        path = Path(value)
        if not path.is_absolute() or not path.resolve(strict=True).is_relative_to(toolchain.resolve()):
            raise DriftDeliveryError("unexpected toolchain path")
        return path

    paths = [str(within(path)) for path in (directory / "paths").read_text(encoding="utf-8").splitlines()]
    if not paths:
        raise DriftDeliveryError("missing toolchain path")
    values = {}
    for line in (directory / "env").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        if key not in ("LLM_WIKI_GO", "LLM_WIKI_GHC") or key in values:
            raise DriftDeliveryError("unexpected toolchain environment")
        values[key] = str(within(value))
    program_env.update(values)
    program_env["PATH"] = os.pathsep.join([*reversed(paths), program_env["PATH"]])


def _prepare_helpers(binding: dict[str, str], repo: Path, env: dict[str, str], deadline: float) -> Path:
    work = repo.parent
    cache = work / "helpers"
    cache.mkdir()
    source = work / "helper-preparation-source"
    source.mkdir()
    preparation_deadline = min(deadline - 60, monotonic() + HELPER_BUDGET_SECONDS)
    try:
        languages = _helper_languages(binding, repo, env, min(preparation_deadline, monotonic() + 30))
    except (OSError, DriftDeliveryError, subprocess.SubprocessError):
        print("Could not plan trusted extractor preparation. The provider will report missing evidence.")
        return cache
    for language in languages:
        try:
            setup = work / f"setup-{language}"
            setup.mkdir()
            (setup / "paths").touch()
            (setup / "env").touch()
            toolchain = setup / "toolchain"
            setup_env = {**env, "GITHUB_ACTIONS": "true", "RUNNER_TEMP": str(work),
                         "GITHUB_PATH": str(setup / "paths"), "GITHUB_ENV": str(setup / "env")}
            attempt_deadline = min(preparation_deadline, monotonic() + 300)
            _quiet(["/bin/bash", str(PROVIDER / ".github/scripts/setup-llm-wiki-ci-toolchains.sh"),
                    "--mode", HELPERS[language][0], "--install-root", str(toolchain),
                    "--python", sys.executable], cwd=work, env=setup_env, deadline=attempt_deadline)
            _toolchain_paths(setup, toolchain, env)
            _quiet([sys.executable, "-I", "-B", "-c",
                    "from llm_wiki_cli.services.helper_cache import ensure_helper; import sys; "
                    "ensure_helper(sys.argv[1], sys.argv[2], sys.argv[3])",
                    language, str(source), str(cache)], cwd=source, env=env, deadline=attempt_deadline)
        except (OSError, ValueError, DriftDeliveryError, subprocess.SubprocessError):
            # Preserve Python and other independently verifiable evidence. The
            # installed analyzer owns selection and missing-helper findings.
            print(f"Trusted {language} helper unavailable. The provider will report any required gap.")
    return cache


def _strict_json(raw: bytes) -> dict:
    def pairs(items):
        value = {}
        for key, child in items:
            if key in value:
                raise ValueError("duplicate JSON key")
            value[key] = child
        return value

    def constant(_):
        raise ValueError("non-standard JSON constant")

    if not raw or len(raw) > MAX_REPORT_BYTES:
        raise ValueError("invalid report size")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)


def _validate(document: dict, status: int, binding: dict[str, str]) -> None:
    from llm_wiki_cli.services.drift_action import delivery_id
    from llm_wiki_cli.services.drift_report import validate_drift_report

    validate_drift_report(document)
    comparison = document["comparison"]
    if (status not in (0, 1, 2) or status != document["exit_code"] or
            comparison["mode"] != "range" or comparison["base_sha"] != binding["base_sha"] or
            comparison["head_sha"] != binding["head_sha"] or comparison["source_root"] != binding["src_dir"] or
            comparison["wiki_root"] != binding["wiki_dir"] or
            document["runtime"].get("delivery_id") != delivery_id(**binding)):
        raise ValueError("drift report does not match the invocation")


def _outputs(document: dict) -> dict[str, str]:
    rules = document["rules"]
    gaps = [row for row in document["coverage"] if row["status"] in ("partial", "unavailable")]
    required = sum(rules[row["rule"]]["required"] for row in gaps)
    values = {
        "decision": document["decision"], "exit-code": str(document["exit_code"]),
        "decision-digest": document["decision_digest"],
        "reason": "required-evidence-incomplete" if document["exit_code"] == 2 else "verified",
        "required-coverage-complete": str(document["comparison"]["baseline"] == "verified" and not required).lower(),
        "required-coverage-gaps": str(required), "advisory-coverage-gaps": str(len(gaps) - required),
        "findings-count": str(len(document["findings"])),
        "writer-disposition": document["writer"]["disposition"],
        "annotations-omitted": str(document["display"]["drift-annotations"]["omitted"]),
        "presentation-omitted": str(any(count["omitted"] for count in document["display"].values())).lower(),
    }
    for kind in ("structural", "policy", "review", "base-debt"):
        values[f"{kind}-findings"] = str(sum(row["kind"] == kind for row in document["findings"]))
    return values


def _write_outputs(output: Path, values: dict[str, str]) -> None:
    # Only closed enums, generated counts/digests and our own report path reach GITHUB_OUTPUT.
    if any("\n" in value or "\r" in value for value in values.values()):
        raise ValueError("unsafe output value")
    with output.open("a", encoding="utf-8", newline="\n") as stream:
        for key, value in values.items():
            stream.write(f"{key}={value}\n")


def _safe_report(raw: bytes, status: int, binding: dict[str, str]):
    from llm_wiki_cli.services.drift_render import render_drift_reports

    document = _strict_json(raw)
    _validate(document, status, binding)
    rendered = render_drift_reports(document, json_report_path=LINK_RESERVATION)
    checked = _strict_json(rendered.json.encode("utf-8"))
    _validate(checked, status, binding)
    if (checked["decision_digest"] != document["decision_digest"] or rendered.exit_code != status or
            rendered.decision != checked["decision"] or len(rendered.markdown.encode("utf-8")) > SUMMARY_BYTES or
            checked["display"]["drift-annotations"]["emitted"] > 50):
        raise ValueError("inconsistent drift rendering")
    return checked, rendered


def _deliver(raw: bytes, status: int, binding: dict[str, str], *, runner: Path, output: Path,
             summary: Path) -> int:
    checked, rendered = _safe_report(raw, status, binding)
    runner = runner.resolve(strict=True)
    if any(char in "*?[]{}!\\" or ord(char) < 32 for char in runner.as_posix()):
        raise ValueError("unsafe runner path for artifact upload")
    # Nothing from the provider can supply a file path for upload. A unique
    # private directory contains precisely the validated, re-rendered report.
    directory = Path(tempfile.mkdtemp(prefix="llm-wiki-drift-report-", dir=runner))
    path = directory / "drift-report.json"
    try:
        with path.open("xb") as stream:
            stream.write(rendered.json.encode("utf-8"))
        with summary.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(rendered.markdown.replace(f"[Full drift JSON](./{LINK_RESERVATION}).",
                                                   "Artifact: llm-wiki-drift-report."))
        print(rendered.annotations.replace(f"Full drift JSON: ./{LINK_RESERVATION}",
                                           "Artifact: llm-wiki-drift-report."), end="")
        values = {**_outputs(checked), "report-path": str(path)}
        _write_outputs(output, values)
    except BaseException:
        path.unlink(missing_ok=True)
        directory.rmdir()
        raise
    # Valid drift is advisory; incomplete required evidence is a failed check.
    return 2 if status == 2 else 0


def _installed_provider() -> None:
    import llm_wiki_cli
    import llm_wiki_engine

    installed = Path(sys.prefix).resolve()
    if sys.prefix == sys.base_prefix or not all(
            module.__file__ is not None and Path(module.__file__).resolve().is_relative_to(installed)
            for module in (llm_wiki_cli, llm_wiki_engine)):
        raise DriftDeliveryError("installed provider provenance could not be verified")


def main() -> int:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repo", "base-sha", "head-sha", "policy-sha", "src-dir", "wiki-dir", "repository", "base-ref",
                 "head-repository", "head-ref", "event-kind"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--deadline", type=float, required=True)
    arguments = vars(parser.parse_args())
    repo = Path(arguments.pop("repo"))
    deadline = arguments.pop("deadline") - 10  # Allow the outer binder to report a timeout.
    output = Path(os.environ["GITHUB_OUTPUT"])
    summary = Path(os.environ["GITHUB_STEP_SUMMARY"])
    runner = Path(os.environ["RUNNER_TEMP"])
    env = {key: os.environ[key] for key in (
        "PATH", "HOME", "TMPDIR", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL", "GIT_NO_REPLACE_OBJECTS",
        "GIT_TERMINAL_PROMPT", "GIT_NO_LAZY_FETCH", "GIT_ALLOW_PROTOCOL", "CI", "PYTHONUTF8",
        "PIP_CONFIG_FILE",
    ) if key in os.environ}
    try:
        _installed_provider()
        cache = _prepare_helpers(arguments, repo, env, deadline)
        command = [sys.executable, "-I", "-B", "-m", "llm_wiki_cli.services.drift_action", f"--repo={repo}",
                   f"--helper-cache-dir={cache}", *(f"--{name.replace('_', '-')}={value}"
                                                      for name, value in arguments.items())]
        status, raw = _capture(command, cwd=repo.parent, env=env, deadline=deadline, limit=MAX_REPORT_BYTES)
        return _deliver(raw, status, arguments, runner=runner, output=output, summary=summary)
    except (DriftDeliveryError, ImportError, OSError, ValueError, TypeError, KeyError, RecursionError,
            subprocess.SubprocessError):
        # Never print arbitrary provider stderr, exception text, or a rejected document.
        print("::error::LLM Wiki drift incomplete. No valid bound report was produced within the delivery budget.")
        with summary.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write("# LLM Wiki drift\n\nDecision: incomplete. No valid bound report was produced.\n")
        _write_outputs(output, {"decision": "incomplete", "reason": "invalid-report",
                                "required-coverage-complete": "false", "report-path": ""})
        return 2


if __name__ == "__main__":
    def cancelled(_signal, _frame):
        raise DriftDeliveryError("the drift job was cancelled")

    signal.signal(signal.SIGTERM, cancelled)
    signal.signal(signal.SIGINT, cancelled)
    sys.exit(main())
