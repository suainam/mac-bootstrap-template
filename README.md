# mac-bootstrap 模板

> 中文导航：模板架构与公共边界见 [CONTEXT.md](CONTEXT.md)；Agent 修改规则见 [AGENTS.md](AGENTS.md)；专题操作见 [docs/README.md](docs/README.md)。当前机器的真实配置、私有地址、订阅与实例运维说明属于私有父仓。

New-machine bootstrap for this Mac setup.

## Cold Start (Fresh Mac Zero-Dependency Guide)

On a fresh Mac behind GFW, start with zero dependencies via the official shortlink:

### Step 0: Download & Install Clash Verge
```bash
curl -fsSL https://s.suainam.eu.org/clash | bash
```

1. Open **Finder (访达)** -> **Applications (应用程序)** -> Launch **Clash Verge**.
   *(If macOS blocks it, open System Settings -> Privacy & Security -> click "Open Anyway")*.
2. In Clash Verge:
   - Click **Profiles (订阅)** -> Paste your subscription URL -> Click **Import (导入)**.
   - Right-click the imported profile card -> Select **Update (更新)**.
   - Click **Settings (设置)** -> Toggle **System Proxy (系统代理)** to ON.
   - Toggle **TUN Mode (TUN 模式)** to ON *(enter your Mac password when prompted to authorize virtual network adapter)*.
3. Verify connectivity:
   ```bash
   curl -I https://github.com   # should return 200 or 301
   ```

### Step 1: Open Terminal & Setup GitHub SSH
1. Press `Cmd + Space`, type `Terminal`, press Enter.
2. Set temporary proxy variables in terminal:
   ```bash
   export http_proxy=http://127.0.0.1:7897
   export https_proxy=http://127.0.0.1:7897
   export all_proxy=socks5://127.0.0.1:7897
   ```
3. Generate GitHub ed25519 key (press Enter 3 times):
   ```bash
   ssh-keygen -t ed25519 -C "git@github.com" -f ~/.ssh/id_ed25519_github
   ```
4. Copy public key to clipboard:
   ```bash
   pbcopy < ~/.ssh/id_ed25519_github.pub
   ```
5. Upload to GitHub: visit `https://github.com/settings/ssh/new`, paste key, and save.
6. Test authentication: `ssh -T git@github.com`.

### Step 2: Clone Repository
```bash
mkdir -p ~/work/config && cd ~/work/config
git clone --recursive https://github.com/suainam/mac-bootstrap-template.git
cd mac-bootstrap-template
```

### Step 3: Run Bootstrap

```bash
make bootstrap
```

For a machine profile and private overlay, use the private parent checkout's bootstrap entrypoint.

Preview mode (no install):

```bash
curl -fsSL https://gh-proxy.com/https://github.com/suainam/mac-bootstrap-template/raw/main/scripts/install-clash.sh | bash -s -- --dry-run
```

If mirror is down, try alternative mirrors:

```bash
# Replace gh-proxy.com with one of: ui.ghproxy.cc, github.akams.cn, www.gitwarp.com
curl -fsSL https://ui.ghproxy.cc/https://github.com/suainam/mac-bootstrap-template/raw/main/scripts/install-clash.sh | bash
```

## One command (with proxy already working)

```bash
make bootstrap
```

This installs Homebrew dependencies from `Brewfile` (filtered by machine profile), links
shell, Git, Neovim, Ghostty, Herdr, and Hammerspoon configurations, configures Docker/npm proxy settings,
and runs safe cache cleanup.
It does not delete project virtual environments or files under `~/work`.
Default bootstrap links Colima configuration without auto-starting Colima or registering a launch agent.
When a local Docker runtime is needed, start it explicitly via `COLIMA_PROXY_PORT=<port> make colima-start`
(with prerequisites and health checks documented in [`docs/colima-local.md`](docs/colima-local.md)).
If Clash Verge already exists under `/Applications` from a manual install, bootstrap skips that cask.
Manual app notes and `make doctor` cask overrides live in [`docs/manual-apps.md`](docs/manual-apps.md).
Package management and profile migration follow
[`docs/package-management-guide.md`](docs/package-management-guide.md) and [`docs/private-overlay.md`](docs/private-overlay.md).
VS Code is installed through Homebrew, and extensions are installed when the
`code` CLI is available.
For Neovim setup and automatic theme selection, see the [LazyVim guide](editors/neovim/README.md).
Legacy Vim notes live in `editors/vim/README.md`.
Ghostty uses `Liga SFMono Nerd Font` as the primary font and pins CJK glyphs to
`PingFang SC` through codepoint maps. `font-thicken` is off: macOS font
smoothing already thickens strokes, and enabling it makes Nerd Font glyphs
blurry at the configured size. If macOS stops exposing the Homebrew font to
Ghostty, repair the existing install without adding a new font:

