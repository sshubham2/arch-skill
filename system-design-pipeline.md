# System Design Pipeline

> A complete system design workflow using Claude Code skills — from rough idea to implementation-ready handoff. Every skill produces Obsidian-compatible markdown with `[[wikilinks]]`, forming one interconnected knowledge graph in the `architecture/` vault.

---

## Pipeline Overview

```
/concept-brainstorm → /act-as P1 → /tech-brainstorm → /architect → /act-as P2 → /frontend-plan → /contracts → /frontend-design → /rollout → /handoff
```

| Step | Skill | Question It Answers | Output |
|------|-------|---------------------|--------|
| 1 | `/concept-brainstorm` | What are we building and why? | Requirements summary |
| 2 | `/act-as` (Phase 1) | Who uses it and how? | Actor workflows, permissions matrix |
| 3 | `/tech-brainstorm` | What technologies should we use? | Tech brief |
| 4 | `/architect` | How is it structured? | Full architecture vault |
| 5 | `/act-as` (Phase 2) | Does the architecture serve every actor? | Validation report, gap analysis |
| 6 | `/frontend-plan` | What screens, navigation, and components does the frontend need? | Screen inventory, page specs, component hierarchy, state plan |
| 7 | `/contracts` | What exact data flows between components? | API specs, event schemas, error codes |
| 8 | `/frontend-design` | How does each screen look and behave? | Design system, styled components, complete pages |
| 9 | `/rollout` | How do we get from here to there? | Phased deployment plan |
| 10 | `/handoff` | What does the team do on Monday? | Roadmap, sprint plan, assignments |

---

## Step 1: `/concept-brainstorm`

### Purpose
Turn a rough idea into clear, well-thought-out requirements through natural conversation. No tech talk — purely **what** and **why**.

### When to Use
You have an idea but haven't nailed down requirements, users, scope, or edge cases.

### How to Invoke
```
/concept-brainstorm a report management system for enterprises
```

### What It Does
- Asks open-ended questions about purpose, users, workflows, boundaries
- Explores edge cases and failure modes
- Surfaces trade-offs and suggests simpler alternatives when appropriate
- **Fully interactive** — ONE topic at a time, engages deeply with your answers
- Produces a requirements summary grouped by theme
- **NEW: Saves output to `architecture/concept.md`** so later skills can read it

### What It Does NOT Do
- No tech stack discussion
- No implementation planning
- No code

### Output
- Conversational requirements summary
- **`architecture/concept.md`** — persisted requirements file read by `/act-as`, `/architect`, and all downstream skills

---

## Step 2: `/act-as` (Phase 1 — Actor Discovery & Role-Play)

### Purpose
Identify every user role, map their workflows, then **become each actor** and walk through their entire experience to discover missing requirements. This is not just documentation — it's requirements stress-testing from each actor's perspective.

### When to Use
After requirements are clear and before designing the architecture.

### How to Invoke
```
/act-as a report management system with uploaders, approvers, admins, and recipients
```

### What It Does
- Proposes actors extracted from the concept (asks you to confirm/adjust)
- For each actor: maps entry points, step-by-step flows, decision points, handoffs, edge cases, and boundaries
- **NEW: Role-plays as each actor** — narrates a full session in first person, discovering gaps:
  - First-time use: "I just got access, what do I see?"
  - Heavy load: "I have 200 pending items, how do I prioritize?"
  - Errors: "Something went wrong, what happens?"
  - Waiting: "I'm blocked on someone else, can I see status?"
  - Collaboration: "I need input from a colleague, can I share/tag?"
  - History/audit: "What did I do last week?"
