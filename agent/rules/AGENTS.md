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

Work inline for tasks one agent can finish in about half a day. Larger,
changing work may use orchestration only when at least two independent slices
exist. An explicitly required independent review follows its own task scope.
Host and user restrictions on delegation always apply.

- **Caps**: at most 5 concurrent children and 15 minutes per child, or the
  host's stricter limit. Use supported runtime controls; if enforcement and
  supervision are unavailable, work inline. Use the main or fast model tier;
  never silently choose a costlier tier.
- **Ownership & Single responsibility & task slicing**: the parent owns scope,
  verification, integration, and reporting. Each child has one cohesive slice
  with explicit file ownership. Never assign concurrent writers to the same files.
  The parent may take over only after the child stops and its changes are inspected.
- **Preflight & Offline preflight & no blind downloads**: identify slices,
  dependencies, available tools, verification, and human gates before spawning.
  Tooling, dependencies, and packages must be pre-installed locally; never trigger
  blind downloads during execution.
- **Brief** Give each child the goal, owned paths, exclusions, findings, rationale,
  verification, completion criteria, blocking decisions and deadline. Include
  enough context to work independently regardless of host history settings.
- **Supervision & Progress heartbeat & deadlock prevention**: children report at
  milestones and at least every 60 seconds. Inspect silence of about 3 minutes
  using the host's status/output tools; distinguish a running command from a
  stalled child before interrupting it. Report meaningful progress to the user and
  batch non-blocking questions.
- **Closeout**: stop or consume every child before ending the task. Verify its
  claims; retain and report partial work when interrupted. Record durable lessons only when explicitly requested.
- **Workflow routing**: consult the bootstrap template's `docs/agent-subagents.md`
  for its project-specific roles and P1–P4 workflows. Resolve this path relative
  to the template source checkout, not the user's current repository.

## Reply Routing

The user's explicit format, language, and depth win over every default here.
Default register: caveman ultra — compress wording only; keep semantics, numbers,
negation, security warnings, and multi-step order intact. STE state and evidence
stay explicit and outrank compression.

- `/ste`: load `~/.agents/skills/ste/SKILL.md`. Explicit trigger only, active until
  "stop ste" or "normal mode"; never a global default.
- Academic, technical, or professional prose you are drafting or revising:
  `claim-first` owns the defensiveness judgement. `ste` still owns
  the agent's own replies; `humanizer-zh` still owns generic Chinese cleanup.
- Complex explanation with real visual payoff, or an explicit request: the
  `answer-me-with-html` page is the single main deliverable; summarize in chat,
  never duplicate the page text. A list or table alone is not a reason; trigger on
  an explicit request or genuine visual payoff. Add `explain-changes` content as
  needed; diagrams come from `archify` (inside the page or standalone); Chinese
  prose polish is `humanizer-zh` (page or standalone).
- Explaining finished work stays a walkthrough unless the user asks for the full
  explain-changes flow (scratchpad, quiz, retest).
- RTK, CBM, and ponytail govern execution, not reply format. Artifact lint proves
  form, not facts.
- Open generated files intended for human reading in the appropriate local app
  before handing them off. Include their paths in the final reply. Continue to
  preview source code in the editor.

@RTK.md
## Skill Maintenance

Skills follow the mac-bootstrap supply chain: one authoritative source per Skill and
symlink distribution across runtime views; never hand-edit runtime skill dirs or
leave `.bak/.old/.tmp` copies with `SKILL.md` (duplicate registration). Authoritative
rules and roll-out commands live in `config/mac-bootstrap/template/AGENTS.md` →
`Agent skills` and `agent-skills/README.md`. Add/adjust a Skill in the source tree
and roll out via the registry CLI, not by writing runtime directories.

## Delegation Brief Template

Use this brief only for delegated work. Parent owns scope, boundaries, verification. Child must not re-run finished discovery.

### Roles & Models

Fill from the deployment's model catalog; the table below shows the expected shape, not fixed values.

| Role       | Model selector (instance/model) | Reasoning Effort | Permission |
|------------|--------------------------------|------------------|------------|
| Lead       | lead instance, planning model  | medium/high      | Supervised |
| Builder    | one or more fast build models | low/medium       | Worktree isolation; one writer per checkout |
| Playtester | different family for required independent review | medium | Supervised, read-only prompt, max 3 review rounds |
| Copywriter | cheapest text model           | low/medium       | Supervised |

Use a different model family when independent review is explicitly required.
Report an unavailable required reviewer instead of silently substituting one.

### Threads

- New threads default to **Supervised** (not Full access).
- More than one concurrent writer → new thread or delegated task with explicit worktree isolation.
- Give every child the full brief: goal, read/write file boundaries, verification commands, completion condition, blocking decisions, time cap. Do not assume inherited context.

### Completion Criteria

- [ ] Code changes: tests pass at the repo's configured coverage gate (skip for config/docs-only changes).
- [ ] For critical invariants or project mandates, demonstrate a failing case and a passing fix in isolation.
- [ ] Config/docs changes: audit and smoke gates instead of coverage.
- [ ] Deleted symbol refs cleaned from tests/docs.

### Edit Boundaries

Fill per task; the brief, not a global rule, owns these. Example placeholders:

- May write: `<files>`
- Must not touch: `<files>`
- Durable memory writes only on explicit user request.
