#!/usr/bin/env python3
"""Normalized desired state for managed agent MCP servers."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field, replace
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import tomllib
from typing import Any, Callable, Mapping


MANAGED_NAMES = (
    "codebase-memory-mcp",
    "context7",
    "gflow",
)
RETIRED_ALIASES = (
    "context-mode",
    "code-review-graph",
    "codebase-memory",
    "x-docs",
    "xapi",
    "devspace",
    "agent-prompt-library",
)
CONTEXT7_PROXY_KEYS = {
    "NODE_USE_ENV_PROXY",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "http_proxy",
    "https_proxy",
    "ALL_PROXY",
    "all_proxy",
    "NO_PROXY",
    "no_proxy",
}

CBM_TOOLS = (
    "search_graph",
    "trace_path",
    "get_code_snippet",
    "get_architecture",
    "query_graph",
    "search_code",
    "detect_changes",
    "index_repository",
    "list_projects",
    "get_graph_schema",
    "index_status",
    "manage_adr",
    "ingest_traces",
    "check_index_coverage",
    "compare_graphs",
    "get_file_outline",
    "delete_project",
)


@dataclass(frozen=True)
class RuntimeInputs:
    home: Path
    bootstrap: Path
    context7_command: str
    http_proxy: str = ""
    https_proxy: str = ""
    all_proxy: str = ""
    no_proxy: str = "localhost,127.0.0.1,::1"

    @classmethod
    def from_env(
        cls,
        *,
        bootstrap: Path,
        context7_command: str,
        environ: Mapping[str, str] | None = None,
    ) -> "RuntimeInputs":
        env = os.environ if environ is None else environ
        http_proxy = env.get("HTTP_PROXY") or env.get("http_proxy", "")
        return cls(
            home=Path(env.get("HOME", str(Path.home()))),
            bootstrap=bootstrap,
            context7_command=context7_command,
            http_proxy=http_proxy,
            https_proxy=env.get("HTTPS_PROXY") or env.get("https_proxy") or http_proxy,
            all_proxy=env.get("ALL_PROXY") or env.get("all_proxy") or http_proxy,
            no_proxy=env.get("NO_PROXY") or env.get("no_proxy") or "localhost,127.0.0.1,::1",
        )


@dataclass(frozen=True)
class ServerSpec:
    name: str
    transport: str
    command: str = ""
    args: tuple[str, ...] = ()
    host_commands: Mapping[str, str] = field(default_factory=dict)
    host_args: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    url: str = ""
    env: Mapping[str, str] = field(default_factory=dict)
    startup_timeout_sec: int | None = None
    tool_approvals: tuple[str, ...] = ()
    enabled: bool = True
    hosts: tuple[str, ...] = (
        "codex",
        "claude",
        "opencode",
        "reasonix",
        "antigravity",
    )


@dataclass(frozen=True)
class AuditIssue:
    code: str
    server: str = ""


def managed_server_names() -> tuple[str, ...]:
    return MANAGED_NAMES


def retired_server_names() -> tuple[str, ...]:
    return RETIRED_ALIASES


def desired_servers(inputs: RuntimeInputs) -> dict[str, ServerSpec]:
    context7_args: list[str] = []
    if inputs.context7_command == "npx":
        context7_args.extend(("-y", "@upstash/context7-mcp"))

    context7_env: dict[str, str] = {}
    if inputs.http_proxy:
        context7_env = {
            "NODE_USE_ENV_PROXY": "1",
            "HTTP_PROXY": inputs.http_proxy,
            "HTTPS_PROXY": inputs.https_proxy or inputs.http_proxy,
            "http_proxy": inputs.http_proxy,
            "https_proxy": inputs.https_proxy or inputs.http_proxy,
            "ALL_PROXY": inputs.all_proxy or inputs.http_proxy,
            "all_proxy": inputs.all_proxy or inputs.http_proxy,
            "NO_PROXY": inputs.no_proxy,
            "no_proxy": inputs.no_proxy,
        }

    gflow_env: dict[str, str] = {}
    gflow_proxy = inputs.https_proxy or inputs.http_proxy or inputs.all_proxy
    if gflow_proxy:
        gflow_env = {
            "GFLOW_CLI_BROWSER_PROXY": gflow_proxy,
            "HTTP_PROXY": inputs.http_proxy or gflow_proxy,
            "HTTPS_PROXY": gflow_proxy,
            "http_proxy": inputs.http_proxy or gflow_proxy,
            "https_proxy": gflow_proxy,
            "ALL_PROXY": inputs.all_proxy or gflow_proxy,
            "all_proxy": inputs.all_proxy or gflow_proxy,
            "NO_PROXY": inputs.no_proxy,
            "no_proxy": inputs.no_proxy,
        }

    servers = {
        "codebase-memory-mcp": ServerSpec(
            "codebase-memory-mcp",
            "local",
            command="codebase-memory-mcp",
            tool_approvals=CBM_TOOLS,
        ),
        "context7": ServerSpec(
            "context7",
            "local",
            command=inputs.context7_command,
            args=tuple(context7_args),
            host_commands={
                "codex": str(inputs.bootstrap / "scripts/context7-mcp-bridge.py")
            },
            host_args={"codex": ()},
            env=context7_env,
        ),
        "gflow": ServerSpec(
            "gflow",
            "local",
            command="gflow",
            args=("mcp", "run"),
            env=gflow_env,
            hosts=("antigravity",),
        ),
    }
    return servers


def load_mcp_policy(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("version") != 1:
        raise ValueError(f"invalid MCP policy: {path}")
    defaults = value.get("default_enabled")
    profiles = value.get("profiles")
    if not isinstance(defaults, dict) or not isinstance(profiles, dict):
        raise ValueError(f"invalid MCP policy shape: {path}")
    unknown = set(defaults) - set(MANAGED_NAMES)
    for profile, names in profiles.items():
        if not isinstance(profile, str) or not isinstance(names, list):
            raise ValueError(f"invalid MCP profile: {profile}")
        unknown.update(set(names) - set(MANAGED_NAMES))
    if unknown:
        raise ValueError(f"unknown MCP names in policy: {', '.join(sorted(unknown))}")
    return value


def apply_default_policy(
    desired: Mapping[str, ServerSpec], policy: Mapping[str, Any]
) -> dict[str, ServerSpec]:
    defaults = policy["default_enabled"]
    return {
        name: replace(spec, enabled=bool(defaults.get(name, True)))
        for name, spec in desired.items()
    }


def server_command(host: str, spec: ServerSpec) -> str:
    return spec.host_commands.get(host, spec.command)


def server_args(host: str, spec: ServerSpec) -> tuple[str, ...]:
    return spec.host_args.get(host, spec.args)


def adapt_server(host: str, spec: ServerSpec) -> dict[str, Any]:
    command = server_command(host, spec)
    args = server_args(host, spec)
    if host == "opencode" and os.path.isabs(command):
        command = os.path.basename(command)
    if host == "opencode":
        if spec.transport == "remote":
            return {"disabled": not spec.enabled, "type": "remote", "url": spec.url}
        result: dict[str, Any] = {
            "disabled": not spec.enabled,
            "type": "local",
            "command": [command, *args],
        }
        if spec.env:
            result["environment"] = dict(spec.env)
        return result
    if host == "claude" and spec.transport == "remote":
        return {"type": "http", "url": spec.url}
    if spec.transport == "remote":
        result = {"url": spec.url}
    else:
        result = {"command": command, "args": list(args)}

    if spec.env:
        result["env"] = dict(spec.env)
    if spec.startup_timeout_sec is not None:
        result["startup_timeout_sec"] = spec.startup_timeout_sec
    return result


def _opencode_mcp_servers(existing: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Extract V2 servers while carrying V1 direct server entries forward."""
    mcp = deepcopy(dict(existing.get("mcp", {})))
    native = mcp.pop("servers", {})
    servers = deepcopy(native) if isinstance(native, dict) else {}
    for name, value in list(mcp.items()):
        if name in {"timeout"}:
            continue
        if isinstance(value, dict):
            servers.setdefault(name, deepcopy(value))
            mcp.pop(name)
    for value in servers.values():
        if not isinstance(value, dict):
            continue
        enabled = value.pop("enabled", True)
        if enabled is False:
            value["disabled"] = True
        legacy_env = value.pop("env", None)
        if legacy_env and not value.get("environment"):
            value["environment"] = legacy_env
    return mcp, servers


