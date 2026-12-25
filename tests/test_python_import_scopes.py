"""Python module candidates need an import root, not a matching leaf name."""

import posixpath
import random
from importlib.machinery import SOURCE_SUFFIXES, FileFinder, SourceFileLoader
from pathlib import Path, PurePosixPath

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services.dependencies import (
    build_dependency_graph,
    build_dependency_observations,
    detect_cycles,
    reconcile_dependencies,
)
from llm_wiki_cli.services.extraction_service import get_inventory_result, resolve_call_edges
from llm_wiki_cli.services.imports import build_module_path_resolver
from llm_wiki_cli.services.inventory_cache import InventoryCacheOptions
from llm_wiki_cli.services.packages import PackageInfo, stamp_inventory_packages


def _module(*imports, **extra):
    return {
        "language": "python",
        "classes": [],
        "functions": [],
        "imports": [
            {"module": name, "name": name, "type": "import"} for name in imports
        ],
        **extra,
    }


def test_nested_stdlib_names_do_not_create_dependencies_or_cycles():
    inventory = {
        "apps/a/src/api.py": _module("logging", "json", "types"),
        "apps/a/src/utils/logging.py": _module("logging"),
        "apps/b/src/utils/logging.py": _module("logging"),
        "libs/helpers/json.py": _module(),
        "libs/helpers/types.py": _module(),
    }
    resolver = build_module_path_resolver(inventory)
    for name in ("logging", "json", "types"):
        assert resolver.candidates(name, "apps/a/src/api.py") == set()
    graph = build_dependency_graph(inventory)
    assert graph["edges"] == []
    assert detect_cycles(graph, import_time_only=True) == []


def test_nearest_src_root_isolated_and_relative_paths_remain_exact():
    inventory = {
        "apps/a/src/api.py": _module("core.settings"),
        "apps/a/src/core/settings.py": _module(),
        "apps/b/src/core/settings.py": _module(),
        "apps/a/src/core/worker.py": _module(),
    }
    resolver = build_module_path_resolver(inventory)
    assert resolver.candidates("core.settings", "apps/a/src/api.py") == {
        "apps/a/src/core/settings.py"
    }
    assert resolver.candidates(".settings", "apps/a/src/core/worker.py") == {
        "apps/a/src/core/settings.py"
    }
    assert resolver.candidates("settings", "apps/a/src/api.py") == set()
    assert resolver.candidates("core.settings", "unscoped.py") == set()


def test_local_stdlib_shadowing_and_root_packages_remain_resolvable():
    inventory = {
        "app.py": _module("logging"),
        "logging.py": _module(),
        "pkg/__init__.py": _module(),
        "pkg/child.py": _module(),
        "elsewhere/pkg/child.py": _module(),
    }
    resolver = build_module_path_resolver(inventory)
    assert resolver.candidates("logging", "app.py") == {"logging.py"}
    assert resolver.import_candidates("pkg", "child", "app.py", import_type="from") == {
        "pkg/child.py"
    }


def test_declared_custom_roots_and_shared_package_imports(tmp_path):
    sources = {
        "apps/a/pyproject.toml": '[project]\nname="a"\n[tool.setuptools.package-dir]\n""="code"\n',
        "libs/shared/pyproject.toml": '[project]\nname="shared"\n[tool.setuptools.packages.find]\nwhere=["lib"]\n',
        "apps/a/code/app.py": "import local\nfrom shared.client import Client\n",
        "apps/a/code/local.py": "VALUE=1\n",
        "libs/shared/lib/shared/client.py": "class Client: pass\n",
        "libs/shared/lib/shared/__init__.py": "",
        "apps/b/code/local.py": "VALUE=2\n",
    }
    for name, text in sources.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    result = get_inventory_result(str(tmp_path), deep=True, include_empty=True)
    resolver = build_module_path_resolver(result.inventory)
    assert resolver.candidates("local", "apps/a/code/app.py") == {
        "apps/a/code/local.py"
    }
    assert resolver.candidates("shared.client", "apps/a/code/app.py") == {
        "libs/shared/lib/shared/client.py"
    }
    assert resolver.candidates("local", "unscoped.py") == set()


