---
name: critic-calibrate
description: "Meta-skill: analyzes 'Critic calibration' + 'Missed by Critic' entries across recent reflections, identifies patterns in Critic blind spots, PROPOSES targeted updates to the critique skill's adversarial prompt. Human reviews and accepts — never auto-applies. Run periodically (every 10-20 slices) to close the feedback loop and systematically reduce Critic misses. Trigger phrases: '/critic-calibrate', 'calibrate the Critic', 'improve Critic prompt based on misses', 'analyze Critic blind spots', 'meta-critique'."
user_invokable: true
argument-hint: [--window N]
---

# /critic-calibrate — Close the Critic Feedback Loop

You analyze patterns in the Critic's misses across recent reflections and PROPOSE (not auto-apply) targeted prompt updates for `~/.claude/skills/critique/SKILL.md`. This closes the feedback loop that was previously manual.

## Why this exists

Every `/reflect` fills a "Critic calibration" section — which Critic findings reality validated, which were false alarms, and what reality surfaced that the Critic MISSED. Over many slices, the "Missed by Critic" entries form patterns: categories of issues the Critic's prompt doesn't explicitly attack. Left manual, this data piles up without improving the Critic. This skill mines it and turns it into prompt improvements.

## When to use

- Every 10-20 slices as a routine calibration pass
- When `/reflect`'s Critic calibration section shows repeated misses in the same category
- When a serious bug slipped past Critic — run right after to update the Critic for next time
- Before a major release (catch accumulated blind spots)

Independent of modes — runs in all three.

## Argument

- `/critic-calibrate` — default window of last 15 reflections
- `/critic-calibrate --window N` — analyze last N reflections instead

## Prerequisite check