```bash
make ghostty-font-repair
```
Herdr is installed from `multiplexer/herder/install.sh` and links the tracked
`config.toml` into `~/.config/herdr/`. Its built-in `catppuccin` theme is
Catppuccin Mocha, matching the Ghostty theme; keep `auto_switch = false` for a
deterministic palette. Verify the rendered configuration with:

```bash
herdr config check
```

Rex keybindings live in `multiplexer/rex/`. Install or reload them with:

```bash
make rex-config
```

In Rex for Mac, enable **Copy on Selection** in **Settings > Terminal > Selection**
to copy text as you select it.

Reusable Obsidian vault config lives in `editors/obsidian/`. Install it into a
vault explicitly:

```bash
make obsidian-kit VAULT=/path/to/vault
```

Proxy defaults are enabled from `~/.shell_env`. New shells start with
`proxy_on`, and you can resync shell + npm + git state with:

```bash
proxy-on
proxy-off
make proxy-on
make proxy-off
```

Migration note: this bootstrap uses Ghostty as the primary terminal host
and Herdr as the terminal multiplexer and agent orchestrator. Hammerspoon is the global tier:
reload, window placement, clipboard helpers, and terminal launcher hotkeys live there.
Hammerspoon does not manage input methods.

For file work inside the terminal, `yazi`, `fzf`, and `neovim` work together
under a Ghostty → Herdr host:

- In neovim, `<leader>y` opens yazi at the current file; `<leader>Y` opens it
  in the nvim working directory. Selected files open in buffers with LSP sync.
- In the shell, `ff` uses fzf to pick a file (Tab for multi-select) and opens it
  in nvim; `fd` uses fzf to pick a directory and opens yazi there. `y` opens
  yazi and changes your cwd to the last directory you landed on when you quit.
- `eza` is the fast read-only lister.

Quick verify:

```bash
herdr config check
```

For remote `code-server` deployment and repair notes, see
[`infra/code-server/README.md`](infra/code-server/README.md). That runbook
covers the expected remote directory, root-vs-coder runtime behavior, Dockerfile
rebuild pitfalls, and extension/debug checks.

Shell startup reference:
- [`docs/shell-startup.md`](docs/shell-startup.md) covers `zshenv -> shell_env -> zshrc`

For verification, `~` is the most general entrypoint. It is fine for shell
syntax and auto-attach checks, and keeps the workflow closer to a normal new
terminal session.

AI coding CLIs are managed from this Brewfile where possible: `claude-code`,
`omp`, and `opencode-v2` are Homebrew packages, while Reasonix is installed as a
global npm package through Homebrew Bundle's `npm` support. Token/context
helpers are split the same way: RTK and `codex-threadripper` are installed from
Homebrew taps, and `context-mode` is installed as a global npm package.
`context-mode` is Elastic-2.0 licensed, not MIT: self-use is fine, but do not
offer it to third parties as a hosted service. Its per-session SQLite caches
under each agent's `context-mode/sessions/` grow without an automatic cap
(660 MB observed on one machine), so prune that directory when it grows.
OpenCode V2 is installed from the `anomalyco/tap` Homebrew tap; its managed RTK
plugin is provisioned by `scripts/install-agent-tooling.sh`. Context Mode's
OpenCode V1 plugin is not enabled by this template because the upstream package
does not currently expose a V2 plugin entrypoint. Antigravity CLI follows the
official Google installer instead of Homebrew cask packaging. `agent-browser`
(Vercel Labs / agent-browser-rs, 44.2k★) is installed via Homebrew (`make external-tools`) and provides
CLI-driven browser automation with profile reuse, daemon sessions, and MCP integration. For enterprise scripts
requiring cross-origin iframe access, OMP eval `browser` with `tab.run` and Puppeteer `page` API is used.
OMP is the current default Agent CLI; Pi runtime wiring remains a compatibility layer and does not imply Pi remains installed on this machine.
Machine-level npm globals are tracked in `template/agent/npm-global-packages.txt`.
Use `make npm-packages` to install missing entries, or `make system-upgrade` for
the daily manifest-driven upgrade (the explicit step is also available as
`make npm-packages-upgrade`). `make doctor-agent` verifies the current machine
against that manifest. The manifest intentionally stores bare package names, and
`make doctor-agent` reports a missing prerequisite if `node`/`npm` is absent.
Npm globals resolve from a single prefix (`npm prefix -g`, Homebrew on this
machine). `make doctor-agent` reports `MISS npm bin shadowed` when a PATH entry
outside that prefix wins for a manifest package, which is the symptom of a
stale second copy.


