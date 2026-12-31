"""Shared fixtures for llm_wiki_cli tests."""

from contextlib import suppress
from dataclasses import dataclass
from functools import cache
import os
from pathlib import Path
import shutil
import subprocess
import textwrap
from types import SimpleNamespace

import pytest

from tests.pytest_portability import require_portable_node_ids
from tests.prepared_workspaces import (
    _prepared_workspace_pool as _prepared_workspace_pool,
    prepared_workspace as prepared_workspace,
)


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    # Check on every host so an auto-generated payload ID cannot pass locally
    # and then fail Windows's PYTEST_CURRENT_TEST update after a long CI run.
    try:
        require_portable_node_ids(item.nodeid for item in items)
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc



def disable_git_auto_maintenance(environ=os.environ) -> None:
    """Append ``maintenance.auto=false`` to the process-wide Git config list.

    Git 2.54 can start background maintenance after ``git commit``; in
    throwaway fixture repositories that races with the next command and fails
    at random with exit 128. Environment entries apply to every helper's
    ``git`` child without touching repository files. A test that sets its own
    ``GIT_CONFIG_COUNT`` replaces this list for its duration, and product code
    that strips ``GIT_CONFIG_*`` keeps doing so.
    """
    count_text = environ.get("GIT_CONFIG_COUNT", "0") or "0"
    count = int(count_text) if count_text.isdigit() else 0
    for index in range(count):
        if environ.get(f"GIT_CONFIG_KEY_{index}", "").lower() == "maintenance.auto":
            environ[f"GIT_CONFIG_VALUE_{index}"] = "false"
            return
    environ[f"GIT_CONFIG_KEY_{count}"] = "maintenance.auto"
    environ[f"GIT_CONFIG_VALUE_{count}"] = "false"
    environ["GIT_CONFIG_COUNT"] = str(count + 1)


disable_git_auto_maintenance()

_FAILED = pytest.StashKey[bool]()


@cache
def _discards_files() -> bool:
    """Whether passed tests must not keep their files, because these are in memory. Tests that start pytest do not pass that on."""
    return bool(os.environ.pop("LLM_WIKI_DISCARD_TEST_FILES", None))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    report = yield
    item.stash[_FAILED] = item.stash.get(_FAILED, False) or report.failed
    return report


@pytest.fixture(autouse=True)
def _discard_files_of_a_passed_test(request: pytest.FixtureRequest):
    """Empty the temporary folder. The folder itself stays, because other tests can have files next to one with the same name."""
    folder = request.getfixturevalue("tmp_path") if _discards_files() and "tmp_path" in request.fixturenames else None
    yield
    if folder is not None and not request.node.stash.get(_FAILED, False):
        with suppress(OSError):  # A test can have taken away its folder, or the right to read it.
            for entry in folder.iterdir():
                if entry.is_dir() and not entry.is_symlink():
                    shutil.rmtree(entry, ignore_errors=True)
                else:
                    entry.unlink(missing_ok=True)


# True when git is on PATH; used to skip/stub git-dependent steps
_GIT_AVAILABLE = shutil.which("git") is not None

# The dedicated CI wrapper and toolchain setup are Ubuntu/Darwin Bash
# boundaries. Linux and macOS exercise them dynamically; Windows still
# validates their static contracts without collecting the Bash-only modules.
collect_ignore = (
    [
        "test_ci_toolchain_setup.py",
        "test_ci_workflow_wrapper.py",
        "test_github_action_shell.py",
        "test_llm_wiki_convergence_script.py",
    ]
    if os.name == "nt"
    else []
)


@dataclass(frozen=True)
class NavigationWikiLayout:
    """Fixture contract for legacy/current wiki navigation smoke tests."""

    name: str
    src_dir: Path
    wiki_dir: Path
    inventory: dict
    docker_inventory: dict
    expected_counts: dict[str, int]
    expected_uris: set[str]
    absent_uris: set[str]
    expected_mirror_paths: set[str]
    absent_mirror_paths: set[str]


def _write_navigation_page(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content), encoding="utf-8")


def _navigation_inventory() -> dict:
    return {
        "models.py": {
            "language": "python",
            "module_docstring": "Navigation fixture module.",
            "classes": [{"name": "User", "line": 1}],
            "functions": [{"name": "run", "line": 5}],
            "all_exports": ["run"],
        }
    }


