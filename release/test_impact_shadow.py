"""Record Python test execution and evaluate advisory selections without changing CI."""

from __future__ import annotations

import argparse
import ast
from bisect import bisect_left
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import hashlib
import importlib.metadata
import inspect
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import types
from typing import Any, Sequence
import xml.etree.ElementTree as ET

if __package__:
    from . import pr_ci as ci
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import pr_ci as ci

SCHEMA = "agent-wiki-test-impact/v1"
RUNTIMES = ("dev", "dev,tokens", "dev,mcp,tokens")
MAX_AGE = 7 * 24 * 3600
MAX_BASE_COMMITS = 20
MAX_SOURCE_CHANGES = 32
TEST_FILE = re.compile(r"tests/(?:[A-Za-z0-9_-]+/)*test_[A-Za-z0-9_]+\.py\Z")
PROCESS_EVENTS = frozenset(
    {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.fork"}
)
MAIN_MODULES = ("src/llm_wiki_cli/", "src/llm_wiki_engine/")


def functions(raw: bytes) -> tuple[str, dict[str, tuple[str, int, int]]]:
    """Describe definition boundaries independently of positions and function bodies."""
    result: dict[str, tuple[str, int, int]] = {}

    class Inventory(ast.NodeTransformer):
        prefix: tuple[str, ...] = ()

        def visit_ClassDef(self, node):
            previous = self.prefix
            self.prefix = (*previous, node.name)
            self.generic_visit(node)
            self.prefix = previous
            return node

        def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef):
            previous = self.prefix
            self.prefix = (*previous, node.name)
            key = ".".join(self.prefix)
            if key in result:
                raise ValueError(f"duplicate function definition {key}")
            result[key] = (
                ast.dump(ast.Module(body=node.body, type_ignores=[])),
                node.body[0].lineno,
                node.end_lineno or node.lineno,
            )
            self.generic_visit(node)
            self.prefix = previous
            node.body = [ast.Pass()]
            return node

        visit_AsyncFunctionDef = visit_FunctionDef

    tree = Inventory().visit(ast.parse(raw))
    return ast.dump(tree), result


def code_file(path: str) -> bool:
    return path.startswith(MAIN_MODULES) and path.endswith(".py")


def document_path(path: str) -> bool:
    return path == "CHANGELOG.md" or path.startswith("docs/")


def read_blob(root: Path, revision: str, path: str) -> bytes:
    return ci.git(root, "show", f"{revision}:{ci.safe_path(path)}")


def recorder_environment() -> dict:
    versions = {}
    for package in (
        "coverage",
        "pytest",
        "agent-wiki-cli",
        "llm-wiki-engine",
        "mcp",
        "tokenizers",
        "PyYAML",
    ):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            pass
    return {
        "platform": sys.platform,
        "machine": platform.machine(),
        "python": platform.python_version(),
        "packages": versions,
    }


OPAQUE_STOP = 78
BUDGET_STOP = 79
DISCOVERY_BUDGET = 30
# Unknown program names and arguments are deliberately omitted from the map.
PROGRAM_FAMILIES = {
    "git",
    "node",
    "npm",
    "bash",
    "sh",
    "go",
    "cargo",
    "rustc",
    "ghc",
    "docker",
    "llm-wiki",
}


def process_family(event: str, args: tuple) -> str:
    if event not in {"subprocess.Popen", "os.posix_spawn", "os.exec"} or not args:
        return "unknown"
    program = args[0]
    if program is None and len(args) > 1:
        # Windows reports no executable unless the caller names one, and its
        # arguments are already one command line. Read only the program token.
        command = args[1]
        if isinstance(command, str):
            token = re.match(r'\s*(?:"([^"]+)"|(\S+))', command)
            program = token and re.split(r"[\\/]", token[1] or token[2])[-1]
        elif isinstance(command, (list, tuple)) and command:
            program = command[0]
    if not isinstance(program, (str, bytes)):
        return "unknown"
    name = os.path.basename(os.fsdecode(program)).lower().removesuffix(".exe")
    if re.fullmatch(r"python(?:[0-9]+(?:\.[0-9]+)*)?", name):
        return "python"
    return name if name in PROGRAM_FAMILIES else "other"


def _custom_git_environment(environment=None, *, probe=False) -> bool:
    for key, value in (os.environ if environment is None else environment).items():
        if probe and (key, value) in {
            ("GIT_CONFIG_NOSYSTEM", "1"),
            ("GIT_CONFIG_GLOBAL", os.devnull),
            ("GIT_OPTIONAL_LOCKS", "0"),
        }:
            continue
        if key in {"GIT_PAGER", "GIT_TERMINAL_PROMPT"}:
            continue
        # setup-python supplies its interpreter's library directory. Git's
        # own environment below always omits it, including for the probe.
        if key == "LD_LIBRARY_PATH" and value == str(Path(sys.base_prefix) / "lib"):
            continue
        if key.startswith(("LD_", "GIT_")):
            return True
    return False


def _git_defaults(root: Path) -> str:
    """Read only initialization options. Refuse configurations the fixture cannot mirror."""
    if sys.platform != "linux" or Path(shutil.which("git") or "").resolve() != Path(
        "/usr/bin/git"
    ):
        return ""
    if _custom_git_environment():
        return ""
    result = subprocess.run(
        [
            "/usr/bin/git",
            "--no-pager",
            "config",
            "--null",
            "--get-regexp",
            r"^(init\.|extensions\.|core\.(sharedrepository|hookspath|prefersymlinkrefs)$)",
        ],
        cwd=root,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        env={k: v for k, v in os.environ.items() if not k.startswith("LD_")},
        timeout=5,
    )
    if result.returncode == 1 and not result.stdout:
        return "default"
    if result.returncode != 0:
        return ""
    branch = "default"
    for item in result.stdout.rstrip(b"\0").split(b"\0"):
        key, _, value = item.partition(b"\n")
        if key != b"init.defaultbranch" or not re.fullmatch(
            rb"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", value
        ):
            return ""
        branch = "branch:" + value.decode("ascii")
    return branch