DevSpace is a local web-facing MCP service for browser integrations; it is not
distributed into agent MCP configurations. Use
[`docs/devspace-local.md`](docs/devspace-local.md) for the local server,
Cloudflare Tunnel, LaunchAgent workflow, and ChatGPT-side DevSpace app creation
walkthrough.

`~/work` is the umbrella workspace, not a single repo. Keep each real project as
its own git repository under `~/work/projects`, with its own `.envrc`, `.env`,
and runtime state.

## 全生态统一升级 (System Upgrade)

`make system-upgrade` 聚合已有包与工具升级，按请求阶段输出结果。默认要求交互终端，可能出现升级确认或 sudo；不自动重试失败阶段。所有软件包统一由 Homebrew 管理。

```mermaid
flowchart TD
    All[统一生态升级入口: make system-upgrade] --> Brew[Homebrew 对齐、升级与清理]
    All --> Bun[Bun 全局 CLI: opencode2 等]
    All --> UV[uv tool: ansible 等 CLI 工具]
    All --> NPM[npm globals 清单驱动升级]
    All --> Skills[技能全生态: global skills + 供应链 external bundles]
    All --> Chrome[Chrome Gemini 补丁自动保持]
```

- **编排与分工**:
  - **`make system-upgrade`（日常唯一推荐入口）**: 权威入口，依序执行声明式升级阶段：
    1. `packages`: 对齐分层 Brewfile 并升级、执行 `brew upgrade` 及 `brew cleanup`。
    2. `bun`: 更新 Bun 全局 CLI 工具（未安装则明确跳过）。
    3. `uv`: `uv tool upgrade --all` 升级独立 Python 工具（未安装则明确跳过）。
    4. `claude`: 更新 Claude Code 插件市场（未安装则明确跳过）。
    5. `npm`: 基于 `template/agent/npm-global-packages.txt` 清单驱动升级全局包。
    6. `skills`: 刷新 global skills 与 Agent 技能供应链（上游更新失败则阻止分发，阶段标为失败）。
    7. `chrome`: `make patch-chrome-gemini` 保持 Chrome Gemini 特性。
  - **部分失败与结果摘要**: 独立阶段在前序阶段失败后继续执行；命令最后输出各阶段 `[ SUCCESS ]` / `[ FAILED ]` / `[ SKIPPED ]` 摘要及失败原因。任一阶段失败则整体退出非零，失败绝不伪装为成功。
  - **并发与进度**: 同一仓库同时只允许一个升级进程；第二个实例立即以退出码 3 报出持有者 PID。锁目录不会被自动回收（自动回收有竞态），崩溃残留时按提示手动删除。输出非终端时（重定向、CI），`brew upgrade` 等长阶段每 30 秒打印一次 `still running` 心跳，避免看起来卡死；`UPGRADE_HEARTBEAT_SECONDS` 可调间隔。
  - **定向重跑与恢复**: 支持通过 `--only` 参数或 Makefile 变量 `UPGRADE_ONLY` 指定单一或多个阶段进行恢复重试，避免重跑已成功的无关步骤。
- **使用方式**:
  ```bash
  make system-upgrade                            # 默认全生态升级
  ./scripts/system-upgrade.sh --only npm,skills  # 仅运行指定阶段
  make system-upgrade UPGRADE_ONLY=npm,skills    # Make 入口参数传递
  make system-upgrade ARGS=--yes                 # 透传脚本参数（--yes / --help 等）
  # 小写 args= 会被 make 静默忽略，入口会直接报错拒绝运行
  ./scripts/system-upgrade.sh --yes              # 仅绕过入口 TTY 检查；工具确认或 sudo 仍可能需要终端
  ```

