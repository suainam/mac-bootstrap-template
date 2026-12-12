---
name: mac-bootstrap-maintenance
description: Maintain the mac-bootstrap dotfiles system with private parent repo and public template submodule. Use when updating templates, syncing submodule pointers, running privacy audits, cleaning branches, or troubleshooting the bootstrap system.
---

# mac-bootstrap Maintenance

Private parent (`mac-bootstrap`) + public child (`mac-bootstrap-template` submodule).
Reusable defaults live in template/. Machine-specific values stay in private/.

Use the smallest relevant project checks. For release, branch cleanup or setup,
read OPERATIONS.md. Publishing and deletion require explicit authorization.
For full host validation use verify-mac-bootstrap.

## Critical rules

1. Keep private content out of the public template.
2. **Run `make check` before pushing parent.**
3. For an authorized release, update the parent pointer only after the verified template commit is available remotely.
4. **Edit `template/install.sh`, not the parent wrapper `install.sh`.**
5. **Plugin vs. Skill Supply Chain**: Claude Code plugins (e.g. `pstack@cursor-plugins`) are managed via `claude plugin` and declared in `private/agent/claude/settings.json`; their portable skills in quarantine are cataloged in `sources.jsonc` targeting non-Claude agents (`codex`, `opencode`, etc.) to prevent duplicate runtime entrypoints.

## Architecture details

See [REFERENCE.md](REFERENCE.md) for full file inventory, privacy layers, and pitfalls.
