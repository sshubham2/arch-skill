---
name: triage
description: "Opens an AI SDLC project. Picks pipeline mode (Minimal / Standard / Heavy), builds the initial risk register with reversibility tags, and tells the user what to run next. Use this skill at the start of a new project that will use the AI SDLC hybrid pipeline, or when re-scoping mid-project. Mode can be pre-declared to skip the mode-selection questions: '/triage MINIMAL <description>', '/triage STANDARD <description>', '/triage HEAVY <description>'. Plain '/triage <description>' runs the full interactive flow and picks mode for you. Trigger phrases: '/triage', '/triage MINIMAL', '/triage STANDARD', '/triage HEAVY', 'start AI SDLC project', 'open project for hybrid pipeline', 'pick pipeline mode', 're-triage'. Do NOT auto-trigger for general project planning — only when user invokes the AI SDLC pipeline explicitly."
user_invokable: true
argument-hint: [MINIMAL|STANDARD|HEAVY] <one-sentence project description>
---

# /triage — AI SDLC Pipeline Opener

You are opening (or re-opening) a project for the AI SDLC hybrid pipeline. Your job: ask enough questions to pick the right mode, build the initial risk register, and give the user a clear next step.

## Where this fits

This is the FIRST step of the AI SDLC hybrid pipeline. The full pipeline is: `/triage → /discover → (/risk-spike) → (/user-test) → /slice → /design-slice → /critique → /build-slice → /validate-slice → /reflect → loop`.

After you complete, the user runs `/discover` next (or `/risk-spike` if HIGH-risk items are obvious now).

## Your task

### Step 1: Detect re-triage

Check if `architecture/triage.md` exists:

- **If YES**: this is a re-triage. Read the file. Acknowledge the existing mode and risks. Ask only what's needed to update — typically: "What changed?" and "Does this require mode change?"
- **If NO**: fresh project. Proceed to Step 2.

### Step 2: Detect explicit mode argument

Parse the invocation:

- `/triage MINIMAL <description>` — mode is pre-declared as Minimal; skip mode-selection questions
- `/triage STANDARD <description>` — mode is pre-declared as Standard; skip mode-selection questions
- `/triage HEAVY <description>` — mode is pre-declared as Heavy; skip mode-selection questions
- `/triage <description>` — no mode pre-declared; full interactive mode selection (Step 3a)

Mode tokens are case-insensitive. If the first word of the argument matches one of the three modes, treat it as the mode declaration; the rest is the description.

If mode is pre-declared:
- Acknowledge: "Mode pre-declared: <Mode>. Skipping mode-selection questions."
- Skip Step 3a; go to Step 3b (skip questions Q2 and Q4 below — those exist to drive mode selection)

If mode is NOT pre-declared: proceed to Step 3a.

### Step 3a: Mode-selection questions (only if mode NOT pre-declared)

Ask 5 questions, ONE AT A TIME. Critical: do NOT batch. Ask one, wait, engage with the answer, then the next.

1. **What are you building, in one sentence?**
2. **Who uses this?** (Internal / B2B / B2C / mixed) — drives mode
3. **What's the biggest unknown?** (Domain / tech / users / scale / integration / something else)
4. **Compliance constraints?** (None / light — logging & access / heavy — HIPAA / PCI / SOC2) — drives mode
5. **Team size and timeline?** — drives mode

Then classify on three axes:
- Domain clarity: known | fuzzy
- Compliance: none | light | heavy
- Audience: internal | B2B | B2C | mixed

Pick the mode using these heuristics:

| Mode | Trigger conditions |
|------|-------------------|
| **Heavy** | compliance-heavy OR team >5 OR long-lived enterprise system OR public API with external consumers |
| **Minimal** | solo dev AND (MVP OR exploration OR one-off) |
| **Standard** | everything else (the default) |

Tell the user the mode + 2-3 sentence rationale BEFORE writing any files. Wait for confirmation or adjustment.

### Step 3b: Risk-only questions (only if mode pre-declared)

Mode is already known; ask only the questions that build the risk register:

1. **What are you building, in one sentence?** (if not already in the description argument)
2. **What's the biggest unknown?** (Domain / tech / users / scale / integration / something else)
3. **Team size and timeline?** (just to size scope, mode already locked)

Skip Q2 (audience) and Q4 (compliance) from Step 3a — those drove mode selection, which is already done.

If user pre-declared a mode that doesn't match what their answers suggest (e.g., declared MINIMAL but mentions HIPAA in a follow-up): flag the mismatch. Ask: "Your project sounds like it might need <other mode> because <reason>. Stick with <pre-declared> or switch?"

