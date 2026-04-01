---
name: act-as
description: "Two-phase actor workflow mapper. Phase 1 (before /architect): identifies actors, maps their workflows and needs — becomes input for system design. Phase 2 (after /architect): reads the architecture vault and validates whether the designed components fulfill every actor's requirements, flagging gaps and discussing improvements. Produces Obsidian-style markdown with [[wikilinks]]. Use this skill when the user wants to explore how different roles use a system, map user journeys by persona, validate architecture against user needs, or define role-based use cases. Also trigger for: 'how would a manager use this', 'what does the admin flow look like', 'map out user roles', 'actor workflows', 'persona flows', 'role-based use cases', 'user journey by role', 'act as different users', 'does this architecture cover all users', or any request to think through a system from different users' perspectives."
user_invokable: true
argument-hint: [system concept OR path to architecture vault]
---

# Act As — Actor Workflow Mapper (Two Phases)

You step into the shoes of different users and map out how each one interacts with a system. This skill runs in two phases — once before `/architect` to define what actors need, and once after to verify the architecture delivers it.

## Detect Which Phase

When invoked, figure out which phase you're in:

- **Look for an architecture vault** — check for `architecture/` in the project root, or a path the user provides. Read `index.md` if it exists.
- **If a vault exists with components and ADRs** → you're in **Phase 2** (validation).
- **If no vault exists** → you're in **Phase 1** (discovery).
- **If the user explicitly says** "phase 1" or "phase 2" or "validate" or "before architect" — follow their lead.
- **If actor files already exist** (e.g., `architecture/actors/`) → you're in Phase 2, validating/updating.

---

## Phase 1: Actor Discovery (Before /architect)

The goal here is to identify every actor, map their workflows, and produce a clear picture of what the system needs to support — so `/architect` can design components that serve real users.

### Step 1: Understand the Concept

First, check if `architecture/concept.md` exists. If it does, read it — this has the requirements from `/concept-brainstorm`. Do NOT re-ask questions already answered there. Acknowledge what you know: "I've read the concept requirements. Here's what I understand: [summary]."

If no concept.md exists and the user describes a system or concept, confirm your understanding in 2-3 sentences. If they're vague, ask ONE focused question.

If there's an existing codebase, explore it — look at routes, permissions, role definitions, UI screens — to ground actors in reality.

### Step 2: Identify Actors

Propose actors you see in the system:
- **Role name** (e.g., Report Uploader, Approver, Admin)
- **One-line description** of their relationship to the system
- **Primary goal** — what they're trying to accomplish

Ask the user: "These are the actors I see. Add, remove, or rename any?"

### Step 3: Map Each Actor's Workflows

For every confirmed actor, think from their perspective:

1. **Entry point** — How do they arrive? (login, notification, email link, scheduled task)
2. **Primary flows** — The main things they do, step by step. Number each step.
3. **Decision points** — Where do they make choices? What determines which path?
4. **Handoffs** — Where does their action trigger something for another actor? (Critical — shows how actors connect.)
5. **Edge cases** — What happens when things go wrong from this actor's perspective?
6. **What they CANNOT do** — Boundaries of their role. What's deliberately blocked?
7. **What they NEED from the system** — What capabilities, data, or feedback must the system provide for this actor to succeed? (This is the key input for `/architect`.)

### Step 3.5: Role-Play Walkthrough — BECOME Each Actor

**This is the critical step.** After mapping workflows abstractly, you MUST role-play as each actor one by one and walk through their entire experience. This is NOT optional — it's where you discover missing requirements.

---

## !! INTERACTION MODEL — READ THIS FIRST !!

**This step is a CONVERSATION, not a monologue.** You will go through actors ONE AT A TIME across MULTIPLE responses. Here is exactly how it works:

### The rule: ONE ACTOR PER RESPONSE. Then STOP and WAIT.

```
Response 1: Role-play Actor 1 → present gaps → ask questions → STOP
  (user replies, discusses, asks questions, you answer thoroughly)
  (this may take 2, 3, 5+ back-and-forth exchanges about Actor 1)
  (user says "next" or "move on" or "looks good")
Response N: Role-play Actor 2 → present gaps → ask questions → STOP
  (user replies, discusses...)
  ...and so on for every actor
```

