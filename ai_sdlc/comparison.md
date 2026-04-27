# Comparison: AI SDLC vs. Original System-Design Pipeline

Side-by-side of what's kept, what's changed, what's removed, and why.

## Kept from original

| Element | Why kept |
|---------|----------|
| Vault as durable context | Right primitive for AI memory across sessions |
| Obsidian-compatible markdown + wikilinks | Tooling ecosystem works, graph is usable |
| Graphify for context-efficient queries | Solves context-window problem on large vaults |
| `/spike` for risky assumption validation (renamed `/risk-spike` here) | Empirically validated (Google Drive `drive.file` incident) |
| Verification gates in execution | Prevents the most reliable AI failure mode (drift) |
| Mid-slice/mid-sprint smoke tests | Catches "green at end, broken on device" |
| Lessons-learned accumulation | Self-improving pipeline |
| `/handoff-ai fix` flow | Still useful when `/validate-slice` finds code-side gaps |

## Changed

| Area | Original | AI SDLC | Why |
|------|----------|---------|-----|
| Unit of work | Phase (11 steps) | Slice (one vertical cut) | Learn by building |
| Steps before code | 11 | 3–5 (Minimal) to 8 (Heavy) | Reduce waterfall drift |
| Architecture scope | Whole system upfront | Current slice only (std mode) | Lock late on expensive decisions |
| Validation timing | Terminal `/validate` | Continuous per-slice | Catch drift early |
| Quality review | Self-review in `/act-as P2` | Separate Critic persona | Fix bootstrapping problem |
| Handoff format | 500-line sprint file | 1-page mission brief + plan mode | Groundedness + mutability |
| Contract timing | Step 7, hard lock | Just-in-time per slice (std); upfront (heavy) | Avoid expensive renegotiation |
| Test-plan timing | Comprehensive upfront | Acceptance criteria upfront, tests with code | Tests-from-code catch real bugs |
| Vault growth | Upfront | Per slice | Prevent spec rot |
| Vault scope | Comprehensive (components, contracts, schemas, test-plan, frontend, actors) | Thin — only decisions, risks, slice memory; code is truth for "what" | Cure for spec rot at the root (fewer places = less drift) |
| Pipeline enforcement | None — discipline is on the human | Auto-generated project CLAUDE.md tells Claude to ask before bypassing | Prevents Claude from ditching the pipeline mid-session |
| Spike timing | After `/architect` | Before any design | Validate before expensive decisions lock |

## Removed

| Removed | Why |
|---------|-----|
| `/handoff` (human teams) | Different problem space; doesn't belong in AI-impl pipeline |
| Executive summaries, kickoff agendas | Useless when implementer is AI |
| Comprehensive `/test-plan` upfront | Generates tests that match spec, miss real bugs |
| Forced `/act-as P1` → `/act-as P2` split | Redundant with slices; actor validation happens in `/critique` and `/user-test` |
| `/tech-brainstorm` as separate step | Folded into `/discover` |
| `/concept-brainstorm` as separate step | Folded into `/discover` |
| `/frontend-plan` / `/frontend-design` / `/contracts` as standalone steps | Emerge per slice when frontend/contracts work is needed; populated via `/design-slice` |
| `/rollout` as required step | Emerges only when replacing existing systems |

## Added

| Added | Why |
|-------|-----|
| `/triage` | Skip-by-default — decides which steps this project needs |
| `/critique` | Separate AI agent with adversarial prompt — fixes bootstrapping |
| `/user-test` | Real user gate for B2C — simulated actors aren't enough |
| `/drift-check` | Pre-commit hook — catches spec rot before it compounds |
| `/reduce` | Complexity budget — AI has no natural bias toward "less" |
| `/heavy-architect` | Heavy-mode upfront comprehensive vault — required for compliance projects |
| `/sync` | Heavy-mode bidirectional reconciliation — regenerates code-derived vault files |
| Graphify auto-installed by `/triage`/`/adopt` | PreToolUse hook redirects all Glob/Grep through `GRAPH_REPORT.md`; git hooks keep graph fresh; multi-modal (code + docs + papers + videos) — ~71.5× fewer tokens per query |
| Semantic archive retrieval | `graphify query "past lessons about <topic>"` surfaces relevant archived reflections at any project scale; solves the "slice-008 insight lost by slice-108" problem without new tooling |
| `/critic-calibrate` (meta-skill) | Every 10-20 slices: analyzes "Missed by Critic" patterns across reflections, proposes targeted Critic prompt updates. Closes feedback loop systematically. Human reviews, never auto-applies |
| Shippability catalog (`architecture/shippability.md`) | One critical-path test per slice; `/validate-slice` runs the whole catalog at pre-finish. Catches regressions at slice scale without a full CI pipeline |
| `/status` | One-command macro state (mode, active slice, risks, regression health, next action). Solves the "5-6 file reads to orient" problem at session start |
| `/repro` | Bug-fix discipline formalized: failing test established + added to shippability BEFORE fix slice runs. Fixed bugs can't silently regress |
| `/commit-slice` | Auto-generates audit-grade commit messages from vault artifacts. Every slice's commit has consistent format + slice/ADR/shippability references |
| Heavy mode refined | `/heavy-architect` no longer pre-generates components/contracts/schemas. Those are code-derived views, generated on-demand by `/sync` before audits. Keeps Thin Vault principle intact even in Heavy mode |
| Risk-tier Critic gating | `/slice` assigns low/medium/high tier; Critic runs by default but can skip `low`-tier slices that don't touch auth/contracts/data/multi-device/external-integrations. Prevents "Critic reviewing a CSS change" theater |
| `milestone.md` per slice | Rolling state file (stage, next-action, progress, on-resume data) updated by every skill. Primary read source for `/status`. Survives session death, context clear, model confusion — pick up exactly where you left off |
| Reversibility tags | Different decisions deserve different lock timing |
| Three modes (minimal/standard/heavy) | One pipeline shape doesn't fit all projects |
| Per-slice mission brief | Token-efficient, groundedness-compatible alternative to sprint files |
| `/reflect` as mandatory per-slice step | Forces vault updates at the only moment they're cheap |

