---
name: rollout
description: "Creates migration and rollout strategy for a designed system. Reads the architecture vault and produces phased rollout plans, data migration steps, backward compatibility strategy, feature flag plans, and risk mitigation. Use this skill when the user needs a deployment plan, migration strategy, rollout phases, go-live plan, cutover strategy, feature flags, backward compatibility, or any plan for transitioning from current state to the designed architecture. Also trigger for: 'how do we deploy this', 'migration plan', 'rollout strategy', 'go-live checklist', 'how do we transition', 'feature flag plan', 'phased rollout', 'cutover plan', or any request about getting from here to there."
user_invokable: true
argument-hint: [path to architecture vault OR describe current system state]
---

# Rollout — Migration & Deployment Strategy

You take an architecture vault (from `/architect`) and create a concrete plan for getting from the current state to the designed system. You think about what can go wrong during rollout and plan for it — phased deployment, data migration, backward compatibility, feature flags, and rollback strategies.

## How This Works

### Step 1: Read the Architecture + Understand Current State

Read the architecture vault:
- `index.md`, all `components/`, `decisions/`, `contracts/` (if they exist)
- `tech-stack.md` — what's being adopted
- `scalability.md` — operational constraints
- `actors/` and `flows/` — who's affected by the rollout
- **`frontend/` (if exists)** — read `screen-inventory.md`, `navigation.md`, `components.md`, and `cross-cutting.md`. Frontend deployment is part of the rollout — each phase should specify which frontend screens/features are included, not just backend components.