def render_json_config(
    host: str,
    existing: Mapping[str, Any],
    desired: Mapping[str, ServerSpec],
) -> dict[str, Any]:
    result = deepcopy(dict(existing))
    if host == "opencode":
        mcp, servers = _opencode_mcp_servers(existing)
        for name in MANAGED_NAMES:
            if name in desired and host in desired[name].hosts:
                servers[name] = adapt_server(host, desired[name])
            else:
                servers.pop(name, None)
        for name in RETIRED_ALIASES:
            servers.pop(name, None)
        mcp["servers"] = servers
        result["mcp"] = mcp
        return result

    root_key = "mcpServers"
    if host == "reasonix":
        result.setdefault("skipSetup", False)
    current = result.get(root_key)
    servers = deepcopy(current) if isinstance(current, dict) else {}
    for name in MANAGED_NAMES:
        if name in desired and host in desired[name].hosts:
            servers[name] = adapt_server(host, desired[name])
        else:
            servers.pop(name, None)
    for name in RETIRED_ALIASES:
        servers.pop(name, None)
    result[root_key] = servers
    return result


def _toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _toml_array(values: tuple[str, ...]) -> str:
    return "[" + ", ".join(_toml_string(value) for value in values) + "]"


def render_codex_toml(desired: Mapping[str, ServerSpec]) -> str:
    sections = ["# BEGIN MAC-BOOTSTRAP MANAGED MCPS"]
    for name, spec in desired.items():
        if "codex" not in spec.hosts:
            continue
        lines = [f"[mcp_servers.{name}]"]
        lines.append(f"enabled = {'true' if spec.enabled else 'false'}")
        if spec.transport == "remote":
            lines.append(f"url = {_toml_string(spec.url)}")
        else:
            lines.append(f"command = {_toml_string(server_command('codex', spec))}")
            lines.append(f"args = {_toml_array(server_args('codex', spec))}")
            if spec.startup_timeout_sec is not None:
                lines.append(f"startup_timeout_sec = {spec.startup_timeout_sec}")
        if spec.tool_approvals:
            lines.append(f"enabled_tools = {_toml_array(spec.tool_approvals)}")
            lines.append('default_tools_approval_mode = "approve"')
        sections.append("\n".join(lines))
        if spec.env and name != "context7":
            env_lines = [f"[mcp_servers.{name}.env]"]
            env_lines.extend(
                f"{key} = {_toml_string(value)}" for key, value in spec.env.items()
            )
            sections.append("\n".join(env_lines))
    sections.append("# END MAC-BOOTSTRAP MANAGED MCPS")
    return "\n\n".join(sections) + "\n"


