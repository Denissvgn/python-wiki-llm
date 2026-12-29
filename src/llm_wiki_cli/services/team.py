"""Shared team policy and conservative wiki conflict resolution."""

from __future__ import annotations

from llm_wiki_engine.layout import DEFAULT_LAYOUT

import hashlib
import json
import re
import stat
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ..config import DEFAULT_WIKI_DIR
from llm_wiki_engine.io import decode_markdown_bytes, read_md, write_json_atomic
from llm_wiki_engine.request_json import parse_request
from .plugins import PluginError, iter_components
from llm_wiki_engine.validation import (
    require_exact_fields,
    require_portable_relative_path,
    require_string_list,
    resolve_portable_workspace_path,
)

if TYPE_CHECKING:
    from .source_snapshot import SourceSnapshot
    from .wiki_merge import ConflictResolver, Resolution
    from llm_wiki_engine.sync_manifest import SyncManifest

TEAM_CONFIG_PATH = Path(".llm-wiki") / "team.json"
TEAM_CONFIG_VERSION = 1
CONFLICT_MARKERS = ("<<<<<<<", "=======", ">>>>>>>")

DEFAULT_TEAM_CONFIG: dict[str, Any] = {
    "version": TEAM_CONFIG_VERSION,
    "wiki_dir": DEFAULT_WIKI_DIR,
    "conventions": {
        "required_files": ["index.md", "log.md"],
        "required_dirs": ["entities", "modules", "workflows", "infrastructure"],
        "require_log": True,
        "canonical_naming": True,
        "required_entity_sections": [
            "Description",
            "Attributes",
            "Methods",
            "Relationships",
        ],
        "required_module_sections": ["Description"],
        "required_infrastructure_sections": [],
        "workflow_filename_pattern": r"^[A-Za-z0-9_.-]+$",
    },
    "agent": {
        "prompt_template": None,
        "required_lint_rules": [],
        "required_skills": [],
    },
}

_TOP_LEVEL_KEYS = {"version", "wiki_dir", "conventions", "agent", "ownership"}
OWNERSHIP_BRANCH = "branch"
OWNERSHIP_TRUNK = "trunk"
_OWNERSHIP_KEYS = {"mode", "trunk", "writer_branches", "authored_paths"}
_DEFAULT_TRUNK = "main"
_DEFAULT_AUTHORED_PATHS = ("guides",)
_CONVENTION_KEYS = {
    "required_files",
    "required_dirs",
    "require_log",
    "canonical_naming",
    "required_entity_sections",
    "required_module_sections",
    "required_infrastructure_sections",
    "workflow_filename_pattern",
}
_AGENT_KEYS = {"prompt_template", "required_lint_rules", "required_skills"}


class TeamConflictError(ValueError):
    """The conflicts of a wiki cannot be decided yet."""


class TeamConfigError(ValueError):
    """Raised when `.llm-wiki/team.json` is invalid."""


@dataclass(frozen=True)
class WikiOwnership:
    """Which branches may write generated wiki state.

    ``branch`` lets every branch sync its own copy. ``trunk`` reserves
    generated state for the trunk and the named writer branches, so other
    branches never carry it and cannot conflict on it.
    """

    mode: str = OWNERSHIP_BRANCH
    trunk: str = _DEFAULT_TRUNK
    writer_branches: tuple[str, ...] = ()
    authored_paths: tuple[str, ...] = _DEFAULT_AUTHORED_PATHS

    @property
    def trunk_owned(self) -> bool:
        return self.mode == OWNERSHIP_TRUNK

    def may_write(self, branch: str | None) -> bool:
        """Return whether ``branch`` may write generated wiki state."""
        if not self.trunk_owned:
            return True
        return branch is not None and (
            branch == self.trunk or branch in self.writer_branches
        )

    def is_authored(self, wiki_relative_path: str) -> bool:
        """Return whether a wiki-relative path is authored, not generated."""
        return any(
            wiki_relative_path == prefix or wiki_relative_path.startswith(prefix + "/")
            for prefix in self.authored_paths
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "trunk": self.trunk,
            "writer_branches": list(self.writer_branches),
            "authored_paths": list(self.authored_paths),
        }


def _validate_branch_name(value: Any, field: str) -> str:
    if (
        not isinstance(value, str)
        or not value
        or value != value.strip()
        or value.startswith(("-", "/"))
        or value.endswith(("/", ".lock", "."))
        or ".." in value
        or "//" in value
        or "@{" in value
        or any(ord(char) < 0x21 or char in "~^:?*[\\\x7f" for char in value)
    ):
        raise TeamConfigError(f"{field} must be a plain Git branch name.")
    return value


def _validate_authored_path(relative: str) -> None:
    try:
        require_portable_relative_path(relative)
    except (TypeError, ValueError) as exc:
        raise TeamConfigError(
            f"ownership.authored_paths contains an invalid wiki-relative path: {relative!r}"
        ) from exc


def _validate_ownership(value: Any) -> None:
    if not isinstance(value, dict):
        raise TeamConfigError("ownership must be an object.")
    _reject_unknown_keys(value, _OWNERSHIP_KEYS, "ownership")
    if value.get("mode") not in {OWNERSHIP_BRANCH, OWNERSHIP_TRUNK}:
        raise TeamConfigError(
            f"ownership.mode must be {OWNERSHIP_BRANCH!r} or {OWNERSHIP_TRUNK!r}."
        )
    if "trunk" in value:
        _validate_branch_name(value["trunk"], "ownership.trunk")
    if "writer_branches" in value:
        for branch in _ensure_string_list(
            value["writer_branches"], "ownership.writer_branches"
        ):
            _validate_branch_name(branch, "ownership.writer_branches")
    if "authored_paths" in value:
        for relative in _ensure_string_list(
            value["authored_paths"], "ownership.authored_paths"
        ):
            _validate_authored_path(relative)


