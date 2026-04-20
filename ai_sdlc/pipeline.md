# AI SDLC — Hybrid Pipeline

Spec-driven SDLC for AI implementers. Hybrid of phase-driven rigor (for knowable domains) and slice-driven iteration (for unknowable ones).

## Five principles

1. **Iterate per slice, not per phase.** Unit of work = one thin vertical cut delivered end-to-end.
2. **Risk-first ordering.** Slice 1 retires the most uncertainty, not whatever's easiest.
3. **Two AI personas.** Builder produces; Critic adversarially reviews.
4. **Reversibility-tagged decisions.** Lock expensive decisions late; lock cheap ones fast.
5. **Vault as commit metadata.** Living artifact; pre-commit hook detects drift.

See [principles.md](principles.md) for rationale.

## Three modes

`/triage` opens every project and chooses the mode:

| Mode | For | Pipeline shape |
|------|-----|----------------|
| **Minimal** | Solo dev, MVP, exploration, one-off scripts | Skip critique/user-test/drift-check. Lightweight slices. |
| **Standard** | B2C, small teams, product work | All skills per slice. User-test before design. |
| **Heavy** | Compliance, enterprise, regulated | Closer to waterfall. Contracts upfront. Full audit trail. |

**Default: Standard.** Upgrade to Heavy only when a compliance constraint demands upfront contracts. Downgrade to Minimal only when the cost of the pipeline itself exceeds the project.

## Macro shape

```
/triage                              ← decide mode, scope pipeline
  ↓
/discover (loop)                     ← concept ↔ user ↔ risk-spike
  ↓
[Build loop per slice:]
  /slice                             ← define thinnest valuable cut
  /design-slice                      ← just-enough spec for THIS slice
  /critique                          ← adversarial review (Critic persona)
  /build-slice                       ← execute with verification gates
  /validate-slice                    ← real device / real user / real data
  /reflect                           ← update vault with learnings
  ↓ next slice

[Continuous:]
  /drift-check                       ← pre-commit, catches spec rot
  /reduce                            ← complexity budget, forces simplification
```

Each loop produces **working code + updated spec**. No comprehensive validation at the end.

## Skills

All 12 skills are drop-in Claude Code skills at `skills/<name>/SKILL.md` with proper frontmatter.

### Phase 0: Triage

| Skill | Purpose |
|-------|---------|
| [/triage](skills/triage/SKILL.md) | Opening step — picks mode, scopes pipeline, builds risk register |

### Phase 1: Discovery

| Skill | Modes | Purpose |
|-------|-------|---------|
| [/discover](skills/discover/SKILL.md) | all | Concept + user + constraint exploration (merges concept-brainstorm + act-as P1 + tech-brainstorm) |
| [/risk-spike](skills/risk-spike/SKILL.md) | all | Validate risky assumptions with throwaway code on real environments — runs BEFORE design (renamed from `spike` to avoid clashing with original-pipeline `/spike`) |
| [/heavy-architect](skills/heavy-architect/SKILL.md) | **Heavy only** | Upfront comprehensive vault — components, contracts, schemas, threat model, cost estimation, requirements, NFRs |
| [/user-test](skills/user-test/SKILL.md) | Standard, Heavy | Real user validation — mockup, prototype, or working slice |

### Phase 2: Slice design

| Skill | Purpose |
|-------|---------|
| [/slice](skills/slice/SKILL.md) | Define the next thinnest valuable cut |
| [/design-slice](skills/design-slice/SKILL.md) | Just-enough vault entries for this slice |
| [/critique](skills/critique/SKILL.md) | Adversarial review by separate AI persona (Agent tool) |

### Phase 3: Build + validate

| Skill | Purpose |
|-------|---------|
| [/build-slice](skills/build-slice/SKILL.md) | Execute with plan mode + continuous verification |
| [/validate-slice](skills/validate-slice/SKILL.md) | Reality check against actual device/user/data |
| [/reflect](skills/reflect/SKILL.md) | Capture learnings, update vault |

### Phase 4: Maintenance