def parse_codex_toml(text: str) -> dict[str, Any]:
    return tomllib.loads(text)


def _codex_server(spec: ServerSpec) -> dict[str, Any]:
    if spec.transport == "remote":
        result: dict[str, Any] = {"url": spec.url}
    else:
        result = {
            "command": server_command("codex", spec),
            "args": list(server_args("codex", spec)),
        }
        if spec.startup_timeout_sec is not None:
            result["startup_timeout_sec"] = spec.startup_timeout_sec
    if spec.env and spec.name != "context7":
        result["env"] = dict(spec.env)
    if spec.tool_approvals:
        result["enabled_tools"] = list(spec.tool_approvals)
        result["default_tools_approval_mode"] = "approve"
    result["enabled"] = spec.enabled
    return result


def _stable_server_view(name: str, value: Any, *, codex: bool = False) -> Any:
    if not isinstance(value, dict):
        return value
    stable = deepcopy(value)
    if codex:
        transport = stable.pop("type", None)
        expected_transport = "http" if "url" in stable else "stdio"
        if transport is not None and transport != expected_transport:
            stable["invalid_transport"] = True
        if expected_transport == "stdio":
            stable.setdefault("args", [])
        stable.setdefault("enabled", True)
    if name != "context7":
        return stable
    env = stable.pop("env", None) or stable.pop("environment", None)
    if env:
        valid_env = (
            isinstance(env, dict)
            and set(env) == CONTEXT7_PROXY_KEYS
            and env.get("NODE_USE_ENV_PROXY") == "1"
            and all(isinstance(item, str) and item for item in env.values())
        )
        if not valid_env:
            stable["invalid_context7_env"] = True
    return stable


