"""Tests for services/entrypoints.py — entry-point detection and flow assembly."""

from __future__ import annotations

import ast
import inspect
import textwrap

import pytest

from llm_wiki_cli.commands.extract_cmd import get_inventory, resolve_call_edges
from llm_wiki_cli.services import entrypoints as entrypoint_service
from llm_wiki_cli.services import plugins
from llm_wiki_cli.services.entrypoints import (
    build_flow,
    build_flow_detailed,
    detect_entry_points,
    get_detailed_entry_points,
    get_entry_points,
    javascript_flow_limitations,
    read_console_scripts,
    _parse_scripts_section,
)


@pytest.mark.parametrize("surface", ["legacy", "detailed", "recovered"])
def test_unbound_console_declarations_keep_distinct_stable_identities(surface):
    scripts = [{"name": "beta", "module": "missing.second", "attr": "main"},
               {"name": "alpha", "module": "missing.first", "attr": "main"}]

    def selected(records):
        if surface == "legacy":
            return get_entry_points({}, console_scripts=records, include_plugins=False)
        detailed = get_detailed_entry_points({}, console_scripts=records, include_plugins=False)
        assert detailed["coverage"]["observed"] == detailed["coverage"]["emitted"] == 2
        if surface == "detailed":
            return [row["entry"] for row in detailed["observations"] if row["selected"]]
        return entrypoint_service.entry_points_from_detailed_observations(detailed)

    forward = selected(scripts)
    assert [entry["label"] for entry in forward] == ["alpha", "beta"]
    assert len({entry["id"] for entry in forward}) == 2
    assert all(entry["file"] is None and entry["symbol"] == "main" for entry in forward)
    assert selected(list(reversed(scripts))) == forward


def _body_line_count(function) -> int:
    source = textwrap.dedent(inspect.getsource(function))
    function_node = ast.parse(source).body[0]
    assert isinstance(function_node, ast.FunctionDef)
    body = function_node.body
    last_body_line = max(stmt.end_lineno or stmt.lineno for stmt in body)
    return last_body_line - min(stmt.lineno for stmt in body) + 1


def _entry(file, symbol):
    return {
        "id": "x",
        "category": "api",
        "file": file,
        "symbol": symbol,
        "label": symbol,
    }


def _write_project_team_open_style_async_main(tmp_path):
    cli_dir = tmp_path / "src" / "cli"
    cli_dir.mkdir(parents=True)
    (tmp_path / "src" / "__init__.py").write_text("", encoding="utf-8")
    (cli_dir / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "src" / "main.py").write_text(
        textwrap.dedent("""\
        import asyncio
        from src.cli.commands import main as cli_main
        from src.cli.commands import print_banner
        from src.cli.orchestrator import CLIOrchestrator

        async def main_entry():
            cli_main()
            print_banner(None)

        if __name__ == "__main__":
            asyncio.run(main_entry())
    """),
        encoding="utf-8",
    )
    (cli_dir / "commands.py").write_text(
        textwrap.dedent("""\
        def main():
            parse()

        def parse():
            pass

        def print_banner(console):
            pass
    """),
        encoding="utf-8",
    )
    (cli_dir / "orchestrator.py").write_text(
        "class CLIOrchestrator:\n    pass\n", encoding="utf-8"
    )


def _write_detector_plugin(tmp_path, *, body, plugin_id="detector-plugin"):
    plugin_dir = tmp_path / "vendor" / plugin_id
    plugin_dir.mkdir(parents=True)
    module_name = "detectors_" + "_".join(tmp_path.parts[-3:])
    module_name = "".join(
        ch if ch.isalnum() or ch == "_" else "_" for ch in module_name
    )
    (plugin_dir / plugins.MANIFEST_FILENAME).write_text(
        textwrap.dedent(f"""\
        {{
          "id": "{plugin_id}",
          "version": "0.1.0",
          "llm_wiki_version": "*",
          "components": [
            {{
              "type": "entrypoint_detector",
              "id": "worker",
              "entry_point": "{module_name}:detect"
            }}
          ]
        }}
        """),
        encoding="utf-8",
    )
    (plugin_dir / f"{module_name}.py").write_text(
        textwrap.dedent(body), encoding="utf-8"
    )
    plugins.install_plugin(str(plugin_dir), root=tmp_path, yes=True)
    return plugin_dir