- **Fully interactive** — ONE actor per response, then STOPS and WAITS for your input
- If you ask a question or challenge a gap, it engages deeply in discussion (doesn't rush to the next actor)
- Only moves to the next actor when you explicitly say "next" or "move on"
- Identifies what each actor **needs from the system** (enriched by role-play findings)
- Produces a permissions matrix

### Output — Files Created

```
architecture/
  actors/
    index.md                    # Actor overview + "System Needs" summary
    report-uploader.md          # Flows, needs, boundaries
    approver.md
    admin.md
    report-recipient.md
  flows/
    report-lifecycle.md         # Cross-actor flow with Mermaid sequence diagram
    user-onboarding.md
  permissions-matrix.md         # Who can do what
  lessons-learned.md            # Phase 1 observations (created here, appended later)
```

### Key Feature
Every actor file has a **"Needs from the System"** section — this is what `/architect` reads to design components that serve real users.

---

## Step 3: `/tech-brainstorm`

### Purpose
Collaborative technical discussion to pick the right tech stack. Challenges weak choices, suggests alternatives, and explains trade-offs.

### When to Use
After you know what to build and who uses it, before the formal architecture.

### How to Invoke
```
/tech-brainstorm a report management system — we're a team of 4, mostly Python/React experience
```

### What It Does
- **Reads `architecture/concept.md`** if it exists — references specific requirements when discussing tech
- Discusses constraints first (team size, timeline, existing infra)
- Engages honestly with your tech preferences — agrees when they fit, pushes back when they don't
- Compares options along real dimensions (learning curve, ecosystem, hiring pool, operational cost)
- Challenges over-engineering for your scale
- **Fully interactive** — ONE technical area at a time, real debate when you push back
- **NEW: Saves output to `architecture/tech-brief.md`** so `/architect` can read it

### What It Does NOT Do
- No code or project structures
- No implementation plans
- No yes-manning — it will tell you if your choice has problems

### Output
- Conversational tech brief
- **`architecture/tech-brief.md`** — persisted tech decisions read by `/architect` and downstream skills

---

## Step 4: `/architect`

### Purpose
Produce the formal architecture as an Obsidian-compatible markdown vault. Components, decisions, diagrams, security, costs, threat model — all cross-linked.

### When to Use
After requirements, actors, and tech stack are decided.

### How to Invoke
```
/architect
```
It reads existing pipeline output — `architecture/concept.md`, `architecture/tech-brief.md`, and `architecture/actors/` — skips questions already answered, asks 3-5 clarifying questions about remaining gaps, then produces the full vault.

### What It Does
- Designs modular, loosely-coupled components (single responsibility, clear interfaces)
- Creates Architecture Decision Records (ADRs) for every key choice
- Produces Mermaid diagrams (system overview, sequence, ER, deployment)
- Estimates infrastructure costs with scaling curves
- Performs STRIDE threat analysis with blast radius assessment
- Makes definitive decisions — no "TBD" or open questions

### Output — Files Created

```
architecture/
  index.md                      # Entry point — links to everything
  requirements.md               # Functional & non-functional
  tech-stack.md                 # Technology choices with rationale
  diagrams.md                   # Mermaid diagrams (overview, sequence, ER, deployment)
  trade-offs.md                 # Consolidated pros/cons
  security.md                   # Auth strategy, data protection
  scalability.md                # Scaling strategy, failure modes
  cost-estimation.md            # Monthly costs, third-party services, scaling curves
  threat-model.md               # STRIDE analysis, attack surfaces, blast radius
  components/
    api-gateway.md              # One file per component
    report-service.md
    approval-engine.md
    notification-service.md
    ...
  decisions/
    ADR-001-use-postgresql.md   # One file per decision
    ADR-002-event-driven-approvals.md
    ...
  lessons-learned.md            # Appended with architecture phase observations
```

### Key Features
- **Cost Estimation**: Per-component infrastructure costs, third-party service pricing, and scaling cost curves (1K → 10K → 100K users)
- **Threat Model**: STRIDE analysis per component, attack surface map, blast radius for component failures
- **Modular First**: Every component has single responsibility, clear interfaces, explicit dependencies

---

## Step 5: `/act-as` (Phase 2 — Validation)

### Purpose
Validate the architecture against actor needs. Does every actor workflow have components supporting it? Are there gaps?

### When to Use
Immediately after `/architect` produces the vault.

### How to Invoke
```
/act-as
```
It auto-detects Phase 2 when it finds an architecture vault with components.

### What It Does
- Reads every actor need and traces it to a specific component
- Validates every cross-actor flow step has a mediating component
- Produces a validation report: ✅ Covered / ⚠️ Partial / ❌ Missing
- **Discusses gaps with you** before suggesting changes
- After resolution, cross-links actor files to architecture components

### Output
- Validation summary (conversational — not a file)
- Updated actor files with component cross-links
- Updated permissions matrix with "Enforced By" column
- Updated `index.md` linking to actors and flows
- Appended `lessons-learned.md` with validation phase observations

---

## Step 6: `/frontend-plan`

### Purpose
Bridge the gap between backend architecture and frontend implementation. Maps actor workflows to screens, defines navigation, builds component hierarchy, and plans state management. This is the step that was **missing** — without it, frontend has no blueprint.

### When to Use
After `/act-as P2` validates the architecture. Before `/contracts` (so contracts can include frontend-facing endpoints) and before `/frontend-design` (so it knows what to build).

### How to Invoke
```
/frontend-plan
```
It reads `architecture/actors/` and `architecture/components/` automatically.

### What It Does
- Walks every actor workflow step and maps it to a screen
- Designs navigation structure (sidebar, routing, role-based menus)
- Defines every page: layout, sections, data requirements, user actions, states
- Builds component hierarchy (layout → page → section → UI components)
- Plans state management (server state, global state, page state, URL state)
- Creates screen-to-API mapping (which endpoints feed which screens)
- Produces ASCII wireframes for key screens
- Identifies gaps: workflow steps with no screen, screens with no API endpoint

### Output — Files Created

```
architecture/
  frontend/
    index.md                    # Entry point — links to everything
    screen-inventory.md         # Complete screen list with actor mapping
    navigation.md               # Nav structure, routing, Mermaid sitemap
    pages/
      dashboard.md              # One file per screen with full spec
      report-list.md
      report-upload.md
      approval-queue.md
      settings.md
      ...
    components.md               # Component hierarchy and inventory
    state-management.md         # State architecture
    screen-api-mapping.md       # Screen-to-endpoint mapping table
    cross-cutting.md            # Auth, errors, loading, a11y, responsive
    wireframes.md               # ASCII wireframes for key screens
```

### Key Features
- **Every actor workflow step maps to a screen** — no orphan workflows
- **Every screen has full spec**: layout, sections, data, actions, loading/empty/error states
- **Screen-to-API mapping** — feeds directly into `/contracts`
- **Component hierarchy** — shared vs. page-specific components identified
- **ASCII wireframes** — spatial layout before any code is written

---

## Step 7: `/contracts`

### Purpose
Define exact API specs, event schemas, error codes, and message formats between every component pair.

### When to Use
After frontend plan is complete. The screen-to-API mapping from `/frontend-plan` ensures contracts cover frontend-facing endpoints too.

### How to Invoke
```
/contracts
```

### What It Does
- Maps every integration point (component → component)
- Defines request/response schemas with field types, required/optional, validation rules
- Specifies event contracts with delivery guarantees and idempotency
- Creates shared entity schemas (referenced, not duplicated)
- Centralizes error codes with HTTP status, description, and resolution
- **Includes frontend-facing API endpoints** identified by `/frontend-plan`

### Output — Files Created

```
architecture/
  contracts/
    index.md                              # All integration points listed
    api-gateway-to-report-service.md      # REST contract with endpoints
    approval-engine-to-notification.md    # Event contract with schema
    ...
  schemas/
    report.md                             # Shared entity schema with state transitions
    user.md
    ...
  error-codes.md                          # Centralized error code registry
  lessons-learned.md                      # Appended with contracts phase observations
```

### Key Features
- Every endpoint: method, path, request schema, success response, error responses
- Event contracts: publisher, subscribers, delivery guarantee, idempotency key, failure behavior
- Versioning strategy per contract
- Shared schemas with Mermaid state transition diagrams

---

## Step 8: `/frontend-design`

### Purpose
Implement the actual frontend code — design system, styled components, and complete pages. Reads the frontend plan and produces production-grade, fully styled UI with zero unstyled elements.

### When to Use
After `/frontend-plan` and `/contracts` are done. The frontend plan tells it **what** to build; contracts tell it **what data** is available.

### How to Invoke
```
/frontend-design
```

### What It Does
1. **Reads the frontend plan** — screen inventory, page specs, component hierarchy, wireframes
2. **Creates design system FIRST** — design tokens (colors, typography, spacing, shadows), CSS reset, base styles
3. **Builds component library** — every UI component fully styled: buttons, inputs, tables, modals, badges, cards, sidebar, header, toasts, empty states, skeletons
4. **Builds app shell** — layout with fixed header, collapsible sidebar, scrollable content area
5. **Builds every page** — following the page specs from frontend plan, with all sections, data displays, forms, and actions
6. **Implements ALL states** — loading (skeleton/shimmer), empty (illustration + CTA), error (message + retry)
7. **Adds micro-interactions** — hover, focus, active states on every interactive element; animations on modals, toasts, transitions
8. **Consistency check** — verifies same styles across all pages

### Key Features
- **Design system first** — tokens, reset, component library before any pages
- **Zero unstyled elements** — every HTML element has intentional styling; custom-styled selects, checkboxes, file uploads, scrollbars
- **All states implemented** — loading, empty, error, success for every data section
- **Hover/focus/active on everything** — no "dead" interactive elements
- **Reads the frontend plan** — builds exactly what was planned, no guessing

### What Changed from Before
Previously this skill focused on artistic direction ("brutalist chaos", "art deco") but didn't enforce:
- Building a design system first
- Styling every element
- Implementing all states
- Following a screen inventory
- Component library before pages

Now it does all of this while still producing distinctive, non-generic visuals.

---

## Step 9: `/rollout`

### Purpose
Plan how to get from the current state to the designed architecture — phased deployment, data migration, feature flags, rollback plans. Now includes frontend deployment phases.

### When to Use
After contracts are defined. Especially important when replacing an existing system.

### How to Invoke
```
/rollout
```

### What It Does
- Asks about current state (greenfield vs. replacing existing system)
- Breaks rollout into independently deployable phases
- Plans data migration per phase with validation steps
- Defines feature flag inventory and lifecycle
- Creates rollback procedures for every phase
- Builds a risk register with likelihood, impact, and mitigation

### Output — Files Created

```
architecture/
  rollout/
    index.md                          # Rollout overview with phase table
    phase-001-foundation.md           # Database, auth, core services
    phase-002-core-features.md        # Report upload, approval workflow
    phase-003-distribution.md         # Notifications, recipients
    data-migration.md                 # Per-phase migration strategy
    feature-flags.md                  # Flag inventory and lifecycle
    rollback-plan.md                  # Per-phase rollback procedures
    validation-checklist.md           # Success criteria per phase
    risk-register.md                  # What can go wrong and how to handle it
  lessons-learned.md                  # Appended with rollout phase observations
```

### Key Features
- Each phase is independently deployable and provides standalone value
- Every phase has: prerequisites, steps, data migration, backward compatibility, rollback, validation criteria, affected actors
- Risk register with blast radius analysis and response plans

---

## Step 10: `/handoff`

### Purpose
Synthesize the entire vault into actionable deliverables — executive summary, prioritized roadmap, team assignments, and sprint plans.

### When to Use
When the design is complete and you're ready to start building.

### How to Invoke
```
/handoff
```

### What It Does
- Reads the entire architecture vault
- Asks about team size, specializations, timeline, sprint cadence
- Prioritizes components by: dependency chain → business value → risk reduction → complexity
- Assigns components to team members/roles
- Plans the first 2-4 sprints in detail
- Creates a definition of done for every component
- Produces a pipeline retrospective synthesizing all lessons learned

### Output — Files Created

```
architecture/
  handoff/
    index.md                      # "Start here" for the team
    executive-summary.md          # 5-minute read for leadership
    implementation-roadmap.md     # Tiered priority list with dependency diagram
    team-assignments.md           # Who works on what (components + contracts)
    sprint-plan.md                # First 2-4 sprints detailed
    dependency-map.md             # What blocks what — build order
    definition-of-done.md        # Per-component acceptance criteria
    kickoff-agenda.md             # Structured meeting agenda
  pipeline-summary.md             # Full retrospective of the design process
  lessons-learned.md              # Appended with handoff phase observations
```

### Key Features
- Executive summary readable in 5 minutes by non-technical stakeholders
- Roadmap explains **why** each component is prioritized where it is
- Sprint plan includes tasks, effort estimates, and acceptance criteria
- Pipeline summary synthesizes ALL lessons learned across every phase

---

## Complete Vault Structure

After running the full pipeline, your `architecture/` folder looks like this:

```
architecture/
  pipeline-status.md                # NEW — tracks which steps are done
  index.md                          # Master entry point
  concept.md                        # NEW — from /concept-brainstorm
  tech-brief.md                     # NEW — from /tech-brainstorm
  requirements.md
  tech-stack.md
  diagrams.md
  trade-offs.md
  security.md
  scalability.md
  cost-estimation.md
  threat-model.md
  lessons-learned.md                # Accumulated across all phases
  pipeline-summary.md               # Full retrospective
  permissions-matrix.md
  error-codes.md
  components/
    api-gateway.md
    report-service.md
    approval-engine.md
    notification-service.md
    ...
  decisions/
    ADR-001-*.md
    ADR-002-*.md
    ...
  actors/
    index.md
    report-uploader.md
    approver.md
    admin.md
    ...
  flows/
    report-lifecycle.md
    ...
  frontend/                         # NEW — from /frontend-plan
    index.md
    screen-inventory.md
    navigation.md
    components.md
    state-management.md
    screen-api-mapping.md
    cross-cutting.md
    wireframes.md
    pages/
      dashboard.md
      report-list.md
      report-upload.md
      approval-queue.md
      settings.md
      ...
  contracts/
    index.md
    api-gateway-to-report-service.md
    ...
  schemas/
    report.md
    user.md
    ...
  rollout/
    index.md
    phase-001-*.md
    phase-002-*.md
    data-migration.md
    feature-flags.md
    rollback-plan.md
    validation-checklist.md
    risk-register.md
  handoff/
    index.md
    executive-summary.md
    implementation-roadmap.md
    team-assignments.md
    sprint-plan.md
    dependency-map.md
    definition-of-done.md
    kickoff-agenda.md
```

Open this folder as an Obsidian vault and you get a fully connected knowledge graph of your system design.

---

## Which Steps Can I Skip?

Not every project needs the full pipeline. Here's a guide:

| Scenario | Recommended Steps |
|----------|------------------|
| Quick MVP, solo dev | `/concept-brainstorm` → `/architect` → `/frontend-plan` → `/frontend-design` → `/handoff` |
| Team project, greenfield | Full pipeline |
| Adding features to existing system | `/act-as P1` → `/architect (review mode)` → `/frontend-plan` → `/contracts` |
| Replacing legacy system | Full pipeline (especially `/rollout`) |
| Just need API design | `/architect (api mode)` → `/contracts` |
| Just need database design | `/architect (database mode)` |
| Frontend-only project | `/concept-brainstorm` → `/act-as P1` → `/frontend-plan` → `/frontend-design` |
| Backend exists, need frontend | `/act-as P1` → `/frontend-plan` → `/contracts` → `/frontend-design` |

The **core loop** that always adds value: `/act-as P1` → `/architect` → `/act-as P2` → `/frontend-plan`

---

## Lessons Learned System

Every skill appends to `architecture/lessons-learned.md` with a consistent format:

```markdown
## {{Phase Name}} — {{Date}}

### What Worked Well
### Assumptions Made
### Friction Points
### Process Improvement Suggestions
```

The `/handoff` skill synthesizes all entries into `pipeline-summary.md` — a full retrospective of the design process. This makes the pipeline self-improving: insights from one project inform the next.

---

## Tips

- **Open in Obsidian**: The `architecture/` folder is designed as an Obsidian vault. Open it to see the full graph of connections between components, actors, decisions, contracts, and flows.
- **Iterate, don't restart**: If `/act-as P2` finds gaps, you don't need to rerun `/architect` from scratch — discuss targeted fixes.
- **Not all steps are sequential**: `/tech-brainstorm` can happen in parallel with `/act-as P1` if the team already has technology preferences.
- **Use in any project directory**: Run the pipeline from your project root. All files go into `architecture/` alongside your code.