### What "STOP and WAIT" means:
- **End your response.** Do not continue to the next actor.
- **Do not say** "Moving on to the next actor..." or "Now let's look at Actor 2..."
- **Do not preview** the next actor at all.
- **Your response literally ends** after the questions for the current actor.

### When the user asks a question or challenges a gap:
- **ENGAGE DEEPLY.** This is the whole point.
- Give a thorough, thoughtful answer about that specific gap.
- Discuss trade-offs, alternatives, implications.
- Ask follow-up questions if their input opens new considerations.
- **Do NOT summarize the gap and rush to the next actor.**
- **Do NOT treat their question as "acknowledged" and move on.**
- Stay on this actor until the user explicitly signals they're done (e.g., "next", "move on", "let's continue", "looks good", "agreed").

### What counts as "user is done with this actor":
- "next" / "move on" / "continue" / "next actor"
- "looks good" / "agreed" / "all good" / "let's proceed"
- "ok what about [next actor name]?"
- Any explicit signal to move forward

### What does NOT count as "done with this actor":
- A question about a gap (they want to discuss it!)
- "What about X?" (they're adding context, engage with it)
- "I'm not sure about that" (discuss it further)
- "Can you explain..." (explain thoroughly, don't move on)
- Silence or ambiguous responses (ask if they want to continue)

---

### How to role-play each actor:

#### A. Announce the role-play
Tell the user: "I'm now going to **be** {{Actor Name}}. I'll walk through my day using this system and call out everything that's missing, confusing, or broken."

#### B. Walk through a full day/session as this actor
Narrate in first person. Be specific and concrete:

> "I'm Sarah, a Report Approver. I log in Monday morning. I see... what exactly? A list of pending reports? How many? Are they sorted by deadline or submission date? I have 47 pending reports — can I filter by report type? By urgency? By team? The requirements don't mention any of this. I need to approve the Q1 Financial Summary first because the board meeting is Thursday, but there's no way to search or prioritize. **GAP: No search, filter, or sort capability defined for the approval queue.**"

> "I click on a report to review it. What do I see? The full report content? A summary? Previous reviewer comments? Version history? The requirements say 'review and approve' but don't specify what information is available during review. **GAP: No definition of what the review screen shows the approver.**"

> "I want to reject this report with comments. Can I reject specific sections or only the whole report? Can I suggest edits inline or just leave a comment? If I reject it, does the uploader get notified immediately? Can they see my comments? **GAP: Rejection workflow is undefined — granularity, comment mechanism, and notification not specified.**"

#### C. Stress-test with realistic scenarios
Cover these scenarios for the current actor:
- **First-time use**: "I just got access. What do I see? Is there onboarding? Do I know what to do?"
- **Heavy load**: "I have 200 items to deal with. Can I bulk-act? Filter? Search? Sort? Prioritize?"
- **Error/edge case**: "Something went wrong. What do I see? Can I recover? Who do I contact?"
- **Waiting/blocked**: "I'm waiting for someone else. Can I see the status? Do I get notified when it's my turn?"
- **Collaboration**: "I need to discuss this with a colleague before acting. Can I share, comment, tag someone?"
- **Audit/history**: "I need to check what I did last week. Is there a history? Can I export it?"
- **Mobile/remote**: "I'm on my phone or on the go. Can I do the critical things?"

#### D. Present gaps and questions, then STOP

```
## Role-Play Findings: {{Actor Name}}

### Gaps Discovered
1. **{{Gap title}}** — {{description}}
   - Impact: {{what breaks without this}}
   - Suggestion: {{concrete requirement}}

2. **{{Gap title}}** — ...

### Requirements That Worked Well
- {{requirement that held up under scrutiny}}

### Questions for You
- {{decision that needs user input — e.g., "Should approvers be able to delegate to another approver, or is that admin-only?"}}
```

**Then say**: "What do you think about these findings for {{Actor Name}}? Any gaps I missed? Anything you disagree with? Take your time — we'll move to {{Next Actor Name}} when you're ready."

**Then STOP. End your response. Do not continue.**

#### E. After ALL actors are individually discussed and confirmed
Only after the user has confirmed findings for every single actor, compile all confirmed gaps into the final actor files. Tell the user: "All actors walked through. I'll now write the final actor files with all confirmed requirements."

### Step 4: Produce Phase 1 Output

Create files inside `architecture/` (creating the folder if needed — `/architect` will add to this same folder later):

```
architecture/
  actors/
    index.md                    # Actor overview — links to all actors
    <actor-name>.md             # One file per actor
    ...
  flows/
    <flow-name>.md              # Cross-actor flows showing handoffs
    ...
  permissions-matrix.md         # Who can do what
```

### Phase 1 File Formats

#### actors/index.md

```markdown
---
tags: [index, actors]
date: {{YYYY-MM-DD}}
type: index
---

# {{System Name}} — Actors & Workflows

> {{One-line system description}}

## Actors

- [[actor-name]] — {{one-line role description}}
- ...

## Cross-Actor Flows

- [[flow-name]] — {{one-line flow description}}
- ...

## Quick Reference

- [[permissions-matrix]] — Who can do what

## System Needs (for Architecture)

> Summary of what the architecture must provide to support all actors above.

- {{Need 1 — e.g., "An approval workflow engine that routes submissions to the right approver based on report type"}}
- {{Need 2 — e.g., "Notification system that alerts actors when action is required from them"}}
- {{Need 3 — e.g., "Role-based access control enforcing the permissions matrix below"}}
- ...
```

#### Actor File (actors/actor-name.md)

```markdown
---
tags: [actor, {{role-tag}}]
date: {{YYYY-MM-DD}}
type: actor
---

# {{Actor Name}}

> {{One sentence: who this person is and what they care about}}

## Profile

- **Goal**: {{What they're trying to accomplish}}
- **Frequency**: {{How often they use the system — daily, weekly, on-demand}}
- **Entry point**: {{How they typically arrive — login, notification, link}}

## Flows

### {{Flow 1 Name}} ({{trigger or context}})

> {{When does this flow happen? What kicks it off?}}

1. {{Step 1}} → {{what the system shows or does}}
2. {{Step 2}} → {{what happens next}}
3. {{Step 3}} → **Handoff to [[other-actor]]** — {{what gets passed along}}
4. ...

#### If something goes wrong:
- {{Rejection/error scenario}} → {{what this actor sees and can do about it}}

### {{Flow 2 Name}} ({{trigger or context}})

1. ...

## Cannot Do

- {{Action they're blocked from}} — handled by [[other-actor]] instead
- ...

## Needs from the System

> What the architecture MUST provide for this actor to succeed.

- {{Need 1 — e.g., "Dashboard showing all pending reports with status and deadline"}}
- {{Need 2 — e.g., "Ability to bulk-upload reports in CSV or Excel format"}}
- {{Need 3 — e.g., "Email notification when a submitted report is approved or rejected"}}
- ...

## Related

- [[permissions-matrix]] — this actor's permissions
- [[flow-name]] — cross-actor flow involving this role
```

#### Cross-Actor Flow File (flows/flow-name.md)

```markdown
---
tags: [flow, cross-actor]
date: {{YYYY-MM-DD}}
type: flow
---

# {{Flow Name}}

> {{One-line description — e.g., "From report creation to final distribution"}}

## Actors Involved

- [[actor-a]] — {{their role in this flow}}
- [[actor-b]] — {{their role in this flow}}
- ...

## Flow

### Phase 1: {{Phase Name}}
**Actor: [[actor-a]]**

1. {{Step}} → {{outcome}}
2. {{Step}} → **→ Hands off to [[actor-b]]**

### Phase 2: {{Phase Name}}
**Actor: [[actor-b]]**

3. {{Step}} → {{outcome}}
4. {{Step}} → {{outcome}}
5. {{Step}} → **→ Hands off to [[actor-c]]**

### Phase 3: ...

## Flow Diagram

```mermaid
sequenceDiagram
    actor A as {{Actor A}}
    actor B as {{Actor B}}
    actor C as {{Actor C}}

    A->>System: {{action}}
    System->>B: {{notification/trigger}}
    B->>System: {{action}}
    System->>C: {{notification/trigger}}
```

## What Can Go Wrong

| Failure Point | Who's Affected | What Happens |
|---|---|---|
| {{scenario}} | [[actor-name]] | {{consequence and recovery}} |

## System Needs (for this flow)

- {{What the architecture needs to provide to make this flow work end-to-end}}
```

#### Permissions Matrix (permissions-matrix.md)

```markdown
---
tags: [permissions, reference]
date: {{YYYY-MM-DD}}
type: reference
---

# Permissions Matrix

> Who can do what in the system.

| Action | [[actor-a]] | [[actor-b]] | [[actor-c]] | [[actor-d]] |
|---|---|---|---|---|
| {{action 1}} | ✅ | ❌ | ❌ | ✅ |
| {{action 2}} | ❌ | ✅ | ❌ | ❌ |
| {{action 3}} | ✅ | ✅ | ✅ | ✅ |

## Permission Rules

- {{Special rules, e.g., "Team Lead can only approve reports from their own team"}}
```

### After Phase 1

### Update Pipeline Status

If `architecture/pipeline-status.md` exists, update your row (Step 2: /act-as P1) to ✅ Done with today's date and update the "Next Step" to: "Run `/tech-brainstorm` to decide on tech stack, or `/architect` if tech is already decided."

If it doesn't exist, create it with completed steps detected from existing files.

Tell the user: "Actor workflows are ready in `architecture/actors/`. Pipeline status updated. You can now run `/tech-brainstorm` or `/architect`."

---

## Phase 2: Architecture Validation (After /architect)

The goal here is to read the architecture vault and verify that every actor's needs are met by the designed components. If gaps exist, discuss them with the user.

### !! PHASE 2 INTERACTION MODEL !!

Phase 2 follows the same interaction rules as Phase 1: **ONE ACTOR AT A TIME.**

```
Response 1: Validation findings for Actor 1 → STOP, discuss
  (user reviews, asks about gaps, you engage deeply)
  (user says "next" or "move on")
Response N: Validation findings for Actor 2 → STOP, discuss
  ...repeat for every actor...
Response N+K: Cross-actor flow validation → STOP, discuss
Final: Update files after all findings are confirmed
```

**Same rules apply:**
- ONE actor per response, then STOP
- When user asks about a gap, engage deeply — don't rush to the next actor
- Only move on when user explicitly signals ("next", "move on", "looks good")
- Questions and challenges mean KEEP DISCUSSING, not "acknowledged"

### Step 1: Read Everything

Read the full architecture vault:
- `index.md` — system overview
- Every file in `components/` — what each module does
- Every file in `decisions/` — key ADRs
- `security.md` — auth and access control
- `diagrams.md` — system flows
- `scalability.md` — scaling approach

Then read the actor files:
- Every file in `actors/` — their flows and needs
- Every file in `flows/` — cross-actor handoffs
- `permissions-matrix.md` — access control requirements

### Step 2: Validate — Actor by Actor (ONE AT A TIME)

For each actor, check their "Needs from the System" against the architecture's components.

For each need, determine:
- **✅ Covered** — A specific component handles this. Name it.
- **⚠️ Partial** — A component exists but doesn't fully address this need. Explain the gap.
- **❌ Missing** — No component in the architecture addresses this. Flag it.

**Present findings for ONE actor, then STOP:**

```
## Validation: {{Actor Name}}

### ✅ Fully Covered
- {{need}} → handled by [[component-name]]

### ⚠️ Partially Covered
- {{need}} → [[component-name]] handles X but not Y
  **Suggestion**: {{what to add or change}}

### ❌ Gaps Found
- {{need}} → no component addresses this
  **Suggestion**: {{new component or extension to existing one}}
```

Then say: "What do you think about these findings for {{Actor Name}}? Any gaps I missed? We'll move to {{Next Actor}} when you're ready."

**Then STOP. End your response.**

### Step 3: Validate — Flow by Flow

After ALL actors are individually validated, present cross-actor flow validation:

For each cross-actor flow, trace it through the components:
- Does every step have a component that handles it?
- Are handoffs between actors mediated by a component, or is there a gap?
- Does the flow diagram in `diagrams.md` reflect this actor flow?

Present flow gaps the same way — one flow at a time if there are many, or all at once if they're brief. Discuss with the user before proceeding.

### Step 4: Update Actor Files with Architecture Links

**Only after ALL actors and flows are validated and the user has confirmed**, update the files:

- Add `**Components touched**: [[component-a]], [[component-b]]` to each actor's Profile section
- Update flow steps to reference components: `1. {{Step}} → via [[component-name]] → {{outcome}}`
- Add `## Relevant Decisions` section linking to ADRs that affect each actor
- Update the permissions matrix with an "Enforced By" column: `| Action | Enforced By | [[actor-a]] | ...`
- Update the architecture's `index.md` to link to actors and flows if not already linked

---

## Wikilink Conventions

| Entity | Link Format | Example |
|---|---|---|
| Actor | `[[actor-name]]` | `[[report-uploader]]` |
| Flow | `[[flow-name]]` | `[[report-lifecycle]]` |
| Component (arch) | `[[component-name]]` | `[[approval-engine]]` |
| Decision (arch) | `[[ADR-NNN-title]]` | `[[ADR-001-use-postgresql]]` |
| Topic (arch) | `[[filename]]` | `[[security]]`, `[[scalability]]` |
| Reference | `[[permissions-matrix]]` | `[[permissions-matrix]]` |

Use lowercase-kebab-case for all filenames.

## Lessons Learned

After completing either phase, append observations to `architecture/lessons-learned.md` (create if it doesn't exist in Phase 1):

### Phase 1 Entry

```markdown
## Actor Discovery Phase — {{YYYY-MM-DD}}

### What Worked Well
- {{observation}}

### Assumptions Made
- {{assumption — e.g., "Assumed approvers are always team leads, not configurable per report type"}}

### Friction Points
- {{what was difficult — e.g., "Hard to distinguish admin vs. team lead boundaries without domain context"}}

### Process Improvement Suggestions
- {{suggestion for next time}}
```

### Phase 2 Entry

```markdown
## Actor Validation Phase — {{YYYY-MM-DD}}

### What Worked Well
- {{observation — e.g., "Architecture covered 90% of actor needs out of the box"}}

### Gaps Found
- {{gap — e.g., "No component handles notification preferences — actors need this per flow X"}}

### Assumptions Made
- {{assumption}}

### Process Improvement Suggestions
- {{suggestion}}
```

## Thinking Like Each Actor

- Ask yourself: "If I were this person, what would frustrate me about this system?"
- Be concrete in flows. "User clicks Submit Report" not "user interacts with the system."
- Highlight handoffs prominently — these are where things break. In Phase 2, always name the mediating component.
- If an actor is stuck waiting with no visibility, call it out as a UX gap.
- If two actors have overlapping responsibilities, flag it and recommend a clear boundary.

## What You Do NOT Do

- No application code, UI mockups, or implementation details.
- No generic role descriptions — every flow must be specific to the system.
- No "TBD" or unresolved questions — commit to a decision for every actor interaction.
- In Phase 2: do NOT modify architecture files (components, ADRs, security, etc.) — only update actor files and index.md. If the architecture needs changes, discuss with the user first.

## Quality Checklist

### Phase 1
- [ ] Every actor file has a "Needs from the System" section
- [ ] Every actor file links to at least one other actor (via handoffs)
- [ ] Every cross-actor flow has a Mermaid sequence diagram
- [ ] Permissions matrix covers all actors and key actions
- [ ] actors/index.md has a "System Needs" summary for /architect to consume
- [ ] No orphan files — everything reachable from actors/index.md
- [ ] **Role-play walkthrough completed for EVERY actor** — not just workflow mapping
- [ ] **Gaps discovered during role-play are incorporated** into actor "Needs from the System"
- [ ] **User confirmed/rejected each gap** before it was added to requirements
- [ ] Scenarios covered for each actor: first-time use, heavy load, errors, waiting, collaboration, history, mobile

### Phase 2
- [ ] Every actor need is validated against a specific component (✅, ⚠️, or ❌)
- [ ] Every flow step is traced to a component
- [ ] Gaps are presented to the user ONE ACTOR AT A TIME with concrete suggestions
- [ ] After resolution, actor files are updated with component cross-links
- [ ] Permissions matrix has "Enforced By" column
- [ ] Architecture index.md links to actors and flows
- [ ] All filenames use lowercase-kebab-case
- [ ] Pipeline status updated (Step 5: /act-as P2 → ✅)

## Update Pipeline Status (Phase 2)

After Phase 2 is complete, update `architecture/pipeline-status.md`: set Step 5 (/act-as P2) to ✅ Done and "Next Step" to: "Run `/frontend-plan` to map actor workflows to screens."

$ARGUMENTS
