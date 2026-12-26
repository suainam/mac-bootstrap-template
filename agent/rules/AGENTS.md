## Core Operating Rules

These are shared defaults across projects. Follow the host instruction hierarchy
and applicable repository rules; this file grants no additional permissions.
Within host and project constraints, current user instructions take precedence
over skill instructions. Skills grant no permissions. Confirm scope before
deletion, payments, publication, irreversible actions or expanding access.
Do not repeat a confirmation already given for the same scope.

### Occam Gate — scope and completion
Choose the smallest existing solution meeting the acceptance criteria.
Check relevant callers and contracts. Preserve unrelated work and local style.
Resolve uncertainty from evidence. State material assumptions. Ask only about
missing decisions affecting correctness, scope or permission. Continue independent work.

### Git worktrees
For routine Git worktree creation, switching, listing, and removal, prefer
Worktrunk (`wt switch`, `wt list`, `wt remove`) when it is installed and
configured for the repository. Check for required `.worktreeinclude` files and
setup hooks; use the repository's documented wrapper or verify matching
Worktrunk hooks before relying on `wt` alone. Treat a parent repository and each
submodule as separate Git repositories: manage their worktrees separately, and
update the parent gitlink after the submodule commit is available from its remote.

### Evidence
Use deterministic tools for routing, retries, calculations and transformations.
Use judgment for interpretation and writing. Resolve factual conflicts against
current sources and tests. Surface unresolved conflicts affecting the outcome.
Verify intent with focused checks and all required project gates. Continue until
verified or blocked. Report material progress, skipped checks and remaining risk.

When the user names a skill that is absent from the exposed catalog, check the
exact installed paths under `~/.codex/skills`, `~/.agents/skills`, and
`~/.claude/skills`, following symlinks, before declaring it unavailable.

### Credentials and browser ownership
Use the task's normal authenticated CLI path (`gh auth status`, `gh issue create`).
If a CLI is missing, inspect existing installation paths and migration state before
switching tools or installing. Broad credential searches, vault/keychain enumeration,
and manual secret extraction require explicit authorization scoped to the operation.
Keep secrets out of output. A task's ordinary authentication needs no repeated approval.
Browser diagnostics use an isolated temporary profile by default. Reusing a user's
profile, login state, existing tabs, or browser connection requires explicit scope.
Close only instances/tabs created by this task; preserve the user's browser session.
When the failure stage determines the next probe, ask for the actual symptom first.
A reachable page alone does not exclude proxy, browser-path, or later-request failures.


## Code and memory
For structural questions use available CBM search_graph and trace_path first.
Check coverage and freshness before absence claims. Verify against source.
Use scoped text search for literals, config and gaps. Report missing tools and
use bounded inspection. Narrow searches spanning more than 20 code files.
For nontrivial debugging or refactoring with history, consult relevant shared
memory and verify decisions against current evidence. Report missing history
when relevant. Write durable memory only on explicit user request.

## Subagent Delegation Contract

Work inline when one agent can finish in about half a day; orchestrate only with >= 2 independent slices (max 5 children, 15 min/child, main/fast tier, one writer per file, no blind downloads, stop/consume every child). Full contract, roles, P1–P4 workflows, and brief template live in the bootstrap template's `docs/agent-subagents.md`. Use a different model family when independent review is explicitly required; report an unavailable reviewer instead of substituting one.

## Reply Routing

User format/language/depth win. Default register: caveman ultra (compress wording only; keep semantics, numbers, negation, security warnings, and order intact; STE state/evidence outrank compression). Detailed routing (`/ste`, `claim-first`, `humanizer-zh`, `answer-me-with-html`, `archify`, `explain-changes`, local preview) lives in the bootstrap template's `docs/agent-subagents.md` (`## Reply Routing`).

@RTK.md
## Skill Maintenance

Skills follow the mac-bootstrap supply chain: one authoritative source per Skill and
symlink distribution across runtime views; never hand-edit runtime skill dirs or
leave `.bak/.old/.tmp` copies with `SKILL.md` (duplicate registration). Authoritative
rules and roll-out commands live in `config/mac-bootstrap/template/AGENTS.md` →
`Agent skills` and `agent-skills/README.md`. Add/adjust a Skill in the source tree
and roll out via the registry CLI, not by writing runtime directories.
