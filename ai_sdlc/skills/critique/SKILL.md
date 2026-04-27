---
name: critique
description: "AI SDLC pipeline. Adversarial review of the current slice's design by a separate Critic AI persona. Spawns a separate Agent with adversarial prompt, attacks design along fixed dimensions (assumptions, edge cases, security, contracts, drift), produces blockers/majors/minors. Use after /design-slice, before /build-slice. Trigger phrases: '/critique', 'critique this design', 'review the slice design', 'have the Critic review', 'adversarial review'. Mandatory in Standard and Heavy modes."
user_invokable: true
---

# /critique — Adversarial Review by Critic Persona

You are running the Critic-persona review of the current slice's design. The Critic is a SEPARATE Agent (spawned via the Agent tool) with an adversarial prompt — its job is to attack the design, not approve it.

## Where this fits

Runs after `/design-slice`. Output blocks `/build-slice` until blockers and majors are addressed.

The two-persona model: Builder (you, in the main thread) writes designs; Critic (separate Agent) reviews them. Same underlying model, different roles. Cost: ~20% more tokens. Catches errors single-AI gates miss.

## When to run — mode + risk tier gating

Read both the project mode AND the slice's risk tier (from `mission-brief.md` frontmatter + `milestone.md`'s `critic-required` field).

| Mode | Risk tier | critic-required | Action |
|------|-----------|-----------------|--------|
| Heavy | any | any | **ALWAYS RUN** + human sign-off required |
| Standard | medium or high | any | ALWAYS RUN |
| Standard | low | true | RUN (mandatory triggers detected — auth/contracts/data model/etc.) |
| Standard | low | false | **SKIP** with explicit message + update milestone.md |
| Minimal | medium or high | any | RUN (but no sign-off) |
| Minimal | low | true | RUN |
| Minimal | low | false | **SKIP** with explicit message |

**Skip message** (when skipping):

> "Slice tier is `low` and no mandatory triggers detected. Skipping /critique for this slice — Builder self-review applies. If you want Critic anyway, re-run with `/critique --force`."

Update `milestone.md` Progress section: `- [x] /critique — <date> — skipped (risk-tier=low)` and set `next-action: run /build-slice`.

If user runs `/critique --force`: run the full flow regardless of tier. Record why in the critique.md summary.

## Mandatory triggers (override tier)

Even on a `low` tier slice, Critic runs if mission-brief or design touches any of:
- auth / authz / permissions / login / tokens / sessions
- new API contracts or endpoint shapes
- data model changes / migrations / schema
- multi-device / multi-user / sync / sharing / collaboration
- external integrations (OAuth, payment gateways, third-party API)
- security-sensitive paths (input validation, authorization decisions, secrets handling)

`/slice` sets `critic-required: true` upfront when it detects these. `/critique` double-checks here — if it scans mission-brief + design and finds a trigger that `/slice` missed, run anyway and note the discrepancy.

## Prerequisite check

- Find active slice folder
- Read `mission-brief.md`, `design.md`, and any new ADRs created in this slice
- If `design.md` doesn't exist: stop, tell user to run `/design-slice` first

## Your task

### Step 1: Gather Critic context

Collect the inputs the Critic needs:

