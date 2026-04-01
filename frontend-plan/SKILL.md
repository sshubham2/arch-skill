---
name: frontend-plan
description: Frontend architecture planner that bridges actor workflows to screens, navigation, component hierarchy, and state management. Use after /architect and /act-as P2 validation, before /contracts and /frontend-design. Produces Obsidian-compatible markdown in the architecture vault.
---

This skill bridges the gap between backend architecture and frontend implementation. It reads actor workflows and system components, then produces a complete frontend architecture plan — screen inventory, navigation structure, component hierarchy, state management, and screen-to-API mappings.

## !! INTERACTION MODEL — READ THIS FIRST !!

This is a structured conversation, NOT a monologue. You present work in stages and get user feedback at each stage.

### The flow:
```
Response 1: Present screen inventory (all actors → screens mapping) → STOP, ask for feedback
  (user reviews, adds/removes screens, discusses)
Response N: Present navigation structure + routing → STOP, ask for feedback
  (user reviews, discusses nav choices)
Response N+1: Present page specs ONE ACTOR AT A TIME → STOP per actor
  (user reviews screens for Actor 1, discusses, says "next")
  (user reviews screens for Actor 2, discusses, says "next")
  ...
Response N+K: Present component hierarchy + state plan → STOP, ask for feedback
Response N+K+1: Present screen-to-API mapping → STOP, ask for feedback
Final: Write all files
```

### Rules:
- **Present the screen inventory FIRST** — this is the foundation. Get user buy-in before detailing pages.
- **Page specs are discussed ONE ACTOR AT A TIME** — do not dump all pages at once.
- **When the user questions a screen or layout** — engage deeply, discuss alternatives, don't rush.
- **Only write files AFTER all sections are discussed and confirmed.**

## When This Skill Runs

**Prerequisites**: Check these files/folders exist. If required ones are missing, show the status and stop.

```
⚠️ Prerequisite check:

Required:
  ✅ or ❌ architecture/actors/       ← from /act-as P1 (REQUIRED)
  ✅ or ❌ architecture/components/   ← from /architect (REQUIRED)

Recommended:
  ✅ or ❌ architecture/permissions-matrix.md  ← from /act-as P1
  ✅ or ❌ architecture/tech-stack.md          ← from /architect
  ✅ or ❌ architecture/contracts/             ← from /contracts (optional, can run after)
```

If `architecture/actors/` OR `architecture/components/` are missing, tell the user which skills to run first and STOP. Do not proceed without both.

**Optional but valuable inputs**:
- `architecture/contracts/` — API contracts (if `/contracts` ran first)
- `architecture/permissions-matrix.md` — role-based access
- `architecture/tech-stack.md` — chosen frontend framework

## What to Do

### Phase 1: Discovery (Read the Vault)

Read ALL of these files before doing anything:
1. Every file in `architecture/actors/` — extract every workflow step, decision point, and "Needs from the System" entry
2. Every file in `architecture/components/` — understand what backend services exist
3. `architecture/permissions-matrix.md` — understand role-based access
4. `architecture/tech-stack.md` — understand the chosen frontend stack
5. `architecture/contracts/` (if exists) — understand available API endpoints
6. `architecture/flows/` (if exists) — understand cross-actor flows

### Phase 2: Screen Inventory

For EVERY actor workflow step, ask: **"What screen does this happen on?"**

Create a complete screen inventory by:
1. Walking through each actor's workflow step-by-step
2. Identifying every distinct screen/page/view needed
3. Identifying shared screens (e.g., login is shared across actors)
4. Identifying role-specific views of the same screen (e.g., admin dashboard vs. user dashboard)

Every workflow step MUST map to a screen. If a step has no screen, flag it as a gap.

### Phase 3: Navigation & Routing Architecture

Design the navigation structure:
1. **Primary navigation** — sidebar, top nav, or hybrid; what links appear for each role
2. **Route structure** — URL patterns, nested routes, dynamic segments
3. **Role-based navigation** — what each actor sees in the nav; hidden vs. disabled for unauthorized
4. **Breadcrumb trails** — for deep navigation paths
5. **Entry points** — where each actor lands after login (role-based redirects)

