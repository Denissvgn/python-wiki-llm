"""Dependency fact comparisons from real, trusted two-commit captures."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_dependencies import compare_dependencies
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from tests.test_change_selection import git
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "synthetic target"
    root.mkdir()
    git(root, "init", "-q")
    return root


def _compare(repo: Path, base: str, *, root: str = ".", partial: bool = False, **options):
    selected = select_diff_range(repo, f"{base}..HEAD", source_root=root)
    with open_drift_snapshots(repo, selected, policy_sha=base, allow_partial=partial) as pair:
        result = compare_dependencies(pair, **options)
    return result


def _changes(result, category):
    return {tuple(json.loads(change.entity)): change for change in result.changes if change.category == category}


def test_cross_boundary_cycle_removal_and_new_edge(repo):
    _write(repo, "src/app/service.py", "import data.store\n")
    _write(repo, "src/app/local.py", "import app.service\n")
    _write(repo, "src/data/store.py", "import app.service\n")
    _write(repo, "src/other/store.py", "VALUE = 1\n")
    base = _commit(repo, "cycle")
    _write(repo, "src/app/service.py", "\n\nimport data.store as store\n")
    _write(repo, "src/data/store.py", "import other.store\n")
    _commit(repo, "swap reverse edge")
    _write(repo, "src/data/store.py", "import ignored_dirty_worktree\n")

    result = _compare(repo, base, root="src", boundaries={"app": "App", "data": "Data", "other": "Other"})
    assert result.complete
    changes = _changes(result, "boundary-edge")
    assert set(changes) == {("data/store.py", "app/service.py"), ("data/store.py", "other/store.py")}
    removed = changes["data/store.py", "app/service.py"]
    added = changes["data/store.py", "other/store.py"]
    assert removed.before and removed.before.source == "data/store.py" and removed.after is None
    assert json.loads(removed.before.value) == {
        "from": "Data", "to": "App", "target": "app/service.py", "modes": ["unconditional"],
    }
    assert added.before is None and added.after and json.loads(added.after.value)["to"] == "Other"
    assert not removed.review_only and not added.review_only


def test_conditional_optional_and_deferred_imports(repo):
    _write(repo, "app/service.py", "import provider.normal\nimport provider.guarded\n")
    for module in ("normal", "guarded", "fallback", "lazy", "typing_only"):
        _write(repo, f"provider/{module}.py", "VALUE = 1\n")
    base = _commit(repo, "unconditional edges")
    _write(repo, "app/service.py", """\
from typing import TYPE_CHECKING

if enabled:
    import provider.guarded
try:
    import provider.normal
except (ImportError, ModuleNotFoundError):
    import provider.fallback
def later():
    import provider.lazy
if TYPE_CHECKING:
    import provider.typing_only