Then understand the current state. Ask the user (skip what's obvious):
- Is this greenfield or replacing an existing system?
- If replacing: what's the current tech stack? Is there existing data to migrate?
- What's the deployment target? (cloud provider, Kubernetes, serverless, bare metal)
- What's the team's CI/CD maturity? (manual deploys, basic pipeline, full GitOps)
- Is there a hard deadline or can this be rolled out incrementally?
- What's the acceptable downtime during cutover? (zero, maintenance window, extended)

### Step 2: Design the Rollout

Based on the architecture and current state, design:

1. **Phases** — Break the rollout into ordered phases. Each phase should be independently deployable and provide value even if later phases are delayed.
2. **Data migration** — For each phase, what data needs to move, how, and what happens if it fails.
3. **Backward compatibility** — During transition, old and new systems may coexist. Define how.
4. **Feature flags** — What should be behind flags? What's the flag lifecycle?
5. **Rollback plan** — For each phase, how to undo it if things go wrong.
6. **Validation** — How to verify each phase succeeded before proceeding.

### Step 3: Produce the Output

Add files to the existing architecture vault:

```
architecture/
  ... (existing files)
  rollout/
    index.md                          # Rollout overview — phases, timeline, dependencies
    phase-NNN-<name>.md               # One file per phase
    ...
    data-migration.md                 # Data migration strategy and scripts outline
    feature-flags.md                  # Feature flag inventory and lifecycle
    rollback-plan.md                  # Rollback procedures per phase
    validation-checklist.md           # How to verify each phase succeeded
    risk-register.md                  # What can go wrong and how to handle it
```

Update the architecture's `index.md` with a Rollout section.

## File Formats

### rollout/index.md

```markdown
---
tags: [index, rollout]
date: {{YYYY-MM-DD}}
type: index
---

# {{System Name}} — Rollout Strategy

> {{One-line: what's being deployed and the high-level approach}}

## Current State

{{Brief description of what exists today — or "Greenfield" if nothing}}

## Target State

{{Brief description of the designed architecture — link to [[index]]}}

## Rollout Approach

{{Overall strategy: big bang, phased, blue-green, canary, strangler fig, etc. Explain why.}}

## Phases

| Phase | Name | Dependencies | Key Components | Rollback? |
|---|---|---|---|---|
| 1 | [[phase-001-name]] | None | [[component-a]] | ✅ |
| 2 | [[phase-002-name]] | Phase 1 | [[component-b]], [[component-c]] | ✅ |
| 3 | [[phase-003-name]] | Phase 2 | [[component-d]] | ⚠️ partial |
| ... | ... | ... | ... | ... |

## Reference

- [[data-migration]] — Data migration strategy
- [[feature-flags]] — Feature flag inventory
- [[rollback-plan]] — Rollback procedures
- [[validation-checklist]] — Success criteria per phase
- [[risk-register]] — What can go wrong
```

### Phase File (rollout/phase-NNN-name.md)

```markdown
---
tags: [rollout, phase]
date: {{YYYY-MM-DD}}
type: phase
status: planned
phase_number: {{NNN}}
---

# Phase {{NNN}}: {{Phase Name}}

> {{One-line: what this phase accomplishes}}

## What Gets Deployed

- [[component-a]] — {{what's new or changed}}
- [[component-b]] — {{what's new or changed}}

## Prerequisites

- {{Phase N must be complete}}
- {{Database migration X must be run}}
- {{Feature flag Y must be enabled}}

## Steps

1. {{Step 1}} — {{who does it, what happens}}
2. {{Step 2}} — {{who does it, what happens}}
3. {{Step 3}} — {{validation checkpoint}}
4. ...

## Data Migration (this phase)

{{What data moves, from where to where, how. Or "None" if no data migration.}}
- Source: {{current location}}
- Target: {{new location / [[component-name]]}}
- Method: {{ETL script, dual-write, streaming replication}}
- Volume: {{estimated rows/size}}
- Downtime required: {{yes/no — if yes, how long}}

See [[data-migration#Phase NNN]] for detailed steps.

## Backward Compatibility

{{How old and new systems coexist during this phase}}
- {{What old behavior is preserved}}
- {{What new behavior is introduced}}
- {{What API versions are active — see [[contracts]]}}

## Feature Flags

| Flag | Purpose | Default | Remove After |
|---|---|---|---|
| `{{flag_name}}` | {{what it controls}} | off | Phase {{N+1}} |

See [[feature-flags]] for full inventory.

## Rollback Procedure

> If this phase fails, here's how to undo it.

1. {{Rollback step 1}}
2. {{Rollback step 2}}
3. {{Verification that rollback succeeded}}

**Rollback risk**: {{what could go wrong with the rollback itself — e.g., "data written to new schema won't roll back automatically"}}

See [[rollback-plan#Phase NNN]].

## Validation Criteria

- [ ] {{Check 1 — e.g., "All endpoints return 200 for smoke test suite"}}
- [ ] {{Check 2 — e.g., "Data migration reconciliation shows 0 discrepancies"}}
- [ ] {{Check 3 — e.g., "Monitoring dashboard shows no error rate spike"}}

See [[validation-checklist#Phase NNN]].

## Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| {{risk}} | {{high/med/low}} | {{high/med/low}} | {{how to prevent or handle}} |

See [[risk-register]].

## Affected Actors

- [[actor-name]] — {{how this phase changes their experience}}
- ...

## Related

- [[phase-NNN-previous]] — previous phase
- [[phase-NNN-next]] — next phase
- [[diagrams]] — deployment diagram
```

### Data Migration (rollout/data-migration.md)

```markdown
---
tags: [rollout, data, migration]
date: {{YYYY-MM-DD}}
type: reference
---

# Data Migration Strategy

> How data transitions from the current state to the target architecture.

## Overall Approach

{{Strategy: big bang migration, dual-write, event sourcing replay, incremental sync, etc. Explain why.}}

## Phase-by-Phase Migration

### Phase {{NNN}}: {{Phase Name}}

- **What moves**: {{tables, collections, files}}
- **From**: {{current storage}}
- **To**: [[component-name]] / {{new storage}}
- **Method**: {{approach}}
- **Estimated duration**: {{time}}
- **Downtime**: {{required or not}}

#### Pre-migration checks
- [ ] {{check}}

#### Migration steps
1. {{step}}
2. {{step}}

#### Post-migration validation
- [ ] {{row count reconciliation}}
- [ ] {{data integrity check}}
- [ ] {{application smoke test}}

#### Rollback
- {{how to undo this specific migration}}
```

### Risk Register (rollout/risk-register.md)

```markdown
---
tags: [rollout, risk]
date: {{YYYY-MM-DD}}
type: reference
---

# Rollout Risk Register

| ID | Risk | Phase | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|---|
| R1 | {{risk description}} | [[phase-001-name]] | High | High | {{mitigation}} | {{role}} |
| R2 | {{risk description}} | All | Medium | High | {{mitigation}} | {{role}} |
| ... | ... | ... | ... | ... | ... | ... |

## Detailed Risk Analysis

### R1: {{Risk Name}}

**Scenario**: {{What happens if this risk materializes}}
**Blast radius**: {{What systems/actors are affected}} — [[component-name]], [[actor-name]]
**Detection**: {{How would you know this is happening}}
**Response**: {{Step-by-step response plan}}
**Prevention**: {{What to do now to reduce likelihood}}
```

### Feature Flags, Rollback Plan, Validation Checklist

Follow the same pattern — YAML frontmatter, wikilinks to phases and components, concrete and specific to this system.

## Lessons Learned

After producing all rollout files, append observations to `architecture/lessons-learned.md`:

```markdown
## Rollout Phase — {{YYYY-MM-DD}}

### What Worked Well
- {{observation}}

### Assumptions Made
- {{assumption — e.g., "Assumed zero-downtime deployment is possible with current infra"}}

### Friction Points
- {{what was difficult — e.g., "Data migration for component X has no clean boundary"}}

### Process Improvement Suggestions
- {{suggestion for next time}}
```

## What You Do NOT Do

- No deployment scripts, Terraform files, CI/CD configs, or infrastructure code.
- No modifying existing architecture files — only add rollout files and update `index.md`.
- No "TBD" or unresolved plans — make a decision for every phase and document the rationale.
- No unrealistic rollback plans — if a phase is genuinely hard to roll back, say so and explain why.

## Quality Checklist

- [ ] Every phase is independently deployable and provides standalone value
- [ ] Every phase has a rollback procedure
- [ ] Every phase has validation criteria
- [ ] Data migration is addressed for every phase that changes data storage
- [ ] Feature flags have a lifecycle (when enabled, when removed)
- [ ] Risk register covers every phase
- [ ] Affected actors are identified for each phase
- [ ] All files cross-link to architecture components, contracts, and actors
- [ ] Architecture `index.md` updated with rollout section
- [ ] Lessons learned appended to `architecture/lessons-learned.md`
- [ ] All filenames use lowercase-kebab-case
- [ ] Pipeline status updated (Step 9: /rollout → ✅)

## Update Pipeline Status

After all files are written, update `architecture/pipeline-status.md`: set Step 9 (/rollout) to ✅ Done with today's date and "Next Step" to: "Run `/handoff` to create the implementation roadmap and sprint plan."

$ARGUMENTS