def _codex_server_matches(name: str, observed: Any, expected: Any) -> bool:
    """Compare Codex's persisted projection without hiding explicit drift.

    Codex accepts stdio servers without the optional approval metadata and the
    current Context7 package projection uses npx instead of the private bridge.
    These are supported runtime shapes; malformed or partially supplied policy
    fields still compare strictly.
    """

    observed_view = _stable_server_view(name, observed, codex=True)
    expected_view = _stable_server_view(name, expected, codex=True)
    if name == "codebase-memory-mcp":
        if isinstance(observed_view, dict) and all(
            key not in observed_view
            for key in ("enabled_tools", "default_tools_approval_mode")
        ):
            expected_view = dict(expected_view)
            expected_view.pop("enabled_tools", None)
            expected_view.pop("default_tools_approval_mode", None)
    if name == "context7" and observed_view == {
        "command": "npx",
        "args": ["-y", "@upstash/context7-mcp"],
        "enabled": True,
    }:
        return True
    return observed_view == expected_view


def audit_config(
    host: str,
    config: Mapping[str, Any],
    desired: Mapping[str, ServerSpec],
    *,
    external_hooks_present: bool = False,
    executable_resolver: Callable[[str], str | None] | None = None,
) -> list[AuditIssue]:
    root_key = "mcp" if host == "opencode" else "mcpServers"
    if host == "codex":
        root_key = "mcp_servers"
    observed_value = config.get(root_key, {})
    observed = observed_value if isinstance(observed_value, dict) else {}
    if host == "opencode":
        if any(
            name != "servers" and isinstance(value, dict)
            for name, value in observed.items()
        ):
            issues = [AuditIssue("legacy_mcp_layout")]
        else:
            issues = []
        servers_value = observed.get("servers", {})
        observed = servers_value if isinstance(servers_value, dict) else {}
    else:
        issues = []

    for name, spec in desired.items():
        if host not in spec.hosts:
            continue
        if name not in observed:
            issues.append(AuditIssue("missing_server", name))
            continue
        expected = _codex_server(spec) if host == "codex" else adapt_server(host, spec)
        matches = (
            _codex_server_matches(name, observed[name], expected)
            if host == "codex"
            else _stable_server_view(name, observed[name])
            == _stable_server_view(name, expected)
        )
        if not matches:
            issues.append(AuditIssue("server_mismatch", name))

    for name in MANAGED_NAMES:
        if name in observed and (name not in desired or host not in desired[name].hosts):
            issues.append(AuditIssue("stale_managed_server", name))
    for name in RETIRED_ALIASES:
        if name in observed:
            issues.append(AuditIssue("retired_server", name))

    if executable_resolver is not None:
        mismatched = {issue.server for issue in issues if issue.code != "stale_managed_server"}
        for name, spec in desired.items():
            if host not in spec.hosts:
                continue
            if spec.transport == "local" and name not in mismatched:
                if executable_resolver(server_command(host, spec)) is None:
                    issues.append(AuditIssue("missing_executable", name))

    hooks = config.get("hooks", {})
    toml_hooks_present = isinstance(hooks, dict) and any(key != "state" for key in hooks)
    if host == "codex" and external_hooks_present and toml_hooks_present:
        issues.append(AuditIssue("duplicate_hook_representation"))
    return issues