""")
    _commit(repo, "guarded imports")

    result = _compare(repo, base, boundaries={"app": "Application", "provider": "Provider"})
    assert result.complete
    conditional = _changes(result, "conditional-edge")
    assert set(conditional) == {
        ("app/service.py", f"provider/{module}.py") for module in ("normal", "guarded", "lazy", "typing_only")
    }
    lazy = conditional["app/service.py", "provider/lazy.py"].after
    assert lazy and json.loads(lazy.value)["modes"] == ["deferred"]
    optional = _changes(result, "optional-edge")
    assert set(optional) == {("app/service.py", "provider/fallback.py")}
    assert all(change.review_only and change.reason for change in result.changes)


@pytest.mark.parametrize("import_statement", ["import shared.client as renamed", "from shared import client as renamed"])
def test_ambiguous_packaging_alias_never_invents_resolution_or_removal(repo, import_statement):
    _write(repo, "app/service.py", "import shared.client\nimport stable.module\n")
    _write(repo, "one/pyproject.toml", '[project]\nname="one"\n')
    _write(repo, "one/shared/client.py", "class Token: pass\n")
    _write(repo, "stable/module.py", "VALUE = 1\n")
    base = _commit(repo, "one provider")
    _write(repo, "two/pyproject.toml", '[project]\nname="two"\n')
    _write(repo, "two/shared/client.py", "class Alternate: pass\n")
    _write(repo, "app/service.py", import_statement + "\n")
    _commit(repo, "ambiguous provider and independent deletion")

    result = _compare(repo, base, boundaries={"app": "App", "one": "One", "two": "Two", "stable": "Stable"})
    assert not result.complete
    changes = _changes(result, "boundary-edge")
    assert set(changes) == {("app/service.py", "stable/module.py")}
    assert changes["app/service.py", "stable/module.py"].after is None
    unresolved, = (change for change in result.changes if change.category == "unresolved-import")
    assert unresolved.after and json.loads(unresolved.after.value) == [
        ["ambiguous", ["unconditional"], ["one/shared/client.py", "two/shared/client.py"]]
    ]
    assert any(row["omitted"] == 1 and row["reason"] and row["recovery"] for row in result.coverage)


def test_partial_capture_retains_independent_changes(repo):
    _write(repo, "app/broken.py", "import peer_pkg.stable\n")
    _write(repo, "app/available.py", "import peer_pkg.broken\nimport peer_pkg.stable\n")
    _write(repo, "peer_pkg/broken.py", "VALUE = 1\n")
    _write(repo, "peer_pkg/stable.py", "VALUE = 2\n")
    base = _commit(repo, "working sources")
    _write(repo, "app/broken.py", "import (\n")
    _write(repo, "app/available.py", "from peer_pkg import broken as alias\n")
    _write(repo, "peer_pkg/broken.py", "VALUE = [\n")
    _commit(repo, "unavailable sources and independently removed edge")

    result = _compare(repo, base, partial=True, boundaries={"app": "App", "peer_pkg": "Peer"})
    assert not result.complete
    changes = _changes(result, "boundary-edge")
    assert set(changes) == {("app/available.py", "peer_pkg/stable.py")}
    unresolved, = (change for change in result.changes if change.category == "unresolved-import")
    assert unresolved.after and json.loads(unresolved.after.value)[0][0] == "target-unavailable"
    incomplete = {row["source"] for row in result.coverage if row["status"] in {"unavailable", "partial"}}
    assert {
        '["head","app/broken.py"]', '["head","peer_pkg/broken.py"]', '["head","app/available.py"]',
    } <= incomplete


def test_real_target_deletion_and_runtime_lookups(repo):
    _write(repo, "app/service.py", "import peer_pkg.gone\n")
    _write(repo, "peer_pkg/gone.py", "VALUE = 1\n")
    base = _commit(repo, "known static edges")
    (repo / "peer_pkg/gone.py").unlink()
    _write(repo, "app/service.py", """\
import peer_pkg.gone
import importlib as runtime
load = runtime.import_module
load(computed_name)
import sibling
""")
    _write(repo, "outside/sibling.py", "VALUE = 2\n")
    _commit(repo, "missing static edge and runtime observations")

    result = _compare(repo, base, boundaries={"app": "App", "peer_pkg": "Peer", "outside": "Outside"})
    assert not result.complete
    edge, = _changes(result, "boundary-edge").values()
    assert edge.before and edge.after is None
    unresolved = _changes(result, "unresolved-import")
    assert {key[1] for key in unresolved} == {"peer_pkg.gone", "sibling", ""}
    assert any(row["unknown"] and row["reason"] for row in result.coverage)


def test_manifest_normalization_direct_optional_and_conditional_changes(repo):
    project = "pkg/pyproject.toml"
    requirements = "pkg/requirements.txt"
    _write(repo, "package.py", "VALUE = 1\n")
    _write(repo, project, """\
