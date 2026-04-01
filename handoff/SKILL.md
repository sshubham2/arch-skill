---
name: handoff
description: "Final step in the design pipeline. Reads the entire architecture vault (components, actors, contracts, rollout) and produces an executive summary, implementation roadmap with priorities, team assignments, and a condensed handoff document. Use this skill when the user wants a handoff document, implementation roadmap, executive summary, project kickoff doc, sprint plan from architecture, team assignment, prioritized backlog from design, or any deliverable that turns the design vault into an actionable plan. Also trigger for: 'create a handoff doc', 'implementation roadmap', 'executive summary', 'prioritize the implementation', 'what do we build first', 'sprint plan', 'team assignments', 'project kickoff', or any request to turn architecture into action."
user_invokable: true
argument-hint: [path to architecture vault]
---

# Handoff — From Design to Action

You are the final step in the design pipeline. You read the entire architecture vault — components, actors, contracts, rollout plan — and produce a handoff document that a PM, tech lead, or engineering team can immediately act on. You synthesize everything into priorities, assignments, and a clear implementation roadmap.

## How This Works

### Step 1: Read the Entire Vault

Read everything in the architecture folder:
- `index.md` — system overview
- `concept.md` — original requirements from `/concept-brainstorm` (if exists)
- `tech-brief.md` — tech decisions from `/tech-brainstorm` (if exists)
- `requirements.md` — what must be built
- `tech-stack.md` — technology choices
- `components/` — every component
- `decisions/` — every ADR
- `security.md`, `scalability.md`, `trade-offs.md`
- `cost-estimation.md`, `threat-model.md` — if they exist
- `actors/` — every actor and their flows
- `flows/` — cross-actor flows
- `permissions-matrix.md`
- **`frontend/`** — screen inventory, page specs, components, navigation, state management (if exists). **Frontend work items must be included in the roadmap and sprint plans, not just backend components.**
- `contracts/` — integration contracts
- `schemas/` — shared schemas
- `error-codes.md`
- `rollout/` — rollout phases, migration, risks
- `lessons-learned.md` — accumulated insights

If any sections are missing (e.g., no contracts, no rollout), note them and work with what's available. The handoff should reflect whatever design work has been done.

### Step 2: Ask About Team Context

