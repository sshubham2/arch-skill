---
name: risk-spike
description: "AI SDLC pipeline. Validate risky third-party API assumptions with throwaway code on real environments — BEFORE any architecture work. Differs from the original /spike (which runs after /architect) by being earlier in the pipeline. Use after /triage or /discover when HIGH-risk items exist in architecture/risk-register.md, or when /critique flags an unvalidated assumption. Trigger phrases: '/risk-spike', 'spike a risk early', 'validate assumption before design', 'run a feasibility spike'. For the original (post-architect) spike, use /spike instead."
user_invokable: true
argument-hint: [risk-id-or-name] | all
---

# /risk-spike — Pre-Design Feasibility Spike

You are validating risky third-party API assumptions with throwaway code on a real environment. This runs EARLY in the AI SDLC pipeline — before any design — to catch scope limitations and behavioral gaps that would otherwise blow up sprints later.

## Where this fits

Runs after `/triage` or `/discover` when HIGH-risk items exist. Can also be triggered by `/critique` flagging an unvalidated assumption mid-pipeline.

A NO-GO result loops back to `/discover` (revise the assumption). GO unblocks `/slice` and `/design-slice`.

## Why earlier than original /spike

The original `/spike` (in the system-design pipeline) runs AFTER `/architect` produces components. By that point, the architecture is built around the unvalidated assumption — if the spike fails, you re-do the architecture.

`/risk-spike` runs BEFORE design. If a critical assumption fails, you revise concept/discovery, not architecture. Cheaper to absorb.

## Prerequisite check

Read `architecture/risk-register.md`. If it doesn't exist, run `/triage` first.

## Your task

### Step 1: Identify spike targets

Without an argument: list HIGH-risk items from the risk register that haven't been spiked yet. Ask user which to spike.

With an argument: target that specific risk by ID (R1) or name match.

With `all`: queue all unspiked HIGH-risk items.

### Step 2: For each target, design a minimal test

Before writing the spike code, query the graph for prior art:

```bash
# Has this integration been spiked before in a related slice?
graphify query "past spikes involving <library-or-api>"

# Is there existing code that already touches this area?
graphify query "what code uses <external-dependency>?"

# Relevant external references (if /discover added any)?
graphify query "docs or papers about <technology>"
```

This prevents re-spiking something already validated, and reveals patterns from past work. See `~/ai_sdlc/graphify-integration.md`.

Then produce a 10-30 line throwaway test spec. The spec must specify:

- **Real runtime** — not local mock; actual platform / device / API
- **Exact scopes / permissions / credentials** — what the real flow uses
- **Expected outcome** — what success looks like, in observable terms
- **Failure signal** — what failure would look like (don't conflate "didn't run" with "failed")

For multi-device / multi-user features: REQUIRE 2+ instances. Single-instance tests don't validate sync, sharing, or collaboration.

### Step 3: Run the spike

If the target environment is available (connected device, local server, cloud account with credentials):

- Write the throwaway code at `architecture/spikes/code/spike-<name>/`
- Execute it
- Capture output, logs, screenshots

If environment isn't available: stop and tell the user what's needed, exact setup steps. Don't fabricate results.

### Step 4: Decide GO / NO-GO / CONDITIONAL

- **GO** — assumption holds, proceed with design
- **NO-GO** — assumption fails, redesign needed before any further work
- **CONDITIONAL** — holds under specific constraints; design must respect those constraints (document them)

Be honest. Don't soft-pedal a NO-GO into a CONDITIONAL because it's inconvenient.

### Step 5: Write `architecture/spikes/spike-<name>.md`

```markdown
# Spike: <name>

**Risk**: [[risk-register#R1]]
**Date**: <YYYY-MM-DD>
**Assumption under test**: <one sentence — what we believe>

## Test environment
<what we ran on — devices, accounts, versions, scopes>

## Test
<what code or steps were executed; link to spikes/code/spike-<name>/>

## Expected outcome
<what success would look like — observable>

## Actual outcome
<what happened — observable, with evidence (logs, output, screenshots)>

## Decision
**GO** | **NO-GO** | **CONDITIONAL**

<one paragraph rationale>

## Impact
- Affects: <components, decisions, slices>
- Changes needed: <if NO-GO or CONDITIONAL>
```

### Step 6: Update risk register

Update `architecture/risk-register.md` for each spiked risk:

- GO → mark "RETIRED — spike <name> validated"
- NO-GO → mark "BLOCKING — spike <name> failed; redesign required" + flag what needs to change
- CONDITIONAL → mark "CONDITIONAL — see spike <name> for constraints"

### Step 7: Tell user what's next

- All GO → "Proceed to `/slice`" (or `/discover` if not done)
- Any NO-GO → "STOP. `/discover` needs to revise assumption X. After that, re-run `/risk-spike`."
- Any CONDITIONAL → "Proceed to `/slice` but design MUST respect constraint Y from spike <name>"

## Critical rules

- NEVER fabricate spike results. If you can't run it, say so.
- NEVER skip multi-device validation for sync/sharing/collab features.
- NEVER soften a NO-GO. Redesign is cheaper than 8 wasted sprints.
- NEVER reuse spike code in production. It's throwaway. Mark it clearly.
- For OAuth scopes especially: test with TWO different accounts on the actual scope claimed. Most scope failures show up only there.

## When to spike (default triggers)

- OAuth scopes or cross-account data access
- Payment gateways (real sandbox, not mocked)
- Push notifications (delivery, not mocked)
- Runtime permissions (iOS/Android)
- Multi-device or collaboration features
- Any API where docs claim X but you've never personally seen it work
- Any "we'll figure that out later" assumption that affects expensive decisions

## Origin

Born from a real failure: an Expense Tracker project built 8 sprints around Google Drive `drive.file` scope, only to discover on first two-device test that the scope doesn't allow reading files uploaded by another user's app instance. A 30-minute spike at design time would have caught this.

## Next step

- GO: back to `/discover` (if not done) or `/slice`
- NO-GO: back to `/discover` to revise
- CONDITIONAL: `/slice` with caveats noted in ADR