def test_ambiguous_declared_packages_are_not_unconditional_graph_edges():
    inventory = {
        "app.py": _module("shared"),
        "one/shared/__init__.py": _module(
            python_import_scope={"root": "one", "search_roots": ["one"]}
        ),
        "two/shared/__init__.py": _module(
            python_import_scope={"root": "two", "search_roots": ["two"]}
        ),
    }
    observation = build_dependency_observations(inventory)["observations"][0]
    assert observation["resolution"] == "ambiguous"
    assert len(observation["candidates"]) == 2
    graph = build_dependency_graph(inventory)
    assert graph["edges"] == []
    assert graph["unresolved"][0]["kind"] == "ambiguous"


def test_changed_packaging_roots_are_restamped_on_cached_inventory(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    for name in ("one", "two"):
        (project / name).mkdir()
        (project / name / "model.py").write_text(
            "class Model: pass\n", encoding="utf-8"
        )
    (project / "app.py").write_text(
        "from model import Model\ndef use(): return Model()\n", encoding="utf-8"
    )
    marker = project / "pyproject.toml"
    marker.write_text(
        '[project]\nname="example"\n[tool.setuptools.package-dir]\n""="one"\n',
        encoding="utf-8",
    )
    options = InventoryCacheOptions(enabled=True, cache_dir=str(tmp_path / "cache"))
    first = get_inventory_result(str(project), deep=True, cache_options=options)
    assert build_module_path_resolver(first.inventory).candidates(
        "model", "app.py"
    ) == {"one/model.py"}
    marker.write_text(marker.read_text().replace('"one"', '"two"'), encoding="utf-8")
    warm = get_inventory_result(str(project), deep=True, cache_options=options)
    cold = get_inventory_result(str(project), deep=True)
    assert warm.cache_stats is not None
    assert warm.cache_stats.hits > 0
    assert warm.inventory == cold.inventory
    assert build_module_path_resolver(warm.inventory).candidates("model", "app.py") == {
        "two/model.py"
    }


def test_unknown_packaging_roots_do_not_fall_back_to_guesses(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname="example"\n[tool.setuptools]\npackage-dir="dynamic"\n',
        encoding="utf-8",
    )
    (tmp_path / "app.py").write_text("import helper\n", encoding="utf-8")
    (tmp_path / "helper.py").write_text("VALUE=1\n", encoding="utf-8")
    result = get_inventory_result(str(tmp_path), deep=True, include_empty=True)
    assert result.inventory["app.py"]["python_import_scope"]["search_roots"] == []
    assert (
        build_module_path_resolver(result.inventory).candidates("helper", "app.py")
        == set()
    )


def _write(root, sources):
    for name, text in sources.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _extract(root, sources):
    _write(root, sources)
    return get_inventory_result(str(root), deep=True).inventory


def _calls(inventory):
    return {
        (edge["from"]["file"], edge["from"]["symbol"], edge["to"]["file"], edge["to"]["symbol"])
        for edge in resolve_call_edges(inventory)
        if edge["kind"] == "internal"
    }


SCRIPTS = {
    "skill/scripts/helper.py": "def work():\n    return 1\n",
    "skill/scripts/app.py": (
        "import helper\nfrom tools.report import show\n\n\n"
        "def main():\n    return show(helper.work())\n"
    ),
    "skill/scripts/tools/__init__.py": "",
    "skill/scripts/tools/report.py": (
        "from helper import work\n\n\ndef show(value):\n    return work() + value\n"
    ),
}


def test_scripts_in_one_folder_are_linked_from_the_repository_root(tmp_path, monkeypatch):
    inventory = _extract(tmp_path, SCRIPTS)
    assert _calls(inventory) == {
        ("skill/scripts/app.py", "main", "skill/scripts/helper.py", "work"),
        ("skill/scripts/app.py", "main", "skill/scripts/tools/report.py", "show"),
        ("skill/scripts/tools/report.py", "show", "skill/scripts/helper.py", "work"),
    }
    monkeypatch.chdir(tmp_path)
    callers = api.callers("skill/scripts/helper.py:work", src_dir=".", wiki_dir="docs/llm_wiki")["callers"]
    assert {(row["file"], row["symbol"]) for row in callers} == {
        ("skill/scripts/app.py", "main"),
        ("skill/scripts/tools/report.py", "show"),
    }
    # Neighbours are no longer mistaken for undeclared packages.
    assert reconcile_dependencies(inventory, str(tmp_path))["languages"] == {}


def test_only_files_that_import_through_a_folder_record_it(tmp_path):
    inventory = _extract(tmp_path, SCRIPTS)
    recorded = {path: data.get("python_import_scope") for path, data in inventory.items()}
    assert recorded == {
        "skill/scripts/helper.py": None,
        "skill/scripts/app.py": {"folder_roots": ["skill/scripts"]},
        "skill/scripts/tools/report.py": {"folder_roots": ["skill/scripts"]},
    }


def test_projects_that_need_no_folder_keep_their_inventory(tmp_path):
    flat = _extract(
        tmp_path / "flat",
        {
            "app.py": "import helper\n\n\ndef run():\n    return helper.x()\n",
            "helper.py": "def x(): pass\n",
            "jobs/json.py": "def loads(): pass\n",
            "jobs/run.py": "import json\n\n\ndef run():\n    return json.loads()\n",
        },
    )
    assert all("python_import_scope" not in data for data in flat.values())
    declared = _extract(
        tmp_path / "declared",
        {
            "pyproject.toml": '[project]\nname="p"\n[tool.setuptools.packages.find]\nwhere=["src"]\n',
            "src/p/__init__.py": "",
            "src/p/a.py": "from p.b import x\n\n\ndef run():\n    return x()\n",
            "src/p/b.py": "def x(): pass\n",
        },
    )
    assert {str(data["python_import_scope"]) for data in declared.values()} == {
        str({"root": ".", "search_roots": ["src"]})
    }


def test_package_neighbours_need_a_qualified_import(tmp_path):
    inventory = _extract(
        tmp_path,
        {
            "app/cache/__init__.py": "",
            "app/cache/redis.py": "class Client: pass\n",
            "app/cache/store.py": "import redis\n\n\ndef open_store():\n    return redis.Client()\n",
        },
    )
    # The empty initializer is not part of the inventory, but it still counts.
    assert "app/cache/__init__.py" not in inventory
    resolver = build_module_path_resolver(inventory)
    assert resolver.candidates("redis", "app/cache/store.py") == set()
    assert resolver.candidates("cache.redis", "app/cache/store.py") == set()
    assert _calls(inventory) == set()


def test_an_initializer_outside_the_selection_still_makes_a_package(tmp_path):
    sources = {"pkg/store.py": "import redis\n", "pkg/redis.py": "class Client: pass\n"}
    _write(tmp_path, {**sources, "pkg/__init__.py": ""})
    for initializer_known, expected in ((True, set()), (False, {"pkg/redis.py"})):
        inventory = {"pkg/store.py": _module("redis"), "pkg/redis.py": _module()}
        stamp_inventory_packages(
            inventory, [], project_root=tmp_path if initializer_known else None
        )
        assert build_module_path_resolver(inventory).candidates("redis", "pkg/store.py") == expected


def test_installed_names_are_not_taken_from_the_folder(tmp_path):
    inventory = _extract(
        tmp_path,
        {
            "jobs/json.py": "def loads(): pass\n",
            "jobs/helper.py": "def load(): pass\n",
            "jobs/stripe.py": (
                "import helper\nimport stripe\n\n\n"
                "def charge():\n    return stripe.charge(helper.load())\n"
            ),
            "jobs/run.py": (
                "import helper\nimport json\n\n\n"
                "def run():\n    return json.loads(helper.load())\n"
            ),
        },
    )
    resolver = build_module_path_resolver(inventory)
    assert resolver.candidates("json", "jobs/run.py") == set()
    assert resolver.candidates("stripe", "jobs/stripe.py") == set()
    assert _calls(inventory) == {
        ("jobs/run.py", "run", "jobs/helper.py", "load"),
        ("jobs/stripe.py", "charge", "jobs/helper.py", "load"),
    }


def test_equally_possible_folders_stay_ambiguous(tmp_path):
    inventory = _extract(
        tmp_path,
        {
            "config.py": "VALUE=1\n\n\ndef load(): pass\n",
            "jobs/config.py": "VALUE=2\n\n\ndef load(): pass\n",
            "jobs/run.py": "import config\n\n\ndef run():\n    return config.load()\n",
            "tools/helper.py": "def help_out(): pass\n",
            "tools/checks/helper.py": "def help_out(): pass\n",
            "tools/checks/run.py": "import helper\n\n\ndef run():\n    return helper.help_out()\n",
        },
    )
    resolver = build_module_path_resolver(inventory)
    assert resolver.candidates("config", "jobs/run.py") == {"config.py", "jobs/config.py"}
    assert resolver.candidates("helper", "tools/checks/run.py") == {
        "tools/helper.py",
        "tools/checks/helper.py",
    }
    assert _calls(inventory) == set()
    rows = build_dependency_observations(inventory)["observations"]
    assert {(row["source_path"], row["resolution"]) for row in rows} == {
        ("jobs/run.py", "ambiguous"),
        ("tools/checks/run.py", "ambiguous"),
    }


def test_import_roots_win_over_folders_further_up(tmp_path):
    inventory = _extract(
        tmp_path,
        {
            "pyproject.toml": '[project]\nname="p"\n[tool.setuptools.packages.find]\nwhere=["src"]\n',
            "settings.py": "VALUE=1\n\n\ndef load(): pass\n",
            "shared.py": "def share(): pass\n",
            "src/settings.py": "VALUE=2\n\n\ndef load(): pass\n",
            "checks/run.py": "import settings\nimport shared\n\n\ndef run():\n    return settings.load(), shared.share()\n",
        },
    )
    resolver = build_module_path_resolver(inventory)
    assert resolver.candidates("settings", "checks/run.py") == {"src/settings.py"}
    assert resolver.candidates("shared", "checks/run.py") == {"shared.py"}


def test_the_own_folder_is_tried_before_other_declared_projects(tmp_path):
    sources = {}
    for name, roots in (("a", "."), ("b", "src")):
        sources[f"services/{name}/pyproject.toml"] = (
            f'[project]\nname="{name}"\n[tool.setuptools.packages.find]\nwhere=["{roots}"]\n'
        )
        sources[f"services/{name}/src/__init__.py"] = ""
        sources[f"services/{name}/src/metrics.py"] = "def count(): pass\n"
    sources["services/b/checks/run.py"] = "from src import metrics\n\n\ndef run():\n    return metrics.count()\n"
    inventory = _extract(tmp_path, sources)
    assert _calls(inventory) == {
        ("services/b/checks/run.py", "run", "services/b/src/metrics.py", "count")
    }


def test_a_project_folder_that_is_a_package_is_not_searched():
    project = PackageInfo("p", ".", "1", "pyproject.toml", ("src",))
    for initializers, expected in (((), {"shared.py"}), (("__init__.py",), set())):
        inventory = {"shared.py": _module(), "checks/run.py": _module("shared")}
        stamp_inventory_packages(inventory, [project], source_paths=initializers)
        assert build_module_path_resolver(inventory).candidates("shared", "checks/run.py") == expected


@pytest.mark.parametrize("recorded", ["jobs", ["other"], ["../jobs"], ["/jobs"], [None], None])
def test_malformed_folder_records_are_ignored(recorded):
    inventory = {
        "jobs/run.py": _module("helper", python_import_scope={"folder_roots": recorded}),
        "jobs/helper.py": _module(),
        "other/helper.py": _module(),
    }
    assert build_module_path_resolver(inventory).candidates("helper", "jobs/run.py") == set()


def test_folders_above_a_declared_project_are_not_searched(tmp_path):
    inventory = _extract(
        tmp_path,
        {
            "shared.py": "def share(): pass\n",
            "libs/pyproject.toml": '[project]\nname="libs"\n',
            "libs/jobs/run.py": "import shared\n\n\ndef run():\n    return shared.share()\n",
        },
    )
    assert build_module_path_resolver(inventory).candidates("shared", "libs/jobs/run.py") == set()


def test_direct_graph_callers_see_the_same_folders(tmp_path):
    _write(
        tmp_path,
        {**SCRIPTS, "pkg/__init__.py": "", "pkg/redis.py": "", "pkg/store.py": "import redis\n"},
    )
    inventory = {
        "skill/scripts/helper.py": _module(),
        "skill/scripts/app.py": _module("helper"),
        "pkg/redis.py": _module(),
        "pkg/store.py": _module("redis"),
    }
    assert build_dependency_graph(inventory, tmp_path)["edges"] == [
        ("skill/scripts/app.py", "skill/scripts/helper.py")
    ]
    # Without a project to look at, an unstamped inventory proves no folder.
    assert build_dependency_graph(inventory)["edges"] == []


def _loaded_by_python(folder, module):
    """The file that Python's own finder loads when *folder* is on the path."""
    locations, origin = [str(folder)], None
    for name in module.split("."):
        finders = (FileFinder(item, (SourceFileLoader, SOURCE_SUFFIXES)) for item in locations)
        spec = next((found for finder in finders if (found := finder.find_spec(name))), None)
        if spec is None:
            return None
        origin, locations = spec.origin, list(spec.submodule_search_locations or ())
    return origin


@pytest.mark.parametrize("seed", range(12))
def test_random_trees_agree_with_the_python_import_system(tmp_path, seed):
    pick = random.Random(seed)
    folders = [""]
    for name in ("one", "two", "three", "four", "five"):
        folders.append(posixpath.join(pick.choice(folders), name))
    initializers = {folder for folder in folders[1:] if pick.random() < 0.4}
    modules = {posixpath.join(folder, name) for folder in folders for name in ("alpha", "beta", "gamma") if pick.random() < 0.5}
    targets = sorted(modules | initializers)
    if not targets:
        return
    sources = {posixpath.join(folder, "__init__.py"): "" for folder in initializers}
    wanted = {}
    for module in sorted(modules):
        names = []
        for _ in range(5):
            parts = pick.choice(targets).split("/")
            names.append(".".join(parts[pick.randrange(len(parts)):]))
        wanted[module + ".py"] = sorted(set(names))
        sources[module + ".py"] = "".join(f"import {name}\n" for name in wanted[module + ".py"]) + "\n\ndef run(): pass\n"
    resolver = build_module_path_resolver(_extract(tmp_path, sources))
    for importer, names in wanted.items():
        above = [parent.as_posix() for parent in PurePosixPath(importer).parents]
        starts = [folder for folder in above if folder not in initializers]
        for name in names:
            possible = {}
            for start in starts:
                loaded = _loaded_by_python(tmp_path / start, name)
                if loaded is None:
                    continue
                path = Path(loaded).relative_to(tmp_path).as_posix()
                if path != importer or "." in name or start == ".":
                    possible[start] = path
            # An empty initializer is no documented module, so it cannot be a target.
            possible = {start: path for start, path in possible.items() if not path.endswith("__init__.py")}
            found = {path for path in resolver.candidates(name, importer) if not path.endswith("__init__.py")}
            case = (seed, importer, name, possible, found)
            nearest = {possible[start] for start in starts[:1] if start in possible}
            if "." in possible:
                assert found == nearest | {possible["."]}, case
            else:
                assert found == set(possible.values()), case