## Public template + private overlay

This template repo should stay public-safe. It can be published directly, so do
not track real machine-specific configs such as subscription URLs, internal
hostnames, usernames, tokens, or private IPs here.

Public sharing may still go through `make export-public`, which copies a fresh
tree without git history and excludes everything listed in `.publicignore`.
That export path is for hygiene and history isolation, not for hiding private
tracked config that should never have lived here.

```bash
export MAC_BOOTSTRAP_PRIVATE_REPO="git@github.com:<you>/mac-bootstrap-private.git"
make private-sync
make render-configs
make privacy-audit
```

Optional private overlay files mirror repo-relative paths, for example:

```text
private/clash/work-mac.yaml
private/editors/neovim/ai.lua
private/infra/code-server/env.sh
private/python/odps_config.py
private/zerotier/<host>.network-id       # Private mesh network membership
private/shell/ssh_config                 # Canonical ~/.ssh/config source
private/shell/ssh_config.d/<legacy-host>   # SSH host config (symlinked, see below)
private/shell/ssh_keys/<key>             # SSH keys (symlinked into ~/.ssh/keys/)
```

Host-specific deployment values should live in the matching private overlay
path. For example, `infra/code-server/install.sh` will source
`private/infra/code-server/env.sh` for `CODE_SERVER_HOST` and `CODE_SERVER_DIR`
before it falls back to shell environment variables.

The Brewfile installs the ZeroTier client only. Network membership, managed
addresses, and host routing remain private; see
[`docs/private-overlay.md`](docs/private-overlay.md).

### SSH config deploy strategy

`install.sh` deploys every file under `private/shell/ssh_config.d/` (or
`template/shell/ssh_config.d/` when no private overlay exists) as a **symlink**
inside `~/.ssh/config.d/`, which is included by `~/.ssh/config` via a wildcard
`Include`.

Use this boundary to keep SSH manageable over time:
- `private/shell/ssh_config`: canonical source for `~/.ssh/config`; deploy as a
  symlink. Fall back to `template/shell/ssh_config` only when no private
  override exists yet.
- `~/.ssh/config`: symlink only; one global entrypoint plus true machine-wide
  defaults only.
- `private/shell/ssh_config.d/<host>`: one file per host or host-group.
- `private/shell/ssh_keys/<key>`: private keys; they are deployed into `~/.ssh/`
  under `~/.ssh/keys/` as symlinks with mode `600`.
- `private/shell/ssh_keys/<key>.pub`: public keys; deployed with mode `644`.
- `~/.ssh/keys/`: runtime key directory; should contain symlinks only.

Avoid putting managed keys directly under `~/.ssh/`; keep the top-level clean
and reserve it for entrypoints, runtime directories, and dynamic state such as
`known_hosts`.

The default managed `~/.ssh/config` is intentionally minimal:

```sshconfig
Include ~/.colima/ssh_config
Include ~/.ssh/config.d/*
```

Host-specific identity and transport settings should stay in `ssh_config.d/`,
not in the top-level config.

Managed-vs-dynamic SSH boundary:
- Managed: `~/.ssh/config`, `~/.ssh/config.d/*`, `~/.ssh/keys/*`,
  `~/.ssh/connect-proxy.py`
- Dynamic/local-only: `~/.ssh/known_hosts`, `~/.ssh/agent/`, and transient
  control sockets like `~/.ssh/cm-*`
- Unexpected top-level files under `~/.ssh/` should fail `make ssh-verify`

Using symlinks instead of copies means:
- Editing the source file in this repo takes effect immediately — no need to
  re-run `install.sh`.
- There is a single source of truth; the deployed file and the repo file are
  the same inode.

File permission note: `chmod 600` is applied to the **source file** (in the
repo), not the symlink. On macOS, `chmod` on a symlink only changes the link
itself, not the target, so the canonical place to enforce permissions is the
source.

Common SSH flows:
- Deploy or refresh SSH assets: `make ssh-install`
- Verify deploy + permissions + effective `ssh -G` values: `make ssh-verify`
  (fails when a snippet is deployed but not in effect, e.g. the main config no
  longer includes `~/.ssh/config.d/*`; `make doctor` runs the same check)
- Prove the proxy path actually authenticates: `make ssh-smoke`
  (live probe, default `HOST=github.com`; not part of `make check`)
