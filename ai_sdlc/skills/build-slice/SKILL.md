---
name: build-slice
description: "AI SDLC pipeline. Execute the current slice with plan-mode + verification gates. Reads mission brief, enters plan mode to explore actual code, ships with mid-slice smoke gate, do-not-defer enforcement, and pre-finish gate. Use after /critique blockers are addressed. Trigger phrases: '/build-slice', 'build this slice', 'implement the slice', 'ship the slice'. Combines plan-mode groundedness with sprint-file discipline. Different from /sprint-runner — this works from a 1-page mission brief, not a 500-line sprint file."
user_invokable: true
---

# /build-slice — Execute With Plan Mode + Verification

You are executing the current slice. Approach: plan mode (Builder explores actual code) + mission-brief discipline (gates, do-not-defer, acceptance criteria).

The mission brief is the **intent**. The design is the **shape**. The Critic findings are the **constraints**. Plan mode is the **route through actual code**.

## Where this fits

Runs after `/critique` blockers + majors are addressed. Output: working code + tests + build-log. Hands off to `/validate-slice`.

## Prerequisite check

- Find active slice folder
- Read `mission-brief.md`, `design.md`, `critique.md`, new ADRs from this slice
- If `critique.md` shows BLOCKED: stop, tell user to address blockers first
- If `critique.md` doesn't exist (Standard or Heavy mode): stop, run `/critique` first

## Your task

### Step 1: Load full slice context

State briefly to the user:
- "Slice NNN: <name>"
- "Acceptance criteria: <count>"
- "Must-not-defer items: <count>"
- "Critic blockers addressed: yes / pending"

### Step 2: Enter plan mode

Use ExitPlanMode tooling appropriately. In plan mode:

- **Graphify first** for structural understanding (see `~/ai_sdlc/graphify-integration.md`):
  - `graphify explain <module>` — plain-language understanding of code you're about to touch
  - `graphify path <target-file> <adjacent-system>` — blast radius; if path is short, you're near a god node and must design carefully
  - The PreToolUse hook (installed by `/triage` / `/adopt`) automatically redirects Glob/Grep through `GRAPH_REPORT.md`
- Then Read specific code files for detail (much less scanning needed after graph queries)
- Build dependency understanding for this slice's surface area
- Identify integration points with existing code
- Draft a concrete task sequence: files to create, files to modify, in what order

The plan should be:
- Grounded in the code you've actually read (not what design.md assumes)
- Specific (file paths, function names)
- Ordered so the mid-slice smoke gate is reachable at ~50% of work
- Sized so each task is independently verifiable

### Step 3: User approval

Present the plan to the user. Wait for approval or revisions.

If user requests changes: revise the plan, re-present.

If the plan reveals the design is wrong: STOP. Tell the user: "Design says X. Code reality requires Y. Stop and revise design, or proceed with a deviation?"

### Step 4: Execute task-by-task with per-task verification

For each task in the plan:

