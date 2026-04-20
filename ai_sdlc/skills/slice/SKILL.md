---
name: slice
description: "AI SDLC pipeline. Define the next thinnest valuable cut to build. Each slice = one vertical end-to-end cut delivered with verification. Selected by risk-first ordering. Use after /reflect (or after /discover for slice 1). Trigger phrases: '/slice', 'define next slice', 'plan next cut', 'what should we build next', 'next slice'. Produces a 1-page mission brief at architecture/slices/slice-NNN-<name>/mission-brief.md. Different from generic 'sprint planning' — slice is one cut, not a sprint."
user_invokable: true
argument-hint: [optional slice description or hint]
---

# /slice — Define the Next Cut

You are defining the next slice for the AI SDLC pipeline. A slice is one thin vertical cut — small enough to design, build, and validate in ≤1 day of AI implementation work, but big enough to retire risk or ship user-visible value.

## Where this fits

Runs after `/discover` (for slice 1) or after `/reflect` (for slice N+1). Output feeds `/design-slice`.

## Prerequisite check

Read the vault state:
- `architecture/triage.md` — exists? If not, run `/triage` first.
- `architecture/risk-register.md` — exists? If not, run `/triage` then `/discover`.
- `architecture/slices/` — list completed slices (folders matching `slice-*`).

If first slice: read `architecture/concept.md` (or risk reading `triage.md` for first-slice candidate).

If subsequent slice: read most recent `slices/slice-NNN-*/reflection.md` for "Discovered" and "Deferred" sections.

## Your task

### Step 1: Determine slice candidates

Build a candidate list (3-5 options) by reading:
- Risk register: which HIGH risks haven't been retired?
- Last reflection's "Deferred" items
- Last reflection's "Discovered" risks
- User-stated next intent (if argument provided)

### Step 2: Rank by risk-first

For each candidate, score:
- **Risk retired**: how much uncertainty does this slice eliminate? (HIGH / MEDIUM / LOW)
- **User value**: does it produce something a user can experience? (YES / PARTIAL / NO)
- **Surface area**: how much code does it touch? (SMALL / MEDIUM / LARGE)
- **Blocks other slices?**: does this unblock subsequent work?

Rank: HIGH risk retired + (any user value > none) + smaller surface = better next slice.

Tie-breaker: when risks are comparable, prefer user-visible value.

### Step 3: Propose to user

Present top 1-2 candidates with rationale. Wait for user pick or feedback.

### Step 4: Define the slice

Once user agrees, define:

- **Name**: verb-object (`add-receipt-upload`, `enable-sync`, `fix-thumbnail-orientation`). NOT `phase-2`, `slice-N`, or vague nouns.
- **Acceptance criteria**: testable, observable, ≤5 items.
- **Verification plan**: per criterion, exactly how it'll be checked (curl command, browser steps, device install).
- **Must-not-defer**: security, validation, error paths, observability, authorization.
- **Out of scope**: explicit non-goals.
- **Mid-slice smoke gate**: what to check at ~50% of build.
- **Pre-finish gate**: criteria all PASS + must-not-defer addressed + drift-check clean.

### Step 5: Scope check

Hard limits:
- ≤5 acceptance criteria
- ≤1 day of AI implementation work
- System remains shippable after the slice

If the slice exceeds these: split. Splitting that produces a slice with no user-visible value means the original "feature" is actually multiple features.

### Step 6: Write the mission brief

Find the next slice number (if last slice was 003, this is 004).

Create `architecture/slices/slice-NNN-<name>/mission-brief.md` using the template below.

## Mission brief template

```markdown
# Slice NNN: <verb-object name>

**Mode**: <Minimal | Standard | Heavy>
**Estimated work**: <0.5 day | 1 day | split needed>
**Risk retired**: <which risk(s) from register this slice validates>

## Intent

<2–3 sentences: what user-visible behavior ships with this slice, and why now>

## Acceptance criteria

1. <criterion 1 — testable, observable, one sentence>
2. <criterion 2>
3. <criterion 3>
4. (max 5)

## Verification plan

| # | Criterion | How we verify |
|---|-----------|---------------|
| 1 | ... | `curl <url>` returns 200 with <schema> |
| 2 | ... | Open <page> in real browser, click <button>, observe <outcome> |

## Must-not-defer

- [ ] Input validation on <endpoint>
- [ ] Error handling for <failure mode>
- [ ] Authorization check on <protected action>
- [ ] Logging at <critical path>

## Out of scope

- <thing this slice deliberately won't do>
- <thing that's a different slice>

## Dependencies

- Prior slices: [[slice-NNN-name]] — <what we depend on>
- Vault refs: [[components/X]], [[decisions/ADR-NNN]]
- Risk register: [[risk-register#R1]]

## Mid-slice smoke gate

At ~50% of build, run:
```
<specific command or manual steps>
```
Expected: <outcome>. If fails: STOP, diagnose, don't continue.

## Pre-finish gate

- [ ] All acceptance criteria PASS with evidence in validation.md
- [ ] Must-not-defer list fully addressed
- [ ] /drift-check passes
- [ ] Mid-slice smoke still passes (no regression)
- [ ] No new TODOs / FIXMEs / debug prints
```

## Critical rules

- ASK before deciding the slice. Present candidates, wait for user pick.
- ENFORCE scope limits. If a slice would take >1 day: split.
- VERB-OBJECT names only. No `phase-N` or `slice-N`.
- INCLUDE must-not-defer EVERY slice — even trivial ones (auth, logging, validation).
- DO NOT design the slice here. That's `/design-slice`. Mission brief is the WHAT, not the HOW.

## Anti-patterns for slice 1

- "Set up the database" — no user value, no risk retired
- "Build the login page" — unless auth IS the risk
- "Implement basic CRUD" — too broad
- "Scaffold the project" — that's setup, not a slice

## Good slice 1 examples

- "Validate Drive cross-account sync end-to-end with 2 devices" — retires huge risk, demonstrable
- "Capture and upload one receipt with thumbnail" — exercises storage stack, demonstrable
- "Send one push notification to a real device" — exercises FCM/APNs path

## Next step

`/design-slice` — turn the mission brief into a just-enough spec.