class TestGoHttpAstHandlers:
    @pytest.mark.parametrize("file_count", [16, 64])
    def test_handler_lookup_traversals_grow_linearly(self, tmp_path, file_count):
        class CountedInventory(dict):
            visits = 0

            def items(self):
                for item in super().items():
                    self.visits += 1
                    yield item

        class CountedFunctions(list):
            visits = 0

            def __iter__(self):
                for function in super().__iter__():
                    self.visits += 1
                    yield function

        inventory = CountedInventory()
        functions = []
        for index in range(file_count):
            records = CountedFunctions([
                {"name": f"health_{index}"}, {"name": f"other_{index}"}
            ])
            functions.append(records)
            inventory[f"web/handlers_{index}.go"] = {
                "language": "go",
                "go_package": "web",
                "functions": records,
                "frameworks": {"go_http": {"registrations": [
                    {"handler": f"health_{index}", "line": 10},
                    {"handler": f"other_{index}", "line": 11},
                ]}},
            }

        entries = entrypoint_service._detect_go_http_servers(inventory, root=tmp_path)

        assert {(entry["file"], entry["symbol"]) for entry in entries} == {
            (f"web/handlers_{index}.go", f"{name}_{index}")
            for index in range(file_count)
            for name in ("health", "other")
        }
        # Bound work by input size, independently of machine speed.
        assert inventory.visits <= 3 * file_count
        assert sum(records.visits for records in functions) <= 4 * file_count

    def test_only_unique_top_level_handlers_in_the_same_package_resolve(self, tmp_path):
        def go_file(*functions, package="web"):
            return {"language": "go", "go_package": package, "functions": list(functions)}

        registration_file = "internal/web/server.go"
        data = go_file({"name": "method", "receiver": "Server"})
        data["frameworks"] = {"go_http": {"registrations": [
            {"handler": name, "line": 12}
            for name in ("health", "ambiguous", "method", "elsewhere", "other_package", "python", "missing")
        ]}}
        inventory = {
            registration_file: data,
            "internal/web/handlers.go": go_file(
                {"name": "health"}, {"name": "health"}, {"name": "ambiguous"}
            ),
            "internal/web/duplicate.go": go_file({"name": "ambiguous"}),
            "internal/other/handlers.go": go_file({"name": "elsewhere"}),
            "internal/web/external_test.go": go_file({"name": "other_package"}, package="web_test"),
            "internal/web/helpers.py": {"language": "python", "functions": [{"name": "python"}]},
        }

        entries = entrypoint_service._detect_go_http_servers(
            inventory, root=tmp_path, include_details=True
        )

        assert entries == [{
            "category": "http", "file": "internal/web/handlers.go", "symbol": "health",
            "label": "health",
            "__source_line": 12, "__detection_file": registration_file,
        }]

    def test_malformed_handler_records_do_not_hide_valid_registrations(self, tmp_path):
        inventory = {
            "server.go": {
                "language": "go", "go_package": "web",
                "functions": [None, "invalid", {}, {"name": []}, {"name": "health"}],
                "frameworks": {"go_http": {"registrations": [
                    None, "invalid", {}, {"handler": []}, {"handler": "health"},
                ]}},
            },
            "invalid.go": None,
            "invalid_package.go": {
                "language": "go", "go_package": [], "functions": [{"name": "health"}],
                "frameworks": {"go_http": {"registrations": [{"handler": "health"}]}},
            },
        }

        assert entrypoint_service._detect_go_http_servers(inventory, root=tmp_path) == [{
            "category": "http", "file": "server.go", "symbol": "health",
            "label": "health",
        }]


