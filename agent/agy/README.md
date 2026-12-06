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