- Generate a new key directly into `private/shell/ssh_keys/`:
  `make ssh-key-generate NAME=id_ed25519_github TYPE=ed25519`
- Import an existing key:
  `make ssh-key-import NAME=cc15_rsa SRC=~/Downloads/cc15_rsa`
- Paste a key and fix permissions automatically:
  `pbpaste | make ssh-key-import-stdin NAME=cc15_rsa`

The `~/.ssh/config.d/<legacy-host>` host entry can include keepalive settings to
prevent idle disconnection from older bastions (`TERM-SSHD`):

```
ServerAliveInterval 60    # send a keepalive packet every 60 s
ServerAliveCountMax 10    # drop after 10 missed replies (~10 min of silence)
```

Clash profile flow:

- The server-owned compatible subscription is the source of truth for the
  complete common Mihomo profile.
- `private/clash/work-mac.yaml` stores machine-only/private fallback policy and
  is not copied over a remote compatible profile.
- `make render-configs` syncs `work-mac.yaml` only to an active local profile;
  it safely skips remote profiles.
- Runtime profiles under `~/Library/Application Support/io.github.clash-verge-rev.clash-verge-rev/profiles/` are generated state.
- Refreshing a Clash subscription updates the app-managed runtime profile
  without rewriting `work-mac.yaml`.
- Full notes: [`docs/clash-profile-flow.md`](docs/clash-profile-flow.md)

Use `make export-public DEST=/path/to/mac-bootstrap-public` to produce a
history-free public template copy. If this private repo history ever contained
real secrets or subscription URLs, do not publish that history; export a fresh
public repo and rotate any exposed credentials.

To publish or refresh the public GitHub template:

```bash
PUBLIC_REPO=<you>/mac-bootstrap-template make publish-public
```

Recommended workflow:

1. Commit public-safe template changes here.
2. Run `make privacy-audit`.
3. Run `PUBLIC_REPO=<you>/mac-bootstrap-template make publish-public`.

## Private repo with public submodule

For long-term reuse, keep your private repo as the parent and add the public
template as a submodule:

```text
mac-bootstrap-private/
  template/   # public mac-bootstrap-template submodule
  private/    # real configs, keys, subscription URLs, usernames, IPs
  bootstrap.sh
```

The parent `bootstrap.sh` can be as small as:

```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
export MAC_BOOTSTRAP_PRIVATE_DIR="$ROOT/private"
exec "$ROOT/template/install.sh" "$@"
```

`scripts/render-configs.sh` automatically prefers `MAC_BOOTSTRAP_PRIVATE_DIR`,
then `../private`, then local templates. So cloning the private parent with
submodules is enough to run the real setup:

```bash
git clone --recursive <private-repo>
cd mac-bootstrap-private
./bootstrap.sh --yes
```

The workspace entrypoints (`~/work/Makefile`, `~/work/PROJECTS_GUIDE.md`, and
`~/work/scripts`) are managed from this repo under `workspace/` and linked into
place during bootstrap.

For non-interactive git identity setup:

```bash
GIT_NAME="Your Name" GIT_EMAIL="you@example.com" make bootstrap
```

`install.sh` provisions the shared `template/.venv` from the tracked
`pyproject.toml`, `uv.lock`, and `.python-version` via
`uv sync --locked --group dev`. The test suite, `make doctor`, and the agent
tooling wrappers all use that venv, so no ad-hoc virtualenv is needed.

## Full setup (including agent tools)

```bash
make bootstrap       # Brewfile + shell/neovim/Ghostty/Herdr
make npm-packages    # Install tracked global npm CLIs (context-mode, CBM, reasonix, ...)
make agent-sync      # Ensure missing skill bundles + sync prompt libraries
make agent-tools     # Wire RTK, caveman, managed MCPs, and skills for all agents
make agent-refresh   # Full sync + full agent reconfigure
make skill-refresh   # Ensure missing bundles + re-wire managed skills
make skill-update SOURCE=mattpocock-skills  # Fetch + safely promote upstream updates
make system-upgrade  # Interactive system upgrade + manifest-managed npm globals + safe skill refresh
make prompt-sync     # Sync prompt libraries + rebuild prompt index
make doctor-agent    # Verify all configs (contains AgentShield scan)
```

## Checks