### Phase 4: Page Architecture

For EVERY screen in the inventory, define:
1. **Page purpose** — one sentence: what the user accomplishes here
2. **Actor(s)** — who sees this page
3. **Layout structure** — header, sidebar, content area, panels; describe the spatial arrangement
4. **Key UI sections** — list every distinct section on the page (e.g., filters bar, data table, summary cards, action buttons)
5. **Data requirements** — what data this page needs, from which API endpoints
6. **User actions** — every button, form, toggle, dropdown the user can interact with
7. **State on this page** — loading states, empty states, error states, success states
8. **Transitions** — where the user goes next (links, redirects after actions)

### Phase 5: Component Architecture

Define the frontend component hierarchy:

1. **Layout Components** — app shell, sidebar, header, footer, content wrapper
2. **Page Components** — one per screen (composes sections)
3. **Section Components** — reusable page sections (data tables, form sections, card grids)
4. **UI Components** — atomic building blocks (buttons, inputs, badges, modals, dropdowns, toasts, alerts)
5. **Data Components** — components that fetch and manage data (hooks, providers, context)

For each component category, list:
- Component name
- Props/inputs it accepts
- Where it's used (which pages)
- Whether it's shared or page-specific

### Phase 6: State Management Plan

Define what state exists and where it lives:

1. **Server state** — data from APIs (use React Query/SWR/TanStack Query pattern)
2. **Global app state** — auth, user profile, theme, notifications, role/permissions
3. **Page-local state** — form inputs, filters, sort order, pagination, modal open/close
4. **URL state** — search params, filters in URL, active tab
5. **Derived state** — computed from other state (filtered lists, aggregations)

Specify the state management approach (context, Zustand, Redux, signals, etc.) based on the tech stack.

### Phase 7: Screen-to-API Mapping

Create an explicit mapping table:
- Screen name → API endpoint(s) it calls
- For each endpoint: HTTP method, request params, response shape, caching strategy
- Identify endpoints that don't exist yet (gaps in `/contracts`)
- Identify screens that need WebSocket/real-time updates

### Phase 8: Cross-Cutting Concerns

Document these frontend-wide patterns:
1. **Authentication flow** — login, logout, session expiry, token refresh, protected routes
2. **Authorization UI** — how unauthorized access is handled (redirect? disabled? hidden?)
3. **Error handling** — global error boundary, toast notifications, inline errors, retry patterns
4. **Loading patterns** — skeleton screens, spinners, progressive loading, optimistic updates
5. **Responsive design** — breakpoints, mobile navigation pattern, touch targets
6. **Accessibility** — keyboard navigation, ARIA labels, focus management, screen reader support
7. **Search & filtering** — global search, page-level filters, debounce strategy
8. **Notifications** — in-app notification center, real-time updates, badge counts

## Output Files

Create all files in `architecture/frontend/`:

```
architecture/
  frontend/
    index.md                    # Entry point — links to everything below
    screen-inventory.md         # Complete screen list with actor mapping
    navigation.md               # Nav structure, routing, role-based menus (with Mermaid sitemap)
    pages/
      dashboard.md              # One file per screen
      report-list.md
      report-detail.md
      report-upload.md
      approval-queue.md
      settings.md
      user-management.md
      ...                       # One file per screen identified
    components.md               # Component hierarchy and inventory
    state-management.md         # State architecture
    screen-api-mapping.md       # Screen-to-endpoint mapping table
    cross-cutting.md            # Auth, errors, loading, a11y, responsive
    wireframes.md               # ASCII/text wireframes for key screens
```

### File Format

Every file MUST use Obsidian `[[wikilinks]]` to cross-reference:
- Pages link to → actors, components, contracts
- Components link to → pages where they're used
- Screen-API mapping links to → contracts and component files

### Frontmatter for each file:
```markdown
---
type: frontend-plan
phase: frontend-architecture
---
```