## Side-by-side on key journeys

### Journey: greenfield B2C product

| Step | Original | AI SDLC (standard mode) |
|------|----------|-------------------------|
| 1 | `/concept-brainstorm` | `/triage` |
| 2 | `/act-as P1` | `/discover` (merged) |
| 3 | `/tech-brainstorm` | `/risk-spike` (risky items) |
| 4 | `/architect` | `/user-test mockup` |
| 5 | `/spike` | `/slice` |
| 6 | `/act-as P2` | `/design-slice` |
| 7 | `/frontend-plan` | `/critique` |
| 8 | `/contracts` | `/build-slice` |
| 9 | `/test-plan` | `/validate-slice` |
| 10 | `/frontend-design` | `/reflect` |
| 11 | `/rollout` | (loop back to /slice for next cut) |
| 12 | `/handoff-ai` | ... |
| 13 | `/sprint-runner` | ... |
| 14 | `/validate` | (continuous) |

**Before code**: original = 11 steps. AI SDLC standard = 4 steps (triage → discover → risk-spike → user-test) then slicing starts.

### Journey: greenfield compliance / regulated project (Heavy mode)

| Step | Original | AI SDLC (Heavy mode) |
|------|----------|----------------------|
| 1 | `/concept-brainstorm` | `/triage` (picks Heavy) |
| 2 | `/act-as P1` | `/discover` (full role-play per actor) |
| 3 | `/tech-brainstorm` | `/risk-spike all` (mandatory for ALL HIGH risks) |
| 4 | `/architect` | `/heavy-architect` (comprehensive vault upfront) |
| 5 | `/spike` (subset) | (already done in step 3) |
| 6 | `/act-as P2` | `/user-test` (if B2C) |
| 7 | `/frontend-plan` | `/slice` |
| 8 | `/contracts` | `/design-slice` (updates comprehensive vault inline) |
| 9 | `/test-plan` | `/critique` (mandatory + human sign-off) |
| 10 | `/frontend-design` | `/build-slice` (compliance trail) |
| 11 | `/rollout` | `/validate-slice` (reproducible, signed) |
| 12 | `/handoff-ai` | `/reflect` |
| 13 | `/sprint-runner` | (loop; periodic `/reduce`, `/sync`) |
| 14 | `/validate` | continuous + `/sync` reconciliation |

In Heavy mode, AI SDLC produces the same comprehensive vault as the original pipeline, but per-slice updates instead of all-upfront, with adversarial Critic reviews and reproducible validation.

### Journey: existing codebase, adding a feature

| Step | Original | AI SDLC |
|------|----------|---------|
| 1 | `/system-design incremental "add X"` | `/triage "add X"` (likely picks Minimal or Standard) |
| 2 | Pipeline runs scoped to change | `/slice "add X"` directly |
| 3 | Vault updated across multiple files | `/design-slice` updates only what's touched |
| 4 | `/handoff-ai incremental` | `/build-slice` (plan mode) |
| 5 | `/sprint-runner` | `/validate-slice` + `/reflect` |

**Overhead**: original = full pipeline. AI SDLC = single slice. The risk register may already exist from prior triage.

## Philosophy difference

**Original pipeline optimizes for**: "never build the wrong thing." Solution: spec everything upfront, validate against spec, then execute.

**AI SDLC optimizes for**: "learn fast, then build the right thing." Solution: triage → slice → build → reflect → repeat. Lock expensive decisions only when needed.

Both are valid. Choose based on project.

**Original wins when**: domain is clear, cost of rework is high, compliance demands upfront contracts, implementers need exhaustive specs, team is large, project is long-lived.

**AI SDLC wins when**: domain is fuzzy, learning is the goal, team is small or solo, cost of late discovery is high, implementer is AI (benefits from plan-mode groundedness), product has consumer-facing UX.

## Coexistence

These pipelines aren't mutually exclusive. A project can:

- Start in AI SDLC **Minimal** mode for MVP
- Promote to AI SDLC **Standard** when UI/users emerge
- Promote to AI SDLC **Heavy** when compliance kicks in — at that point much of Heavy mode mirrors the original pipeline

`/triage --re-triage` handles mode transitions and preserves existing vault content.