[project]
name = "pkg"
dependencies = ["foo_bar[CLI,HTTP] >=1, <2", "retired==2", "new_ver==1", "platform-lib>=1 ; python_version >= '3.11'"]
[project.optional-dependencies]
Docs = ["render==1"]
""")
    _write(repo, requirements, "Py.Yaml==6.0.3 # note\nother>=2\n")
    base = _commit(repo, "old declarations")
    _write(repo, project, """\
[project]
name = "pkg"
dependencies = ["FOO-BAR[http,cli](< 2, >= 1)", "new-ver == 2", 'platform_lib >= 1; python_version >= "3.12"']
[project.optional-dependencies]
docs = ["render==2"]
""")
    line = "Py-YAML == 6.0.3 " + chr(92) + "\n    --hash=sha256:" + "a" * 64
    _write(repo, requirements, line + "\nother>=3\n")
    _commit(repo, "new declarations")

    result = _compare(repo, base, manifests=(project, requirements))
    assert result.complete
    direct = _changes(result, "direct-dependency")
    assert set(direct) == {(project, "", "retired"), (project, "", "new-ver"), (requirements, "", "other")}
    assert direct[project, "", "retired"].after is None
    updated = direct[project, "", "new-ver"].after
    assert updated and json.loads(updated.value)[0]["version"] == ["==2"]
    assert set(_changes(result, "optional-dependency")) == {(project, "docs", "render")}
    assert set(_changes(result, "conditional-dependency")) == {(project, "", "platform-lib")}
    assert not any("foo-bar" in change.entity or "py-yaml" in change.entity for change in result.changes)


def test_lock_only_and_absent_manifest_on_one_side(repo):
    _write(repo, "package.py", "VALUE = 1\n")
    _write(repo, "pyproject.toml", """\
[project]
name="pkg"
dependencies=["sample>=01.00", "pre==v00!01.02.003-RC01", "post==1.2-2", "local==1.0+05-ABC"]
""")
    _write(repo, "uv.lock", "old lock bytes")
    base = _commit(repo, "lock basis")
    _write(repo, "pyproject.toml", """\