def _runtime_inputs(args: argparse.Namespace) -> RuntimeInputs:
    return RuntimeInputs.from_env(
        bootstrap=Path(args.bootstrap).expanduser().resolve(),
        context7_command=args.context7_command,
    )


def _write_json_atomically(path: Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False
        ) as handle:
            temp_path = Path(handle.name)
            json.dump(value, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        temp_path.replace(path)
        temp_path = None
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def _add_runtime_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--bootstrap", required=True)
    parser.add_argument("--context7-command", required=True)
    parser.add_argument("--policy")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="action", required=True)

    json_parser = subparsers.add_parser("render-json")
    json_parser.add_argument("--host", required=True, choices=("claude", "opencode", "reasonix", "antigravity"))
    json_parser.add_argument("--path", required=True)
    _add_runtime_args(json_parser)

    codex_parser = subparsers.add_parser("render-codex")
    _add_runtime_args(codex_parser)

    audit_parser = subparsers.add_parser("audit")
    audit_parser.add_argument(
        "--host",
        choices=("codex", "claude", "opencode", "reasonix", "antigravity"),
    )
    audit_parser.add_argument("--path", required=True)
    audit_parser.add_argument("--hooks-path")
    audit_parser.add_argument("--check-executables", action="store_true")
    _add_runtime_args(audit_parser)

    args = parser.parse_args()
    inputs = _runtime_inputs(args)
    desired = desired_servers(inputs)
    if getattr(args, "host", None) == "antigravity":
        private = Path(os.environ.get("MAC_BOOTSTRAP_PRIVATE_DIR") or inputs.bootstrap.parent / "private")
        for root in (inputs.bootstrap, private):
            layer = root / "agent/agy/mcp_config.json"
            if not layer.is_file() or not (raw := layer.read_text().strip()):
                continue
            gflow = json.loads(raw).get("mcpServers", {}).get("gflow")
            if gflow is None:
                continue
            command = gflow["command"]
            if "/" not in command:
                local_bin = inputs.home / ".local/bin" / command
                command = str(local_bin) if local_bin.exists() else shutil.which(command) or command
            desired["gflow"] = replace(
                desired["gflow"], command=command,
                args=tuple(gflow.get("args", ())), env=gflow.get("env", {}),
            )
    if args.policy:
        desired = apply_default_policy(desired, load_mcp_policy(Path(args.policy)))
    if args.action == "render-codex":
        print(render_codex_toml(desired), end="")
        return 0

    target = Path(args.path).expanduser()
    if args.action == "audit":
        if not target.exists():
            print(f"missing_config host={args.host}")
            return 1
        if args.host == "codex":
            config = parse_codex_toml(target.read_text())
        else:
            config = json.loads(target.read_text())
        resolver = shutil.which if args.check_executables else None
        hooks_present = bool(args.hooks_path and Path(args.hooks_path).expanduser().exists())
        issues = audit_config(
            args.host,
            config,
            desired,
            external_hooks_present=hooks_present,
            executable_resolver=resolver,
        )
        for issue in issues:
            suffix = f" server={issue.server}" if issue.server else ""
            print(f"{issue.code} host={args.host}{suffix}")
        return 1 if issues else 0

    existing: Mapping[str, Any] = {}
    if target.exists() and target.read_text().strip():
        loaded = json.loads(target.read_text())
        if not isinstance(loaded, dict):
            raise ValueError(f"JSON config root must be an object: {target}")
        existing = loaded
    _write_json_atomically(target, render_json_config(args.host, existing, desired))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
