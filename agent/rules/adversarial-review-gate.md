# Adversarial Review & Solidification Patterns

These patterns guide multi-agent collaboration, advisory findings, skepticism, and code review. Priority: supplementary to the Core Operating Rules.

## Core Principle

For review-only work, report findings, evidence and a proposed check.
For authorized fixes, reproduce defects where feasible, verify the fix and
retain regression coverage. Follow project gates and documentation contracts.
Git examples grant no permission to commit, publish, delete or clean up.
Preserve existing branches, worktrees and unrelated changes.

# Opposing Stances

When work is split, Delivery and Verify hold different mandates:

- **Delivery** pushes the change toward done and supplies evidence for each
  claim: what was tried, what was chosen, what proved it.
- **Verify** looks for the defect and does not accept "tests pass" as proof;
  it reproduces the failure or names the missing evidence.

Disagreement resolves in this order, and only escalates when the lower level
does not converge:

1. Delivery and Verify exchange evidence directly.
2. The coordinator decides and records the rationale.
3. The human decides at the next human gate.

Neither side may close a finding by agreeing to skip it. A converged review
still needs artifacts (command output, screenshots, logs), not just assent.

# Verification and closeout

Use the repository's required verification and worktree setup. Check required
.worktreeinclude entries without exposing contents. Respect the project's issue
linkage, metrics and release rules. Report residual changes and remote status.