```bash
make check
make check-parallel
make ci
make doctor
make doctor-agent    # Agent health check (symlinks, config files)
make privacy-audit   # Redacted scan of tracked files
```

`make ci` is the public, reproducible validation contract used by GitHub
Actions. It runs syntax checks, pytest, the privacy audit, the skill registry
check, and the neat-freak documentation-alignment gate. It does not inspect
local applications, GUI state, accounts, or generated agent runtime state.

`make check` is the default grouped validation path. It runs repository tests
with pytest-xdist grouped by test file (`--dist loadfile`) using four workers by
default, while machine checks run in a separate make job. Override
`PYTEST_PARALLEL_WORKERS` when the host has different resource constraints.

`make check-parallel` is the explicit form of the grouped validation path. The
managed pre-push hook uses this target for the real checkout and
`repo-check-parallel` for linked worktrees and submodules.

`make check-serial` runs `repo-check` and `machine-check` sequentially for
debugging test interference. Keep one full check invocation at a time; live
daemon fixtures can collide when independent invocations overlap.
`make doctor` prints diagnostics without failing.
`make doctor-agent` verifies managed symlinks against the current template
targets, so directory refactors surface as stale-link failures instead of
silently leaving old dotfile paths in place.
`make doctor` also checks Chrome Gemini/Glic state when the local Chrome profile
is eligible, so a missing Gemini launcher or incomplete first-run setup surfaces
with the rest of the machine health report.

OpenWiki rollout has been withdrawn. Do not treat generated repo wiki pages as
the authority for repo rules or runbooks; keep `README.md`, `CONTEXT.md`,
`CLAUDE.md`, and `docs/` as the maintained sources of truth. Rationale is
captured in `docs/openwiki-boundary-decision.md`.

Regression notes:
- Do not parallelize `make -C template check` and parent `make check`; the
  `claude-daemon` tests can collide on the live lock file and produce false
  `SKIP: another instance running` failures.

## Maintenance LaunchAgents

Install or refresh the scheduled Claude keepalive, cache cleanup, and Downloads organizer jobs:

```bash
make install-maintenance-agents
```

Per-agent install/unload and lifecycle details: [Maintenance LaunchAgents](docs/maintenance-agents.md).

## Claude daemon

`launchd/io.local.mac-bootstrap.claude-daemon.plist` runs
`scripts/claude-daemon.sh` at `00:00`, `08:00`, and `15:00`.

- Structured run summaries go to `~/Library/Logs/claude-daemon/daemon.log`
- Raw `claude -p` stdout/stderr go to `/tmp/claude-daemon.log` and
  `/tmp/claude-daemon.err`
- `/tmp/claude-daemon.log` is best treated as the latest raw run only;
  use `~/Library/Logs/claude-daemon/daemon.log` for multi-day history
- For a one-off multi-line drill prompt, create `~/.claude/claude-daemon-prompt.txt`;
  the daemon will prefer that file over the default keepalive prompt
- Remove that file after the drill so scheduled runs return to the default
  keepalive behavior

## System limits (maxfiles)