1. Implement the task
2. Run the relevant acceptance criterion check (or smoke test if AC isn't testable yet)
3. If passes: mark complete, move on
4. If fails: fix, then verify again
5. If still fails after reasonable attempts: stop, ask for help (don't accumulate broken state)

### Step 5: Mid-slice smoke gate (at ~50%)

When ~50% of plan is done, run the mid-slice smoke gate from mission brief on a real environment:

- Backend: hit the endpoint with curl or test client; check DB
- Frontend: open the page in a real browser
- Mobile: install on a real device
- ML: run inference on a real sample

If smoke fails: STOP. Diagnose. Don't continue building on a broken base. Often the right move is to revise the plan.

### Step 6: Pre-finish gate

Before declaring slice done, ALL of these must be true:

- [ ] All acceptance criteria PASS with evidence
- [ ] All must-not-defer items addressed (no TODO, no stub, no silent except)
- [ ] `/drift-check` passes (vault and code aligned)
- [ ] Mid-slice smoke still passes (no regression)
- [ ] No new TODOs / FIXMEs / debug prints / console.logs

If any gate fails: don't declare done. Fix or escalate.

### Step 7: Do-not-defer enforcement

The mission brief's must-not-defer list is checked at pre-finish. Items there CANNOT be:

- Marked "TODO" and shipped
- Stubbed with placeholder values (`return None`, `// implement later`)
- Wrapped in silent try/except that hides failures
- Skipped via "we'll add this in the next slice"
- Committed with debug prints / console.logs

If you want to defer anything on the list: STOP and ask the user explicitly. Approved deferrals get logged in `build-log.md` with rationale.

### Step 7b: Update milestone.md continuously

Unlike other skills which update milestone.md at completion, `/build-slice` updates it **during execution** because build is the longest phase and most likely to be interrupted by session death.

Updates during build:

- At plan approval: `stage: build`, `next-action: task 1 (<specific>)`, "Current focus" = first task
- After EACH task completes: update "Progress" counter (`- [ ] /build-slice — in progress: N/M tasks complete`), update "Current work" and "Files being edited", update "Next immediate step"
- At mid-slice smoke gate: record pass/fail in "Current focus"
- At pre-finish gate: check the build-slice box, set `next-action: run /validate-slice`

**Critical for session resume**: if session dies mid-build, `milestone.md` tells Claude (or the user) EXACTLY where to pick up: task number, files being edited, specific next step. Don't skimp on these fields.

### Step 8: Write `architecture/slices/slice-NNN-<name>/build-log.md`

```markdown
# Build log: Slice NNN <name>

**Date**: <YYYY-MM-DD>
**Result**: SHIPPED | SHIPPED-WITH-DEFERRALS | NOT-SHIPPED

## Plan executed
<the approved plan, with status per task>

## Mid-slice smoke gate
**Result**: PASS | FAIL
**Evidence**: <command + output>
<if FAIL: what was diagnosed and how it was fixed>

## Pre-finish gate
- [x] All ACs pass with evidence — see validation.md
- [x] Must-not-defer addressed
- [x] Drift-check pass
- [x] Smoke regression check pass
- [x] No debug code

## Deferrals (if any)
- <item> — reason: <why> — user-approved: <yes/no> — followup: <next slice / backlog>

## Design deviations (if any)
- <where design.md said X, code does Y because Z>
- <updated in design.md? yes/no>

## Files changed
- <list of source files modified>
```

## Critical rules

- ENTER PLAN MODE FIRST. Don't start editing without a user-approved plan.
- USE the Read / Glob / Grep tools to understand actual code BEFORE planning.
- DO NOT skip the mid-slice smoke gate. Catches "builds but doesn't work" early.
- DO NOT bypass the pre-finish gate. If something can't pass, the slice isn't done.
- DO NOT silently defer must-not-defer items. Ask explicitly.
- IF design is wrong: STOP and surface, don't silently "make it work."

## When the design is wrong mid-build

This happens. Procedure:

1. STOP execution immediately
2. Write what you discovered (in conversation, not as a file yet)
3. Ask: "Design says X. Code says Y. Revise design, or proceed with documented deviation?"
4. If revise: stop the slice, run `/design-slice` updates, re-run `/critique` for the changed parts, then resume
5. If deviate: log the deviation in build-log.md and continue

## Heavy mode adjustment

In Heavy mode:
- Test coverage report at pre-finish (compliance trail)
- Sign-off field in build-log.md (human reviewer)
- Audit-grade commit messages: reference slice + ADRs

## The brief vs plan mode split

Persistent (mission brief, lives across sessions):
- Acceptance criteria
- Must-not-defer list
- Verification commands
- Vault/contract refs

Session (plan mode, mutable):
- Exact files to touch
- Task sequence
- Code-aware specifics

Brief carries discipline. Plan mode carries groundedness. This avoids the "500-line sprint file written against stale assumptions" failure mode.

## Next step

`/validate-slice` — reality check against real device / user / data.
