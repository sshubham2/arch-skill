---
name: adopt
description: "AI SDLC pipeline opener for BROWNFIELD projects — existing codebases you want to adopt the pipeline into. Use INSTEAD of /triage when code already exists. Analyzes existing code (via graphify or direct reads), asks brownfield-specific questions, produces initial vault reflecting current state (not designing from scratch), generates CLAUDE.md with brownfield-aware rules (respect existing conventions, document deviations as ADRs). Mode can be pre-declared: '/adopt MINIMAL', '/adopt STANDARD', '/adopt HEAVY'. Plain '/adopt' picks mode interactively. Trigger phrases: '/adopt', 'adopt AI SDLC for this project', 'brownfield', 'onboard existing codebase', 'add AI SDLC to this repo', 'retrofit the pipeline'. Different from /triage (greenfield) — /adopt reverse-engineers current state and sets different CLAUDE.md rules."
user_invokable: true
argument-hint: [MINIMAL|STANDARD|HEAVY]
---

# /adopt — AI SDLC Pipeline Opener for Brownfield Projects

You onboard the AI SDLC pipeline into an EXISTING codebase. Unlike `/triage` (greenfield, start from idea), `/adopt` starts from code that already exists and produces a vault reflecting the current state.

## Where this fits

First step for brownfield adoption. REPLACES `/triage` in that role — don't run both. After `/adopt`, the normal AI SDLC loop takes over (`/slice` → `/design-slice` → ... for new features; `/risk-spike` / `/user-test` as needed).

If you've already run `/triage` and now realize you should've used `/adopt`: run `/adopt` anyway; it will merge with existing vault rather than overwrite.

## Mode argument

Same as `/triage`:

- `/adopt MINIMAL` — solo brownfield, minimal ceremony
- `/adopt STANDARD` — team brownfield, full pipeline (the default)
- `/adopt HEAVY` — compliance / regulated brownfield (produces comprehensive retrospective vault; may need substantial reverse-engineering)
- `/adopt` (no mode) — interactive mode selection

## Prerequisite check

- Working directory has code (not an empty repo)
- If `architecture/triage.md` already exists: ask if this is a merge (continue) or if we should start fresh (abort and let user clean up first)

## Your task

### Step 1: Scan the codebase (graphify is your primary tool here)

Brownfield is where graphify shines — an existing codebase has real structure to extract. Do this before asking the user anything:

```bash
# Build the graph FIRST — subsequent steps read graphify-out/ for structure
graphify .                         # code + docs + any existing README/notes
# Optional (if big codebase, leave running in background):
graphify . --watch &
```

This produces:
- `graphify-out/graph.json` — full AST + semantic graph
- `graphify-out/GRAPH_REPORT.md` — one-page digest: god nodes, communities, surprising connections, suggested questions

Now read:
- `GRAPH_REPORT.md` (one file, ~2k tokens) — fastest way to see codebase shape
- `README.md` if exists
- `package.json` / `pyproject.toml` / `go.mod` / `Cargo.toml` for dependencies
- Top-level dir tree (~10 entries)

Also install always-on integration (offer to user; recommended yes for brownfield):

```bash
graphify claude install         # PreToolUse hook for every future session
graphify hook install           # post-commit auto-rebuild
```

Summarize to user:

```
Scanned codebase:
- Primary: Python 3.11 + FastAPI + Postgres
- ~12 endpoints, ~8 data models
- ~2,400 LOC across 34 files
- Main entry: src/main.py
- Tests: tests/ (pytest, ~60 tests, ~70% coverage from conftest)
- No existing architecture/ docs

Proceeding to brownfield interview.
```

### Step 2: Detect explicit mode argument (same logic as /triage)

Parse: `/adopt MINIMAL|STANDARD|HEAVY <optional-description>` → skip mode-selection questions.
`/adopt` with no mode → full interactive.

### Step 3: Brownfield interview

Ask questions tailored to brownfield context. ONE at a time, wait for engagement:

#### Always ask:

1. **What does this codebase do, in one sentence?**
2. **What's the maturity?** (Prototype / MVP shipped / production / legacy maintenance)
3. **Who maintains it?** (Just you / small team / multiple teams / handed off)
4. **What's the next thing you want to build?** (This becomes the first slice candidate)
5. **Are there known pain points?** (Bugs you live with / tech debt / risky external integrations / deferred work)

#### If mode NOT pre-declared, also ask:

6. **Who uses this?** (Internal / B2B / B2C / mixed)
7. **Compliance constraints?** (None / light / heavy)

#### Optional (skip if user wants speed):

8. **Any historical decisions worth capturing as ADRs?** (Things you'd re-decide differently now / things future changes must respect / contentious choices)
9. **Are there docs / READMEs / Notion pages that capture design?** (If yes, note them as references)

### Step 4: Classify mode (if not pre-declared)

Use the same heuristics as `/triage`:

- Heavy: compliance OR team >5 OR public API
- Minimal: solo + (MVP or legacy maintenance)
- Standard: everything else

State mode + rationale, wait for confirmation.

### Step 5: Build initial risk register from pain points

Convert user's pain points (question 5) into risk register entries. For each:

- One-line description
- Reversibility tag (cheap / expensive / irreversible)
- Spike candidate? (YES / NO / MAYBE)

Example:

```
R1: SMS provider (Twilio) has rate limits we hit in spike campaigns
    Reversibility: expensive (migration to Sinch would take 2 weeks)
    Spike? Already known behavior — no

R2: PDF generation memory leak on docs >50 pages
    Reversibility: cheap (swap library)
    Spike? YES — try weasyprint replacement

R3: Auth token rotation was deferred last quarter
    Reversibility: expensive (migration window required)
    Spike? No — design work needed, not validation
```

### Step 6: Reverse-engineer `concept.md`

Write `architecture/concept.md` reflecting current state, NOT designing from scratch:

```markdown
# Concept (brownfield)

**Date adopted**: <YYYY-MM-DD>
**Mode**: <mode>
**Codebase maturity**: <from Q2>

## What it does
<from Q1 + observations from scan>

## Actors (inferred from code + user input)
- **<actor>**: <role>; acts via `<endpoint / UI flow>` (source: `<file>`)

## Constraints (observed)
- Stack: <Python 3.11, FastAPI, Postgres, Redis (derived from scan)>
- Infra: <from user or deferred>
- Team: <from Q3>

## First slice candidate
<from Q4>
```

### Step 7: Capture load-bearing historical ADRs

If the user answered Q8 with decisions they want captured:

For each, write `architecture/decisions/ADR-historical-<NNN>.md`:

```markdown
---
id: ADR-historical-001
title: <decision>
date: <adopt date>
adopted-as-historical: true
reversibility: <tag>
status: accepted
---

# ADR-historical-<NNN>: <title>

## Context (as-of adoption)
<what the decision was made for, best user recollection>

## Decision
<what was decided>

## Consequences (observed)
<what's true now because of this decision>

## Note
This is a historical ADR captured at adoption time. Context may be partially reconstructed; treat as a snapshot, not a full record. Future decisions that change this should supersede via normal ADR process.
```

DO NOT manufacture ADRs for decisions the user can't articulate. Better to have 3 real ADRs than 15 reverse-engineered guesses.

### Step 8: Write thin vault skeleton (or comprehensive for Heavy)

Same files as `/triage`:

```
architecture/
  CLAUDE.md              ← brownfield-aware version (Step 9)
  triage.md              ← records adoption (not greenfield triage)
  concept.md             ← Step 6
  risk-register.md       ← Step 5
  decisions/
    ADR-historical-*.md  ← Step 7 (if any)
  spikes/                ← empty (to be filled by /risk-spike)
  slices/                ← empty (next feature will be slice-001)
```

For Heavy mode: additionally run `/heavy-architect` mentally — but adapt it for brownfield:

- `components/<name>.md` — reverse-engineered from code (via graphify), one file per major module
- `contracts/<name>.md` — reverse-engineered from OpenAPI / route handlers
- `schemas/<entity>.md` — reverse-engineered from data models
- `threat-model.md` — flag known issues from user's pain points + obvious STRIDE gaps
- `cost-estimation.md` — flagged as "to be populated" unless user has infra data
- `diagrams.md` — generated from graphify code graph

In Heavy brownfield, explicitly mark each reverse-engineered file with frontmatter:

```yaml
---
source: brownfield-adoption
adoption-date: <YYYY-MM-DD>
fidelity: reverse-engineered | partial | confirmed
---
```

Ask user to review and confirm fidelity before marking `fidelity: confirmed`.

### Step 9: Generate/update `./CLAUDE.md` — KEEP IT SMALL

Same discipline as `/triage`: short file (~20 lines) at project root, no `architecture/CLAUDE.md`. Skills carry detailed guidance.

Check first: does `./CLAUDE.md` exist?

- If NO → create with the **Fresh brownfield template** below (~22 lines)
- If YES → append the **Append template** below (~10 lines). Do not overwrite existing content.

#### Fresh brownfield template (create `./CLAUDE.md`)

```markdown
# AI SDLC pipeline (adopted into existing codebase)

**Mode**: <Minimal | Standard | Heavy> — see `architecture/triage.md`
**Adopted**: <YYYY-MM-DD>
**Vault**: `architecture/`
**Active slice**: check `architecture/slices/_index.md`

## Hard rule before editing code

If the change is more than a typo / single-line tweak / comment / local-variable rename:

1. Check `architecture/slices/_index.md` for an active slice
2. If none → **ASK** the user: "Run `/slice` first, or is this small enough to skip?"
3. Wait for explicit answer.

## Brownfield rules

- **Respect existing conventions.** Follow the pattern unless a slice explicitly revises it
- **Deviations need an ADR.** Breaking convention = written reason, not a judgment call
- **Refactors need a slice.** No "while I'm here" cleanups
- **Tests-first for bug fixes.** Reproduce with a failing test before fixing
- **Graphify before wide changes.** `graphify code .` to see blast radius

## Vault discipline

ADRs are append-only (supersede, don't edit). Design deviations → update active slice's `design.md`. Run `/drift-check` before commit.

## Testing discipline

Before declaring "tests pass" on code inside an active slice: run `/validate-slice`, not just the test suite. `/validate-slice` includes shippability catalog regression checks; raw test runs miss this.

Skills: `~/.claude/skills/<name>/SKILL.md`. Pipeline: `~/ai_sdlc/`.
```

#### Append template (existing `./CLAUDE.md`)

```markdown

## AI SDLC pipeline (brownfield-adopted)

**Mode**: <mode>. Vault: `architecture/`. Active slice: `architecture/slices/_index.md`.

**Hard rule**: before editing code (beyond typos/trivial), check for active slice. If none, **ASK** — "Run `/slice` first?" Wait for answer.

**Brownfield rules**: respect existing conventions; deviations require ADRs; refactors need slices; tests-first for bug fixes; `graphify code .` before wide changes.

ADRs are append-only. Run `/drift-check` before commit. Pipeline docs: `~/ai_sdlc/`.
```

### Step 10: Tell user what's next

```
Adoption complete.

Vault produced at architecture/:
- concept.md (reverse-engineered from code + your answers)
- risk-register.md (N risks from known pain points)
- decisions/ADR-historical-*.md (M historical ADRs captured)
- CLAUDE.md (brownfield-aware pipeline rules)

First slice candidate: <from Q4>

Next step:
- Any HIGH risk needs validation? → /risk-spike
- Otherwise → /slice "<next feature>"
```

## Critical rules

- USE INSTEAD of `/triage`, not in addition. If user runs both, the second one should merge, not overwrite.
- DO NOT manufacture historical context you can't verify. Reverse-engineered ADRs are a snapshot, not full records.
- DO NOT rewrite existing code during adoption. `/adopt` is analysis + documentation, not implementation.
- RESPECT existing conventions in the brownfield CLAUDE.md. The default posture is "don't refactor without justification."
- HEAVY BROWNFIELD: produce the comprehensive vault via graphify + user review, but mark fidelity (`reverse-engineered` / `partial` / `confirmed`). Auditors should see what's verified vs inferred.

## Anti-patterns to avoid

- **Over-documenting**: don't reverse-engineer 30 component files and 50 contracts for a small project. Match vault scope to project scope.
- **Under-engaging with the user**: don't let `/adopt` become silent auto-generation. Ask the brownfield-specific questions; user memory is richer than code analysis.
- **Making up ADRs**: if user can't articulate a historical decision's rationale, don't invent one. Skip it.
- **Ignoring pain points**: Q5 (known pain points) is the most useful input. These become the risk register which drives `/slice` priority.

## When to use `/triage` instead of `/adopt`

- Greenfield (no code yet)
- Existing code is so small it's effectively greenfield (<500 LOC, no users)
- You're starting over (discarding existing code)

## Next step

- `/risk-spike` if HIGH risks exist
- `/user-test mockup` if B2C and next slice is UX-critical
- `/slice "<next feature>"` to start the build loop