# Only this reviewed generator gets a private subprocess binding. Fixture edits
# require review before its operations can contribute complete trace evidence.
TMP_PROJECT_SHA256 = "a13152b356140a423e905abfe9d90c887f7ab8bc2f8b3324381d5159f2c34281"


# Fingerprints of relative filenames and file contents from Ubuntu's Git
# 2.43.0 and git-core PPA 2.56.1 packages. Hosted images chmod /usr/share;
# even stock templates must be verified and privately staged before use.
STOCK_GIT_TEMPLATES = {
    "9753bd49ac50f91f05bf5e4f75b72fe2bd8c101928528cf49d1d0a8e118bcdd0",
    "79daee794d32f250a6e378842fc09cbf59a1fc96d00675c5f1cbeb93a55e482b",
}


def _stock_git_templates(source: Path) -> dict[str, tuple[bytes, int]] | None:
    """Snapshot only the reviewed inactive template data, preserving Git's execute bit."""
    if not hasattr(os, "O_NOFOLLOW"):
        return None
    entries: dict[str, tuple[bytes, int]] = {}
    directories = [source]
    try:
        if source.resolve(strict=True) != source:
            return None
        while directories:
            for item in directories.pop().iterdir():
                name = item.relative_to(source).as_posix()
                mode = item.lstat().st_mode
                if name in {"branches", "hooks", "info"} and stat.S_ISDIR(mode):
                    entries[name] = (b"", 0)
                    directories.append(item)
                    continue
                if (
                    len(entries) >= 32
                    or not stat.S_ISREG(mode)
                    or not (
                        name in {"description", "info/exclude"}
                        or (
                            item.parent == source / "hooks" and item.suffix == ".sample"
                        )
                    )
                ):
                    return None
                fd = os.open(item, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(fd, "rb") as stream:
                    mode = os.fstat(stream.fileno()).st_mode
                    if not stat.S_ISREG(mode):
                        return None
                    data = stream.read(32769)
                if len(data) > 32768:
                    return None
                entries[name] = (data, 0o755 if mode & 0o111 else 0o644)
    except (OSError, RuntimeError):
        return None
    manifest = hashlib.sha256()
    for name, (data, mode) in sorted(entries.items()):
        if mode:
            manifest.update(os.fsencode(name) + b"\0" + hashlib.sha256(data).digest())
    return entries if manifest.hexdigest() in STOCK_GIT_TEMPLATES else None


class FixtureGit:
    """Permit single, recorder-issued Git processes during tmp_project setup."""

    def __init__(self, root: Path, defaults: str):
        self.root = root
        self.scratch = Path(tempfile.gettempdir()).resolve()
        self.defaults = defaults
        self.home = (os.environ.get("HOME"), os.environ.get("XDG_CONFIG_HOME"))
        self.pending = threading.local()
        self.completed: Counter[str] = Counter()
        self.runner = subprocess.run
        self.popen = subprocess.Popen
        self.git = Path("/usr/bin/git")
        self.identity = None
        self.templates = None
        if (
            defaults
            and sys.platform == "linux"
            and self.git.is_file()
            and self.scratch.name.startswith("test-impact-")
            and self.scratch.stat().st_uid == os.getuid()
            and stat.S_IMODE(self.scratch.stat().st_mode) == 0o700
        ):
            chain = (self.git, *self.git.parents)
            if all(
                not p.is_symlink()
                and p.stat().st_uid == 0
                and not p.stat().st_mode & 0o022
                for p in chain
            ):
                self.templates = _stock_git_templates(
                    Path("/usr/share/git-core/templates")
                )
                self.identity = ci.digest(self.git.read_bytes())

    def launch(self, command, project, env):
        self.pending.event = (str(self.git), command.copy(), str(project), env.copy())
        try:
            result = subprocess.run(
                command,
                cwd=str(project),
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=True,
            )
            if self.pending.event is not None:
                raise RuntimeError("Missing fixture Git audit event")
            return result
        finally:
            self.pending.event = None

    def accepts(self, event: str, args: tuple) -> bool:
        expected = getattr(self.pending, "event", None)
        if expected is None or event != "subprocess.Popen" or args != expected:
            return False
        self.pending.event = None
        return True

    def fixture(self, function, project: Path):
        """Give only this fixture generator its own subprocess binding."""
        templates = self.templates
        if (
            templates is None
            or not self.identity
            or function.__name__ != "tmp_project"
            or Path(function.__code__.co_filename).resolve()
            != self.root / "tests/conftest.py"
            or function.__globals__.get("subprocess") is not subprocess
            or ci.digest(inspect.getsource(function).encode()) != TMP_PROJECT_SHA256
            or project.resolve() != project
            or not project.is_relative_to(self.scratch)
            or project.is_relative_to(self.root)
        ):
            return function

        expected = (
            (["git", "init", str(project)], "init"),
            (
                ["git", "-C", str(project), "config", "user.email", "test@test.com"],
                "email",
            ),
            (["git", "-C", str(project), "config", "user.name", "Test"], "name"),
        )
        step = 0
        config = project / ".git/config"
        config_bytes = None
        # Invoke Git builtins in the private fixture directory with explicit
        # configuration, template, hooks and executable. Inherited Git and
        # loader overrides never enter an admitted child.
        env = {
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C",
            "HOME": str(self.scratch),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_ATTR_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_DIR": str(project / ".git"),
            "GIT_WORK_TREE": str(project),
        }

        def run(*args, **kwargs):
            nonlocal step, config_bytes
            # Nonmatching calls go through the normal opaque-process path.
            if (
                subprocess.run is not self.runner
                or subprocess.Popen is not self.popen
                or step >= len(expected)
                or args != (expected[step][0],)
                or kwargs != {"capture_output": True, "check": True}
                or project.resolve() != project
                or Path.cwd() != self.root
                or self.home
                != (os.environ.get("HOME"), os.environ.get("XDG_CONFIG_HOME"))
                or Path(shutil.which("git") or "").resolve() != self.git
                or _custom_git_environment()
            ):
                return subprocess.run(*args, **kwargs)
            _, operation = expected[step]
            command = [
                str(self.git),
                "--no-pager",
                "-c",
                f"core.hooksPath={os.devnull}",
            ]
            if step == 0:
                if not project.is_dir() or any(project.iterdir()):
                    return subprocess.run(*args, **kwargs)
                # Git never opens the shared template directory. Recreate the
                # reviewed bytes in a fresh private directory for this one init.
                with tempfile.TemporaryDirectory(dir=self.scratch) as private:
                    for name, (data, mode) in sorted(templates.items()):
                        target = Path(private) / name
                        if mode:
                            target.write_bytes(data)
                            target.chmod(mode)
                        else:
                            target.mkdir()
                    command.extend(["init", f"--template={private}"])
                    if self.defaults.startswith("branch:"):
                        command.append(
                            "--initial-branch=" + self.defaults.removeprefix("branch:")
                        )
                    command.append(str(project))
                    result = self.launch(command, project, env)
            else:
                if (
                    config.resolve() != config
                    or not config.is_file()
                    or config.stat().st_nlink != 1
                    or config.read_bytes() != config_bytes
                ):
                    return subprocess.run(*args, **kwargs)
                command.extend(
                    ["config", "--no-includes", "--file", str(config), *args[0][-2:]]
                )
                result = self.launch(command, project, env)
            config_bytes = config.read_bytes()
            self.completed[operation] += 1
            step += 1
            return result

        return types.FunctionType(
            function.__code__,
            {**function.__globals__, "subprocess": types.SimpleNamespace(run=run)},
            function.__name__,
            function.__defaults__,
            function.__closure__,
        )


# Pin the function bodies, including the transparent Host.run forwarding frame.
# Resolve code from source without importing product modules before coverage starts.
DISCOVERY_CALLERS = {
    "_run_git_result": (
        "llm_wiki_engine/knowledge_envelope.py",
        "501161b6122288aa2c92f2ff0666d851074d71940b9cd426312eb95eccad5bc2",
        ("--is-inside-work-tree",),
    ),
    "_git_changed_files": (
        "llm_wiki_cli/services/extraction_service.py",
        "d44c2925b802d453e1246d0364660c7636d48da009539bb4d48cfb33ba0845cb",
        ("--show-toplevel",),
    ),
    "_git_identity.<locals>.git": (
        "llm_wiki_cli/services/context_session.py",
        "cc020b9d1f4fea52c357bdd7ce05ab6b11977b4adccd78dd4c4795e30ef829fb",
        ("--absolute-git-dir", "--git-path", "index"),
    ),
    "source_identity": (
        "llm_wiki_cli/services/documentation_run/refresh.py",
        "ef2c78512b7ef20a52a07c924a7b9e667e8bac736b790b2c798b1d4713ac25dd",
        ("HEAD",),
    ),
}
HOST_RUN = (
    "llm_wiki_engine/host.py",
    "c79422616d53f2e45c314608181b31051dcc120f8fa092f099d080b3de500621",
)


@lru_cache(maxsize=8)
def _reviewed_code(path: Path, name: str, digest: str) -> types.CodeType | None:
    try:
        code = compile(path.read_bytes(), str(path), "exec", dont_inherit=True)
        for part in name.replace(".<locals>", "").split("."):
            code = next(
                child
                for child in code.co_consts
                if isinstance(child, types.CodeType) and child.co_name == part
            )
        if ci.digest(inspect.getsource(code).encode()) == digest:
            return code
    except (OSError, StopIteration, SyntaxError, TypeError):
        pass
    return None


def _private_nonrepository(target: Path, scratch: Path, root: Path) -> bool:
    try:
        if (
            not target.is_relative_to(scratch)
            or target.is_relative_to(root)
            or target.resolve(strict=True) != target
            or not target.is_dir()
        ):
            return False
        # lstat also detects dangling gitfiles. Fail closed on unreadable ancestors.
        for directory in (target, *target.parents):
            for marker in (".git", "HEAD"):
                try:
                    (directory / marker).lstat()
                except FileNotFoundError:
                    continue
                return False
        return True
    except (OSError, RuntimeError):
        return False


class GitDiscovery:
    """Verify real negative results only for the four reviewed product calls."""

    def __init__(self, fixture_git: FixtureGit, opaque, first_permit):
        self.first_permit = first_permit
        self.git = fixture_git
        self.original_run = subprocess.run
        self.opaque = opaque
        self.started = 0
        self.completed: Counter[str] = Counter()
        self.lock = threading.Lock()

    def matches(self, frame, path, digest):
        code = frame.f_code
        source = self.git.root / "src" / path
        return code.co_filename == str(source) and code == _reviewed_code(
            source, code.co_qualname, digest
        )

    def caller(self, frame):
        through_host = frame.f_code.co_qualname == "Host.run"
        if through_host:
            if not self.matches(frame, *HOST_RUN):
                return None
            frame = frame.f_back
        name = frame.f_code.co_qualname
        entry = DISCOVERY_CALLERS.get(name)
        if entry is None or through_host != (name != "source_identity"):
            return None
        return name if self.matches(frame, entry[0], entry[1]) else None

    def run(self, *args, **options):
        if (
            len(args) != 1
            or type(args[0]) is not list
            or args[0][:1] != ["git"]
            or subprocess.Popen is not self.git.popen
            or not self.git.identity
        ):
            return self.original_run(*args, **options)
        caller = self.caller(sys._getframe(1))
        if caller is None:
            return self.original_run(*args, **options)
        command = args[0]
        query = ["rev-parse", *DISCOVERY_CALLERS[caller][2]]
        cwd = Path.cwd() / options.get("cwd", ".")
        if caller == "_git_changed_files" and command == ["git", *query]:
            target = cwd
        elif (
            command[:2] == ["git", "-C"]
            and command[3:] == query
            and isinstance(command[2], str)
        ):
            target = cwd / command[2]
        else:
            return self.original_run(*args, **options)

        # The reviewed frames own stdin, capture, timeout and check semantics.
        # Reject additions to the call contract and Git/loader redirections.
        env = dict(options.get("env", os.environ))
        if (
            shutil.which("git", path=env.get("PATH", os.defpath)) != str(self.git.git)
            or _custom_git_environment()
            or _custom_git_environment(env, probe=True)
            or not _private_nonrepository(target, self.git.scratch, self.git.root)
        ):
            return self.original_run(*args, **options)
        env.pop("LD_LIBRARY_PATH", None)
        actual = {
            **options,
            "executable": str(self.git.git),
            "env": env,
            "cwd": str(cwd),
        }
        permit = (str(self.git.git), list(command), str(cwd), env.copy())
        with self.lock:
            if not self.started:
                self.first_permit()
            self.started += 1
        self.git.pending.event = permit
        verified = False
        try:
            try:
                result = self.original_run(command, **actual)
            except subprocess.CalledProcessError as exc:
                verified = self.negative(exc)
                raise
            else:
                verified = self.negative(result)
                return result
        finally:
            consumed = self.git.pending.event is None
            self.git.pending.event = None
            if verified and consumed:
                with self.lock:
                    self.completed[caller] += 1
            else:
                self.opaque("subprocess.Popen", permit)

    @staticmethod
    def negative(result):
        expected = (
            b"fatal: not a git repository (or any of the parent directories): .git\n"
        )
        return (
            result.returncode == 128
            and result.stdout in (b"", "")
            and result.stderr in (expected, expected.decode("ascii"))
        )


def record_worker(
    root: Path,
    path: str,
    output: Path,
    *,
    control: bool = False,
    git_defaults: str = "",
    worker_start: float | None = None,
) -> None:
    """Measure one test module in its own interpreter, including collection."""
    import coverage
    import pytest

    launch = time.monotonic() if worker_start is None else worker_start
    first_discovery = None

    def first_permit():
        nonlocal first_discovery
        first_discovery = time.monotonic() - launch
        if not control and worker_start is not None:
            # Publish once and atomically, before launching the verified child.
            marker = output.with_suffix(".admission")
            temp = marker.with_suffix(".tmp")
            try:
                temp.write_text(str(first_discovery), encoding="ascii")
                temp.replace(marker)
            except OSError:
                # Product callers can catch I/O errors as an ordinary non-repository
                # result. A failed notification cannot supply complete evidence.
                os._exit(1)
            if time.monotonic() - launch >= DISCOVERY_BUDGET:
                os._exit(BUDGET_STOP)

    fixture_git = FixtureGit(root, git_defaults)

    class Observer:
        outcomes: dict[str, str] = {}
        collected: set[str] = set()
        first_process: dict | None = None
        phase = "startup"
        collection_done: float | None = None
        counts: Counter[str] = Counter()
        lock = threading.Lock()
        documents: set[str] = set()

        def audit(self, event, args):
            if event in PROCESS_EVENTS:
                if fixture_git.accepts(event, args):
                    return
                self.opaque(event, args)
            elif event == "open" and isinstance(args[0], str):
                path = os.path.abspath(args[0])
                prefix = str(root) + os.sep
                if path.startswith(prefix):
                    relative = Path(path[len(prefix) :]).as_posix()
                    if document_path(relative):
                        self.documents.add(relative)

        def opaque(self, event, args):
            with self.lock:
                if self.first_process is None:
                    self.first_process = {
                        "event": event,
                        "family": process_family(event, args),
                        "phase": self.phase,
                        "seconds": round(time.monotonic() - started, 3),
                    }
                if not control:
                    # Stop at the first unverified process. Never unwind through pytest,
                    # which could catch an exception and continue running the file.
                    ci.write_json(
                        output,
                        {
                            "status": "subprocess",
                            "seconds": None,
                            "files": {},
                            "documents": [],
                            "collected": len(self.collected),
                            "early_stopped": True,
                            "diagnostics": {
                                **self.diagnostics(),
                                "loaded_product_modules": sum(
                                    name.partition(".")[0]
                                    in {"llm_wiki_cli", "llm_wiki_engine"}
                                    for name in tuple(sys.modules)
                                ),
                            },
                        },
                    )
                    os._exit(OPAQUE_STOP)

        def diagnostics(self):
            return {
                "first_process": self.first_process,
                "verified_fixture_git": dict(fixture_git.completed),
                "verified_git_discovery": dict(discovery.completed),
                "git_discovery_started": discovery.started,
                "first_git_discovery_seconds": first_discovery,
                "git_sha256": fixture_git.identity
                if fixture_git.completed or discovery.started
                else None,
                "phase_outcomes": dict(self.counts),
                "reported_cases": len(self.outcomes),
                "full_control": control,
                "document_paths_observed": len(self.documents),
                "collection_finished_seconds": self.collection_done,
                "elapsed_seconds": round(time.monotonic() - started, 3),
            }

        @pytest.hookimpl(hookwrapper=True)
        def pytest_fixture_setup(self, fixturedef, request):
            original = fixturedef.func
            if (
                fixturedef.argname == "tmp_project"
                and "tmp_path" in fixturedef.argnames
            ):
                project = request.getfixturevalue("tmp_path") / "project"
                fixturedef.func = fixture_git.fixture(original, project)
            try:
                yield
            finally:
                fixturedef.func = original

        @pytest.hookimpl(tryfirst=True)
        def pytest_collection(self, session):
            self.phase = "collection"

        @pytest.hookimpl(tryfirst=True)
        def pytest_runtest_setup(self, item):
            self.phase = "setup"

        @pytest.hookimpl(tryfirst=True)
        def pytest_runtest_call(self, item):
            self.phase = "call"

        @pytest.hookimpl(tryfirst=True)
        def pytest_runtest_teardown(self, item):
            self.phase = "teardown"

        def pytest_sessionfinish(self, session):
            self.phase = "session-finish"

        def pytest_collection_finish(self, session):
            self.collected = {item.nodeid for item in session.items}
            self.collection_done = round(time.monotonic() - started, 3)

        def pytest_runtest_logreport(self, report):
            self.counts[f"{report.when}.{report.outcome}"] += 1
            if report.outcome != "passed" or report.when == "call":
                self.outcomes[report.nodeid] = report.outcome

    observer = Observer()
    discovery = GitDiscovery(fixture_git, observer.opaque, first_permit)
    trace = coverage.Coverage(
        data_file=None,
        config_file=False,
        include=[str(root / prefix / "*") for prefix in MAIN_MODULES],
    )
    started = time.monotonic()
    sys.addaudithook(observer.audit)
    trace.start()
    if fixture_git.identity:
        subprocess.run = discovery.run
        fixture_git.runner = subprocess.run
    try:
        result = pytest.main(
            [
                path,
                "-q",
                "-p",
                "no:cacheprovider",
                "--strict-config",
                "--strict-markers",
                "-W",
                "error",
                "-o",
                "xfail_strict=true",
            ],
            plugins=[observer],
        )
    finally:
        subprocess.run = discovery.original_run
        trace.stop()
    data = trace.get_data()
    files: dict[str, list[int]] = {}
    for name in data.measured_files():
        source = Path(name).resolve()
        if source.is_relative_to(root):
            files[source.relative_to(root).as_posix()] = sorted(data.lines(name) or [])
    foreign_package = any(
        (filename := getattr(module, "__file__", None)) is not None
        and not Path(filename).resolve().is_relative_to(root / "src")
        for name, module in tuple(sys.modules.items())
        if name in {"llm_wiki_cli", "llm_wiki_engine"}
        or name.startswith(("llm_wiki_cli.", "llm_wiki_engine."))
    )
    complete = bool(
        not foreign_package
        and result == 0
        and observer.collected
        and observer.collected == observer.outcomes.keys()
        and all(status == "passed" for status in observer.outcomes.values())
        and discovery.started == sum(discovery.completed.values())
        and observer.first_process is None
        and files
    )
    ci.write_json(
        output,
        {
            "status": "complete"
            if complete
            else "subprocess"
            if observer.first_process is not None
            else "incomplete",
            "seconds": round(time.monotonic() - started, 3),
            "collected": len(observer.collected),
            "early_stopped": False,
            "diagnostics": {
                **observer.diagnostics(),
                "pytest_exit": int(result),
                "foreign_package": foreign_package,
                "product_files": len(files),
                "collection_matches": observer.collected == observer.outcomes.keys(),
                "collected_any": bool(observer.collected),
            },
            "files": files if complete else {},
            "documents": sorted(observer.documents) if complete else [],
        },
    )


def wait_for_file(
    process, marker: Path, started: float, timeout: int, control: bool
) -> int:
    """Enforce file age only once discovery is admitted, including a stalled child."""
    hard_deadline = started + timeout
    budget_deadline = started + DISCOVERY_BUDGET
    while True:
        now = time.monotonic()
        if now >= hard_deadline:
            raise subprocess.TimeoutExpired(process.args, timeout)
        if control or sys.platform != "linux":
            wait = hard_deadline - now
        elif now < budget_deadline:
            wait = min(budget_deadline, hard_deadline) - now
        elif marker.exists():
            return BUDGET_STOP
        else:
            # A late first admission also exits synchronously in the worker.
            wait = min(0.25, hard_deadline - now)
        try:
            status = process.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            continue
        if not control and time.monotonic() >= budget_deadline and marker.exists():
            return BUDGET_STOP
        return status


def stop_file(process):
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
    except ProcessLookupError:
        pass
    process.wait()


def record(
    root: Path,
    output: Path,
    profile: str,
    paths: Sequence[str],
    jobs: int,
    timeout: int,
) -> dict:
    revision = ci.git(root, "rev-parse", "HEAD").decode().strip()
    ci.require(
        not ci.git(root, "status", "--porcelain", "--untracked-files=no").strip(),
        "recording requires clean tracked inputs",
    )
    catalog = ci.tree(root, revision)
    tests = sorted(
        set(paths)
        if paths
        else {
            p
            for p in catalog
            if TEST_FILE.fullmatch(p) and not p.startswith("tests/fixtures/")
        }
    )
    ci.require(
        bool(tests) and 1 <= jobs <= 8 and 1 <= timeout <= 3600,
        "invalid recording size, jobs or timeout",
    )
    ci.require(
        all(path in catalog and TEST_FILE.fullmatch(path) for path in tests),
        "recording requires tracked test files",
    )
    output.mkdir(parents=True, exist_ok=False)
    profile_data = recorder_environment()
    started = time.monotonic()
    env = {
        key: value
        for key, value in os.environ.items()
        if key
        not in {
            "PYTHONPATH",
            "PYTEST_ADDOPTS",
            "GITHUB_TOKEN",
            "GH_TOKEN",
            "COVERAGE_PROCESS_START",
            "COVERAGE_FILE",
            "COVERAGE_RCFILE",
        }
    }
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    try:
        git_defaults = _git_defaults(root)
    except (OSError, subprocess.SubprocessError):
        git_defaults = ""

    def run_file(item: tuple[int, str]):
        index, path = item
        raw = output / f"{index}.json"
        # A rotating, reproducible 1/32 full-run sample provides timing and
        # rejection controls without using partial durations as test weights.
        control = int(ci.digest(f"{revision}:{path}".encode())[:8], 16) % 32 == 0
        worker_started = time.monotonic()
        with tempfile.TemporaryDirectory(prefix="test-impact-") as scratch:
            environment = {**env, "TMPDIR": scratch, "TEMP": scratch, "TMP": scratch}
            with (output / f"{index}.log").open("wb") as log:
                with subprocess.Popen(
                    [
                        sys.executable,
                        "-B",
                        "-I",
                        __file__,
                        "worker",
                        str(root),
                        path,
                        str(raw),
                        "--worker-start",
                        str(worker_started),
                        *(["--control"] if control else []),
                        *(["--git-defaults", git_defaults] if git_defaults else []),
                    ],
                    cwd=root,
                    env=environment,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    start_new_session=os.name == "posix",
                ) as process:
                    marker = raw.with_suffix(".admission")
                    try:
                        status = wait_for_file(
                            process, marker, worker_started, timeout, control
                        )
                    except subprocess.TimeoutExpired:
                        stop_file(process)
                        return {"status": "timeout", "seconds": timeout, "files": {}}
                    if status in {OPAQUE_STOP, BUDGET_STOP}:
                        stop_file(process)
                    if status == BUDGET_STOP and not control and marker.is_file():
                        elapsed = round(time.monotonic() - worker_started, 3)
                        return {
                            "status": "budget-exhausted",
                            "seconds": None,
                            "files": {},
                            "documents": [],
                            "early_stopped": True,
                            "worker_wall_seconds": elapsed,
                            "diagnostics": {
                                "full_control": False,
                                "first_git_discovery_seconds": float(
                                    marker.read_text()
                                ),
                                "elapsed_seconds": elapsed,
                            },
                        }
                if status in {0, OPAQUE_STOP} and raw.is_file():
                    entry = ci.read_json(raw)
                    if status == OPAQUE_STOP:
                        if not (
                            entry.get("early_stopped") is True
                            and entry.get("status") == "subprocess"
                            and entry.get("seconds") is None
                            and not entry.get("files")
                            and not entry.get("documents")
                        ):
                            return {
                                "status": "unavailable",
                                "seconds": None,
                                "files": {},
                            }
                    entry["worker_wall_seconds"] = round(
                        time.monotonic() - worker_started, 3
                    )
                    return entry
        return {"status": "unavailable", "seconds": None, "files": {}}

    observed: dict[str, int] = {}
    hits: dict[str, int] = {}
    documents: dict[str, int] = {}
    definitions: dict[str, dict] = {}
    rows = []
    aggregation_seconds = 0.0
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for position, entry in enumerate(pool.map(run_file, enumerate(tests))):
            aggregating = time.monotonic()
            rows.append(
                {k: v for k, v in entry.items() if k not in {"files", "documents"}}
            )
            for path in entry.get("documents", []):
                documents[path] = documents.get(path, 0) | 1 << position
            for path, lines in entry["files"].items():
                if path not in catalog or not code_file(path):
                    rows[-1]["status"] = "incomplete"
                    continue
                if path not in definitions:
                    try:
                        definitions[path] = functions(read_blob(root, revision, path))[
                            1
                        ]
                    except (SyntaxError, ValueError):
                        definitions[path] = {}
                observed[path] = observed.get(path, 0) | 1 << position
                for name, (_, first, last) in definitions[path].items():
                    index = bisect_left(lines, first)
                    if index < len(lines) and lines[index] <= last:
                        key = f"{path}:{name}"
                        hits[key] = hits.get(key, 0) | 1 << position
            aggregation_seconds += time.monotonic() - aggregating
    ci.require(
        not ci.git(root, "status", "--porcelain", "--untracked-files=no").strip(),
        "recording modified tracked inputs",
    )
    result = {
        "recorder_sha256": ci.digest(Path(__file__).read_bytes()),
        "schema": SCHEMA,
        "revision": revision,
        "tree": ci.git(root, "rev-parse", "HEAD^{tree}").decode().strip(),
        "runtime": profile_data,
        "profile": profile,
        "recorded_at": int(time.time()),
        "test_files": tests,
        "records": rows,
        "worker_count": jobs,
        "discovery_budget_seconds": DISCOVERY_BUDGET,
        "aggregation_seconds": round(aggregation_seconds, 3),
        "wall_seconds": round(time.monotonic() - started, 3),
        "files": {path: format(mask, "x") for path, mask in sorted(observed.items())},
        "symbols": {symbol: format(mask, "x") for symbol, mask in sorted(hits.items())},
        "documents": {
            path: format(mask, "x") for path, mask in sorted(documents.items())
        },
        "evidence_authority": "advisory",
    }
    ci.require(
        len(ci.canonical(result)) < ci.MAX_JSON, "execution map exceeds size limit"
    )
    ci.write_json(output / "map.json", result)
    return result


def protected_tests(plan: dict, selected: set[str]) -> set[str]:
    ownership = plan.get("test_ownership", {})
    protected = set(ownership.get("changed_tests", []))
    for topic in ("policy_groups", "fixture_owners"):
        protected.update(
            p for paths in ownership.get(topic, {}).values() for p in paths
        )
    protected.update(plan.get("proposal", {}).get("tests", []))
    protected.update(plan.get("typescript_families", []))
    protected.update(edge["node_id"] for edge in plan.get("skip_edges", []))
    for lane, entry in plan["lanes"].items():
        if lane != "ubuntu":
            protected.update(entry["selectors"])
    protected.update(
        plan.get("impact", {}).get("additional_selectors", {}).get("ubuntu", [])
    )
    return {p.partition("::")[0] for p in protected} | {
        p.partition("::")[0] for p in selected if "::" in p
    }


def map_inputs(root: Path, execution: dict, base: str, profile: str, now: int) -> str:
    if execution.get("schema") != SCHEMA or execution.get("profile") != profile:
        return "map-profile-mismatch"
    revision = execution.get("revision")
    if not isinstance(revision, str) or not ci.SHA.fullmatch(revision):
        return "map-revision-invalid"
    runtime = execution.get("runtime", {})
    if runtime.get("platform") != "linux" or not str(
        runtime.get("python", "")
    ).startswith(ci.LANES["ubuntu"]["python"] + "."):
        return "map-runtime-mismatch"
    age = now - execution["recorded_at"]
    if not 0 <= age <= MAX_AGE:
        return "map-age-invalid"
    if (
        execution["tree"]
        != ci.git(root, "rev-parse", revision + "^{tree}").decode().strip()
    ):
        return "map-tree-mismatch"
    if revision == base:
        return ""
    try:
        ci.git(root, "merge-base", "--is-ancestor", revision, base)
    except ci.SelectionError:
        return "map-outside-base-history"
    distance = int(ci.git(root, "rev-list", "--count", f"{revision}..{base}"))
    if distance > MAX_BASE_COMMITS:
        return "map-too-far-from-base"
    for row in ci.changes(root, revision, base):
        for path in (row["old"], row["path"]):
            if not path.startswith("docs/llm_wiki/"):
                return "map-execution-inputs-changed"
    return ""


def changed_symbols(root: Path, plan: dict) -> tuple[set[str], str]:
    result = set()
    count = 0
    for change in plan["changes"]:
        path = change["path"]
        if all(document_path(p) for p in (change["old"], path)):
            continue
        if all(
            TEST_FILE.fullmatch(p) and not p.startswith("tests/fixtures/")
            for p in (change["old"], path)
        ):
            continue
        if change["status"] != "M" or path != change["old"] or not code_file(path):
            return set(), "non-body-execution-input-changed"
        count += 1
        if count > MAX_SOURCE_CHANGES:
            return set(), "too-many-changed-source-files"
        try:
            old_shape, old = functions(read_blob(root, plan["base_sha"], path))
            new_shape, new = functions(read_blob(root, plan["candidate_tree"], path))
        except (SyntaxError, ValueError):
            result.add(f"{path}:*")
            continue
        if old_shape != new_shape:
            result.add(f"{path}:*")
        else:
            result.update(
                f"{path}:{name}" for name in old if old[name][0] != new[name][0]
            )
    return result, "" if result else "no-changed-python-function-bodies"


def changed_test_helpers(root: Path, plan: dict) -> bool:
    changed = {
        ci.module_name(path)
        for row in plan["changes"]
        for path in (row["path"], row["old"])
        if TEST_FILE.fullmatch(path)
    }
    if not changed:
        return False
    for revision in (plan["base_sha"], plan["candidate_tree"]):
        catalog = ci.tree(root, revision)
        tests = ci.blobs(
            root,
            {
                path: entry
                for path, entry in catalog.items()
                if path.startswith("tests/")
            },
        )
        if any(
            changed.intersection(ci.imports(path, raw)) for path, raw in tests.items()
        ):
            return True
    return False


def reconstruct_ownership(root: Path, plan: dict) -> dict:
    """Recover mandatory file owners for historical receipts without ownership fields."""
    base = plan["base_sha"]
    policy = ci.validate_policy(
        ci.strict_json(read_blob(root, base, "release/pr-ci-policy.json"))
    )
    allowlist = ci.strict_json(read_blob(root, base, "release/skip-allowlist.json"))
    before = ci.blobs(root, ci.tree(root, base))
    after = ci.blobs(root, ci.tree(root, plan["candidate_tree"]))
    selection = ci.select(policy, before, after, plan["changes"], None, allowlist)
    ownership = selection["test_ownership"]
    for group in plan.get("groups", []):
        if group in policy["groups"]:
            ownership["policy_groups"][group] = policy["groups"][group]["tests"]
    return ownership


def shadow(
    root: Path,
    plan: dict,
    execution: dict | None,
    *,
    now: int | None = None,
    full_closure: bool = False,
    historical: bool = False,
) -> dict:
    ubuntu = plan.get("lanes", {}).get("ubuntu", {})
    selected = set(ubuntu.get("selectors", []))
    files = {selector.partition("::")[0] for selector in selected}
    reason = ""
    symbols: set[str] = set()
    ownership_source = "receipt"
    if full_closure or not selected or plan.get("mode") != "pull-request":
        reason = "full-closure-requested" if full_closure else "no-ubuntu-pr-selection"
    else:
        symbols, reason = changed_symbols(root, plan)
    if not reason and "test_ownership" not in plan:
        if historical:
            try:
                plan = {**plan, "test_ownership": reconstruct_ownership(root, plan)}
                ownership_source = "reconstructed-from-historical-base"
            except (ValueError, KeyError):
                reason = "historical-test-ownership-unavailable"
        else:
            reason = "test-ownership-unavailable"
    if not reason and changed_test_helpers(root, plan):
        reason = "shared-test-module-changed"
    protected = protected_tests(plan, selected)
    if not reason:
        possible = (files - protected).intersection(
            plan["test_ownership"]["import_chains"]
        )
        before = ci.tree(root, plan["base_sha"])
        after = ci.tree(root, plan["candidate_tree"])
        if not any(p in before and before[p] == after.get(p) for p in possible):
            reason = "no-deferrable-tests"
    if not reason:
        if execution:
            reason = map_inputs(
                root,
                execution,
                plan["base_sha"],
                ubuntu["profile"],
                int(time.time()) if now is None else now,
            )
        else:
            reason = "execution-map-unavailable"
    retain = {path: reason for path in files} if reason else {}
    if not reason and execution is not None:
        positions = {p: i for i, p in enumerate(execution["test_files"])}
        observed_sources = {symbol.rpartition(":")[0] for symbol in symbols}
        if observed_sources - execution["files"].keys():
            retain.update(dict.fromkeys(files, "changed-source-unobserved"))
            reason = "changed-source-unobserved"
        else:
            touched = 0
            for symbol in symbols:
                path, _, function = symbol.rpartition(":")
                values, key = (
                    (execution["files"], path)
                    if function == "*"
                    else (execution["symbols"], symbol)
                )
                touched |= int(values.get(key, "0"), 16)
            for change in plan["changes"]:
                for path in {change["old"], change["path"]}:
                    touched |= int(execution["documents"].get(path, "0"), 16)
            map_tree = ci.tree(root, execution["revision"])
            base_tree = ci.tree(root, plan["base_sha"])
            current_tree = ci.tree(root, plan["candidate_tree"])
            for path in sorted(files):
                position = positions.get(path)
                if path in protected:
                    retain[path] = "mandatory-test-or-platform-owner"
                elif path not in plan["test_ownership"].get("import_chains", {}):
                    retain[path] = "outside-inferred-import-closure"
                elif position is None:
                    retain[path] = "test-unrecorded"
                elif execution["records"][position]["status"] != "complete":
                    retain[path] = execution["records"][position]["status"]
                elif (
                    not map_tree.get(path)
                    == base_tree.get(path)
                    == current_tree.get(path)
                ):
                    retain[path] = "test-bytes-changed"
                elif touched & (1 << position):
                    retain[path] = "changed-input-observed"
    deferred = sorted(s for s in selected if s.partition("::")[0] not in retain)
    return {
        "schema": SCHEMA,
        "mode": "shadow",
        "qualification": False,
        "base_sha": plan["base_sha"],
        "candidate_sha": plan["candidate_sha"],
        "map_revision": execution.get("revision") if execution else None,
        "map_runtime": execution.get("runtime") if execution else None,
        "map_wall_seconds": execution.get("wall_seconds") if execution else None,
        "map_worker_count": execution.get("worker_count") if execution else None,
        "ownership_source": ownership_source,
        "reason": reason or "execution-evaluated",
        "changed_functions": sorted(symbols),
        "conservative": sorted(selected),
        "would_run": sorted(selected.difference(deferred)),
        "would_defer": deferred,
        "retained_file_reasons": dict(sorted(retain.items())),
    }


def junit_observations(
    raw: bytes, files: set[str]
) -> tuple[dict[str, float], list[dict]]:
    ci.require(len(raw) <= ci.MAX_SOURCE, "oversized JUnit")
    text = raw.decode("utf-8-sig")
    ci.require("<!DOCTYPE" not in text and "<!ENTITY" not in text, "unsafe JUnit")
    identities = {
        ".".join(PurePosixPath(path).with_suffix("").parts): path for path in files
    }
    durations: dict[str, float] = {}
    failures = []
    for index, case in enumerate(ET.fromstring(text).iter("testcase")):
        ci.require(index < ci.MAX_NODES, "JUnit case limit exceeded")
        parts = case.get("classname", "").split(".")
        path = next(
            (
                identities[key]
                for end in range(len(parts), 0, -1)
                if (key := ".".join(parts[:end])) in identities
            ),
            None,
        )
        if case.find("failure") is not None or case.find("error") is not None:
            failures.append({"file": path, "case": case.get("name", "")})
        if path is not None and case.get("time") is not None:
            seconds = float(case.attrib["time"])
            ci.require(
                math.isfinite(seconds) and seconds >= 0, "invalid JUnit duration"
            )
            durations[path] = durations.get(path, 0) + seconds
    return durations, failures


def metrics(report: dict, junit: bytes | None, timing: dict | None = None) -> dict:
    files = {p.partition("::")[0] for p in report["conservative"]}
    deferred = {p.partition("::")[0] for p in report["would_defer"]}
    durations, failures = (
        junit_observations(junit, files) if junit is not None else ({}, [])
    )
    covered = set(durations) == files and junit is not None
    seconds = sum(durations.values())
    saved = sum(durations.get(path, 0) for path in deferred)
    result: dict[str, Any] = {
        "observed_failures": len(failures) if junit is not None else None,
        "unattributed_failures": sum(row["file"] is None for row in failures),
        "missed_failures": [row for row in failures if row["file"] in deferred],
        "timed_files": len(durations),
        "complete_timing": covered,
        "observed_test_case_seconds": round(seconds, 3),
        "would_defer_test_case_seconds": round(saved, 3),
        "modeled_test_case_savings_percent": round(100 * saved / seconds, 2)
        if covered and seconds
        else None,
        "measured_ci_savings_seconds": 0,
    }

    def scheduled(paths: set[str], workers: int) -> float:
        loads = [0.0] * workers
        for length in sorted((durations[p] for p in paths), reverse=True):
            index = min(range(workers), key=loads.__getitem__)
            loads[index] += length
        return max(loads)

    if covered and timing and seconds:
        workers = timing["workers"]
        before = scheduled(files, workers)
        ratio = scheduled(files - deferred, workers) / before
        wall = timing["ubuntu_test_wall_seconds"]
        win = wall * (1 - ratio)
        critical = max(timing["ubuntu_finish_seconds"], timing["other_finish_seconds"])
        proposed = max(
            timing["ubuntu_finish_seconds"] - win, timing["other_finish_seconds"]
        )
        result["modeled_ubuntu_wall_savings_seconds"] = round(win, 3)
        result["modeled_ci_critical_path_savings_seconds"] = round(
            critical - proposed, 3
        )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    worker = commands.add_parser("worker")
    worker.add_argument("root", type=Path)
    worker.add_argument("path")
    worker.add_argument("output", type=Path)
    worker.add_argument("--control", action="store_true")
    worker.add_argument("--git-defaults", default="")
    worker.add_argument("--worker-start", type=float)
    recording = commands.add_parser("record")
    recording.add_argument("--root", type=Path, default=Path.cwd())
    recording.add_argument("--output", type=Path, required=True)
    recording.add_argument("--profile", choices=RUNTIMES, required=True)
    recording.add_argument("--jobs", type=int, default=4)
    recording.add_argument("--timeout", type=int, default=1800)
    recording.add_argument("tests", nargs="*")
    replay = commands.add_parser("replay")
    replay.add_argument("--root", type=Path, default=Path.cwd())
    replay.add_argument("--plan", type=Path, required=True)
    replay.add_argument("--map", type=Path)
    replay.add_argument("--junit", type=Path)
    replay.add_argument("--timing", type=Path)
    replay.add_argument("--output", type=Path, required=True)
    replay.add_argument("--full-closure", action="store_true")
    replay.add_argument("--historical", action="store_true")
    args = parser.parse_args()
    if args.command == "worker":
        record_worker(
            args.root.resolve(),
            args.path,
            args.output,
            control=args.control,
            git_defaults=args.git_defaults,
            worker_start=args.worker_start,
        )
    elif args.command == "record":
        record(
            args.root.resolve(),
            args.output.resolve(),
            args.profile,
            args.tests,
            args.jobs,
            args.timeout,
        )
    else:
        plan = ci.read_json(args.plan)
        execution = ci.read_json(args.map) if args.map else None
        report = shadow(
            args.root,
            plan,
            execution,
            full_closure=args.full_closure,
            historical=args.historical,
        )
        report["metrics"] = metrics(
            report,
            ci.bounded_file(args.junit, ci.MAX_SOURCE) if args.junit else None,
            ci.read_json(args.timing) if args.timing else None,
        )
        ci.write_json(args.output, report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