| Skill | Modes | Purpose |
|-------|-------|---------|
| [/drift-check](skills/drift-check/SKILL.md) | all | Compare vault vs code, flag divergence (detect-only; pre-commit hook ready) |
| [/sync](skills/sync/SKILL.md) | **Heavy only** | Bidirectional vault-code reconciliation — regenerates code-derived files (components, contracts, schemas) AND detects drift on the rest |
| [/reduce](skills/reduce/SKILL.md) | all (mandatory every 5 slices in Heavy) | Complexity budget — force simplification if exceeded |

## Vault structure (thin vault)

The vault holds **only what code can't carry**: decisions, rationale, risks, slice memory. Components, contracts, schemas, test plans, screens — those live in code (or auto-derived views like OpenAPI, type defs, AST queries via graphify).

This is a deliberate departure from the original pipeline. See [principles.md#5](principles.md) for the rationale; the short version: the same fact in two places drifts; fewer places = less drift.

### Standard / Minimal mode (the default)

```
architecture/
  CLAUDE.md                  # Auto-generated by /triage; pipeline enforcement
  triage.md                  # Mode + rationale + initial risks
  concept.md                 # What + who + constraints (one file; no separate actors/)
  risk-register.md           # Risks + spike status + reversibility tags
  decisions/                 # ADRs — the WHY of expensive decisions
    ADR-001-*.md             #   each tagged: reversibility: cheap | expensive | irreversible
  spikes/                    # From /risk-spike
    spike-*.md
  slices/                    # THE CORE — one folder per slice
    slice-001-<name>/
      mission-brief.md       # Per-slice intent + acceptance criteria + gates
      design.md              # Just-enough — references code locations, doesn't duplicate them
      critique.md            # Critic's review + Builder's responses
      build-log.md           # What was built, verification results
      validation.md          # Reality-check per acceptance criterion
      reflection.md          # Validated / corrected / discovered / deferred
    slice-002-<name>/
      ...
  user-tests/                # From /user-test (B2C only)
    <test-name>.md
  drift-log.md               # Drift events over time
  lessons-learned.md         # Accumulated insights, chronological
  changelog.md               # Pipeline-bypass log, if any

graphify-out/                # Query cache; CODE graph used heavily in thin-vault mode
  vault-graph.json
  graph.json
```

**Deliberately NOT in the vault** (derived from code on demand):

- `components/` → read the code; or `graphify code` for a graph view
- `contracts/` → auto-generated from OpenAPI / Pydantic / type defs
- `schemas/` → from data models / migrations
- `test-plan/` → tests are the plan
- `frontend/` → code structure shows screens; mission briefs reference them by path
- `actors/` → inline section in `concept.md` (one paragraph per actor); no separate files

If you find yourself wanting one of these, ask: would code (or a code-derived view) capture this better? Usually yes.

### Heavy mode (compliance / regulated / audit)

Heavy mode produces and maintains the **full comprehensive vault structure** for compliance reasons. `/heavy-architect` runs after `/discover` and `/risk-spike` to produce the upfront architecture; per-slice `/design-slice` updates the comprehensive vault inline; `/sync` reconciles vault and code periodically.

Heavy vault structure adds these on top of the thin vault:

```
architecture/
  (everything from thin vault, plus:)
  components/
    <component>.md           # one per component, written by /heavy-architect, updated by /design-slice and /sync
  contracts/
    <integration>.md         # one per integration point
  schemas/
    <entity>.md              # shared entities with state transitions
  test-plan/
    index.md                 # categories per area; populated as slices complete
    unit-tests/
    integration-tests/
    e2e-tests/
  actors/
    <actor>.md               # one per actor with full role-play walkthroughs
  threat-model.md            # STRIDE per component
  cost-estimation.md         # per-component infra costs at 1K / 10K / 100K users
  requirements.md            # functional requirements by actor
  non-functional.md          # NFRs + compliance constraints (HIPAA / PCI / SOC2 / GDPR)
  diagrams.md                # Mermaid: system overview, sequence, ER, deployment
  sync-log.md                # /sync execution history (audit trail)
```

Heavy mode pipeline:

```
/triage (Heavy) → /discover (full) → /risk-spike all → /heavy-architect → /user-test (if B2C)
  → [per slice with audit trails:]
    /slice → /design-slice (updates comprehensive vault inline) → /critique (mandatory + human sign-off)
    → /build-slice (compliance trail: test coverage report, sign-off, audit-grade commits)
    → /validate-slice (reproducible commands, timestamped evidence, QA sign-off)
    → /reflect (full vault updates including components/contracts/schemas)
  → [every 5 slices:] /reduce (mandatory in Heavy)
  → [every 5-10 slices:] /sync (regenerates components/contracts/schemas from code; detects drift on the rest)
```

## How the two-persona model works

Every slice uses two Agent personas, same underlying model, different roles:

- **Builder** (main thread): runs `/slice`, `/design-slice`, `/build-slice`, `/validate-slice`, `/reflect`
- **Critic** (spawned per `/critique` via Agent tool): reads Builder's design + mission brief, attacks it adversarially, produces findings

Cost: ~20% more tokens per slice vs single-persona. Cheaper than building the wrong thing.

See [skills/critique/SKILL.md](skills/critique/SKILL.md) for the Critic prompt shape.

## The mission brief vs sprint file

The original pipeline's `/handoff-ai` produces a 500-line sprint file per sprint. This pipeline produces a **1-page mission brief** per slice (embedded in [slice/SKILL.md](skills/slice/SKILL.md)), then relies on Claude Code's plan mode for execution details.

| Mission brief (persistent) | Plan mode (session) |
|----------------------------|---------------------|
| Acceptance criteria | Exact files to touch |
| Must-not-defer list | Task sequence |
| Verification commands | Current-code-aware details |
| Vault/contract refs | Plan visible to user for approval |

**Why**: the brief carries the discipline (gates, don't-defer, acceptance). Plan mode carries the groundedness (adapts to actual code seen at build time). Avoids the "500-line sprint file written against stale assumptions" failure mode.

See [templates/mission-brief.md](templates/mission-brief.md) (also embedded inline in [skills/slice/SKILL.md](skills/slice/SKILL.md)).

## How to iterate

- **Next feature** → `/slice` defines it, loop executes
- **Scope change mid-slice** → abandon slice folder, re-run `/slice`
- **Design wrong** → `/reflect` captures, next `/design-slice` incorporates
- **Drift detected** → `/drift-check` flags, resolve before next `/build-slice`
- **Complexity creeping** → `/reduce` forces a simplification slice

## Handoff between modes

Projects can change mode mid-life:

- **Minimal → Standard**: triggered when a user-facing UI emerges, or when a second dev joins
- **Standard → Heavy**: triggered when compliance / regulatory requirement surfaces
- **Heavy → Standard**: unusual but valid when a compliance burden is lifted

`/triage` can be re-run at any time; it preserves existing vault content and updates mode config.

## Getting started

```bash
cd your-project/
/triage "family expense tracker that syncs between two phones"
```

`/triage` asks ~5 questions, picks a mode, creates `architecture/triage.md` + initial risk register, and tells you what to run next.

## How this differs from the original pipeline

See [comparison.md](comparison.md) for the full breakdown.

Headlines:

- Iterative (slices) not phased (11 steps upfront)
- Risk-first not dependency-first
- Two-persona (Builder + Critic) not single
- Vault grows per slice not upfront
- Validation continuous not terminal
- Plan mode + mission brief instead of 500-line sprint files
- `/drift-check` as pre-commit hook enforces spec-code sync

## When NOT to use this pipeline

- **Pure research / data exploration**: notebooks don't need slicing
- **One-off scripts**: `/triage` → Minimal → tiny single slice → done
- **Codebases with established patterns**: the existing conventions are your spec; don't rewrite them into a vault
- **Compliance-heavy enterprise**: use the original pipeline's Heavy mode equivalent — comprehensive upfront contracts may be legally required

For everything in between (most product and internal-tool work), this pipeline's Standard mode is the default.
