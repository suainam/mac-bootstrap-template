# Agent Subagents

Use subagents for mac-bootstrap work when the task has independent risk lanes.
Keep the main thread responsible for scope, staging, commit selection, and final
publish order.

## Recommended Roles

| Role | Owns | Good tasks | Should not own |
|------|------|------------|----------------|
| Deploy | install and publish flow | dry-run install paths, submodule pointer checks, push-order review | broad debugging |
| Troubleshoot | root-cause analysis | font discovery, launchd logs, shell startup drift, proxy failures | committing or pushing |
| Test | regression gates | `make doctor`, `make check`, `pytest`, CLI smoke checks | code edits |

## Model Defaults

The delegation contract allows only the main tier or the fast tier; pick the
smallest role that still matches risk and never escalate to a costlier tier
without a stated reason. Role names and their tier mapping belong to the host
catalog, not to this document.

| Role | Default tier | Why |
|------|--------------|-----|
| Deploy | fast tier | mostly deterministic git/status/publish checks |
| Test | fast tier | runs fixed commands and reports exact output |
| Troubleshoot | main tier, or fast tier when the evidence is narrow | needs root-cause reasoning across machine state |

Escalate deploy/test only when their findings require design judgment, not just
command execution.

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
- **Brief**: Give each child the goal, owned paths, exclusions, findings, rationale,
  verification, completion criteria, blocking decisions and deadline. Include
  enough context to work independently regardless of host history settings.
- **Supervision & Progress heartbeat & deadlock prevention**: children report at
  milestones and at least every 60 seconds. Inspect silence of about 3 minutes
  using the host's status/output tools; distinguish a running command from a
  stalled child before interrupting it. Report meaningful progress to the user and
  batch non-blocking questions.
- **Closeout**: stop or consume every child before ending the task. Verify its
  claims; retain and report partial work when interrupted. Record durable lessons only when explicitly requested.
- **Workflow routing**: see the role table and P1–P4 workflows in this document.
  Resolve this path relative to the template source checkout, not the user's current repository.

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

## When To Spawn

This document holds the authoritative delegation contract above alongside role detail and workflow routing.

Every task text carries the contract fields, including the reporting duty: one
line per milestone and at least every ~60 s, or the parent treats silence as a
defect and intervenes. Liveness is separate from human interruptions: agents
run async while the human coordinates at settled checkpoints. A task must also
hand the child the parent's concluded findings, an explicit executable boundary
(what it may and may not touch), and the Why behind the slice, so the child does
not re-run discovery the parent finished, wait passively for the next
instruction, or idle while it is unblocked.

Concurrency and time caps belong to the authoritative contract above. They
require supported host runtime controls and supervision; prose alone does not
enforce them. Use the stricter host limit and work inline when controls are unavailable.

Acceptance requires substantive live evidence (end-to-end runs, transcripts,
artifacts, or `/create-verification-skill` feature maps). Raw unit test counts
are evidence, but not sufficient alone for live behavior.

After the authoritative size and permission gates pass, possible independent lanes include:

- implementation is still changing while regression checks can run in parallel
- machine state and repo state both need verification
- a fix touches both public `template/` and private parent wrapper
- one agent can do read-only review while another runs live commands

Do not spawn them for tiny single-file edits, when all work depends on the
same mutable file set, or when one agent can finish in about half a day.

## Workflow Pipelines & Skills (P1–P4)

### P1: Verification Skills & Statechart
- `/create-verification-skill`: generate project-local verification skills (`.agents/skills/verify-<app>/`, `.claude/skills/`, `.cursor/skills/`) driving real app behavior from the user's POV with Launch, Doctor, Drive, Evidence, Cleanup sections and feature maps.
- `/maintain-verification-skill`: upkeep loop keeping feature maps honest against source churn.
- `/create-formal-verification-skill` & `/maintain-formal-verification-skill`: formal verification for concurrency races, state machines, or data structure invariants; pairs with `/statechart` for visual rendering.
- Negative control: required only for new or modified verification harnesses or formal properties (demonstrating the check fails on broken code).