def _write_legacy_navigation_wiki(root: Path) -> NavigationWikiLayout:
    src_dir = root / "legacy_project"
    wiki = src_dir / "docs" / "llm_wiki"
    src_dir.mkdir(parents=True)
    _write_navigation_page(
        src_dir / "models.py",
        """
        class User:
            pass

        def run():
            return User()
        """,
    )
    for subdir in ["entities", "modules", "workflows"]:
        (wiki / subdir).mkdir(parents=True, exist_ok=True)
    _write_navigation_page(
        wiki / "index.md",
        """
        # LLM Wiki Index

        ## Entities

        - [User](entities/User.md)

        ## Modules

        - [models](modules/models.md)

        ## Workflows

        - [signup](workflows/signup.md)

        ## Log

        - [Architectural log](log.md)
        """,
    )
    _write_navigation_page(wiki / "log.md", "# Architectural Log\n\nLegacy log.\n")
    _write_navigation_page(
        wiki / "entities" / "User.md",
        "# User\n\nLegacy navigation entity.\n\n**Location:** `models.py:1`\n",
    )
    _write_navigation_page(
        wiki / "modules" / "models.md",
        "# models Module\n\nLegacy navigation module.\n\n**Path:** `models.py`\n",
    )
    _write_navigation_page(
        wiki / "workflows" / "signup.md",
        "# signup\n\nLegacy workflow links to [models](../modules/models.md).\n",
    )
    return NavigationWikiLayout(
        name="legacy",
        src_dir=src_dir,
        wiki_dir=wiki,
        inventory=_navigation_inventory(),
        docker_inventory={},
        expected_counts={
            "index": 1,
            "log": 1,
            "entities": 1,
            "modules": 1,
            "workflows": 1,
            "guides": 0,
            "flows": 0,
            "infrastructure": 0,
            "dependencies": 0,
            "load-order": 0,
            "api-contracts": 0,
            "architecture_pages": 0,
        },
        expected_uris={
            "llm-wiki://index",
            "llm-wiki://log",
            "llm-wiki://entities/User",
            "llm-wiki://modules/models",
            "llm-wiki://workflows/signup",
        },
        absent_uris={
            "llm-wiki://flows/api-run",
            "llm-wiki://infrastructure/Dockerfile",
            "llm-wiki://dependencies",
            "llm-wiki://load-order",
        },
        expected_mirror_paths={
            "LLM Wiki/Index.md",
            "LLM Wiki/Log.md",
            "LLM Wiki/Entities/User.md",
            "LLM Wiki/Modules/models.md",
            "LLM Wiki/Workflows/signup.md",
        },
        absent_mirror_paths={
            "LLM Wiki/Flows/api-run.md",
            "LLM Wiki/Infrastructure/Dockerfile.md",
            "LLM Wiki/Dependencies.md",
            "LLM Wiki/Load order.md",
        },
    )