### screen-inventory.md Format:
```markdown
# Screen Inventory

## Actor: [[Report Uploader]]
| Screen | Route | Purpose | Key Actions |
|--------|-------|---------|-------------|
| Dashboard | /dashboard | Overview of uploaded reports | View stats, quick upload |
| Upload Report | /reports/upload | Upload new report | Drag-drop file, fill metadata |
| ...

## Actor: [[Approver]]
| Screen | Route | Purpose | Key Actions |
|--------|-------|---------|-------------|
| Approval Queue | /approvals | Review pending reports | Approve, reject, comment |
| ...

## Shared Screens
| Screen | Route | Actors | Purpose |
|--------|-------|--------|---------|
| Login | /login | All | Authentication |
| Profile | /profile | All | View/edit profile |
| ...
```

### Individual Page File Format (e.g., pages/dashboard.md):
```markdown
# Dashboard

**Route**: `/dashboard`
**Actors**: [[Report Uploader]], [[Admin]]
**Backend**: [[API Gateway]], [[Report Service]]

## Purpose
One sentence about what the user accomplishes here.

## Layout
Describe the spatial arrangement — sidebar, header, content zones.

## Sections
### Summary Cards
- Total reports uploaded (this month)
- Pending approvals
- Recent activity count
- [Data source: GET /api/reports/stats → [[api-gateway-to-report-service]]]

### Recent Reports Table
- Columns: Name, Status, Uploaded Date, Actions
- Sorting: by date (default), by name, by status
- Pagination: 20 per page
- [Data source: GET /api/reports?limit=20&sort=date → [[api-gateway-to-report-service]]]

### Quick Actions
- Upload Report → navigates to [[report-upload]]
- View All Reports → navigates to [[report-list]]

## States
- **Loading**: Skeleton cards + table shimmer
- **Empty**: "No reports yet" with CTA to upload
- **Error**: Toast notification + retry button

## User Actions
| Action | Type | Result |
|--------|------|--------|
| Click "Upload" | Navigation | → [[report-upload]] |
| Click report row | Navigation | → [[report-detail]] |
| Sort column | In-page | Re-sort table |
| ...
```

### wireframes.md Format:
Use ASCII wireframes for key screens:
```
+------------------------------------------+
|  Logo    [Dashboard] [Reports] [Settings] |  <- Top Nav
+--------+---------------------------------+
|        |  [Upload Report]    [Filter v]   |
| SIDE   |---------------------------------|
| BAR    |  +------+ +------+ +------+     |
|        |  |Stats | |Stats | |Stats |     |  <- Summary Cards
| - Dash |  |Card 1| |Card 2| |Card 3|     |
| - Rpts |  +------+ +------+ +------+     |
| - Appv |---------------------------------|
| - Logs |  | Name | Status | Date | Act | |  <- Data Table
| - Sett |  |------|--------|------|-----|  |
|        |  | Rpt1 | Active | 3/28 | ... |  |
|        |  | Rpt2 | Pend.  | 3/27 | ... |  |
+--------+---------------------------------+
```

## Mermaid Diagrams

Include in `navigation.md`:
1. **Site map** — all pages and their connections
2. **Navigation flow per actor** — how each actor moves through the app

Include in `wireframes.md`:
1. **Key user flow diagrams** — critical paths through the app

## Quality Checklist

Before finishing, verify:
- [ ] Every actor workflow step maps to at least one screen
- [ ] Every screen has a defined route
- [ ] Every screen lists its data requirements and API endpoints
- [ ] Every screen defines loading, empty, and error states
- [ ] Navigation covers all screens (no orphan pages)
- [ ] Role-based access is defined for every screen and navigation item
- [ ] Shared components are identified and listed
- [ ] State management approach is defined
- [ ] Cross-cutting concerns are documented

## Update Pipeline Status

After all files are written, update `architecture/pipeline-status.md`: set Step 6 (/frontend-plan) to ✅ Done with today's date and "Next Step" to: "Run `/contracts` to define API contracts (including frontend-facing endpoints)."

## Lessons Learned

Append observations to `architecture/lessons-learned.md` under:
```markdown
## Frontend Planning — {{Date}}

### What Worked Well
### Assumptions Made
### Friction Points
### Process Improvement Suggestions
```