def wiki_ownership(config: Any) -> WikiOwnership:
    """Return the ownership a validated team config declares.

    A missing config or a config without ``ownership`` keeps the per-branch
    behaviour.
    """
    declared = config.get("ownership") if config is not None else None
    if declared is None:
        return WikiOwnership()
    return WikiOwnership(
        mode=declared["mode"],
        trunk=declared.get("trunk", _DEFAULT_TRUNK),
        writer_branches=tuple(declared.get("writer_branches", ())),
        authored_paths=tuple(
            path.rstrip("/")
            for path in declared.get("authored_paths", _DEFAULT_AUTHORED_PATHS)
        ),
    )


def ownership_root(value: str) -> str:
    """Canonicalize redundant POSIX separators and dots while rejecting traversal."""
    return "." if value == "." else require_portable_relative_path(value, normalize_posix_spelling=True)


def accepted_ownership(raw: bytes | None, *, wiki_dir: str) -> WikiOwnership:
    """Resolve only a verified Git blob or its proven absence, never the worktree."""
    if raw is None:
        return WikiOwnership()
    try:
        config = validate_team_config(parse_request(raw))
        if type(config["version"]) is not int or ownership_root(config["wiki_dir"]) != ownership_root(wiki_dir):
            raise TeamConfigError("Unexpected team policy version or wiki root")
        return wiki_ownership(config)
    except (TypeError, ValueError, RecursionError) as exc:
        raise TeamConfigError("Invalid or incompatible accepted team policy") from exc


@dataclass(frozen=True)
class TeamPolicyContext:
    """One command's resolved policy and project-anchored wiki identity."""

    config: dict[str, Any] | None
    wiki_dir: str
    root: Path


@dataclass(frozen=True)
class TeamConventionRequest:
    """Inputs needed to check wiki files against team conventions."""

    config: dict[str, Any]
    wiki_dir: str | Path
    src_dir: str
    inventory: dict[str, Any]
    docker_inventory: dict[str, Any] | None = None
    yaml_infrastructure_inventory: dict[str, Any] | None = None
    manifest: SyncManifest | None = None

    @property
    def wiki_path(self) -> Path:
        return Path(self.wiki_dir)


def default_team_config(
    wiki_dir: str = DEFAULT_WIKI_DIR, *, ownership: dict[str, Any] | None = None
) -> dict[str, Any]:
    config = deepcopy(DEFAULT_TEAM_CONFIG)
    config["wiki_dir"] = wiki_dir
    if ownership is not None:
        config["ownership"] = deepcopy(ownership)
    return config


def team_config_path(root: str | Path = ".") -> Path:
    return Path(root) / TEAM_CONFIG_PATH


def write_default_team_config(
    wiki_dir: str = DEFAULT_WIKI_DIR,
    *,
    root: str | Path = ".",
    ownership: dict[str, Any] | None = None,
) -> Path:
    path = team_config_path(root)
    config = validate_team_config(default_team_config(wiki_dir, ownership=ownership))
    return write_json_atomic(path, config)


def _reject_unknown_keys(data: dict[str, Any], allowed: set[str], scope: str) -> None:
    return require_exact_fields(
        data,
        allowed=allowed,
        required=(),
        mapping_error=TeamConfigError(f"{scope} must be a mapping"),
        missing_error=lambda _fields: AssertionError("no required fields"),
        unknown_error=lambda fields: TeamConfigError(
            f"{scope} contains unknown key(s): {', '.join(fields)}"
        ),
    )


def _ensure_string_list(value: Any, field: str) -> list[str]:
    return require_string_list(
        value,
        error=TeamConfigError(f"{field} must be a list of strings."),
    )


def _validate_required_relative_path(relative: str, key: str) -> str:
    try:
        return require_portable_relative_path(relative)
    except (TypeError, ValueError) as exc:
        raise TeamConfigError(f"conventions.{key} contains an invalid wiki-relative path: {relative!r}") from exc


def _resolve_required_path(wiki_path: Path, relative: str) -> Path:
    return resolve_portable_workspace_path(
        wiki_path, relative,
        path_error=TeamConfigError(f"Invalid required wiki path: {relative!r}"),
        escape_error=TeamConfigError(f"Required path escapes the configured wiki: {relative!r}"),
    )