def _write_current_navigation_wiki(root: Path) -> NavigationWikiLayout:
    src_dir = root / "current_project"
    wiki = src_dir / "docs" / "llm_wiki"
    src_dir.mkdir(parents=True)
    _write_navigation_page(
        src_dir / "models.py",
        """
        __all__ = ["run"]

        class User:
            pass

        def run():
            return User()
        """,
    )
    (src_dir / "Dockerfile").write_text("FROM python:3.11\n", encoding="utf-8")
    for subdir in ["entities", "modules", "workflows", "flows", "infrastructure"]:
        (wiki / subdir).mkdir(parents=True, exist_ok=True)
    _write_navigation_page(
        wiki / "index.md",
        """
        # LLM Wiki Index

        ## Entities

        - [User](entities/User.md)

        ## Modules

        - [models](modules/models.md)

        ## Workflows

        - [signup](workflows/signup.md)

        ## User Flows

        - [api-run](flows/api-run.md)

        ## Infrastructure

        - [Dockerfile](infrastructure/Dockerfile.md)

        ## Dependency Architecture

        - [Dependencies](dependencies.md)
        - [Load order](load-order.md)

        ## Log

        - [Architectural log](log.md)
        """,
    )
    _write_navigation_page(wiki / "log.md", "# Architectural Log\n\nCurrent log.\n")
    _write_navigation_page(
        wiki / "entities" / "User.md",
        "# User\n\nCurrent navigation entity.\n\n**Location:** `models.py:3`\n",
    )
    _write_navigation_page(
        wiki / "modules" / "models.md",
        "# models Module\n\nCurrent navigation module.\n\n**Path:** `models.py`\n",
    )
    _write_navigation_page(
        wiki / "workflows" / "signup.md",
        "# signup\n\nCurrent workflow links to [models](../modules/models.md).\n",
    )
    _write_navigation_page(
        wiki / "flows" / "api-run.md",
        "# api-run\n\nCurrent user flow links to [models](../modules/models.md).\n",
    )
    _write_navigation_page(
        wiki / "infrastructure" / "Dockerfile.md",
        "# Dockerfile\n\nCurrent infrastructure links to [models](../modules/models.md).\n",
    )
    _write_navigation_page(
        wiki / "dependencies.md",
        "# Dependencies\n\nCurrent dependency graph links to [models](modules/models.md).\n",
    )
    _write_navigation_page(
        wiki / "load-order.md",
        "# Load order\n\nCurrent load order links to [models](modules/models.md).\n",
    )
    return NavigationWikiLayout(
        name="current",
        src_dir=src_dir,
        wiki_dir=wiki,
        inventory=_navigation_inventory(),
        docker_inventory={"Dockerfile": {"type": "dockerfile"}},
        expected_counts={
            "index": 1,
            "log": 1,
            "entities": 1,
            "modules": 1,
            "workflows": 1,
            "guides": 0,
            "flows": 1,
            "infrastructure": 1,
            "dependencies": 1,
            "load-order": 1,
            "api-contracts": 0,
            "architecture_pages": 2,
        },
        expected_uris={
            "llm-wiki://index",
            "llm-wiki://log",
            "llm-wiki://entities/User",
            "llm-wiki://modules/models",
            "llm-wiki://workflows/signup",
            "llm-wiki://flows/api-run",
            "llm-wiki://infrastructure/Dockerfile",
            "llm-wiki://dependencies",
            "llm-wiki://load-order",
        },
        absent_uris=set(),
        expected_mirror_paths={
            "LLM Wiki/Index.md",
            "LLM Wiki/Log.md",
            "LLM Wiki/Entities/User.md",
            "LLM Wiki/Modules/models.md",
            "LLM Wiki/Workflows/signup.md",
            "LLM Wiki/Flows/api-run.md",
            "LLM Wiki/Infrastructure/Dockerfile.md",
            "LLM Wiki/Dependencies.md",
            "LLM Wiki/Load order.md",
        },
        absent_mirror_paths=set(),
    )


@pytest.fixture(autouse=True)
def _restore_cwd():
    """Safety net: restore CWD after every test, even if it fails mid-chdir."""
    old = os.getcwd()
    yield
    os.chdir(old)


@pytest.fixture(params=("posix", "nt"), ids=("posix", "powershell"))
def assert_helper_recovery(request, monkeypatch):
    """Check complete recovery guidance using the selected command shell."""
    from llm_wiki_cli.services import extractor_helpers
    from llm_wiki_cli.services.helper_cache import user_helper_cache_root
    from llm_wiki_engine.paths import render_shell_command

    shell = request.param
    monkeypatch.setattr(
        extractor_helpers, "os", SimpleNamespace(**{**vars(os), "name": shell})
    )

    def check(message, *, language, src_dir=".", cache_dir=None):
        source = Path(src_dir).resolve()
        cache = extractor_helpers.resolve_helper_cache_root(source, cache_dir)
        cache_base = cache.parent if cache is not None else user_helper_cache_root().parent
        argv = [
            "llm-wiki",
            "prepare-extractors",
            "--language",
            language,
            "--src-dir",
            str(source),
        ]
        if not source.is_relative_to(Path.cwd().resolve()):
            argv.append("--allow-external-src")
        argv.extend(["--cache-dir", str(cache_base)])
        shell_label = "PowerShell" if shell == "nt" else "POSIX shell"
        command = render_shell_command(argv, windows=shell == "nt")
        assert f"Recovery ({shell_label}): `{command}`" in message
        assert "only when setup is authorized" in message
        assert "retry the original command" in message
        assert "Read-only commands never prepare helpers" in message

    return check