class TestGetEntryPoints:
    def test_stays_decomposed(self):
        assert _body_line_count(get_entry_points) <= 35

    def test_detects_api_exports(self, tmp_path):
        (tmp_path / "api.py").write_text(
            textwrap.dedent("""\
            __all__ = ["extract_source", "_internal", "Service", "MISSING"]

            def extract_source():
                pass

            def _internal():
                pass

            class Service:
                pass
        """)
        )
        inventory = get_inventory(str(tmp_path), deep=True)
        api = [e for e in get_entry_points(inventory) if e["category"] == "api"]
        assert len(api) == 1
        assert api[0]["symbol"] == "extract_source"
        assert api[0]["id"] == "api-extract_source"

    def test_detects_decorated_cli_http_mcp(self, tmp_path):
        (tmp_path / "app.py").write_text(
            textwrap.dedent("""\
            @cli.command
            def build():
                pass

            @app.get("/users")
            def list_users():
                pass

            @server.tool()
            def search():
                pass
        """)
        )
        inventory = get_inventory(str(tmp_path), deep=True)
        by_cat = {e["category"]: e["symbol"] for e in get_entry_points(inventory)}
        assert by_cat["cli"] == "build"
        assert by_cat["http"] == "list_users"
        assert by_cat["mcp"] == "search"

    def test_detects_top_level_argparse_dispatch_commands_only(self, tmp_path):
        (tmp_path / "commands").mkdir()
        (tmp_path / "commands" / "site_cmd.py").write_text(
            "def run(args):\n    return args\n", encoding="utf-8"
        )
        (tmp_path / "services").mkdir()
        for service_name in (
            "bootstrap_runtime",
            "context_service",
            "extraction_service",
            "lint_service",
        ):
            (tmp_path / "services" / f"{service_name}.py").write_text(
                "def run(args):\n    return args\n", encoding="utf-8"
            )
        (tmp_path / "cli.py").write_text(
            textwrap.dedent("""\
            from .commands import site_cmd
            from .services import (
                bootstrap_runtime as bootstrap_cmd,
                context_service as context_cmd,
                extraction_service as extract_cmd,
                lint_service as lint_cmd,
            )

            _COMMAND_MODULES = {
                "bootstrap": bootstrap_cmd,
                "context": context_cmd,
                "extract": extract_cmd,
                "lint": lint_cmd,
                "site": site_cmd,
            }

            def _register_commands(subparsers):
                subparsers.add_parser("bootstrap")
                site_parser = subparsers.add_parser("site")
                site_sub = site_parser.add_subparsers(dest="site_action")
                site_sub.add_parser("export")
                site_sub.add_parser("check")
            """),
            encoding="utf-8",
        )
        inventory = get_inventory(str(tmp_path), deep=True)

        cli_entries = [
            entry for entry in get_entry_points(inventory) if entry["category"] == "cli"
        ]

        assert cli_entries == [
            {
                "category": "cli",
                "file": "commands/site_cmd.py",
                "symbol": "run",
                "label": "site",
                "id": "cli-site",
            },
            {
                "category": "cli",
                "file": "services/bootstrap_runtime.py",
                "symbol": "run",
                "label": "bootstrap",
                "id": "cli-bootstrap",
            },
            {
                "category": "cli",
                "file": "services/context_service.py",
                "symbol": "run",
                "label": "context",
                "id": "cli-context",
            },
            {
                "category": "cli",
                "file": "services/extraction_service.py",
                "symbol": "run",
                "label": "extract",
                "id": "cli-extract",
            },
            {
                "category": "cli",
                "file": "services/lint_service.py",
                "symbol": "run",
                "label": "lint",
                "id": "cli-lint",
            },
        ]

    def test_detects_decorated_nested_handlers(self, tmp_path):
        (tmp_path / "factory.py").write_text(
            textwrap.dedent("""\
            def create_server():
                @server.tool()
                def search(query):
                    return run(query)
                return server
        """)
        )
        inventory = get_inventory(str(tmp_path), deep=True)
        mcp = [e for e in get_entry_points(inventory) if e["category"] == "mcp"]
        assert [e["symbol"] for e in mcp] == ["search"]

    def test_detects_raw_javascript_create_server_as_http_entrypoint(self):
        inventory = {
            "docker/proxy.js": {
                "language": "javascript",
                "imports": [{"module": "node:http", "name": "http"}],
                "functions": [],
                "classes": [],
                "module_calls": [
                    {"name": "createServer", "target": "server", "line": 7}
                ],
            }
        }

        assert get_entry_points(inventory) == [
            {
                "category": "http",
                "file": "docker/proxy.js",
                "symbol": "server",
                "label": "server",
                "id": "http-server",
            }
        ]

    def test_deduplicates_duplicate_javascript_create_server_calls(self):
        inventory = {
            "docker/proxy.js": {
                "language": "javascript",
                "imports": [{"module": "https", "name": "https"}],
                "functions": [],
                "classes": [],
                "module_calls": [
                    {"name": "createServer", "target": "server", "line": 7},
                    {"name": "createServer", "target": "server", "line": 12},
                ],
            }
        }

        entries = get_entry_points(inventory)

        assert [entry["id"] for entry in entries] == ["http-server"]
        assert len(entries) == 1

    def test_resolves_javascript_create_server_named_handler(self):
        inventory = {
            "server.js": {
                "language": "javascript",
                "imports": [{"module": "node:http", "name": "http"}],
                "functions": [{"name": "handleRequest", "kind": "function"}],
                "classes": [],
                "module_calls": [
                    {
                        "name": "createServer",
                        "target": "server",
                        "line": 8,
                        "args": ["handleRequest"],
                    }
                ],
            }
        }

        assert get_entry_points(inventory) == [
            {
                "category": "http",
                "file": "server.js",
                "symbol": "handleRequest",
                "label": "handleRequest",
                "id": "http-handleRequest",
            }
        ]

    def test_falls_back_for_inline_javascript_create_server_handler(self):
        inventory = {
            "server.js": {
                "language": "javascript",
                "imports": [{"module": "node:http", "name": "http"}],
                "functions": [{"name": "helper", "kind": "function"}],
                "classes": [],
                "module_calls": [
                    {"name": "createServer", "target": "server", "line": 8}
                ],
            }
        }

        assert get_entry_points(inventory)[0]["symbol"] == "server"

    def test_detects_go_net_http_server_patterns(self, tmp_path):
        server = tmp_path / "internal" / "web" / "server.go"
        server.parent.mkdir(parents=True)
        server.write_text(
            textwrap.dedent("""\
            package web

            import "net/http"

            func dashboard(w http.ResponseWriter, r *http.Request) {}

            func main() {
                http.HandleFunc("/dashboard", dashboard)
                srv := &http.Server{Addr: ":8080"}
                _ = srv.ListenAndServe()
            }
            """),
            encoding="utf-8",
        )
        inventory = {
            "internal/web/server.go": {
                "language": "go",
                "imports": [{"module": "net/http", "name": "http"}],
                "functions": [{"name": "dashboard"}, {"name": "main"}],
                "classes": [],
            }
        }

        http_entries = [
            entry
            for entry in get_entry_points(inventory, root=tmp_path)
            if entry["category"] == "http"
        ]

        assert {
            "category": "http",
            "file": "internal/web/server.go",
            "symbol": "dashboard",
            "label": "dashboard",
            "id": "http-dashboard",
        } in http_entries

        inventory["internal/web/server.go"]["frameworks"] = {"go_http": {}}
        assert not [
            entry for entry in get_entry_points(inventory, root=tmp_path)
            if entry["category"] == "http"
        ]

    def test_detects_haskell_servant_warp_server_patterns(self, tmp_path):
        app = tmp_path / "hls-analysis" / "app" / "Main.hs"
        app.parent.mkdir(parents=True)
        app.write_text(
            textwrap.dedent("""\
            module Main where

            import Network.Wai (Application)
            import Network.Wai.Handler.Warp (run)
            import Servant (serve)

            app :: Application
            app = serve api server

            main :: IO ()
            main = run 8080 app
            """),
            encoding="utf-8",
        )
        inventory = {
            "hls-analysis/app/Main.hs": {
                "language": "haskell",
                "imports": [
                    {"module": "Network.Wai", "qualified": False, "alias": None},
                    {
                        "module": "Network.Wai.Handler.Warp",
                        "qualified": False,
                        "alias": None,
                    },
                    {"module": "Servant", "qualified": False, "alias": None},
                ],
                "functions": [
                    {"name": "app", "kind": "signature", "signature": "Application"},
                    {"name": "app", "kind": "value"},
                    {"name": "main", "kind": "signature", "signature": "IO ()"},
                    {"name": "main", "kind": "function"},
                ],
                "classes": [],
            }
        }

        http_entries = [
            entry
            for entry in get_entry_points(inventory, root=tmp_path)
            if entry["category"] == "http"
        ]

        assert {
            "category": "http",
            "file": "hls-analysis/app/Main.hs",
            "symbol": "app",
            "label": "app",
            "id": "http-app",
        } in http_entries

    def test_javascript_flow_limitations_warns_for_uncovered_create_server(self):
        inventory = {
            "not-node-server.js": {
                "language": "javascript",
                "imports": [{"module": "custom-framework", "name": "framework"}],
                "functions": [],
                "classes": [],
                "module_calls": [
                    {"name": "createServer", "target": "server", "line": 8}
                ],
            }
        }

        assert [entry["id"] for entry in get_entry_points(inventory)] == []
        assert javascript_flow_limitations(inventory, []) == [
            {
                "file": "not-node-server.js",
                "line": 8,
                "message": (
                    "JavaScript HTTP flow detection for createServer at line 8 "
                    "is still advisory for patterns outside raw "
                    "http.createServer/https.createServer; add an entry-point "
                    "detector plugin to generate flow pages for this file."
                ),
            }
        ]

    def test_bare_http_decorator_is_ignored(self, tmp_path):
        (tmp_path / "m.py").write_text("@get\ndef fetch():\n    pass\n")
        inventory = get_inventory(str(tmp_path), deep=True)
        assert [e for e in get_entry_points(inventory) if e["category"] == "http"] == []

    def test_detects_main_block_process(self, tmp_path):
        (tmp_path / "cli.py").write_text(
            textwrap.dedent("""\
            def main():
                pass

            if __name__ == "__main__":
                main()
        """)
        )
        inventory = get_inventory(str(tmp_path), deep=True)
        proc = [e for e in get_entry_points(inventory) if e["category"] == "process"]
        assert proc[0]["symbol"] == "main"
        assert proc[0]["label"] == "cli"

    def test_resolves_console_script_to_file(self, tmp_path):
        (tmp_path / "pkg").mkdir()
        (tmp_path / "pkg" / "cli.py").write_text("def main():\n    pass\n")
        inventory = get_inventory(str(tmp_path), deep=True)
        scripts = [{"name": "tool", "module": "pkg.cli", "attr": "main"}]
        proc = [
            e
            for e in get_entry_points(inventory, console_scripts=scripts)
            if e["label"] == "tool"
        ]
        assert proc[0]["file"] == "pkg/cli.py"
        assert proc[0]["symbol"] == "main"

    def test_console_script_uses_package_roots_and_preserves_ambiguity(self, tmp_path):
        project = tmp_path / "pyproject.toml"
        project.write_text('[project]\nname = "sample"\n[project.scripts]\n'
                           'llm-wiki = "llm_wiki_cli.cli:main"\n'
                           '[tool.setuptools.packages.find]\nwhere = ["src", "other"]\n')
        scripts = read_console_scripts(str(tmp_path))

        def detected():
            inventory = get_inventory(str(tmp_path), deep=True)
            details = get_detailed_entry_points(inventory, console_scripts=scripts, include_plugins=False)
            entry, = entrypoint_service.entry_points_from_detailed_observations(details)
            assert entry["id"] == "process-llm-wiki"
            return entry["file"]

        for root, expected in (("src", "src/llm_wiki_cli/cli.py"), ("other", None)):
            path = tmp_path / root / "llm_wiki_cli" / "cli.py"
            path.parent.mkdir(parents=True)
            path.write_text("def main(): pass\n")
            assert detected() == expected

    def test_main_block_and_console_script_collapse_to_one(self, tmp_path):
        (tmp_path / "cli.py").write_text(
            textwrap.dedent("""\
            def main():
                pass

            if __name__ == "__main__":
                main()
        """)
        )
        inventory = get_inventory(str(tmp_path), deep=True)
        scripts = [{"name": "mytool", "module": "cli", "attr": "main"}]
        proc = [
            e
            for e in get_entry_points(inventory, console_scripts=scripts)
            if e["category"] == "process"
        ]
        assert len(proc) == 1
        assert (
            proc[0]["label"] == "mytool"
        )  # the specific script name wins over the stem

    def test_ids_are_unique_and_deterministic(self, tmp_path):
        (tmp_path / "a.py").write_text('__all__ = ["run"]\n\ndef run():\n    pass\n')
        (tmp_path / "b.py").write_text('__all__ = ["run"]\n\ndef run():\n    pass\n')
        inventory = get_inventory(str(tmp_path), deep=True)
        eps = get_entry_points(inventory)
        ids = [e["id"] for e in eps]
        assert len(ids) == len(set(ids))
        assert {"api-run-a", "api-run-b"} == set(ids)
        assert get_entry_points(inventory) == eps  # deterministic across runs

    def test_detailed_entries_add_detector_evidence_without_changing_legacy(
        self, tmp_path
    ):
        (tmp_path / "api.py").write_text(
            '__all__ = ["run"]\n\ndef run():\n    pass\n', encoding="utf-8"
        )
        inventory = get_inventory(str(tmp_path), deep=True)
        legacy = get_entry_points(inventory, include_plugins=False)

        result = get_detailed_entry_points(inventory, include_plugins=False)

        assert get_entry_points(inventory, include_plugins=False) == legacy
        assert legacy == [
            {
                "category": "api",
                "file": "api.py",
                "symbol": "run",
                "label": "run",
                "id": "api-run",
            }
        ]
        assert result == {
            "schema_version": "llm-wiki-entrypoint-observations/v1",
            "observations": [
                {
                    "entry": legacy[0],
                    "detector": {
                        "id": "builtin.api-export",
                        "version": "3",
                        "reason": "non-private local function is listed in __all__",
                        "source_location": {
                            "source_path": "api.py",
                            "line": 3,
                        },
                        "plugin_component": None,
                    },
                    "selected": True,
                }
            ],
            "coverage": {
                "observed": 1,
                "emitted": 1,
                "limit": None,
                "truncated": False,
                "omitted": 0,
                "limitations": [
                    "static-entrypoint-detection-does-not-claim-runtime-reachability"
                ],
            },
        }

    def test_detailed_javascript_observations_preserve_each_detection(self):
        calls = [
            {"name": "createServer", "target": "server", "line": 12},
            {"name": "createServer", "target": "server", "line": 7},
        ]
        forward = {
            "server.js": {
                "language": "javascript",
                "imports": [{"module": "node:http", "name": "http"}],
                "functions": [],
                "classes": [],
                "module_calls": list(calls),
            },
            "other.js": {
                "language": "javascript",
                "imports": [],
                "functions": [],
                "classes": [],
            },
        }
        reverse = {
            "other.js": forward["other.js"],
            "server.js": {
                **forward["server.js"],
                "module_calls": list(reversed(calls)),
            },
        }

        first = get_detailed_entry_points(forward, include_plugins=False)
        second = get_detailed_entry_points(reverse, include_plugins=False)

        assert get_entry_points(forward, include_plugins=False) == [
            {
                "category": "http",
                "file": "server.js",
                "symbol": "server",
                "label": "server",
                "id": "http-server",
            }
        ]
        assert first == second
        assert first["coverage"]["observed"] == 2
        assert first["coverage"]["emitted"] == 2
        assert [
            observation["detector"]["source_location"]["line"]
            for observation in first["observations"]
        ] == [7, 12]

    def test_installed_plugin_detector_adds_entry_point(self, tmp_path):
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                assert "tasks.py" in inventory
                return [{
                    "id": "ignored-by-core",
                    "category": "task",
                    "file": "tasks.py",
                    "symbol": "handle",
                    "label": "task-handler",
                }]
            """,
        )
        (tmp_path / "tasks.py").write_text("def handle():\n    return 1\n")
        inventory = get_inventory(str(tmp_path), deep=True)

        result = detect_entry_points(inventory, root=tmp_path)

        assert result.warnings == []
        assert {
            "id": "task-task-handler",
            "category": "task",
            "file": "tasks.py",
            "symbol": "handle",
            "label": "task-handler",
        } in result.entries

        with_provenance = detect_entry_points(
            inventory,
            root=tmp_path,
            include_provenance=True,
        )
        plugin_entry = next(
            entry for entry in with_provenance.entries if entry["category"] == "task"
        )
        assert plugin_entry["detector"] == "plugin:detector-plugin/worker@0.1.0"

    def test_detailed_plugin_entry_identifies_component_reason_and_location(
        self, tmp_path
    ):
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                return [{
                    "category": "task",
                    "file": "tasks.py",
                    "symbol": "handle",
                    "label": "task-handler",
                    "reason": "registered by the task worker",
                    "line": 1,
                }]
            """,
        )
        (tmp_path / "tasks.py").write_text(
            "def handle():\n    return 1\n", encoding="utf-8"
        )
        inventory = get_inventory(str(tmp_path), deep=True)

        result = get_detailed_entry_points(inventory, root=tmp_path)
        observation = result["observations"][0]

        assert observation["entry"]["id"] == "task-task-handler"
        assert observation["detector"] == {
            "id": "plugin:detector-plugin/worker",
            "version": "0.1.0",
            "reason": "registered by the task worker",
            "source_location": {"source_path": "tasks.py", "line": 1},
            "plugin_component": "detector-plugin/worker",
        }
        assert observation["selected"] is True

    def test_detailed_recovery_preserves_the_legacy_winning_detector(
        self, tmp_path
    ):
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                return [{
                    "category": "http",
                    "file": "server.js",
                    "symbol": "server",
                    "label": "public-http-server",
                }]
            """,
        )
        inventory = {
            "server.js": {
                "language": "javascript",
                "imports": [{"module": "node:http", "name": "http"}],
                "functions": [],
                "classes": [],
                "module_calls": [
                    {"name": "createServer", "target": "server", "line": 7}
                ],
            }
        }

        legacy = detect_entry_points(
            inventory,
            root=tmp_path,
            include_provenance=True,
        ).entries
        detailed = get_detailed_entry_points(inventory, root=tmp_path)
        recovered = entrypoint_service.entry_points_from_detailed_observations(
            detailed,
            include_provenance=True,
        )

        assert recovered == legacy
        selected = [
            observation
            for observation in detailed["observations"]
            if observation["selected"]
        ]
        assert len(selected) == 1
        assert selected[0]["detector"]["id"].startswith("plugin:")

    def test_get_entry_points_can_exclude_plugin_discovery(
        self, tmp_path, monkeypatch
    ):
        inventory = {
            "api.py": {
                "classes": [],
                "functions": [{"name": "run"}],
                "all_exports": ["run"],
            }
        }

        monkeypatch.setattr(
            entrypoint_service,
            "entrypoint_detector_components",
            lambda **_kwargs: (_ for _ in ()).throw(
                AssertionError("plugin discovery must remain disabled")
            ),
        )

        entries = get_entry_points(
            inventory,
            root=tmp_path,
            fallback_root=tmp_path.parent,
            include_plugins=False,
        )

        assert [entry["id"] for entry in entries] == ["api-run"]

    def test_plugin_detector_falls_back_to_cwd_root(self, tmp_path):
        source = tmp_path / "source"
        source.mkdir()
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                return [{
                    "category": "task",
                    "file": "tasks.py",
                    "symbol": "handle",
                    "label": "fallback-task",
                }]
            """,
        )
        (source / "tasks.py").write_text("def handle():\n    return 1\n")
        inventory = get_inventory(str(source), deep=True)

        result = detect_entry_points(inventory, root=source, fallback_root=tmp_path)

        assert [entry["id"] for entry in result.entries] == ["task-fallback-task"]

    def test_source_root_plugin_detector_wins_over_cwd_fallback(self, tmp_path):
        source = tmp_path / "source"
        source.mkdir()
        _write_detector_plugin(
            source,
            body="""
            def detect(inventory):
                return [{
                    "category": "task",
                    "file": "tasks.py",
                    "symbol": "handle",
                    "label": "source-task",
                }]
            """,
        )
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                return [{
                    "category": "task",
                    "file": "tasks.py",
                    "symbol": "handle",
                    "label": "fallback-task",
                }]
            """,
            plugin_id="fallback-detector-plugin",
        )
        (source / "tasks.py").write_text("def handle():\n    return 1\n")
        inventory = get_inventory(str(source), deep=True)

        result = detect_entry_points(inventory, root=source, fallback_root=tmp_path)

        assert [entry["id"] for entry in result.entries] == ["task-source-task"]

    def test_plugin_detector_failure_warns_and_keeps_builtins(self, tmp_path):
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                raise RuntimeError("detector exploded")
            """,
        )
        (tmp_path / "api.py").write_text('__all__ = ["run"]\n\ndef run():\n    pass\n')
        inventory = get_inventory(str(tmp_path), deep=True)

        result = detect_entry_points(inventory, root=tmp_path)

        assert [entry["id"] for entry in result.entries] == ["api-run"]
        assert len(result.warnings) == 1
        assert "detector-plugin/worker" in result.warnings[0]
        assert "detector exploded" in result.warnings[0]

    def test_plugin_entry_collisions_use_existing_stable_ids(self, tmp_path):
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                return [{
                    "category": "api",
                    "file": "b.py",
                    "symbol": "run",
                    "label": "run",
                }]
            """,
        )
        (tmp_path / "a.py").write_text('__all__ = ["run"]\n\ndef run():\n    pass\n')
        (tmp_path / "b.py").write_text("def run():\n    pass\n")
        inventory = get_inventory(str(tmp_path), deep=True)

        result = detect_entry_points(inventory, root=tmp_path)

        assert [entry["id"] for entry in result.entries] == ["api-run-a", "api-run-b"]

    def test_invalid_plugin_records_warn_without_crashing(self, tmp_path):
        _write_detector_plugin(
            tmp_path,
            body="""
            def detect(inventory):
                return [{"category": "bad category", "symbol": "run"}]
            """,
        )
        inventory = {"api.py": {"functions": [{"name": "run"}], "classes": []}}

        result = detect_entry_points(inventory, root=tmp_path)

        assert result.entries == []
        assert len(result.warnings) == 1
        assert "bad category" in result.warnings[0]

        detailed = get_detailed_entry_points({}, root=tmp_path)
        assert detailed["observations"] == []
        assert detailed["coverage"] == {
            "observed": 1,
            "emitted": 0,
            "limit": None,
            "truncated": True,
            "omitted": 1,
            "limitations": [
                "plugin-entrypoint-records-invalid",
                "static-entrypoint-detection-does-not-claim-runtime-reachability",
            ],
        }


class TestBuildFlow:
    def test_stays_decomposed(self):
        assert _body_line_count(build_flow) <= 35

    def _edges(self, tmp_path, name, body):
        (tmp_path / name).write_text(textwrap.dedent(body))
        inventory = get_inventory(str(tmp_path), deep=True)
        return resolve_call_edges(inventory)

    def test_traces_internal_call_path(self, tmp_path):
        edges = self._edges(
            tmp_path,
            "m.py",
            """\
            def entry():
                step_one()

            def step_one():
                step_two()

            def step_two():
                pass
        """,
        )
        flow = build_flow(_entry("m.py", "entry"), edges)
        assert [(s["symbol"], s["depth"]) for s in flow["steps"]] == [
            ("entry", 0),
            ("step_one", 1),
            ("step_two", 2),
        ]
        assert flow["truncated"] is False
        assert flow["modules_touched"] == ["m.py"]

    def test_external_calls_are_leaf_steps(self, tmp_path):
        edges = self._edges(
            tmp_path,
            "m.py",
            """\
            import os

            def entry():
                return os.getcwd()
        """,
        )
        flow = build_flow(_entry("m.py", "entry"), edges)
        external = [s for s in flow["steps"] if s["kind"] == "external"]
        assert external[0]["symbol"] == "getcwd"

    def test_cycles_terminate(self, tmp_path):
        edges = self._edges(
            tmp_path,
            "m.py",
            """\
            def ping():
                pong()

            def pong():
                ping()
        """,
        )
        flow = build_flow(_entry("m.py", "ping"), edges)
        assert [s["symbol"] for s in flow["steps"]] == ["ping", "pong", "ping"]

    def test_depth_bound_marks_truncation(self, tmp_path):
        edges = self._edges(
            tmp_path,
            "m.py",
            """\
            def a():
                b()
            def b():
                c()
            def c():
                d()
            def d():
                pass
        """,
        )
        flow = build_flow(_entry("m.py", "a"), edges, max_depth=2)
        assert max(s["depth"] for s in flow["steps"]) == 2
        assert flow["truncated"] is True

    def test_detailed_flow_preserves_exact_reachable_step_coverage(self, tmp_path):
        edges = self._edges(
            tmp_path,
            "m.py",
            """\
            def a():
                b()
            def b():
                c()
            def c():
                d()
            def d():
                pass
        """,
        )
        entry = _entry("m.py", "a")

        legacy = build_flow(entry, edges, max_depth=2)
        detailed = build_flow_detailed(entry, edges, max_depth=2)

        assert {
            key: value
            for key, value in detailed.items()
            if key not in {"schema_version", "coverage"}
        } == legacy
        assert detailed["schema_version"] == "llm-wiki-flow-observations/v1"
        assert detailed["coverage"]["steps"] == {
            "observed": 4,
            "emitted": 3,
            "omitted": 1,
            "limit": None,
            "depth_limit": 2,
            "truncated": True,
            "limitations": ["flow-steps-are-statically-inferred"],
        }

    def test_async_main_guard_process_flow_expands_to_wrapped_entrypoint(
        self, tmp_path
    ):
        _write_project_team_open_style_async_main(tmp_path)
        inventory = get_inventory(str(tmp_path), deep=True)
        entry = [
            entry
            for entry in get_entry_points(inventory)
            if entry["id"] == "process-main"
        ][0]
        edges = resolve_call_edges(inventory)

        flow = build_flow(entry, edges)
        truncated = build_flow(entry, edges, max_depth=1)

        assert entry["symbol"] == "__main__"
        assert entry["file"] == "src/main.py"
        assert entry["related_modules"] == [
            "src/cli/commands.py",
            "src/cli/orchestrator.py",
        ]
        assert [
            (step["symbol"], step["kind"], step["file"], step["depth"])
            for step in flow["steps"]
        ] == [
            ("__main__", "entry", "src/main.py", 0),
            ("run", "external", None, 1),
            ("main_entry", "internal", "src/main.py", 1),
            ("main", "internal", "src/cli/commands.py", 2),
            ("parse", "internal", "src/cli/commands.py", 3),
            ("print_banner", "internal", "src/cli/commands.py", 2),
        ]
        assert flow["modules_touched"] == ["src/main.py", "src/cli/commands.py"]
        assert flow["related_modules"] == [
            "src/cli/commands.py",
            "src/cli/orchestrator.py",
        ]
        assert truncated["truncated"] is True
        assert [step["symbol"] for step in truncated["steps"]] == [
            "__main__",
            "run",
            "main_entry",
        ]


class TestConsoleScripts:
    def test_parses_project_scripts_section(self):
        text = textwrap.dedent("""\
            [project]
            name = "x"

            [project.scripts]
            llm-wiki = "llm_wiki_cli.cli:main"
            other = "pkg.mod:run"

            [tool.foo]
            bar = "baz"
        """)
        assert _parse_scripts_section(text) == [
            {"name": "llm-wiki", "module": "llm_wiki_cli.cli", "attr": "main"},
            {"name": "other", "module": "pkg.mod", "attr": "run"},
        ]

    def test_read_console_scripts_missing_file(self, tmp_path):
        assert read_console_scripts(str(tmp_path)) == []

    def test_read_console_scripts_from_pyproject(self, tmp_path):
        (tmp_path / "pyproject.toml").write_text(
            '[project.scripts]\ntool = "pkg.cli:main"\n'
        )
        assert read_console_scripts(str(tmp_path)) == [
            {"name": "tool", "module": "pkg.cli", "attr": "main"}
        ]