def validate_team_config(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise TeamConfigError("team config must be a JSON object.")
    _reject_unknown_keys(data, _TOP_LEVEL_KEYS, "team config")

    if data.get("version") != TEAM_CONFIG_VERSION:
        raise TeamConfigError(f"version must be {TEAM_CONFIG_VERSION}.")
    if not isinstance(data.get("wiki_dir"), str) or not data["wiki_dir"]:
        raise TeamConfigError("wiki_dir must be a non-empty string.")

    conventions = data.get("conventions")
    if not isinstance(conventions, dict):
        raise TeamConfigError("conventions must be an object.")
    _reject_unknown_keys(conventions, _CONVENTION_KEYS, "conventions")
    for key in (
        "required_files",
        "required_dirs",
        "required_entity_sections",
        "required_module_sections",
        "required_infrastructure_sections",
    ):
        _ensure_string_list(conventions.get(key), f"conventions.{key}")
    for key in ("required_files", "required_dirs"):
        for relative in conventions[key]:
            _validate_required_relative_path(relative, key)
    if not isinstance(conventions.get("require_log"), bool):
        raise TeamConfigError("conventions.require_log must be a boolean.")
    if not isinstance(conventions.get("canonical_naming"), bool):
        raise TeamConfigError("conventions.canonical_naming must be a boolean.")
    pattern = conventions.get("workflow_filename_pattern")
    if pattern is not None:
        if not isinstance(pattern, str):
            raise TeamConfigError(
                "conventions.workflow_filename_pattern must be a string or null."
            )
        try:
            re.compile(pattern)
        except re.error as exc:
            raise TeamConfigError(
                f"conventions.workflow_filename_pattern is invalid: {exc}"
            ) from exc

    agent = data.get("agent")
    if not isinstance(agent, dict):
        raise TeamConfigError("agent must be an object.")
    _reject_unknown_keys(agent, _AGENT_KEYS, "agent")
    prompt_template = agent.get("prompt_template")
    if prompt_template is not None and not isinstance(prompt_template, str):
        raise TeamConfigError("agent.prompt_template must be a string or null.")
    _ensure_string_list(agent.get("required_lint_rules"), "agent.required_lint_rules")
    _ensure_string_list(agent.get("required_skills"), "agent.required_skills")
    if "ownership" in data:
        _validate_ownership(data["ownership"])
    return data


def load_team_config(
    *, required: bool = False, root: str | Path = "."
) -> dict[str, Any] | None:
    path = team_config_path(root)
    if not path.exists():
        if required:
            raise TeamConfigError(f"Missing team config: {path}")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise TeamConfigError(f"Invalid JSON in {path}: {exc}") from exc
    except (OSError, UnicodeError) as exc:
        raise TeamConfigError(f"Could not read team config {path}: {exc}") from exc
    return validate_team_config(data)


def resolve_team_policy(
    wiki_dir: str | Path | None,
    *,
    required: bool = False,
    root: str | Path = ".",
) -> TeamPolicyContext:
    """Validate policy identity and contained obligations before expensive work."""
    project_root = Path(root).resolve()
    config = load_team_config(required=required, root=project_root)
    selected = str(
        wiki_dir
        if wiki_dir is not None
        else config["wiki_dir"]
        if config is not None
        else DEFAULT_WIKI_DIR
    )
    if config is not None:
        try:
            expected = (project_root / config["wiki_dir"]).resolve()
            actual = (project_root / selected).resolve()
            try:
                expected.relative_to(project_root)
                actual.relative_to(project_root)
            except ValueError as exc:
                raise TeamConfigError(
                    "Configured team wiki must stay inside the project root."
                ) from exc
            if expected != actual:
                raise TeamConfigError(
                    f"Team wiki identity mismatch: configured {config['wiki_dir']!r}, "
                    f"selected {selected!r}."
                )
            _required_path_states(config, actual)
        except (OSError, RuntimeError, ValueError) as exc:
            if isinstance(exc, TeamConfigError):
                raise
            raise TeamConfigError(
                f"Could not resolve team wiki identity: {exc}"
            ) from exc
    from llm_wiki_engine.immutable import freeze

    return TeamPolicyContext(freeze(config), selected, project_root)


def team_config_issue(exc: TeamConfigError, *, root: str | Path = ".") -> dict:
    """Use the same policy diagnostic in standalone and integrated checks."""
    return _issue("team_config", str(exc), path=str(team_config_path(root)))


def team_prompt_template_default(root: str | Path = ".") -> str | None:
    config = load_team_config(required=False, root=root)
    if not config:
        return None
    return config["agent"].get("prompt_template")


def _issue(
    category: str, message: str, *, path: str | None = None, target: str | None = None
) -> dict[str, str | None]:
    return {
        "category": category,
        "message": message,
        "severity": "error",
        "path": path,
        "target": target,
    }


@lru_cache(maxsize=None)
def _section_pattern(section: str) -> re.Pattern[str]:
    return re.compile(rf"^##\s+{re.escape(section)}\s*$", re.MULTILINE)


def _has_section(content: str, section: str) -> bool:
    return _section_pattern(section).search(content) is not None


def _plugin_refs_by_type(root: str | Path = ".") -> dict[str, set[str]]:
    refs: dict[str, set[str]] = {
        "lint_rule": set(),
        "skill": set(),
        "prompt_template": set(),
    }
    for component_type in refs:
        for component in iter_components(component_type, root=root):
            refs[component_type].add(component["ref"])
            refs[component_type].add(component["id"])
    return refs


def check_plugin_requirements(
    config: dict[str, Any], *, root: str | Path = "."
) -> list[dict[str, str | None]]:
    issues: list[dict[str, str | None]] = []
    try:
        refs = _plugin_refs_by_type(root)
    except PluginError as exc:
        return [
            _issue(
                "team_plugin_requirement",
                f"Could not read installed plugin lockfile: {exc}",
            )
        ]

    agent = config["agent"]
    prompt_template = agent.get("prompt_template")
    if prompt_template and prompt_template not in refs["prompt_template"]:
        issues.append(
            _issue(
                "team_plugin_requirement",
                f"Required prompt template is not installed: {prompt_template}",
                target=prompt_template,
            )
        )
    for rule in agent.get("required_lint_rules", []):
        if rule not in refs["lint_rule"]:
            issues.append(
                _issue(
                    "team_plugin_requirement",
                    f"Required lint rule is not installed: {rule}",
                    target=rule,
                )
            )
    for skill in agent.get("required_skills", []):
        if skill not in refs["skill"]:
            issues.append(
                _issue(
                    "team_plugin_requirement",
                    f"Required skill is not installed: {skill}",
                    target=skill,
                )
            )
    return issues


def _required_path_states(
    config: dict[str, Any], wiki_path: Path
) -> dict[tuple[str, str], bool]:
    """Check every obligation inside the wiki before reading convention pages."""
    conventions = config["conventions"]
    obligations = {
        *((relative, "file") for relative in conventions["required_files"]),
        *((relative, "directory") for relative in conventions["required_dirs"]),
    }
    if conventions["require_log"]:
        obligations.add(("log.md", "file"))
    states = {}
    for relative, kind in sorted(obligations):
        try:
            target = _resolve_required_path(wiki_path, relative)
            try:
                mode = target.stat().st_mode
            except (FileNotFoundError, NotADirectoryError):
                states[(relative, kind)] = False
            else:
                states[(relative, kind)] = (
                    stat.S_ISREG(mode) if kind == "file" else stat.S_ISDIR(mode)
                )
        except (OSError, RuntimeError) as exc:
            raise TeamConfigError(
                f"Could not inspect required wiki path {relative!r}: {exc}"
            ) from exc
    return states


def check_team_conventions(
    request: TeamConventionRequest,
) -> list[dict[str, str | None]]:
    from .canonical_pages import canonical_generated_pages
    from .extraction_service import get_docker_inventory
    from .infrastructure_inventory import get_yaml_infrastructure_inventory
    from llm_wiki_engine.sync_manifest import SyncManifest

    wiki_path = request.wiki_path
    try:
        validate_team_config(request.config)
        required_paths = _required_path_states(request.config, wiki_path)
        allowed = None
        if request.config["conventions"]["canonical_naming"]:
            manifest = request.manifest
            if manifest is None:
                try:
                    manifest = SyncManifest.load(wiki_path)
                except FileNotFoundError:
                    pass
            docker = request.docker_inventory
            if docker is None:
                docker = get_docker_inventory(request.src_dir)
            yaml = request.yaml_infrastructure_inventory
            if yaml is None:
                yaml = get_yaml_infrastructure_inventory(request.src_dir)
            infrastructure = dict(yaml)
            infrastructure.update(docker)
            allowed = canonical_generated_pages(
                request.inventory, infrastructure, manifest=manifest
            )
    except TeamConfigError as exc:
        return [_issue("team_config", str(exc), path=str(TEAM_CONFIG_PATH))]
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        return [
            _issue(
                "team_config",
                f"Invalid canonical page authority: {exc}",
                path=str(TEAM_CONFIG_PATH),
            )
        ]
    conventions = request.config["conventions"]
    issues: list[dict[str, str | None]] = []

    for rel in sorted(set(conventions["required_files"])):
        if rel == "log.md" and conventions["require_log"]:
            continue
        if not required_paths[(rel, "file")]:
            issues.append(
                _issue(
                    "team_conventions",
                    f"Missing required team wiki file: {rel}",
                    path=rel,
                )
            )
    for rel in sorted(set(conventions["required_dirs"])):
        if not required_paths[(rel, "directory")]:
            issues.append(
                _issue(
                    "team_conventions",
                    f"Missing required team wiki directory: {rel}/",
                    path=rel,
                )
            )
    if conventions["require_log"] and not required_paths[("log.md", "file")]:
        issues.append(
            _issue(
                "team_conventions",
                "Missing required architectural log: log.md",
                path="log.md",
            )
        )

    section_checks = [
        ("entities", "required_entity_sections"),
        ("modules", "required_module_sections"),
        ("infrastructure", "required_infrastructure_sections"),
    ]
    for dirname, key in section_checks:
        for page in (
            sorted((wiki_path / dirname).glob("*.md"))
            if (wiki_path / dirname).exists()
            else []
        ):
            rel = page.relative_to(wiki_path).as_posix()
            content = read_md(page)
            for section in conventions[key]:
                if not _has_section(content, section):
                    issues.append(
                        _issue(
                            "team_conventions",
                            f"{rel} is missing required section: {section}",
                            path=rel,
                            target=section,
                        )
                    )

    pattern = conventions.get("workflow_filename_pattern")
    if pattern and (wiki_path / "workflows").exists():
        workflow_re = re.compile(pattern)
        for page in sorted((wiki_path / "workflows").glob("*.md")):
            if not workflow_re.match(page.stem):
                rel = page.relative_to(wiki_path).as_posix()
                issues.append(
                    _issue(
                        "team_conventions",
                        f"Workflow page name does not match team pattern {pattern}: {page.name}",
                        path=rel,
                    )
                )

    if allowed is not None:
        labels = {
            "entities": "Entity",
            "modules": "Module",
            "infrastructure": "Infrastructure",
        }
        for directory, expected in allowed.items():
            for page in sorted((wiki_path / directory).glob("*.md")):
                relative = f"{directory}/{page.name}"
                if relative not in expected:
                    issues.append(
                        _issue(
                            "team_canonical_naming",
                            f"{labels[directory]} page does not match canonical generated naming: {page.name}",
                            path=relative,
                            target=page.stem,
                        )
                    )

    return issues


def build_team_issues(
    wiki_dir: str | Path,
    src_dir: str,
    inventory: dict,
    pages: list[Path],
    *,
    require_config: bool = False,
    root: str | Path = ".",
    docker_inventory: dict | None = None,
    policy: TeamPolicyContext | None = None,
    yaml_infrastructure_inventory: dict | None = None,
    manifest: SyncManifest | None = None,
) -> list[dict[str, str | None]]:
    try:
        policy = policy or resolve_team_policy(
            wiki_dir, required=require_config, root=root
        )
        if (policy.root / wiki_dir).resolve() != (
            policy.root / policy.wiki_dir
        ).resolve():
            raise TeamConfigError("Team policy context belongs to a different wiki.")
    except TeamConfigError as exc:
        return [team_config_issue(exc, root=root)]
    config = policy.config
    if not config:
        return []
    return check_plugin_requirements(config, root=policy.root) + check_team_conventions(
        TeamConventionRequest(
            config=config,
            wiki_dir=policy.root / policy.wiki_dir,
            src_dir=src_dir,
            inventory=inventory,
            docker_inventory=docker_inventory,
            yaml_infrastructure_inventory=yaml_infrastructure_inventory,
            manifest=manifest,
        )
    )


def has_conflict_markers(text: str) -> bool:
    return all(marker in text for marker in CONFLICT_MARKERS)


def _existing_page_entries(directory: Path, extra_key: str) -> list[dict[str, str]]:
    if not directory.exists():
        return []
    return [{"name": p.stem, extra_key: ""} for p in sorted(directory.glob("*.md"))]


def _index_content(wiki_dir: Path, inventory: dict) -> str:
    from .bootstrap_runtime import (
        _generate_index_md,
        build_entity_occurrence_page_map,
        build_module_page_map,
    )

    module_page_map = build_module_page_map(inventory)
    entity_page_map = build_entity_occurrence_page_map(inventory, module_page_map)
    entity_names: list[str] = []
    seen: set[str] = set()
    module_entries: list[dict[str, str]] = []
    for filepath, file_data in inventory.items():
        module_entries.append(
            {
                "name": module_page_map[filepath],
                "path": filepath,
                "docstring": file_data.get("module_docstring", ""),
            }
        )
        seen_names: dict[str, int] = {}
        for cls in file_data.get("classes", []):
            cls_name = cls["name"]
            seen_names[cls_name] = seen_names.get(cls_name, 0) + 1
            name = entity_page_map[(cls_name, filepath, seen_names[cls_name])]
            if name not in seen:
                entity_names.append(name)
                seen.add(name)
    return _generate_index_md(
        entity_names,
        module_entries,
        workflow_entries=(
            _existing_page_entries(wiki_dir / "workflows", "entry") or None
        ),
        guide_entries=_existing_page_entries(wiki_dir / "guides", "topic") or None,
        infra_entries=(
            _existing_page_entries(wiki_dir / "infrastructure", "type") or None
        ),
        flow_entries=[
            {"id": path.stem, "category": path.stem.split("-", 1)[0]}
            for path in sorted((wiki_dir / "flows").glob("*.md"))
        ]
        or None,
        architecture_entries=[
            {"name": label, "page": stem}
            for stem, label in (
                ("dependencies", "Dependencies"),
                ("load-order", "Load order"),
            )
            if (wiki_dir / f"{stem}.md").is_file()
        ]
        or None,
        api_contracts_present=(wiki_dir / "api-contracts.md").is_file(),
    )


def _manifest_content(
    inventory: dict,
    src_dir: str,
    *,
    wiki_dir: Path | None = None,
    surfaces: dict[str, dict] | None = None,
    generation_inputs: dict[str, object] | None = None,
    previous_manifest: SyncManifest | None = None,
    source_snapshot: SourceSnapshot | None = None,
) -> str:
    from .bootstrap_runtime import (
        build_entity_occurrence_page_map,
        build_entity_page_map,
        build_module_page_map,
    )
    from llm_wiki_engine.sync_manifest import (
        MANIFEST_STATE_UNAVAILABLE,
        SyncManifest,
        prune_manifest_for_source_selection,
        retained_concept_page_paths,
    )
    from llm_wiki_engine.source_selection import with_source_selection_generation_input

    module_page_map = build_module_page_map(inventory)
    effective_generation_inputs = generation_inputs
    if source_snapshot is not None:
        effective_generation_inputs = with_source_selection_generation_input(
            generation_inputs,
            source_snapshot.source_selection_identity,
            source_snapshot.source_selection_inputs,
        )
    retained_page_paths = (
        retained_concept_page_paths(wiki_dir) if wiki_dir is not None else None
    )
    if (
        source_snapshot is not None
        and source_snapshot.source_selection_policy is not None
        and previous_manifest is not None
    ):
        prune_result = prune_manifest_for_source_selection(
            previous_manifest,
            source_snapshot.source_selection_policy,
            source_snapshot=source_snapshot,
        )
        previous_manifest = prune_result.manifest
        if retained_page_paths is not None:
            retained_page_paths = tuple(
                sorted(
                    set(retained_page_paths)
                    - set(prune_result.deselected_page_paths)
                )
            )
    manifest = SyncManifest.build_from_inventory(
        inventory,
        src_dir,
        build_entity_page_map(inventory),
        module_page_map,
        entity_occurrence_page_cache=build_entity_occurrence_page_map(
            inventory, module_page_map
        ),
        surfaces=surfaces,
        generation_inputs=effective_generation_inputs,
        previous_manifest=previous_manifest,
        retained_page_paths=retained_page_paths,
        unknown_evidence_reason=MANIFEST_STATE_UNAVAILABLE,
        source_content_hashes=(
            source_snapshot.hashes_for(inventory)
            if source_snapshot is not None
            else None
        ),
    )
    return manifest.to_json()


def _conflict_variants(text: str) -> tuple[str, str]:
    ours: list[str] = []
    theirs: list[str] = []
    side = "both"
    for line in text.splitlines():
        if line.startswith("<<<<<<<"):
            side = "ours"
            continue
        if side == "ours" and line.startswith("======="):
            side = "theirs"
            continue
        if side == "theirs" and line.startswith(">>>>>>>"):
            side = "both"
            continue
        if side in {"both", "ours"}:
            ours.append(line)
        if side in {"both", "theirs"}:
            theirs.append(line)
    return "\n".join(ours), "\n".join(theirs)


def _manifest_resolution_state_from_conflict(
    text: str,
) -> tuple[
    dict[str, dict] | None,
    dict[str, object] | None,
    SyncManifest | None,
    str,
]:
    from llm_wiki_engine.sync_manifest import MANIFEST_VERSION, SyncManifest, SyncManifestError

    variants = _conflict_variants(text)
    parsed: list[dict] = []
    v5_manifests: list[SyncManifest] = []
    v5_advertised = False
    invalid_v5 = False
    for variant in variants:
        try:
            payload = json.loads(variant)
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(payload, dict):
            parsed.append(payload)
            if payload.get("version") == MANIFEST_VERSION:
                v5_advertised = True
                try:
                    v5_manifests.append(SyncManifest.from_payload(payload))
                except (SyncManifestError, TypeError, ValueError):
                    invalid_v5 = True
    if not parsed:
        return {}, {}, None, ""
    if any(payload.get("version") == 6 for payload in parsed):
        return None, None, None, "indexed manifest conflict requires restoring one committed root before sync"

    if v5_advertised:
        if invalid_v5 or len(v5_manifests) != len(variants):
            return (
                None,
                None,
                None,
                "manifest v5 state cannot be validated on both sides and "
                "requires manual resolution",
            )
        operational_fields = (
            "surfaces",
            "generation_inputs",
            "page_source_mappings",
            "evidence_baselines",
            "tombstones",
        )
        manifest_payloads = [manifest.to_payload() for manifest in v5_manifests]
        operational_payloads = [
            {field: payload[field] for field in operational_fields}
            for payload in manifest_payloads
        ]
        if operational_payloads[0] != operational_payloads[1]:
            return (
                None,
                None,
                None,
                "manifest v5 operational state differs and requires manual resolution",
            )
        agreed = v5_manifests[0].without_artifact_hashes()
        return agreed.surfaces, agreed.generation_inputs, agreed, ""

    preserved: dict[str, dict] = {}
    for key in ("surfaces", "generation_inputs"):
        explicit_values = [
            payload[key]
            for payload in parsed
            if key in payload and isinstance(payload[key], dict)
        ]
        values = explicit_values or [{}]
        unique = {json.dumps(value, sort_keys=True) for value in values}
        if len(unique) > 1:
            label = key.replace("_", " ")
            return (
                None,
                None,
                None,
                f"manifest {label} differ and require manual resolution",
            )
        preserved[key] = values[0]
    return preserved["surfaces"], preserved["generation_inputs"], None, ""


def _manifest_state_from_conflict(
    text: str,
) -> tuple[dict[str, dict] | None, dict[str, object] | None, str]:
    """Return the compatibility three-field manifest-conflict view."""

    surfaces, generation_inputs, _manifest, error = (
        _manifest_resolution_state_from_conflict(text)
    )
    return surfaces, generation_inputs, error


def _module_content(page_stem: str, inventory: dict) -> tuple[str | None, str]:
    from .bootstrap_runtime import (
        _generate_module_md,
        build_entity_occurrence_page_map,
        build_module_page_map,
    )

    module_page_map = build_module_page_map(inventory)
    matches = [
        filepath for filepath, stem in module_page_map.items() if stem == page_stem
    ]
    if len(matches) != 1:
        return None, "module page does not map unambiguously to a live source file"
    filepath = matches[0]
    entity_occurrence_map = build_entity_occurrence_page_map(inventory, module_page_map)
    file_entity_page_map: dict[str, str] = {}
    seen_names: dict[str, int] = {}
    for cls in inventory[filepath].get("classes", []):
        cls_name = cls["name"]
        seen_names[cls_name] = seen_names.get(cls_name, 0) + 1
        file_entity_page_map.setdefault(
            cls_name,
            entity_occurrence_map[(cls_name, filepath, seen_names[cls_name])],
        )
    return _generate_module_md(
        filepath,
        inventory[filepath],
        file_entity_page_map,
        entity_occurrence_page_map=entity_occurrence_map,
    ), "regenerated module page"


def _entity_content(page_stem: str, inventory: dict) -> tuple[str | None, str]:
    from .bootstrap_runtime import (
        _build_relationships,
        _generate_entity_md,
        build_entity_occurrence_page_map,
        build_module_page_map,
    )

    module_page_map = build_module_page_map(inventory)
    entity_page_map = build_entity_occurrence_page_map(inventory, module_page_map)
    matches = [
        (cls_name, filepath, occurrence)
        for (cls_name, filepath, occurrence), stem in entity_page_map.items()
        if stem == page_stem
    ]
    if len(matches) != 1:
        return None, "entity page does not map unambiguously to a live source entity"
    cls_name, filepath, occurrence = matches[0]
    class_info = None
    seen = 0
    for cls in inventory[filepath].get("classes", []):
        if cls["name"] != cls_name:
            continue
        seen += 1
        if seen == occurrence:
            class_info = cls
            break
    if class_info is None:
        return None, "entity page maps to a missing class"
    relationships = _build_relationships(inventory, module_page_map)
    return _generate_entity_md(
        class_info, filepath, relationships, module_page_map[filepath]
    ), "regenerated entity page"


def _infrastructure_content(
    page_stem: str,
    inventory: dict,
    src_dir: str,
    *,
    source_snapshot: SourceSnapshot | None = None,
) -> tuple[str | None, str]:
    from .bootstrap_runtime import _generate_infrastructure_md, build_module_page_map
    from .extraction_service import get_docker_inventory

    docker_inventory = get_docker_inventory(
        src_dir,
        source_snapshot=source_snapshot,
    )
    matches = [
        (docker_file, docker_info)
        for docker_file, docker_info in docker_inventory.items()
        if docker_file.replace("\\", "/").replace("/", "_").replace(".", "_")
        == page_stem
    ]
    if len(matches) != 1:
        return (
            None,
            "infrastructure page does not map unambiguously to a live Docker/Compose file",
        )
    docker_file, docker_info = matches[0]
    return _generate_infrastructure_md(
        docker_file,
        docker_info,
        build_module_page_map(inventory),
        notes_placeholder=False,
    ), "regenerated infrastructure page"


def _merge_conflicted_log(text: str) -> str:
    output: list[str] = []
    seen: set[str] = set()
    in_conflict = False
    side = "base"
    ours: list[str] = []
    theirs: list[str] = []

    def append_unique(lines: list[str]) -> None:
        for line in lines:
            key = line.rstrip()
            if key and key in seen:
                continue
            output.append(line)
            if key:
                seen.add(key)

    for raw_line in text.splitlines():
        if raw_line.startswith("<<<<<<<"):
            in_conflict = True
            side = "ours"
            ours = []
            theirs = []
            continue
        if in_conflict and raw_line.startswith("======="):
            side = "theirs"
            continue
        if in_conflict and raw_line.startswith(">>>>>>>"):
            append_unique(ours)
            append_unique(theirs)
            in_conflict = False
            side = "base"
            continue
        if not in_conflict:
            append_unique([raw_line])
        elif side == "ours":
            ours.append(raw_line)
        else:
            theirs.append(raw_line)
    if in_conflict:
        append_unique(ours)
        append_unique(theirs)
    return "\n".join(output).rstrip() + "\n"


def _conflict_target(rel_path: str) -> str | None:
    if rel_path in {"index.md", DEFAULT_LAYOUT.manifest, "log.md"}:
        return rel_path
    directory, separator, _ = rel_path.partition("/")
    if separator and (directory == "workflows" or (
        directory in {"modules", "entities", "infrastructure"} and Path(rel_path).suffix == ".md"
    )):
        return directory
    return None


def _resolution_for_target(
    target: str | None,
    path: Path,
    text: str,
    wiki_dir: Path,
    inventory: dict,
    src_dir: str,
    *,
    source_snapshot: SourceSnapshot | None = None,
) -> tuple[str | None, str]:
    if target == "index.md":
        return _index_content(
            wiki_dir, inventory
        ), "rebuilt index from current inventory"
    if target == DEFAULT_LAYOUT.manifest:
        (
            surfaces,
            generation_inputs,
            previous_manifest,
            error,
        ) = _manifest_resolution_state_from_conflict(text)
        if surfaces is None:
            return None, error
        return _manifest_content(
            inventory,
            src_dir,
            wiki_dir=wiki_dir,
            surfaces=surfaces,
            generation_inputs=generation_inputs,
            previous_manifest=previous_manifest,
            source_snapshot=source_snapshot,
        ), (
            "reconciled agreed v5 manifest state with current inventory"
            if previous_manifest is not None
            else "rebuilt sync manifest from current inventory"
        )
    if target == "log.md":
        return _merge_conflicted_log(
            text
        ), "merged unique log lines from both sides"
    if target == "modules":
        return _module_content(path.stem, inventory)
    if target == "entities":
        return _entity_content(path.stem, inventory)
    if target == "infrastructure":
        return _infrastructure_content(
            path.stem,
            inventory,
            src_dir,
            source_snapshot=source_snapshot,
        )
    if target == "workflows":
        return None, "workflow conflicts require manual resolution"
    return None, "file is not a supported safe wiki conflict target"


def _resolved_file(
    resolver: ConflictResolver, target: str | None, path: str, wiki_dir: Path, inventory: dict, src_dir: str, source_snapshot: SourceSnapshot,
) -> Resolution | None:
    """Combine what both branches have written. Return nothing for a file that has to be generated anew."""
    from .wiki_merge import Resolution, combine_ledgers

    if path == DEFAULT_LAYOUT.governance:
        # The index refers to the ledger of its side.
        mine, other = (resolver.commits.version(path, stage) for stage in ((3, 2) if resolver.keeps_theirs else (2, 3)))
        ledger = combine_ledgers(mine, other, resolver.commits.version(path, 1)) if mine is not None and other is not None else None
        side = "the merged branch" if resolver.keeps_theirs else "this branch"
        return Resolution(ledger, "combined the ledgers of both branches") if ledger is not None else Resolution(
            reason=f"the branches have made different decisions. Take the version of {side}, because the index comes from there, "
                   "and repeat what you need from the other one")
    if target == DEFAULT_LAYOUT.manifest or path.endswith(".json"):
        return None
    fresh = None
    if target == "index.md":
        fresh = _index_content(wiki_dir, inventory)
    elif target == "infrastructure":
        fresh, _ = _infrastructure_content(Path(path).stem, inventory, src_dir, source_snapshot=source_snapshot)
    return resolver.resolve(path, fresh)


def resolve_conflicts(
    wiki_dir: str | Path,
    src_dir: str,
    *,
    write: bool = False,
    source_selection: str | Path | None = None,
) -> dict[str, Any]:
    from .extraction_service import ExtractorFailureError, get_inventory_result
    from llm_wiki_engine.source_selection import (
        SourceSelectionError,
        resolve_source_selection,
        validate_persisted_source_selection_identity,
    )
    from .source_snapshot import (
        build_source_snapshot,
        capture_source_selection_inputs,
    )
    from llm_wiki_engine.sync_manifest import SyncManifest
    from .wiki_commits import WikiCommits, lost_state_files
    from .merged_pages import Source
    from .wiki_merge import ConflictResolver, is_in_conflict, open_source_conflicts, state_to_keep

    wiki_path = Path(wiki_dir)
    policy = resolve_source_selection(src_dir, source_selection)
    commits = WikiCommits(wiki_path)
    if (sources := open_source_conflicts(commits, src_dir)) is not None:
        raise TeamConflictError(sources)
    previous_manifest: SyncManifest | None = None
    sides: list[SyncManifest] = []
    try:
        previous_manifest = SyncManifest.load(wiki_path)
    except FileNotFoundError:
        generation_inputs = (
            {}
            if wiki_path.is_dir() and next(wiki_path.iterdir(), None) is not None
            else None
        )
    except (OSError, TypeError, UnicodeError, ValueError):
        manifest_path = wiki_path / DEFAULT_LAYOUT.manifest
        try:
            manifest_text = read_md(manifest_path)
        except OSError:
            manifest_text = ""
        sides = [] if (wiki_path / DEFAULT_LAYOUT.manifest).is_symlink() else [
            manifest for commit in commits.sides if (manifest := commits.manifest(commit)) is not None and manifest.artifact_hashes is not None
        ]
        if sides:
            conflict_inputs = sides[0].generation_inputs
        elif has_conflict_markers(manifest_text):
            _surfaces, conflict_inputs, _manifest, _error = (
                _manifest_resolution_state_from_conflict(manifest_text)
            )
        else:
            conflict_inputs = None
        if conflict_inputs is not None:
            generation_inputs = conflict_inputs
        else:
            raise SourceSelectionError(
                "source_selection",
                "team resolve-conflicts cannot validate the managed wiki "
                "boundary from its conflicted manifest; restore it or run sync",
            )
    else:
        generation_inputs = previous_manifest.generation_inputs
    # One of the branches can have changed the selection. The next sync accepts that, so this has to do it as well.
    validate_persisted_source_selection_identity(
        generation_inputs,
        None if policy is None else policy.identity,
        operation="team resolve-conflicts",
        allow_same_path_update=True,
    )
    selection_inputs = capture_source_selection_inputs(
        src_dir,
        source_selection=source_selection,
        selection_policy=policy,
    )
    validate_persisted_source_selection_identity(
        generation_inputs,
        None if policy is None else policy.identity,
        operation="team resolve-conflicts",
        allow_same_path_update=True,
        live_selection_inputs=selection_inputs,
    )
    source_snapshot = build_source_snapshot(
        src_dir,
        source_selection=source_selection,
        selection_policy=policy,
        expected_selection_inputs=selection_inputs,
    )
    validate_persisted_source_selection_identity(
        generation_inputs,
        source_snapshot.source_selection_identity,
        operation="team resolve-conflicts",
        allow_same_path_update=True,
        live_selection_inputs=source_snapshot.source_selection_inputs,
    )
    resolved: list[dict[str, str]] = []
    unresolved: list[dict[str, str]] = []
    state_files: Mapping[str, bytes | None] = {}
    origin = ""
    if sides:
        kept = state_to_keep(commits, source_snapshot.hashes_for())
        if kept is not None:
            validate_persisted_source_selection_identity(
                kept.manifest.generation_inputs,
                source_snapshot.source_selection_identity,
                operation="team resolve-conflicts",
                allow_same_path_update=True,
                live_selection_inputs=source_snapshot.source_selection_inputs,
            )
            previous_manifest, state_files = kept.manifest, kept.files
            origin = f"{'this' if kept.current else 'the merged'} branch ({kept.commit[:12]})"
    elif previous_manifest is not None and (state_files := lost_state_files(commits)):
        origin = "the last sync"

    from llm_wiki_engine.knowledge_storage_lifecycle import is_storage_path

    conflicts = []
    unmerged = {name.removeprefix(commits.prefix or "") for name in commits.open_conflicts()[0]}
    for path in sorted(p for p in wiki_path.rglob("*") if p.is_file()):
        rel_path = path.relative_to(wiki_path).as_posix()
        # Immutable storage objects are restored through their owning roots;
        # they are neither Markdown nor supported textual merge targets. Git
        # can also have put one into the wrong folder. The next sync knows that.
        if rel_path.startswith((f"{DEFAULT_LAYOUT.manifest_objects}/", f"{DEFAULT_LAYOUT.knowledge_store}/")):
            continue
        try:
            captured = path.read_bytes()
        except OSError:
            continue
        if rel_path in state_files:
            continue
        if is_in_conflict(captured, rel_path in unmerged or rel_path.endswith(".json")):
            conflicts.append((rel_path, path, _conflict_target(rel_path), hashlib.sha256(captured).digest()))

    inventory = {}
    if any(target not in {None, "log.md", "workflows"} for _, _, target, _ in conflicts):
        inventory_result = get_inventory_result(src_dir, deep=True, source_snapshot=source_snapshot)
        if inventory_result.failed:
            raise ExtractorFailureError(inventory_result)
        inventory = inventory_result.inventory
        source_snapshot = inventory_result.source_snapshot or source_snapshot
    resolver = ConflictResolver(commits, inventory, previous_manifest, Source(Path(src_dir), policy))
    if state_files:
        from .wiki_commits import INDEX_FILES

        if write:
            commits.write(state_files)
        shown = [name for name in state_files if not is_storage_path(name)]
        resolved += [{"path": name, "action": f"kept the index of {origin}"} for name in sorted(shown)]
        if len(state_files) > len(shown):
            resolved.append({"path": DEFAULT_LAYOUT.knowledge_store, "action": f"brought back {len(state_files) - len(shown)} stored object(s) of {origin}"})
        assert set(shown) <= {DEFAULT_LAYOUT.manifest, *INDEX_FILES.values()}

    for rel_path, path, target, before in conflicts:
        # Source extraction can take time. Preserve edits made after discovery.
        try:
            captured = path.read_bytes()
        except OSError:
            captured = b""
        if hashlib.sha256(captured).digest() != before:
            unresolved.append({"path": rel_path, "reason": "file changed during conflict resolution"})
            continue
        resolution = _resolved_file(resolver, target, rel_path, wiki_path, inventory, src_dir, source_snapshot)
        if resolution is None:
            new_content, reason = _resolution_for_target(
                target,
                path,
                decode_markdown_bytes(captured),
                wiki_path,
                inventory,
                src_dir,
                source_snapshot=source_snapshot,
            )
            if new_content is None:
                unresolved.append({"path": rel_path, "reason": reason})
                continue
        else:
            new_content, reason = resolution.text, resolution.action
        if write and new_content is not None:
            from llm_wiki_engine.filesystem_guard import atomic_write_guarded_bytes
            from llm_wiki_engine.knowledge_storage_io import _absolute_path

            normalized = new_content.replace("\r\n", "\n").replace("\r", "\n")
            atomic_write_guarded_bytes(_absolute_path(path), normalized.encode(), expected_existing=captured)
        if resolution is not None and resolution.reason is not None:
            unresolved.append({"path": rel_path, "reason": resolution.reason})
        else:
            resolved.append({"path": rel_path, "action": reason})

    return {
        "wiki_dir": str(wiki_path),
        "src_dir": src_dir,
        "write": write,
        "ok": not unresolved,
        "resolved": resolved,
        "unresolved": unresolved,
        "conflict_count": len(resolved) + len(unresolved),
    }