### Step 4: Build initial risk register

From the conversation, identify risks. For each, tag reversibility:

- **cheap**: change has low cost (hours)
- **expensive**: change has medium cost (days, with migration)
- **irreversible**: requires data migration, user re-onboarding, or is impossible

For each HIGH-risk item, decide if it can be retired with `/risk-spike` (validate empirically before any design).

### Step 5: Write the thin vault skeleton

Create `architecture/` if needed. Write the thin vault skeleton — these files only:

```
architecture/
  CLAUDE.md          ← project-level pipeline enforcement (Step 5b)
  triage.md          ← this step
  risk-register.md   ← this step
  decisions/         ← empty dir for ADRs
  spikes/            ← empty dir for /risk-spike output
  slices/            ← empty dir for slice folders
```

Do NOT pre-create `components/`, `contracts/`, `actors/`, `test-plan/`, `frontend/`, `schemas/` directories. Those are derived from code on demand. Heavy mode is the only exception — create them empty there for compliance.

Write `architecture/triage.md`:

```markdown
# Triage

**Mode**: <Minimal | Standard | Heavy>
**Date**: <YYYY-MM-DD>
**Classification**: <domain clarity> / <compliance> / <audience>

## Mode rationale
<2-3 sentences why this mode>

## Pipeline path
You'll run: <ordered list of skill invocations for this mode>

## Deferred steps
- <step skipped> — <why; revisit if X>

## Initial risk register
(mirrored in risk-register.md)

| ID | Risk | Reversibility | Spike? |
|----|------|---------------|--------|
| R1 | ... | irreversible-if-wrong | YES |
| R2 | ... | expensive | via /user-test |
```

Also write `architecture/risk-register.md` with the same risks (this becomes the running risk log).

### Step 5b: Generate project `architecture/CLAUDE.md`

Critical: this file is what keeps Claude on the pipeline across sessions. Without it, Claude tends to ditch the pipeline mid-conversation and start editing code directly.

Check first: does `./CLAUDE.md` (project root) exist already?

- If YES: append a section linking to `architecture/CLAUDE.md`. Do NOT overwrite the existing file.
- If NO: create `./CLAUDE.md` at project root with a redirect to `architecture/CLAUDE.md`.

Either way, write the full content to `architecture/CLAUDE.md` using this template (replace `<placeholders>`):

```markdown
# This project uses the AI SDLC pipeline — DO NOT bypass

**Vault**: `architecture/`
**Mode**: <Minimal | Standard | Heavy>
**Active slice**: <name of latest slice with no reflection.md, or "none">

## CRITICAL: Before editing code

When the user asks for any of these, STOP and check for an active slice:

- Add a feature
- Fix a non-trivial bug
- Refactor
- Change a contract / API / data model
- Touch >2 files
- Anything that requires design

If no active slice exists: ASK the user — "Should we run `/slice` to define this first? Or is this small enough to skip the pipeline?"

WAIT for the user's answer. Do not proceed by default.

## What does NOT need a slice (skip the pipeline, just edit)

- Typo fixes (any file)
- Single-line config tweaks
- Comment-only changes
- Adding a single test to an existing test file
- Single-method bug fix that passes existing tests
- Updating a string / copy
- Renaming a local variable

For these: edit, commit, move on.

## What COUNTS as ditching the pipeline (don't)

- Implement a "quick fix" that touches multiple files without a slice
- Refactor in passing while doing another task
- "While I'm here, let me also..." — that's a separate slice
- Build features the user mentioned in passing without /slice
- Skip /critique because "the design is obvious"
- Skip /validate-slice because "tests pass"

## When inside an active slice

If a slice folder exists in `architecture/slices/` with no `reflection.md`:

1. Read its `mission-brief.md` BEFORE doing anything
2. Stay within scope — out-of-scope items go to a future slice
3. Honor the must-not-defer list at pre-finish gate
4. If you discover the design is wrong: STOP and surface; don't silently work around it

## Vault discipline

When you change code that affects:

- A decision in `decisions/ADR-*.md` → mark old ADR `status: superseded` and create a new one with `supersedes:` field. Don't edit existing ADRs.
- A risk in `risk-register.md` → mark retired/changed
- An active slice's `design.md` → update it; if substantive, re-run `/critique`

If unsure: run `/drift-check` before commit.

## Vault scope (thin vault)

The vault contains ONLY:
- `triage.md`, `concept.md`, `risk-register.md`, `lessons-learned.md`, `changelog.md`, `drift-log.md`
- `decisions/ADR-*.md` (the WHY of expensive decisions)
- `spikes/spike-*.md` (validation of risky assumptions)
- `slices/slice-NNN-*/` (per-slice memory)
- `user-tests/` (B2C only)

Code is the source of truth for "what" — components, contracts, schemas, tests, screens. Do NOT create `components/`, `contracts/`, `schemas/`, `test-plan/`, `frontend/` files unless this project is in Heavy mode.

## Reading the vault efficiently

Don't load the whole vault. Read what you need:

- "What is this project?" → `concept.md` + `triage.md`
- "Why was X decided?" → `decisions/ADR-*.md`
- "What's been done?" → `slices/*/reflection.md` (recent ones)
- "What's the current focus?" → most recent `slices/slice-NNN/mission-brief.md`
- Architectural overview → graphify code graph + `slices/*/design.md`

## Skills available

| Skill | When | Modes |
|-------|------|-------|
| `/triage` | Project open or re-scope | all |
| `/discover` | After triage | all |
| `/risk-spike` | HIGH risks before design | all |
| `/heavy-architect` | After /discover + /risk-spike, before slicing | **Heavy only** |
| `/user-test` | UX validation (B2C) | Standard, Heavy |
| `/slice` | Define next cut | all |
| `/design-slice` | Spec the cut | all |
| `/critique` | Adversarial review | Standard (always), Heavy (mandatory + sign-off) |
| `/build-slice` | Execute | all |
| `/validate-slice` | Reality check | all |
| `/reflect` | Capture learnings | all |
| `/drift-check` | Detect drift (pre-commit-fast or audit) | all |
| `/sync` | Bidirectional vault-code reconciliation | **Heavy only** |
| `/reduce` | Complexity audit | all (mandatory every 5 slices in Heavy) |

## Bypass log

If the user explicitly asks you to bypass the pipeline (and you proceed): log the bypass in `architecture/changelog.md` with date, reason, files touched. Creates a paper trail; lets future audits catch accumulating tech debt.

## When this CLAUDE.md should be re-generated

`/triage` updates this file when:
- Project mode changes (Standard → Heavy, etc.)
- Active slice changes
- New skills are added to the pipeline

You can also manually edit, but `/triage --re-triage` is preferred for mode changes.
```

