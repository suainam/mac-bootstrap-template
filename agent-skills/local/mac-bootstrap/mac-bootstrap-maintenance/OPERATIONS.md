## Quick start

```bash
# Full status check
make check && make submodule-status && git status

# Only for an explicitly authorized release after verification (commits and pushes)
bash .agents/skills/mac-bootstrap-maintenance/scripts/sync-template.sh

# Privacy audit before push
make privacy-audit

# Only for explicitly authorized branch cleanup
bash .agents/skills/mac-bootstrap-maintenance/scripts/clean-branches.sh
```

## Workflows

### Update template

Proceed through publication only with explicit authorization. Otherwise stop at verified local changes.

1. Edit files under `template/`
2. Run `scripts/sync-template.sh` — pulls latest, verifies, commits, pushes
3. Or manually: commit in template, then `git add template && git commit && git push`

### Privacy audit

```bash
make privacy-audit
# or detailed scan:
bash .agents/skills/mac-bootstrap-maintenance/scripts/privacy-check.sh
```

### Clean merged branches

```bash
bash .agents/skills/mac-bootstrap-maintenance/scripts/clean-branches.sh
```

### Initialize after clone

```bash
git submodule update --init --recursive
# or: make submodule-init
```