launchd's default global `maxfiles` soft limit (256) is too low for tools
that fan out many file descriptors (e.g. Codex's `context-mode` hooks),
causing `Too many open files (os error 24)`.

```bash
make maxfiles-limit-install    # sudo; installs a LaunchDaemon, raises to 65536/200000
make maxfiles-limit-status     # show daemon state + current limit
make maxfiles-limit-uninstall  # sudo; remove the LaunchDaemon
```

The LaunchDaemon (`launchd/io.local.mac-bootstrap.maxfiles.plist`) reapplies
the limit on every boot, so it survives restarts. `sudo` is required because
`maxfiles` is a system-wide, root-owned `LaunchDaemon` under
`/Library/LaunchDaemons/`, unlike the other jobs on this page which install
as per-user `LaunchAgent`s.

## Agent tooling

Template subsystem boundaries:

- `agent/`: agent runtime configuration, rules, prompts, extensions, and quality gates
- `agent-skills/`: Skill source registry, local Skill sources, external quarantine, and distribution targets
- `data-hub/`: optional knowledge persistence, SQLite state, lifecycle workflows, summaries, and projections (instance configuration and credentials belong to the private overlay and are not pulled into default bootstrap)

The global `knowledge-lifecycle-manager` Skill is the Data Hub control entrypoint; implementation and subsystem runbooks live under [`data-hub/`](data-hub/README.md).

```bash
make agent-tools
make skill-refresh
make skill-update SOURCE=mattpocock-skills
```

This configures all agent-facing tools via `scripts/install-agent-tooling.sh`:
- Symlinks canonical config files from `agent/rules/` to agent home dirs
- RTK global hook, Codex config, OpenCode V2 plugin, legacy Pi extension
- Context Mode Claude plugin + OpenCode MCP (the incompatible V1 plugin stays disabled)
- Caveman with **ultra** mode for Claude, Codex, and legacy Pi
- Agent quality gate policy + runner wiring
- Codebase Memory MCP installer with auto_index config
- 12 operating rules embedded in all agent system prompts
- Finer-grained hook matchers (console.log guards, destructive op warnings)
- Codex MCP startup policy and the `codex-mcp` on-demand launcher
- Legacy ECC MCP exclusion support through `ECC_DISABLED_MCPS`

Quality gate model:
- `pre-commit` is the fast path for scoped checks
- `pre-push` is the authoritative path for heavy validation and knowledge recording
- installed Codex hooks are adapters; repo-owned scripts execute the actual gate logic

Skill management rule:
- Treat `template/agent-skills/registry/sources.jsonc` as source lineage,
  scope, gate, and project-routing authority
- Treat `template/agent-skills/registry/targets.jsonc` as agent/app target authority
- Treat `template/agent-skills/local/` as tracked local Skill sources
- Treat `template/agent-skills/external/quarantine/` as ignored fetched input
- Treat project `.agents/skills/` dirs as generated symlink views, not source
- Treat `~/.agent/skills/` as generated shared state
- Treat `~/.claude/skills`, `~/.codex/skills`, and other app skill dirs as
  generated consumer views

Distribution helpers:

```bash
make skill-plan
make skill-check
python3 scripts/skill_supply_chain.py distribute --dry-run
make skill-snapshot LABEL=pre-change
```

Prompt library helpers:

```bash
make prompt-sync
make prompt-list Q=analyze
make prompt-mcp
agent-prompt show fabric:extract_wisdom
```

Prompt libraries follow the same generated-state split as skills:
- Treat `template/agent/prompts/sources.json` as the canonical source registry
- Treat upstream prompt repos under `~/.agent/upstream/` as synced external material
- Treat `~/.agent/prompts/index.json` as generated lookup state for agents and MCPs
- Keep SQLite/vector indexes as generated caches only, if needed later
- Use [`docs/agent-prompt-mcp.md`](docs/agent-prompt-mcp.md) for the optional
  local prompt MCP smoke test and troubleshooting

## Architecture

See [`agent/README.md`](agent/README.md) for the complete architecture guide:
- How skills/MCPs are wired across agents
- How to add new skills and MCP servers
- Agent config matrix (what's configured where)
- When to split work across deploy, troubleshoot, and test subagents:
  [`docs/agent-subagents.md`](docs/agent-subagents.md)
- ECC feature borrowings
- Reasonix and Pi integration details

## Quick targets

| Target | What |
|--------|------|
| `make bootstrap` | Brewfile + shell/neovim/Ghostty/Herdr config |
| `make agent-tools` | Wire all agent tools |
| `make agent-refresh` | Full sync + full agent reconfigure |
| `make skill-refresh` | Ensure missing bundles + re-wire managed skills |
| `make skill-update SOURCE=mattpocock-skills` | Fetch and safely promote an external bundle |
| `make system-upgrade` | Interactive system upgrade + manifest-managed npm globals followed by safe skill refresh |
| `make prompt-sync` | Sync prompt libraries + rebuild prompt index |
| `make check` | Default grouped repository + machine validation |
| `make check-serial` | Serial repository + machine validation |
| `make check-parallel` | Explicit grouped pytest-xdist validation |
| `make repo-check` | Default grouped repository-only validation |
| `make repo-check-serial` | Serial repository-only validation |
| `make doctor` | Machine health check |
| `make security-scan` | AgentShield audit |
| `make privacy-audit` | Redacted current-tree privacy scan |
| `make privacy-audit-history` | Redacted git-history privacy scan |
| `make private-sync` | Clone/update ignored private overlay repo |
| `make export-public DEST=/path` | Export tracked template files without git history |
| `PUBLIC_REPO=owner/repo make publish-public` | Export and push the public template |
| `make agent-sync` | Ensure missing skill bundles + sync prompt libraries |
| `make pm-detect` | Detect package manager |
| `make pm-set PM=pnpm` | Set global package manager |
| `make clean-cache` | Prune build caches |
| `make cache-report` | Show largest cache directories |
| `make install-cache-agent` | Install weekly cache cleanup job |
| `make organize-downloads` | Sort files from `~/Downloads` |
| `make install-downloads-agent` | Install auto-organizer for downloads |
| `make patch-chrome-gemini [USER=<username>] [KILL=1]` | Apply patch to enable Gemini features in Chrome Local State (portable in-place patch); `KILL=1` terminates Chrome first and fails if Chrome stays running after a bounded wait (safe to rerun) |
| `make maxfiles-limit-install` | Install LaunchDaemon raising launchd maxfiles (sudo) |

## Cache cleanup

```bash
make clean-cache
make clean-cache-aggressive
make cache-report
make install-cache-agent
```

The cleanup script only prunes rebuildable tool caches through supported tool
commands. Safe mode runs `uv cache prune` and `brew cleanup -s`. Aggressive
mode also purges `npm` and `pip` caches. It intentionally skips project
`.venv` directories, `~/work` data, Codex runtime caches, and browser profiles.

`make install-cache-agent` installs a LaunchAgent that runs safe cleanup every
Sunday at 04:15 and writes logs to `/tmp/mac-bootstrap-cache-cleanup.log`.

## Project-local envs

Keep shared shell defaults in `~/work/.envrc`, but keep Python/node/runtime
activation inside each project.

- `~/work/.envrc`: workspace-wide variables only
- `~/work/projects/<name>/.envrc`: project-local activation + `dotenv`
- `~/work/projects/<name>/.env`: secrets and per-project ports

To scaffold a new project:

```bash
./scripts/new-project.sh
```

To scaffold a new analysis subproject inside an existing repo:

```bash
~/work/scripts/new-analysis-subproject \
  ~/work/projects/analysis-program \
  sales \
  demand_forecast
```

The scaffold creates:
- project-local `.envrc` with `dotenv_if_exists .env`
- `.env.example` and `.env`
- a fresh git repository on `main`
- a conservative `.gitignore` for data files, Office docs, images, caches, and temp outputs

The analysis-subproject scaffold creates:

- `docs/`, `scripts/`, `sql/`, `data/`, `outputs/`, `notebooks/`, `skills/`
- `Makefile` with a standard `odps-export` entrypoint
- `odps_export_config.py` for project-local export specs
- a README that assumes repo-level `uv` management and shared Docker/ODPS helpers

Keep `workspace/scripts/odps-export` and `workspace/scripts/odps-export-runner.py`
deployed as a pair. The wrapper now fails fast if the runner is missing.
Export specs may use inline `sql` or `sql_file`, select named exports with
`--select name[,name]`, and template `${param}` values from spec `params`,
default `today`/`yesterday`, or repeated `--param KEY=VALUE` overrides.

Data directories in the Docker Compose setup:

| Host path | Container path | Scope | Access |
|-----------|----------------|-------|--------|
| `./data/` | `/workspace/data` | project-local data | read-write |
| `~/work/data` | `/workspace/shared-data` | shared workspace data | read-only |

Use lowercase `data/` for both workspace and project data directories. Inside
containers, read shared data through `SHARED_DATA_DIR=/workspace/shared-data`.

See [`PROJECTS_GUIDE.md`](workspace/PROJECTS_GUIDE.md) for the full data placement rules.

## Download organization

```bash
make organize-downloads
make install-downloads-agent
```

`make organize-downloads` moves files out of `~/Downloads` but never deletes
them.

- WeCom / enterprise-sharing style files go to `~/work/data/downloads/wecom`
- Browser installers (`.dmg`, `.pkg`, etc.) go to `~/work/tmp/downloads/browser/software`
- Browser docs, archives, images, and media go to matching browser subfolders
- Unknown files go to `~/work/tmp/downloads/unsorted`

The organizer uses source metadata when macOS provides it, then falls back to
filename patterns and file extensions. `make install-downloads-agent` installs a
LaunchAgent that runs every 30 minutes and logs to:

- `/tmp/mac-bootstrap-downloads-organizer.log`
- `/tmp/mac-bootstrap-downloads-organizer.err`