- `architecture/slices/archive/` exists with at least 5 archived slices (can't find patterns in <5)
- `architecture/slices/_index.md` exists (optional; if present, use for quick navigation)

If fewer than 5 archived slices: tell user to return after more slices have accumulated.

## Your task

### Step 1: Gather calibration data

Read the last N (default 15) archived reflections:

```bash
ls -t architecture/slices/archive/ | head -N
```

For each reflection.md, extract:
- "Critic calibration" section — VALIDATED / FALSE ALARM / NOT YET counts
- "Missed by Critic" entries — the specific misses

Also read current `critique/SKILL.md` to know the current prompt / dimensions (so proposals are additive, not duplicative).

### Step 2: Pattern-match misses

Classify each miss into a category. Use concrete language, not generic labels. Examples:

| Category | Example misses |
|----------|---------------|
| Platform-specific quirks | iPhone HEIC EXIF orientation, Android FileProvider behavior, Safari localStorage quota |
| Concurrency | Race conditions on simultaneous uploads, stale-read after write, lock ordering |
| External API brittleness | Stripe rate limits hit at load, Google Drive scope evolution, OAuth token rotation |
| Data migration edge cases | Null-to-default backfill, partial rollout behavior, backward-compat across schemas |
| UX edge cases | Empty states, error-recovery flows, long-running progress UI |
| Performance at scale | P95 latency with real data volume, memory leak in long-lived process |
| Security gaps | Missing rate limit on un-authenticated endpoint, secrets in logs, IDOR on nested resources |

Count frequency per category. Example output:

```
Pattern analysis across last 15 reflections:

Category                  Missed N  Example slices
Platform-specific quirks    7       slice-023 (EXIF), slice-031 (Android FileProvider), slice-042 (Safari quota)...
Concurrency                 4       slice-019 (race on upload), slice-028 (stale read)...
External API brittleness   3       slice-015 (Stripe), slice-034 (OAuth rotation)...
Data migration              2       slice-007, slice-041
UX edge cases               2       slice-011, slice-038
Performance                 1       slice-025
Security                    0       —
```

### Step 3: Correlate with current Critic prompt

Open `~/.claude/skills/critique/SKILL.md` and find the "dimensions" section. For each high-frequency miss category, check:

- Is this category ALREADY an explicit Critic dimension? (If yes: dimension is too vague — needs specificity)
- Is this category ABSENT from the dimensions list? (If no dimension covers it: needs a new dimension or a sub-bullet)

### Step 4: Propose prompt updates

For each high-frequency pattern, draft a specific, actionable prompt addition. Use examples from actual past misses so the Critic has concrete cases to anchor against.

Example proposal:

```
Proposal 1: Add specificity to "Missing edge cases" dimension

Current prompt says:
  "Missing edge cases (load, empty, network fail, concurrent, permission denied, offline)"

Misses observed: 7 platform-specific quirks missed across slices 023, 031, 042, ...
  - EXIF orientation on HEIC (slice-023)
  - Android FileProvider URIs on Android 10+ (slice-031)
  - Safari localStorage 5MB limit (slice-042)

Proposed addition to critique/SKILL.md dimensions list:

  "- Missing edge cases: load, empty, network fail, concurrent, permission denied, offline,
     PLATFORM-SPECIFIC (iOS file handling + EXIF; Android FileProvider + storage-access-framework; 
     Safari storage quotas; browser-specific behavior on Edge vs Chrome)"

Accept? (yes / modify / reject)
```

### Step 5: Present proposals one-at-a-time

Do NOT bundle all proposals into a single accept/reject. Present each separately:
- Show the pattern (with evidence from slices)
- Show the current prompt section
- Show the proposed change
- Explain why this addition would help
- Wait for user: accept / modify / reject

User reviews each in turn.

### Step 6: NEVER auto-apply

This skill PRODUCES proposals. It does NOT edit `~/.claude/skills/critique/SKILL.md` itself. Reasons:

- Critic prompt is load-bearing — a bad auto-edit propagates to every subsequent slice
- Human review is the cheap safety
- Audit trail matters — accepted proposals should be explicit user actions

For accepted proposals, state:

```
Accepted. To apply, edit ~/.claude/skills/critique/SKILL.md and add [exact text].
Suggested location: under "REVIEW ALONG THESE 7 DIMENSIONS" section, dimension 2.
```

User edits manually. If they want help applying: they can ask Claude to edit (this skill doesn't auto-edit).

### Step 7: Log the calibration run

Append to `architecture/critic-calibration-log.md`:

```markdown
## Calibration run — <YYYY-MM-DD>

**Window**: last <N> reflections (slice-<first> through slice-<last>)
**Total misses analyzed**: <count>

### Pattern summary

<table from Step 2>

### Proposals

| # | Pattern | Proposed | User action |
|---|---------|----------|-------------|
| 1 | Platform-specific quirks | Added sub-category to dimension 2 | ACCEPTED |
| 2 | Concurrency naming | New dedicated dimension | REJECTED (too niche) |
| 3 | ... | ... | MODIFIED (user changed wording) |

### Effectiveness check

Next calibration run should verify the accepted proposals actually reduced misses in those categories. Compare miss counts in categories pre-proposal vs post-proposal.
```

This creates an audit trail + enables measuring whether the calibration actually works over time.

## Critical rules

- NEVER auto-apply prompt changes. Always propose and wait.
- ONE proposal at a time. Don't bundle.
- EVIDENCE-BASED proposals only. Use actual miss counts + specific slice references. No hypothetical "might be useful" additions.
- TRACK effectiveness across calibration runs. If a proposal was accepted and next calibration shows no reduction in that category: the proposal may have been too generic; refine.
- DON'T propose changes to attack dimensions that aren't showing misses. If security misses = 0, leave that dimension alone.

## Anti-patterns

- **Over-prompting the Critic**: too many specific cases make the prompt bloated and Critic starts skimming. Each calibration should add at most 2-3 items.
- **Generic additions**: "pay more attention to edge cases" is useless. Specific: "Check HEIC EXIF orientation when handling iPhone image uploads" is useful.
- **Removing existing dimensions**: this skill ADDS specificity. If a dimension is never used: that's not this skill's job; address in a different calibration review.

## Effectiveness signals

Good calibration runs produce:
- 1-3 accepted proposals (not 0, not 10)
- Specific, evidence-backed additions
- Measurable reduction in miss category counts at next calibration

Bad signals:
- 0 accepted proposals three calibrations in a row → either Critic is already excellent (unlikely) or this skill is being run too frequently; stretch window to last 25-30 slices
- Accepted proposals don't reduce misses in next calibration → proposals were too generic; refine specificity

## Principle alignment

- [Two AI personas](../../principles.md#3-two-ai-personas): this is the continuous-improvement loop for the Critic persona
- [Vault as commit metadata](../../principles.md#5-thin-vault--ai-memory-not-system-documentation): `critic-calibration-log.md` is vault-appropriate (why the Critic prompt evolved)

## Next step

- Accepted proposals → user edits `~/.claude/skills/critique/SKILL.md` manually
- Run next calibration in 10-20 slices to measure effectiveness
- If nothing accepted 3x in a row → widen window or skip runs until more data
