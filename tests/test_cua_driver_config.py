from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess


REPO_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = REPO_ROOT / "scripts" / "install-cua-driver.sh"
AGENT_MCP_SH = REPO_ROOT / "scripts" / "lib" / "agent-mcp.sh"


def test_install_cua_driver_syntax_and_help():
    syntax = subprocess.run(["bash", "-n", str(INSTALLER)], capture_output=True, text=True)
    assert syntax.returncode == 0, syntax.stderr

    help_res = subprocess.run(["bash", str(INSTALLER), "--help"], capture_output=True, text=True)
    assert help_res.returncode == 0, help_res.stderr
    assert "CuaDriver.app" in help_res.stdout


def _run_configure_antigravity_mcp(tmp_path: Path, create_cua_bin: bool) -> dict:
    home = tmp_path / "home"
    home.mkdir()
    if create_cua_bin:
        local_bin = home / ".local" / "bin"
        local_bin.mkdir(parents=True)
        cua_bin = local_bin / "cua-driver"
        cua_bin.write_text("#!/bin/sh\nexit 0\n")
        cua_bin.chmod(0o755)

    cli_dir = home / ".gemini" / "antigravity-cli"
    cli_dir.mkdir(parents=True)
    agy_mcp = home / ".gemini" / "antigravity" / "mcp_config.json"
    agy_mcp.parent.mkdir(parents=True)

    script = f"""
set -euo pipefail
export HOME="{home}"
export BOOTSTRAP="{REPO_ROOT}"
export ANTIGRAVITY_MCP_JSON="{agy_mcp}"
have() {{ command -v "$1" >/dev/null 2>&1; }}
run() {{ "$@"; }}
write_mcp_config() {{ :; }}
write_json_file() {{
  local target="$1"
  local script_body="$2"
  mkdir -p "$(dirname "$target")"
  node -e "const fs = require('fs'); const path = process.argv[1]; $script_body" "$target"
}}
source "{AGENT_MCP_SH}"
configure_antigravity_mcp_file
"""
    res = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    return json.loads((cli_dir / "mcp_config.json").read_text())


def test_configure_antigravity_mcp_adds_cua_driver_when_installed(tmp_path: Path):
    cfg = _run_configure_antigravity_mcp(tmp_path, create_cua_bin=True)
    assert cfg["mcpServers"]["cua-driver"] == {
        "command": str(tmp_path / "home" / ".local" / "bin" / "cua-driver"),
        "args": ["mcp"],
    }


def test_configure_antigravity_mcp_omits_cua_driver_when_absent(tmp_path: Path):
    cfg = _run_configure_antigravity_mcp(tmp_path, create_cua_bin=False)
    assert "cua-driver" not in cfg["mcpServers"]