[project]
name="pkg"
dependencies=["sample >= 1", "pre==1.2.3rc1", "post==1.2.post2", "local==1+5.abc"]
""")
    _write(repo, "uv.lock", "new lock bytes")
    _write(repo, "sub/requirements.txt", "example==1\n")
    _commit(repo, "lock churn and unrelated declaration")

    result = _compare(repo, base, manifests=("pyproject.toml", "sub/requirements.txt"), lockfiles=("uv.lock",))
    assert result.complete
    lock, = (change for change in result.changes if change.category == "lock-only")
    assert lock.entity == "uv.lock" and lock.before and lock.after and lock.review_only
    assert lock.before.value.startswith("sha256:") and lock.after.value.startswith("sha256:")
    assert lock.before.value != lock.after.value
    added, = _changes(result, "direct-dependency").values()
    assert added.before is None and added.after and added.after.source == "sub/requirements.txt"


def test_invalid_and_unsupported_inputs_do_not_turn_into_removals(repo):
    _write(repo, "pkg/main.py", "VALUE = 1\n")
    _write(repo, "pkg/pyproject.toml", '[project]\ndependencies=["example==1"]\n')
    _write(repo, "requirements.txt", "hidden==1\nexample==1\noversize==1\n")
    _write(repo, "sub/requirements-test.txt", "verified==1\n")
    _write(repo, "unrelated/requirements.txt", "shadow==1\n")
    base = _commit(repo, "manifest basis")
    _write(repo, "pkg/pyproject.toml", "[project")
    _write(repo, "requirements.txt", (
        "-r unrelated/requirements.txt\n"
        "example @ https://example.invalid/synthetic-token\n"
        "oversize" + " " * 65536 + "==2\n"
    ))
    _write(repo, "sub/requirements-test.txt", "verified==2\n")
    _write(repo, "unrelated/requirements.txt", "shadow==2\n")
    _write(repo, "pkg/code.rb", "require 'unmodeled'\n")
    _commit(repo, "invalid and unsupported inputs")

    result = _compare(
        repo, base, partial=True, boundaries={"pkg": "Package"}, manifests=(
            "pkg/pyproject.toml", "requirements.txt", "sub/requirements-test.txt", "package.json",
        ),
    )
    assert not result.complete
    assert set(_changes(result, "direct-dependency")) == {("sub/requirements-test.txt", "", "verified")}
    assert "synthetic-token" not in repr(result)
    assert any("unsupported for this source" in (row["reason"] or "") for row in result.coverage)
    assert any(row["origin"] == "dependency-declarations" and row["status"] == "unavailable"
               for row in result.coverage)


def test_version_precision_and_invalid_pep_requirements(repo):
    _write(repo, "package.py", "VALUE = 1\n")
    path = "pyproject.toml"
    previous = [
        "compatible~=1.2", "prefix==1.2.*", "short==1", "wildcard==1",
        "local==1", "marker==1", "implicit-string==1",
    ]
    _write(repo, path, "[project]\ndependencies=" + json.dumps(previous))
    base = _commit(repo, "valid precision and checks")
    updated = [
        "compatible~=1.2.0", "prefix==1.2.0.*", "short~=1", "wildcard==1.0rc1.*",
        "local>=1.2+build", "marker==1; python_version == '3.12' # invalid",
        "implicit-string==1; python_version == '3.' '12'",
    ]
    _write(repo, path, "[project]\ndependencies=" + json.dumps(updated))
    _commit(repo, "precision changes and invalid declarations")

    result = _compare(repo, base, manifests=(path,))
    assert not result.complete
    changes = _changes(result, "direct-dependency")
    assert set(changes) == {(path, "", "compatible"), (path, "", "prefix")}
    for package, version in (("compatible", "~=1.2.0"), ("prefix", "==1.2.0.*")):
        after = changes[path, "", package].after
        assert after and json.loads(after.value)[0]["version"] == [version]
    assert any(row["omitted"] == 5 for row in result.coverage)


@pytest.mark.parametrize("source", [
    "artifacts/demo.whl", "demo.whl", "demo-1.0.tar.gz", "./vendor/demo",
    "demo-1.0-py3-none-any.whl; python_version < '3.11'",
    "demo-1.0.zip[docs]; python_version < '3.11'",
    "demo-1.0.whl#sha256=abc", "demo-1.0.whl?opaque=1",
    "demo-1.0.tbz", "demo-1.0.tlz", "demo-1.0.tar.lz", "demo-1.0.tar.lzma",
])
def test_local_requirements_cannot_prove_package_removal(repo, source):
    _write(repo, "package.py", "VALUE = 1\n")
    path = "requirements.txt"
    _write(repo, path, "demo==1\nstable==1\n")
    base = _commit(repo, "named declarations")
    _write(repo, path, source + "\nstable==2\n")
    _commit(repo, "opaque local source")

    result = _compare(repo, base, manifests=(path,))
    assert not result.complete
    assert set(_changes(result, "direct-dependency")) == {(path, "", "stable")}
    assert source not in repr(result)


def test_configured_paths_validate_and_empty_selection_still_has_rows(repo):
    _write(repo, "package.py", "VALUE = 1\n")
    base = _commit(repo, "basis")
    _write(repo, "package.py", "VALUE = 2\n")
    _commit(repo, "head")
    selected = select_diff_range(repo, "HEAD~..HEAD")
    with open_drift_snapshots(repo, selected, policy_sha=base) as pair:
        with pytest.raises(ValueError):
            compare_dependencies(pair, manifests=("../requirements.txt",))
        result = compare_dependencies(pair, boundaries={"empty": "Empty"})
    assert result.complete and not result.changes
    assert {"base", "head"} == {json.loads(row["source"])[0] for row in result.coverage}
    assert all(row["status"] == "complete" for row in result.coverage)
