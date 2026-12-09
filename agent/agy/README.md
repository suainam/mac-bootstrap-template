# Antigravity (`agy`) Configuration & Gemini API CLI

## Settings Layering

`make agent-apply` runs `configure_antigravity_settings_file` (`scripts/lib/agent-mcp.sh`), which merges:

1. `template/agent/agy/settings.json` (public defaults: sandbox mode, tool permissions)
2. `private/agent/agy/settings.json` (machine-specific overrides: `trustedWorkspaces`, UI flags)

into `~/.gemini/antigravity-cli/settings.json`, and ensures `~/.gemini/antigravity-cli/skills` is listed under `skills`.

## Global Instructions (`~/.gemini/GEMINI.md`)

`make agent-apply` runs `scripts/agent-instructions.py --host agy`, which appends `agy`-specific instruction blocks from `template/agent/agy/` into `~/.gemini/GEMINI.md`:

- `context-control.md` — bounded pre-reading and `rg` output limits
- `gflow.md` — Google Flow (`gflow`) MCP & CLI usage
- `autoresearch.md` — self-improving autoresearch loop guardrails for `gemini-4-neon` (`High` effort, read-only `eval.py`, `<60s` checks inside the 5-minute cache window, `15–20` round cap, `results.tsv` logging)
- `cua-driver.md` — Computer Use (`cua-driver`) background desktop automation rules and operational boundaries

To run an autoresearch loop with Gemini 4 Neon:

```bash
agy --model gemini-4-neon --effort high
```

Or pin `"model": "Gemini 4 Neon (High)"` in `private/agent/agy/settings.json` (run `agy models` to list available model IDs and labels).

## `gemini-api` CLI & `gemini-skills`

- **CLI installer**: `scripts/install-gemini-api.sh` (registered in `manifests/external-tools.json`, installs to `~/.local/bin/gemini-api` via `google-gemini/gemini-api-cli`).
- **Skills**: `google-gemini-skills` (`gemini-api-cli`, `gemini-api-dev`, `gemini-live-api-dev`, `gemini-omni-flash-api`) are registered in `agent-skills/registry/sources.jsonc` and distributed to `~/.gemini/antigravity-cli/skills/` (and other agents) via `make skill-refresh`.
- **Auth** (never commit keys to `template/`):
  - `export GEMINI_API_KEY="..."` (env var, highest precedence after CLI flags), or
  - `gemini-api configure --api-key "..."` (OS keychain), or
  - `~/.config/gemini-api/config.yaml` (fallback).
- **Verify**:
  - `gemini-api --version`
  - `gemini-api whoami`
  - `gemini-api models`
  - `gemini-api image "test icon" --dry-run`

## `gflow-cli` (Google Flow MCP & CLI)

- **CLI & Chromium install** (installs `gflow` / `flow` / `gflow-cli` to `~/.local/bin/`):
  - `uv tool install gflow-cli`
  - `PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright uv tool run --from gflow-cli playwright install chromium`
- **Proxy & Auth** (browser processes read `GFLOW_CLI_BROWSER_PROXY` only and ignore `HTTPS_PROXY`; never commit profile dirs):
  - Persist browser proxy in `~/Library/Application Support/gflow-cli/.env`:
    `GFLOW_CLI_BROWSER_PROXY=http://127.0.0.1:7897`
  - Interactive sign-in (uses real Chrome with an isolated `profile_*` dir, safe alongside existing Chrome windows):
    `HTTPS_PROXY=http://127.0.0.1:7897 gflow auth login --browser chrome`
- **MCP registration** (declared in `template/agent/agy/mcp_config.json` and merged into `~/.gemini/antigravity-cli/mcp_config.json` by `make agent-apply`; full mode `["mcp", "run"]`, or add `"--no-spend"` to disable `gflow_generate_image`, `gflow_generate_video`, `gflow_edit_video`, `gflow_extend_video`, and `gflow_upscale_video`):
  ```json
  "gflow": {
    "command": "gflow",
    "args": ["mcp", "run"],
    "env": {
      "HTTPS_PROXY": "http://127.0.0.1:7897",
      "GFLOW_CLI_BROWSER_PROXY": "http://127.0.0.1:7897"
    }
  }
  ```
- **Verify**:
  - `gflow --version`
  - `gflow auth status`
  - `gflow credits user`
  - `gflow doctor`

## `cua-driver` (Computer Use MCP)

- **Installer**: `template/scripts/install-cua-driver.sh` (cleans stale `~/.cua-driver/packages/.install.lock.d`, downloads `v0.73.0` via resumable HTTP/1.1 `curl`, verifies SHA256, installs the signed `/Applications/CuaDriver.app` bundle + `codesign --verify --deep --strict`, and symlinks `~/.local/bin/cua-driver`).
- **MCP registration**: `make agent-apply` (`configure_antigravity_mcp_file` in `template/scripts/lib/agent-mcp.sh`) automatically registers `cua-driver` (`args: ["mcp"]`) in `~/.gemini/antigravity-cli/mcp_config.json` when `~/.local/bin/cua-driver` is present, and `template/agent/agy/settings.json` already allows `mcp(*)`.
- **macOS TCC permissions**: open `System Settings -> Privacy & Security -> Accessibility` and `Screen Recording`, and enable `CuaDriver`.
- **Verify**:
  - `cua-driver --version`
  - `codesign --verify --deep --strict /Applications/CuaDriver.app`
  - In a fresh `agy` session after granting TCC permissions, ask it to call `check_permissions` and calculate `2026 * 2` in macOS Calculator in the background without stealing focus.

## `GemBridge` (remote MCP + local gateway)

- **Install**: `bash scripts/install-gembridge.sh` installs `gembridge` from PyPI with `uv` (Python 3.11+).
- **Start as a macOS service**: set `TASK_GATEWAY_PUBLIC_URL=https://<public-host>` in GemBridge's private `gateway.env`, then run `make gembridge-service-install`. The LaunchAgent reads the existing local workspace, port, and security settings and starts at user login without Tern.
- **Tunnel**: when a shared Cloudflare Tunnel already publishes `127.0.0.1:8788`, keep its connector under the host's service manager and use `--tunnel none` for GemBridge foreground runs. Do not install a second connector for the same hostname.
- **Connect Antigravity**: add the public HTTPS `/mcp` URL to Antigravity's remote MCP setup, then complete OAuth with `gembridge pair` or `/ui`. Keep generated credentials and state in `~/.local-agent-gateway/`; never copy them into this public template.
- **Manage / verify**: `make gembridge-service-status`, `make gembridge-doctor`, `make gembridge-restart`, and `make gembridge-service-uninstall`. `gembridge doctor --live` probes both local and configured public endpoints.
- **Security profile**: `--read-only` is the safe default. `power` mode enables shell access and must only be exposed to trusted clients.
- **Private machine settings**: keep hostnames and tunnel details under `private/agent/agy/`; keep generated credentials under `~/.local-agent-gateway/`.