### P2: Behavioral Proof & Context Hygiene
- Results tied to requirements, not raw test counts.
- Build deterministic reusable tools only when justified by repeated execution; avoid blanket boilerplate.
- Structural lessons: encode verified traps/decisions into `rules/` or `docs/`.
- Context hygiene: keep context lean; disclose reference details behind pointers.

### P3: Ceremony-Free Vertical Slicing (Matt Skills)
Optional vertical slicing using local skills:
- `/grilling`: Stress-test assumptions and extract hidden constraints into design trees before committing.
- `/to-spec`: Synthesize discussion and codebase state into structured spec without redundant user interviews.
- `/to-tickets`: Decompose spec into context-sized tracer-bullet vertical slices with explicit blocking edges.
- `/implement`: Implement individual slice with TDD at pre-agreed seams.
- `/code-review`: Review diff/branch against repo standards and acceptance criteria.

### P4: Long-Horizon Governance & Decision Records
- Keep scratch decision/evidence/outcome notes during long multi-turn runs; write formal ADR into `docs/adr/` only for durable, surprising architectural choices (no second wiki in `notes/`).
- Adversarial review: reuse `code-review` and `grilling` with skeptic/acceptor dual lenses on critical boundaries and security assumptions.
- Competing designs: compare 2–3 minimal alternatives against explicit criteria before locking in architecture.
- Bespoke playbooks: reserved for multi-subsystem migrations when standard vertical slicing is demonstrably mismatched.
## Prompt Contracts

Deploy subagent:

```text
Verify publish readiness for mac-bootstrap. Do not edit files. Check child
template status, parent status, submodule pointer, privacy gate, and push order.
Report exact commands and blockers.
```

Troubleshoot subagent:

```text
Diagnose the reported runtime issue. Do not edit files unless explicitly asked.
Prove ownership before proposing fixes. Prefer live commands over assumptions.
Report root cause, evidence, and the smallest durable fix.
```

Test subagent:

```text
Run regression checks only. Do not edit files. Use the repo-local environment.
Run make doctor, make check, and focused smoke checks relevant to the change.
Report exit codes, skipped tests, and warnings.
```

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

## Adversarial Review & Solidification Patterns

These patterns guide multi-agent collaboration, advisory findings, skepticism, and code review. Priority: supplementary to the Core Operating Rules.

- **Core Principle**: For review-only work, report findings, evidence and a proposed check. For authorized fixes, reproduce defects where feasible, verify the fix and retain regression coverage. Follow project gates and documentation contracts. Git examples grant no permission to commit, publish, delete or clean up. Preserve existing branches, worktrees and unrelated changes.
- **Opposing Stances**: **Delivery** pushes the change toward done and supplies evidence for each claim (what was tried, chosen, and proved). **Verify** looks for defects and does not accept "tests pass" as proof; it reproduces the failure or names the missing evidence. Disagreement resolves by: (1) direct evidence exchange, (2) coordinator decision with rationale, (3) human decision at the next human gate. Neither side may close a finding by agreeing to skip it; converged review still requires artifacts (command output, screenshots, logs).
- **Verification and closeout**: Use required verification and worktree setup. Check required `.worktreeinclude` entries without exposing contents. Respect issue linkage, metrics and release rules. Report residual changes and remote status.

## Commit Boundary

Subagents may report findings, but the main thread stages and commits. For the
private-parent/public-template layout:

1. commit and push `template/` first
2. update and commit the parent submodule pointer second
3. keep private overlay changes out of the public template

Do not yield while a child still runs: each one must end as consumed, killed,
or reported lost, and its claims must be verified before they count. The
parent-first ordering above preserves privacy review and avoids publishing a
pointer to a child commit that is not on the remote.
