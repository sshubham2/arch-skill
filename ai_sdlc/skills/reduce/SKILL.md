---
name: reduce
description: "AI SDLC maintenance. Complexity budget enforcer. Audits vault + code for over-engineering, speculative generality, dead claims. Proposes a simplification slice. Use when vault exceeds component count threshold, before major releases, or when complexity feels off. Trigger phrases: '/reduce', 'reduce complexity', 'simplify the design', 'check for over-engineering', 'complexity audit'."
user_invokable: true
argument-hint: [--force]
---

# /reduce — Complexity Budget Enforcer

You audit the vault and code for over-engineering, then propose a simplification slice. AI has no natural bias toward "less" — left alone, specs grow, components proliferate, abstractions accumulate. This skill is the counterweight.

## Where this fits

Maintenance skill. Runs:
- When vault exceeds component count threshold (auto-suggested by `/reflect`)
- Before major releases as a cleanup pass
- When `/drift-log` accumulates >5 unresolved entries
- Periodically in Heavy mode (every ~5 slices)
- On-demand when complexity feels off

## Argument modes

- `/reduce` — audit + suggestions (no commitment)
- `/reduce --force` — proceed to a mandatory simplification slice (skip "are you sure")

## Your task

### Step 1: Determine thresholds for this project

Read `architecture/triage.md` for mode. Apply mode-specific thresholds:

| Mode | Component cap | Contract cap | ADR cap | Files / total cap |
|------|--------------|--------------|---------|-------------------|
| Minimal | 8 | 10 | 15 | ~50 |
| Standard | 15 | 25 | 30 | ~100 |
| Heavy | 25 | 50 | 60 | ~200 |

### Step 2: Measure current complexity

Vault metrics:
- Component file count
- Contract count
- ADR count (vs. how many are referenced elsewhere)
- Total vault file count
- Average wikilinks per file (low = islands; high = healthy graph)

Code metrics (use graphify code if available):
- Source file count
- Average file length
- Max function length
- Dependency depth

### Step 3: Identify reduction candidates

Use graphify for systematic detection (see `~/ai_sdlc/graphify-integration.md`):

```bash
# God nodes that are doing too much
graphify query "highest-degree nodes" | head

# Orphans — nodes with no callers (possibly dead)
graphify query "orphan nodes"

# Layer-cake detection — pass-through chains
graphify path "<external-caller>" "<actual-implementation>"
# If intermediate layer just forwards with no added logic: candidate for inlining
```

Then walk the vault + code looking for:

- **Components with <50 lines of doc + <100 lines of impl** → consolidate?
- **ADRs never referenced after creation** (`grep -r "ADR-NNN" architecture/` returns only the ADR itself) → obsolete?
- **Contracts with single caller** (graph shows 1 inbound edge) → inline?
- **Speculative interfaces** (1 implementation, 1 caller, abstracted "for flexibility") — graphify shows `interface → 1 impl → 1 caller` = over-engineered
- **Configuration sprawl** (env vars / settings / flags that nothing reads — orphan config nodes in graph)
- **Dead vault entries** (components removed from code but doc still exists — vault node with no code-side counterpart)
- **Layer-cake** (pass-through layers that add no value)
- **Premature ADRs** (decisions documented for trivial choices like naming convention)
- **Duplicated patterns** across slices (sparingly — three similar files is OK)

### Step 4: Tag candidates by severity

- **Reduce now** — clear win, no risk
- **Reduce next slice** — needs a small refactor
- **Watch** — at threshold; if grows further, reduce

### Step 5: Present audit

Show the user:

```
Complexity audit (mode: Standard)

Current:
- Components: 18 (cap 15) — OVER
- Contracts: 22 (cap 25) — OK
- ADRs: 28 (cap 30) — OK
- Total files: 87 (cap 100) — OK

Reduction candidates:

REDUCE NOW (clear wins):
1. components/notification-old.md — sendgrid migration done in slice-008; no longer used. Delete.
2. ADR-012 ("use kebab-case for filenames") — not load-bearing, no future variation expected. Delete.
3. components/cache-wrapper.md + components/cache.md — wrapper adds nothing. Inline into cache.

REDUCE NEXT SLICE (refactor needed):
4. contracts/notification-internal.md — single caller (NotificationDispatcher). Inline.

WATCH:
5. ADR count climbing fast — 6 added in last 3 slices. Pattern: ADRs for non-decisions. Tighten.
```

### Step 6: User decides

Without `--force`: ask user which reductions to take. Wait for selection.

With `--force`: proceed with all "REDUCE NOW" items as a slice.

### Step 7: If user agrees, propose a reduction slice

Treat the reductions as a normal slice. Run through `/slice → /design-slice → /critique → /build-slice → /validate-slice → /reflect`.

Mission brief acceptance criteria for a reduction slice are typically:
- Files X, Y, Z deleted (with justification per file)
- Components A and B merged
- Code paths C and D inlined
- All tests still pass after reductions
- No external behavior change (backward-compat preserved)

### Step 8: Append to lessons-learned.md

After the reduction slice, note the pattern that led to the over-engineering. Helps future slices avoid it.

## Critical rules

- DO NOT extract abstractions for hypothetical reuse. Three similar files is better than premature abstraction.
- DO NOT rename for cosmetic consistency. Rename has cost.
- DO NOT collapse components with different responsibilities just because they're small.
- DO NOT touch code that isn't hurting. Old code that works is asset, not debt.
- DO catch speculative generality, dead vault entries, configuration sprawl, layer-cake.
- USE `--force` carefully. It's for confidence cases (clear deletes), not "decide for me."

## Anti-patterns to specifically catch

| Pattern | Why it's bad |
|---------|--------------|
| Single-implementation interface | Abstract for no benefit |
| Single-product factory | YAGNI |
| Single-plugin plugin system | YAGNI++ |
| ADR for naming convention | Not a decision worth recording |
| Pass-through service ("UserServiceWrapper" wrapping UserService) | Adds layer, no value |
| Config flags never overridden | Inline the value |

## Healthy patterns to LEAVE ALONE

- Three similar slice folders — they may genuinely be separate concerns
- Two components with similar responsibilities — they may have different consumers / SLAs
- Multiple ADRs in same area — historical record is valuable

## Heavy mode adjustment

In Heavy mode, run `/reduce` at minimum every 5 slices (scheduled by `/triage`). Compliance environments accumulate complexity faster (audit trails, sign-offs, redundant checks) — periodic reduction is essential.

## Next step

- Audit only (no `--force`): user picks what to reduce → if any picked, proceed via `/slice`
- With `--force`: jump to `/slice "reduce: <summary>"` then through normal slice flow