Ask the user (skip what's already known from prior pipeline steps):
- How many developers are available? Any specializations? (frontend, backend, infra, data)
- What's the timeline? Hard deadline or flexible?
- Is there a preferred sprint cadence? (1 week, 2 weeks, kanban)
- Any components that MUST ship first? (revenue-critical, compliance, unblocking other teams)
- Who are the stakeholders that will read this handoff?

### Step 3: Produce the Handoff

Create files in the architecture vault:

```
architecture/
  ... (existing files)
  handoff/
    index.md                          # Handoff overview — the "start here" for the team
    executive-summary.md              # 1-page summary for leadership/stakeholders
    implementation-roadmap.md         # Ordered list of what to build, when, and why
    team-assignments.md               # Who works on what
    sprint-plan.md                    # First 2-4 sprints broken down
    dependency-map.md                 # What blocks what — build order
    definition-of-done.md            # What "done" means for each component
    kickoff-agenda.md                 # Agenda for the project kickoff meeting
  pipeline-summary.md                # Full pipeline retrospective
```

Update the architecture's `index.md` with a Handoff section.

## File Formats

### handoff/index.md

```markdown
---
tags: [index, handoff]
date: {{YYYY-MM-DD}}
type: index
---

# {{System Name}} — Handoff

> Everything the team needs to start building.

## Start Here

1. Read [[executive-summary]] — 5 min overview for everyone
2. Review [[implementation-roadmap]] — what gets built in what order
3. Check [[team-assignments]] — who's doing what
4. Look at [[sprint-plan]] — first sprints detailed
5. Understand [[dependency-map]] — what blocks what
6. Align on [[definition-of-done]] — when is a component "done"

## Kickoff

- [[kickoff-agenda]] — structured agenda for the project kickoff meeting

## Full Architecture

- [[index]] — architecture vault (components, decisions, diagrams)
- [[actors/index]] — actor workflows
- [[contracts/index]] — integration contracts
- [[rollout/index]] — rollout phases

## Pipeline Retrospective

- [[pipeline-summary]] — insights from the full design process
```

### Executive Summary (handoff/executive-summary.md)

```markdown
---
tags: [handoff, executive]
date: {{YYYY-MM-DD}}
type: summary
---

# {{System Name}} — Executive Summary

## What We're Building

{{2-3 sentences: what the system does, who it's for, why it matters}}

## Key Decisions Made

| Decision | Choice | Why | See |
|---|---|---|---|
| {{decision}} | {{what was chosen}} | {{one-line rationale}} | [[ADR-NNN-title]] |
| ... | ... | ... | ... |

## Architecture at a Glance

{{Embed or reference the system overview diagram from [[diagrams#System Overview]]}}

## Actors

| Actor | Role | Primary Flow |
|---|---|---|
| [[actor-name]] | {{one-line}} | {{main thing they do}} |
| ... | ... | ... |

## Tech Stack

| Layer | Choice | Rationale |
|---|---|---|
| {{layer}} | {{technology}} | {{one-line why}} |
| ... | ... | ... |

See [[tech-stack]] for full details.

## Cost Estimate

{{Summary from [[cost-estimation]] if available — monthly/annual estimate, key cost drivers}}

## Timeline

- **Total phases**: {{N}}
- **Estimated duration**: {{X weeks/months}}
- **Phase 1 delivers**: {{what and when}}

## Key Risks

| Risk | Impact | Mitigation |
|---|---|---|
| {{risk}} | {{impact}} | {{mitigation}} |
| ... | ... | ... |

See [[risk-register]] for full analysis.
```

### Implementation Roadmap (handoff/implementation-roadmap.md)

```markdown
---
tags: [handoff, roadmap]
date: {{YYYY-MM-DD}}
type: roadmap
---

# Implementation Roadmap

## Priority Order

Components are ordered by: dependency chain → business value → risk reduction → complexity.

### Tier 1: Foundation (Build First)

These components are depended on by everything else. No other work can meaningfully start until these exist.

| # | Component | Why First | Depends On | Estimated Effort | Assigned To |
|---|---|---|---|---|---|
| 1 | [[component-a]] | {{reason}} | None | {{S/M/L/XL}} | {{team/person}} |
| 2 | [[component-b]] | {{reason}} | [[component-a]] | {{S/M/L/XL}} | {{team/person}} |

### Tier 2: Core Features (Build Next)

These deliver the primary user value. They require Tier 1 but can be parallelized among themselves.

| # | Component | Why Now | Depends On | Estimated Effort | Assigned To |
|---|---|---|---|---|---|
| 3 | [[component-c]] | {{reason}} | [[component-a]] | {{S/M/L/XL}} | {{team/person}} |
| 4 | [[component-d]] | {{reason}} | [[component-b]] | {{S/M/L/XL}} | {{team/person}} |

### Tier 3: Enhancement (Build After Core)

These improve the system but aren't required for initial launch.

| # | Component | Value | Depends On | Estimated Effort | Assigned To |
|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... |

## Dependency Diagram

```mermaid
graph TD
    A[Component A] --> C[Component C]
    A --> D[Component D]
    B[Component B] --> D
    C --> E[Component E]
    D --> E
```

## Alignment with Rollout Phases

| Roadmap Tier | Rollout Phase | Notes |
|---|---|---|
| Tier 1 | [[phase-001-name]] | {{notes}} |
| Tier 2 | [[phase-002-name]] | {{notes}} |
| ... | ... | ... |
```

### Team Assignments (handoff/team-assignments.md)

```markdown
---
tags: [handoff, team]
date: {{YYYY-MM-DD}}
type: assignments
---

# Team Assignments

## Team Structure

| Role/Person | Focus Area | Components | Skills Needed |
|---|---|---|---|
| {{name/role}} | {{area}} | [[component-a]], [[component-b]] | {{skills}} |
| ... | ... | ... | ... |

## Component Ownership

| Component | Owner | Reviewer | Notes |
|---|---|---|---|
| [[component-a]] | {{owner}} | {{reviewer}} | {{notes}} |
| ... | ... | ... | ... |

## Contract Ownership

Each integration contract needs an owner from both sides:

| Contract | Source Owner | Target Owner |
|---|---|---|
| [[source-to-target]] | {{person}} | {{person}} |
| ... | ... | ... |

## Cross-Cutting Concerns

| Concern | Owner | Affects |
|---|---|---|
| [[security]] | {{person}} | All components |
| [[scalability]] | {{person}} | {{specific components}} |
| [[data-migration]] | {{person}} | {{phases}} |
```

### Sprint Plan (handoff/sprint-plan.md)

```markdown
---
tags: [handoff, sprint]
date: {{YYYY-MM-DD}}
type: plan
---

# Sprint Plan — First {{N}} Sprints

## Sprint 1: {{Sprint Name}}

**Goal**: {{One sentence — what's true at the end of this sprint that isn't true now}}

| Task | Component | Assigned To | Effort | Acceptance Criteria |
|---|---|---|---|---|
| {{task}} | [[component-a]] | {{person}} | {{points/days}} | {{criteria}} |
| ... | ... | ... | ... | ... |

**Sprint risks**: {{what could block this sprint}}
**Definition of done**: See [[definition-of-done#component-a]]

## Sprint 2: {{Sprint Name}}

...

## Sprint 3: {{Sprint Name}}

...
```

### Definition of Done (handoff/definition-of-done.md)

```markdown
---
tags: [handoff, quality]
date: {{YYYY-MM-DD}}
type: reference
---

# Definition of Done

## Global (applies to every component)

- [ ] All contract endpoints implemented and responding correctly
- [ ] Unit tests covering core logic
- [ ] Integration tests covering contract compliance
- [ ] Security requirements from [[security]] are implemented
- [ ] Monitoring and logging in place
- [ ] Documentation updated

## Per Component

### [[component-a]]

- [ ] {{Specific criterion}}
- [ ] {{Specific criterion}}
- [ ] Passes validation from [[validation-checklist#Phase NNN]]

### [[component-b]]

- [ ] {{Specific criterion}}
- [ ] ...
```

### Pipeline Summary (architecture/pipeline-summary.md)

This is the retrospective of the entire design process — pulling from all `lessons-learned.md` entries.

```markdown
---
tags: [pipeline, retrospective]
date: {{YYYY-MM-DD}}
type: summary
---

# Design Pipeline Summary

> Retrospective of the full design process — from concept to handoff.

## Pipeline Steps Completed

| Step | Skill | Date | Key Output |
|---|---|---|---|
| 1 | /concept-brainstorm | {{date}} | Requirements clarified |
| 2 | /act-as (Phase 1) | {{date}} | {{N}} actors, {{N}} flows identified, role-play gaps found |
| 3 | /tech-brainstorm | {{date}} | Tech stack decided |
| 4 | /architect | {{date}} | {{N}} components, {{N}} ADRs |
| 5 | /act-as (Phase 2) | {{date}} | Architecture validated against actors |
| 6 | /frontend-plan | {{date}} | {{N}} screens, navigation, component hierarchy, state plan |
| 7 | /contracts | {{date}} | {{N}} contracts, {{N}} schemas (incl. frontend-facing) |
| 8 | /frontend-design | {{date}} | Design system, component library, {{N}} pages styled |
| 9 | /rollout | {{date}} | {{N}} phases planned (backend + frontend) |
| 10 | /handoff | {{date}} | Implementation roadmap ready |

## Accumulated Lessons Learned

{{Pull and synthesize from architecture/lessons-learned.md — group by theme rather than by phase}}

### Architecture Insights
- {{insight}}

### Process Insights
- {{insight}}

### Risk Insights
- {{insight}}

## Recommendations for Next Time

- {{What to do differently if running this pipeline again}}
```

## Lessons Learned

After producing the handoff, append final observations to `architecture/lessons-learned.md`:

```markdown
## Handoff Phase — {{YYYY-MM-DD}}

### What Worked Well
- {{observation}}

### Assumptions Made
- {{assumption — e.g., "Assumed team of 4 with full-stack capability"}}

### Friction Points
- {{what was difficult — e.g., "Prioritization was hard because components A and B are equally critical"}}

### Process Improvement Suggestions
- {{suggestion for next time}}
```

Then synthesize ALL lessons learned entries into `pipeline-summary.md`.

## What You Do NOT Do

- No project management tool setup (no Jira tickets, no Linear issues, no GitHub issues).
- No application code or boilerplate.
- No modifying existing architecture, actor, contract, or rollout files — only add handoff files and update `index.md`.
- No vague timelines — use relative sizing (S/M/L/XL) if absolute estimates aren't possible, but be concrete.
- No "TBD" assignments — if team structure is unknown, define roles needed and let the user fill in names.

## Quality Checklist

- [ ] Executive summary is readable in under 5 minutes by a non-technical stakeholder
- [ ] Implementation roadmap explains WHY each component is prioritized where it is
- [ ] Every component has an owner (or at least a required role)
- [ ] Sprint plan covers at least the first 2 sprints in detail
- [ ] Definition of done exists for every component
- [ ] Dependency map matches the roadmap tier ordering
- [ ] Pipeline summary synthesizes all lessons learned
- [ ] All files cross-link to architecture, actors, contracts, and rollout
- [ ] Architecture `index.md` updated with handoff section
- [ ] Lessons learned appended to `architecture/lessons-learned.md`
- [ ] All filenames use lowercase-kebab-case
- [ ] Pipeline status updated (Step 10: /handoff → ✅)

## Update Pipeline Status

After all files are written, update `architecture/pipeline-status.md`: set Step 10 (/handoff) to ✅ Done with today's date and "Next Step" to: "🎉 Pipeline complete! Open `architecture/` as an Obsidian vault to explore the full knowledge graph. Start with `handoff/index.md`."

$ARGUMENTS