@pytest.fixture
def require_prepared_diagnostics_helper():
    """Optional core controls are mandatory in their prepared toolchain owner."""
    from llm_wiki_cli.services.extractor_helpers import (
        get_prepared_binary, typescript_dependencies_ready,
    )

    def require(language):
        root = Path(__file__).resolve().parents[1]
        cache = os.environ.get("LLM_WIKI_CACHE_DIR", str(root / ".git/llm-wiki-extractors"))
        ready = (
            typescript_dependencies_ready(root, cache)
            if language == "typescript"
            else get_prepared_binary(language, root, cache) is not None
        )
        if not ready:
            if os.environ.get("LLM_WIKI_REQUIRE_NATIVE_DIAGNOSTICS") == "1":
                scope = os.environ.get("LLM_WIKI_REQUIRED_NATIVE_LANGUAGES", "")
                required = {name.strip() for name in scope.split(",") if name.strip()}
                if required - {"typescript", "go", "rust", "haskell"}:
                    pytest.fail("unsupported required native diagnostic language")
                if not required or language in required:
                    pytest.fail(f"prepared {language} helper is required in the owner lane")
            pytest.skip(f"Prepared {language} helper required; owned by toolchains")
        return cache

    return require


@pytest.fixture
def tmp_project(tmp_path):
    """Create a temporary project directory with git init and sample Python files."""
    proj = tmp_path / "project"
    proj.mkdir()

    # git init — optional; create a stub .git dir if git is unavailable so that
    # tests relying on the path (e.g. circuit breaker state files) still work.
    if _GIT_AVAILABLE:
        subprocess.run(["git", "init", str(proj)], capture_output=True, check=True)
        subprocess.run(
            ["git", "-C", str(proj), "config", "user.email", "test@test.com"],
            capture_output=True,
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(proj), "config", "user.name", "Test"],
            capture_output=True,
            check=True,
        )
    else:
        (proj / ".git").mkdir(exist_ok=True)

    # sample Python files
    (proj / "models.py").write_text(
        textwrap.dedent("""\
        from pydantic import BaseModel

        class User(BaseModel):
            \"\"\"A user in the system.\"\"\"
            name: str
            email: str
            age: int = 0

        class Item(BaseModel):
            \"\"\"An item belonging to a user.\"\"\"
            title: str
            owner: User
            price: float = 0.0
    """)
    )

    (proj / "main.py").write_text(
        textwrap.dedent("""\
        from models import User, Item

        def create_user(name: str, email: str) -> User:
            \"\"\"Create a new user.\"\"\"
            return User(name=name, email=email)

        def list_items(user: User) -> list[Item]:
            \"\"\"List items for a user.\"\"\"
            return []
    """)
    )

    (proj / "utils.py").write_text(
        textwrap.dedent("""\
        import os
        from pathlib import Path

        def get_data_dir() -> Path:
            return Path(os.environ.get("DATA_DIR", "."))
    """)
    )

    # pyproject.toml for version tests
    (proj / "pyproject.toml").write_text(
        textwrap.dedent("""\
        [project]
        name = "sample"
        version = "0.1.0"
    """)
    )

    old_cwd = os.getcwd()
    os.chdir(proj)
    yield proj
    os.chdir(old_cwd)


@pytest.fixture
def tmp_wiki(tmp_path):
    """Create a pre-populated wiki directory."""
    wiki = tmp_path / "docs" / "llm_wiki"
    for subdir in ["entities", "modules", "workflows"]:
        (wiki / subdir).mkdir(parents=True)

    (wiki / "index.md").write_text(
        textwrap.dedent("""\
        # LLM Wiki Index

        ## Entities

        - [User](entities/User.md)
        - [Item](entities/Item.md)

        ## Modules

        - [models](modules/models.md)
        - [main](modules/main.md)

        ## Workflows
    """)
    )

    (wiki / "log.md").write_text("# Architectural Log\n\n")

    (wiki / "entities" / "User.md").write_text(
        "# User\n\n**Location:** `models.py:3`\n"
    )
    (wiki / "entities" / "Item.md").write_text(
        "# Item\n\n**Location:** `models.py:9`\n"
    )
    (wiki / "modules" / "models.md").write_text(
        "# models Module\n\n**Path:** `models.py`\n"
    )
    (wiki / "modules" / "main.md").write_text("# main Module\n\n**Path:** `main.py`\n")

    return wiki


@pytest.fixture
def legacy_navigation_wiki(tmp_path):
    return _write_legacy_navigation_wiki(tmp_path)


@pytest.fixture
def current_navigation_wiki(tmp_path):
    return _write_current_navigation_wiki(tmp_path)


@pytest.fixture(params=["legacy", "current"])
def navigation_wiki(request, tmp_path):
    if request.param == "legacy":
        return _write_legacy_navigation_wiki(tmp_path)
    return _write_current_navigation_wiki(tmp_path)