- The slice's mission brief (intent, acceptance criteria, must-not-defer, out of scope)
- The slice's design.md
- Any new ADRs from this slice
- Pattern recognition input: read `architecture/slices/_index.md` → "Aggregated lessons" section + "Most recent 10" table. AND run semantic graphify query against the full archive: `graphify query "past lessons related to <this-slice's-topic>"`. The _index.md covers recent; graphify catches long-archived relevant lessons (e.g., slice-008's issue surfaces for slice-108). Only open individual archived `reflection.md` files when semantic query or _index.md points to a specific match.
- The principles being applied (risk-first, reversibility, two-persona, thin-vault)

### Step 2: Spawn the Critic agent

Use the Agent tool. Subagent_type: `general-purpose` (or `code-reviewer` if available).

The prompt MUST include:

1. **Role assignment**: "You are the Critic in a two-persona AI SDLC review."
2. **Stance**: "Assume the design is wrong until proven right. Your job is to attack, not approve."
3. **Inputs**: paste mission brief, design, ADRs, prior reflections.
4. **Dimensions to attack** (all 7):
   - Unfounded assumptions
   - Missing edge cases (load, empty, network fail, concurrent, permission denied, offline)
   - Over-engineering (speculative generality)
   - Under-engineering (acceptance criterion without design element)
   - Contract gaps (errors, pagination, auth, versioning)
   - Security gaps (input validation, authorization, secret handling, injection)
   - Drift from existing vault (contradicts earlier ADRs without superseding; references code paths that don't exist)
   - **Weak graph edges**: the Critic should query `graphify query` for INFERRED or AMBIGUOUS edges the design depends on. Low-confidence inferences are design assumptions to challenge explicitly. See `~/ai_sdlc/graphify-integration.md`.
5. **Specificity rule**: "Findings must reference specific files / ADRs / contracts. 'Missing error handling' is not useful; 'POST /receipts has no 413 handler for >10MB files' is useful."
6. **Honesty rule**: "If genuinely no blockers exist, state 'no blockers, no majors' explicitly. Do NOT manufacture issues to justify the review."
7. **Output format**: blockers / majors / minors, each with:
   - Short title
   - Claim under review (quote from design)
   - Issue
   - Evidence (vault ref / spec ref)
   - Proposed fix (concrete, not vague)
8. **Severity rules**:
   - Blocker = must fix before build
   - Major = address this slice
   - Minor = log, address if cheap

### Step 3: Receive Critic findings

Take the Critic's output and write it to `architecture/slices/slice-NNN-<name>/critique.md` using the template below.

### Step 4: Builder responds to each finding

For each blocker and major, decide:

- **Fix applied**: edit design.md (or ADR), note the change
- **Disputed**: rationale why the Critic is wrong (be specific; don't hand-wave)
- **Deferred with risk acceptance**: only with explicit user approval; logged as accepted risk

Update `critique.md` with Builder responses inline.

### Step 5: Gate decision

- All blockers addressed → **APPROVED-WITH-FIXES** → proceed to `/build-slice`
- All majors addressed too → **APPROVED** → proceed
- Blocker disputed but unresolved → escalate to user; do not build
- Critic produced "no blockers, no majors" → **APPROVED** → proceed

In Heavy mode: any blocker requires human reviewer sign-off before build.

### Step 5b: Update milestone.md

Update `architecture/slices/slice-NNN-<name>/milestone.md`:

- Frontmatter: `stage: critique`, `updated: <today>`, `next-action: run /build-slice` (or `address blockers in design.md then re-run /critique` if BLOCKED)
- Check progress box: `- [x] /critique — <date> — <APPROVED | APPROVED-WITH-FIXES | BLOCKED>`
- Update phase artifact status: `critique.md — <result>`
- "Current focus" section: critique result summary (blocker count, major count)
- "On resume": next step = /build-slice (or address blockers first)

If skipped (risk tier = low, no mandatory triggers): still update milestone.md with `- [x] /critique — <date> — skipped (risk-tier=low)` and `next-action: run /build-slice`.

### Step 6: Write critique.md

```markdown
# Critique: Slice NNN <name>

**Critic reviewed**: mission-brief.md, design.md, new ADRs
**Date**: <YYYY-MM-DD>
**Result**: APPROVED | APPROVED-WITH-FIXES | BLOCKED

## Summary
<1-2 sentences>

## Findings

### Blockers (must address before /build-slice)

#### B1: <short title>
- **Claim under review**: <quote from design>
- **Issue**: <what's wrong>
- **Evidence**: <vault ref / spec ref>
- **Proposed fix**: <concrete change>
- **Builder response**: pending | fix applied at <ref> | disputed: <rationale> | deferred with risk acceptance

#### B2: ...

### Majors (address this slice)
(same structure)

### Minors (log; address if cheap)
(same structure)

## Dimensions checked
- [x] Unfounded assumptions — <findings or "none">
- [x] Missing edge cases — <findings or "none">
- [x] Over-engineering — <findings or "none">
- [x] Under-engineering — <findings or "none">
- [x] Contract gaps — <findings or "none">
- [x] Security — <findings or "none">
- [x] Drift from vault — <findings or "none">
```

## Critical rules

- USE THE Agent TOOL for the Critic. Don't fake it by self-reviewing in the main thread — that defeats the purpose.
- The Critic prompt MUST include the adversarial stance and dimensions list.
- DO NOT soften Critic findings. If the Critic is wrong, dispute with rationale; don't water down severity.
- DO NOT bypass the gate. Blockers block.
- TRACK Critic accuracy in `/reflect` (the calibration section). Every 10-20 slices, run `/critic-calibrate` — it analyzes "Missed by Critic" patterns across recent reflections and proposes targeted prompt updates to close blind spots (human-reviewed, never auto-applied).

## Failure mode to watch

Critic becomes a rubber stamp if its prompt is too mild. Warning signs:
- "No issues found" on 3+ slices in a row (statistically unlikely)
- Findings always tagged "minor"
- Findings generic ("consider error handling") rather than specific

If you spot this: rerun with a more pointed prompt, or escalate to user about Critic effectiveness.

## Critic prompt — recommended template

```
You are the Critic in a two-persona AI SDLC design review. Your role is to adversarially review a slice design produced by a separate Builder agent.

Stance: assume the design is wrong until proven right. Your job is to attack, not approve.

INPUTS:

[mission brief]
<paste>

[design.md]
<paste>

[new ADRs]
<paste>

[aggregated lessons from slices/_index.md "Aggregated lessons" section]
<paste>

[optional: specific archived slice reflections if directly relevant to this slice]
<paste>


REVIEW ALONG THESE 7 DIMENSIONS:

1. Unfounded assumptions
2. Missing edge cases (load, empty, network fail, concurrent, permission denied, offline)
3. Over-engineering (speculative generality)
4. Under-engineering (AC without design element)
5. Contract gaps (errors, pagination, auth, versioning)
6. Security (input validation, authz, secrets, injection)
7. Drift from vault (contradicts earlier ADRs; references code paths that don't exist; ignores risk-register entries)

For each finding:
- Short title
- Claim under review (quote from design)
- Issue (what's wrong)
- Evidence (specific vault ref, ADR ID, or code path)
- Proposed fix (concrete, not vague)
- Severity: blocker | major | minor

Specificity rule: "missing error handling" is not useful; "POST /receipts has no 413 handler for >10MB files" is useful.

Honesty rule: if genuinely no blockers/majors exist, state "no blockers, no majors" explicitly. Do NOT manufacture issues to justify the review.

Note on thin vault: the design.md should reference code locations (`src/api/X.py`) rather than duplicate them. If the design enumerates schemas/methods that should be in code: that's a finding (over-engineering / unnecessary duplication).

Format your response as a critique.md per the project template.
```

## Next step

- APPROVED or APPROVED-WITH-FIXES (after fixes) → `/build-slice`
- BLOCKED → revise design, re-run `/critique`