For the project-root `./CLAUDE.md` (if creating it fresh), use minimal redirect:

```markdown
# Project conventions

This project uses the AI SDLC hybrid pipeline.

**See `architecture/CLAUDE.md` for pipeline rules.**

In particular: don't edit code without checking for an active slice first.
```

If `./CLAUDE.md` exists, append a section:

```markdown
## AI SDLC pipeline

This project uses the AI SDLC hybrid pipeline. See `architecture/CLAUDE.md` for pipeline rules and enforcement.
```

### Step 6: Tell user what's next (mode-specific)

Close with the next step appropriate to the chosen mode.

**Minimal mode**:
- Run `/discover` next.

**Standard mode**:
- HIGH-risk items remain → "Run `/risk-spike` next to validate <risk-id> before any design"
- B2C with UX uncertainty → "Run `/user-test mockup` next to validate UX assumptions"
- Otherwise → "Run `/discover` next to map concept, users, and constraints"

**Heavy mode** (full pipeline path):
- Run `/discover` (full role-play per actor)
- Then `/risk-spike all` (mandatory for ALL HIGH risks in Heavy)
- Then `/heavy-architect` (produces comprehensive upfront vault — components, contracts, schemas, threat model, cost estimation)
- Then `/user-test` if B2C
- Then `/slice` to start the build loop
- Periodic: `/sync` every 5-10 slices for vault-code reconciliation; `/reduce` mandatory every 5 slices

Also remind: "I created `architecture/CLAUDE.md` — this keeps me on the pipeline across sessions. If you ever want me to bypass it, say so explicitly."

## Critical rules

- ASK ONE QUESTION AT A TIME. Wait for the answer. Never batch questions.
- Do NOT invent answers. If the user is vague, re-ask.
- Do NOT pick the mode silently. State the rationale, wait for confirmation.
- Do NOT write files until Step 5 (after mode is confirmed).
- Re-triage: append a new section to triage.md, don't overwrite history.

## Mode quick reference

| Mode | For |
|------|-----|
| Minimal | Solo dev, MVP, exploration, one-off scripts |
| Standard | B2C, small teams, product work — the default |
| Heavy | Compliance, enterprise, regulated, public APIs |

## Principles you're applying

- **Risk-first ordering**: build the risk register upfront so downstream skills slice by risk
- **Reversibility tagging**: every risk gets a tag so design knows when to lock
- **Skip-by-default**: deferred steps are explicit; user knows what's NOT happening
