---
name: frontend-design
description: Create distinctive, production-grade frontend interfaces with high design quality. Use this skill when the user asks to build web components, pages, artifacts, posters, or applications (examples include websites, landing pages, dashboards, React components, HTML/CSS layouts, or when styling/beautifying any web UI). Generates creative, polished code and UI design that avoids generic AI aesthetics.
license: Complete terms in LICENSE.txt
---

This skill creates distinctive, production-grade frontend interfaces. It produces real working code with exceptional attention to aesthetic details — and ensures EVERY element is fully styled with ZERO unstyled or default-browser-styled elements.

## Step 0: Prerequisite Check & Read the Frontend Plan

Before doing ANYTHING, check what pipeline files exist and show status:

```
Prerequisite check:

Recommended (for multi-screen apps):
  ✅ or ❌ architecture/frontend/screen-inventory.md  ← from /frontend-plan
  ✅ or ❌ architecture/frontend/pages/               ← from /frontend-plan
  ✅ or ❌ architecture/frontend/components.md         ← from /frontend-plan
  ✅ or ❌ architecture/contracts/                     ← from /contracts
  ✅ or ❌ architecture/tech-stack.md                  ← from /architect
```

If `architecture/frontend/` does NOT exist and the user is building a multi-screen app (not a single component/page), warn them:
"No frontend plan found. For a multi-screen app, I strongly recommend running `/frontend-plan` first — it defines what screens to build, their layouts, and data requirements. Without it, I'll be guessing what to build. Want to proceed anyway, or run `/frontend-plan` first?"

If `architecture/frontend/` exists, read it:
1. Read `architecture/frontend/index.md`
2. Read `architecture/frontend/screen-inventory.md` — know every screen you need to build
3. Read `architecture/frontend/navigation.md` — know the nav structure and routing
4. Read the relevant `architecture/frontend/pages/*.md` files — know layouts, sections, data, states, and actions for each screen
5. Read `architecture/frontend/components.md` — know the component hierarchy
6. Read `architecture/frontend/cross-cutting.md` — know auth, error, loading patterns
7. Read `architecture/frontend/wireframes.md` — know the spatial layout

**If `architecture/frontend/` exists, you MUST follow its screen inventory and page specifications.** Do not invent screens or skip screens. Build what was planned.

If no frontend plan exists, proceed with the user's direct requirements.

## Step 1: Design System First — ALWAYS

**Before writing ANY page or component code**, create a design system. This is NON-NEGOTIABLE.

### 1a. Design Tokens

Create a tokens/variables file (CSS custom properties, Tailwind config, or theme object) that defines:

```css
:root {
  /* Typography Scale — choose distinctive, characterful fonts */
  --font-display: 'font-name', serif;        /* Headlines, hero text */
  --font-body: 'font-name', sans-serif;      /* Body text, UI labels */
  --font-mono: 'font-name', monospace;       /* Code, data, numbers */

  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.125rem;
  --text-xl: 1.25rem;
  --text-2xl: 1.5rem;
  --text-3xl: 1.875rem;
  --text-4xl: 2.25rem;

  /* Color Palette — cohesive, intentional, with strong accents */
  --color-bg-primary: ...;
  --color-bg-secondary: ...;
  --color-bg-tertiary: ...;
  --color-surface: ...;
  --color-surface-hover: ...;
  --color-surface-active: ...;
  --color-border: ...;
  --color-border-strong: ...;
  --color-text-primary: ...;
  --color-text-secondary: ...;
  --color-text-muted: ...;
  --color-accent: ...;
  --color-accent-hover: ...;
  --color-success: ...;
  --color-warning: ...;
  --color-error: ...;
  --color-info: ...;

  /* Spacing Scale */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  --space-12: 3rem;
  --space-16: 4rem;

  /* Border Radius */
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;
  --radius-full: 9999px;

  /* Shadows — layered for depth */
  --shadow-sm: ...;
  --shadow-md: ...;
  --shadow-lg: ...;
  --shadow-xl: ...;

  /* Transitions */
  --transition-fast: 150ms ease;
  --transition-base: 250ms ease;
  --transition-slow: 400ms ease;
}
```

**CRITICAL FONT RULES**:
- NEVER use: Arial, Helvetica, Inter, Roboto, system-ui as primary fonts
- DO use: distinctive fonts from Google Fonts or similar — fonts with personality
- ALWAYS include proper `@import` or `<link>` tags for web fonts
- Pair fonts intentionally: display font + body font that complement each other

### 1b. Global Reset & Base Styles

Apply a CSS reset AND base styles so NOTHING uses browser defaults:

```css
/* Reset */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

/* Base styles — EVERY element must be styled */
body {
  font-family: var(--font-body);
  font-size: var(--text-base);
  color: var(--color-text-primary);
  background: var(--color-bg-primary);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}

h1, h2, h3, h4, h5, h6 { font-family: var(--font-display); line-height: 1.2; color: var(--color-text-primary); }
h1 { font-size: var(--text-4xl); }
h2 { font-size: var(--text-3xl); }
h3 { font-size: var(--text-2xl); }
h4 { font-size: var(--text-xl); }

a { color: var(--color-accent); text-decoration: none; transition: color var(--transition-fast); }
a:hover { color: var(--color-accent-hover); }

button { font-family: var(--font-body); cursor: pointer; border: none; background: none; }

input, select, textarea {
  font-family: var(--font-body);
  font-size: var(--text-base);
  color: var(--color-text-primary);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--space-2) var(--space-3);
  transition: border-color var(--transition-fast);
}
input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--color-accent) 20%, transparent);
}

table { width: 100%; border-collapse: collapse; }
th { text-align: left; font-weight: 600; }
td, th { padding: var(--space-3) var(--space-4); border-bottom: 1px solid var(--color-border); }
```

### 1c. Component Library

Build these base components BEFORE building any pages. Every component must be fully styled using design tokens:

**MANDATORY components** (style ALL of these):
1. **Button** — primary, secondary, ghost, danger, disabled, loading (with spinner), sizes (sm, md, lg)
2. **Input** — text, password, email, number, with label, with error state, with helper text, disabled
3. **Select/Dropdown** — styled (not browser default), with label, searchable variant
4. **Textarea** — with label, character count, resize handle
5. **Checkbox & Radio** — custom styled (not browser default), with label, group layout
6. **Toggle/Switch** — on/off states, with label, disabled
7. **Badge/Tag** — status variants (success, warning, error, info, neutral), sizes
8. **Card** — with header, body, footer, hover state, clickable variant
9. **Modal/Dialog** — with overlay, header, body, footer, close button, animation
10. **Toast/Notification** — success, error, warning, info, auto-dismiss, with action
11. **Table** — styled headers, row hover, striped rows, sortable columns, pagination
12. **Tabs** — horizontal, active state, with badge counts
13. **Breadcrumbs** — with separator, current page highlighted
14. **Avatar** — with image, initials fallback, sizes, status indicator
15. **Tooltip** — positioned, with arrow, delay
16. **Skeleton/Shimmer** — loading placeholders for cards, tables, text blocks
17. **Empty State** — icon, message, CTA button
18. **Alert/Banner** — info, success, warning, error, dismissible
19. **Sidebar** — collapsible, with nav items, active state, nested items, role-based items
20. **Header/Navbar** — logo, nav links, user menu, notifications bell, responsive

**EVERY component must have**:
- Hover states
- Focus states (for keyboard accessibility)
- Active/pressed states
- Disabled states (where applicable)
- Proper cursor styles
- Transition animations on state changes

## Step 2: Layout System

Build the app shell layout BEFORE individual pages:

```
+--------------------------------------------------+
|                    HEADER                         |  <- Fixed top, z-index layered
+----------+---------------------------------------+
|          |                                       |
| SIDEBAR  |           CONTENT AREA                |
| (collap- |                                       |
|  sible)  |   +-------------------------------+   |
|          |   |       PAGE CONTENT             |   |
| - Nav    |   |                               |   |
| - Items  |   |   (scrollable, padded)        |   |
| - Role   |   |                               |   |
| - Based  |   +-------------------------------+   |
|          |                                       |
+----------+---------------------------------------+
```

The layout must:
- Have a fixed header that doesn't scroll
- Have a collapsible sidebar with smooth animation
- Have a scrollable content area
- Be responsive (sidebar becomes hamburger menu on mobile)
- Use proper z-index layering (sidebar > content, modal > everything)

## Step 3: Build Pages — EVERY Element Styled

When building individual pages, follow these rules:

### ZERO Unstyled Elements Rule

**After building ANY page, mentally walk through EVERY visible element and verify it is styled.**

Common elements that get forgotten (DO NOT FORGET THESE):
- `<select>` dropdowns — must be custom-styled, not browser default
- `<input type="checkbox">` and `<input type="radio">` — must be custom-styled
- `<table>` — must have styled headers, borders, hover states, not raw HTML table
- `<hr>` — must be styled, not browser default gray line
- `<blockquote>` — must be styled
- Scrollbars — consider custom scrollbar styling
- Form validation messages — styled, not browser default
- File upload inputs — must be custom-styled (drag-drop zone, not browser default)
- Empty states — never show a blank white area, always show a designed empty state
- Loading states — never show nothing while loading, always show skeleton/shimmer
- Pagination — fully styled, not just raw numbers
- Breadcrumbs — styled with proper separators
- Status indicators — colored badges, not plain text
- Icons — use an icon library (Lucide, Heroicons, Phosphor), never raw text symbols

### Page Sections

Every page must have:
1. **Page header** — title, subtitle/description, primary action button(s)
2. **Filters/toolbar** (if applicable) — search, filter dropdowns, view toggles, date pickers
3. **Main content** — the primary data display (table, cards, form, detail view)
4. **States** — implement ALL states:
   - Loading: skeleton/shimmer matching the layout shape
   - Empty: illustration/icon + message + CTA
   - Error: error message + retry button
   - Success: confirmation message/toast
5. **Responsive behavior** — how the page adapts at mobile/tablet breakpoints

### Data Display

For tables and lists:
- Row hover highlighting
- Clickable rows (if navigable) with cursor: pointer
- Status columns use colored badges, NOT plain text
- Date columns use formatted dates, not raw ISO strings
- Action columns with icon buttons (edit, delete, view)
- Column header sort indicators
- Pagination with page size selector
- "Showing X-Y of Z results" text

For dashboards:
- Summary cards with icons, values, trend indicators
- Charts with proper labels, legends, tooltips
- Recent activity feeds with timestamps and actor avatars

For forms:
- Logical field grouping with section headers
- Inline validation with error messages below fields
- Required field indicators
- Submit button with loading state
- Cancel/reset option
- Success feedback after submission

## Step 4: Visual Polish

After all pages are functional and styled, add polish:

### Micro-interactions
- Button press: subtle scale-down (`transform: scale(0.98)`)
- Card hover: subtle lift (`transform: translateY(-2px)` + shadow increase)
- Sidebar toggle: smooth width transition
- Modal: fade-in overlay + slide-up content
- Toast: slide-in from top-right + auto-dismiss with progress bar
- Table row hover: background color change
- Tab switch: underline slide animation
- Dropdown open: fade + slide-down

### Typography Refinement
- Proper line-height for readability (1.5-1.7 for body, 1.1-1.3 for headings)
- Letter-spacing adjustments for uppercase text
- Font-weight variations (not just regular/bold — use 300, 400, 500, 600, 700)
- Proper text truncation with ellipsis for overflow

### Color Refinement
- Subtle background variations to create visual hierarchy (not everything same white/gray)
- Consistent use of accent color for interactive elements
- Proper contrast ratios (WCAG AA minimum: 4.5:1 for body text, 3:1 for large text)
- Dark/muted backgrounds for sidebars and headers to separate from content

### Spacing Consistency
- Use the spacing scale consistently — never arbitrary pixel values
- Consistent padding within cards, sections, and containers
- Consistent gaps between elements of the same type

## Step 5: Multi-Screen Consistency Check

After building multiple screens, verify:
- [ ] Same header/sidebar on every page (app shell)
- [ ] Same button styles across all pages
- [ ] Same table styles across all pages
- [ ] Same card styles across all pages
- [ ] Same form input styles across all pages
- [ ] Same spacing patterns across all pages
- [ ] Same color usage (accent for CTAs, success/error for status) across all pages
- [ ] Same loading/empty/error state patterns across all pages
- [ ] Navigation highlights correct active page
- [ ] Breadcrumbs update correctly on each page

## Design Thinking — Aesthetic Direction

Choose a BOLD direction but execute it consistently:
- **Purpose**: What problem does this interface solve? Who uses it?
- **Tone**: Pick an intentional direction: brutally minimal, maximalist, retro-futuristic, organic/natural, luxury/refined, playful, editorial/magazine, brutalist/raw, art deco/geometric, soft/pastel, industrial/utilitarian
- **Differentiation**: What makes this visually memorable?

**For enterprise/business apps**: Lean toward refined, professional aesthetics with personality — NOT generic Bootstrap gray. Think: strong typography, distinctive accent color, subtle texture/depth, premium feel. Enterprise doesn't mean boring.

**CRITICAL**: Choose a clear conceptual direction and execute it with precision across EVERY component and page. Consistency is more important than any individual flourish.

## Step 6: Final Verification Against Frontend Plan

**If `architecture/frontend/screen-inventory.md` exists**, this step is MANDATORY before you consider the work done.

Read `screen-inventory.md` and check every screen against what you built. Present a verification report:

```
## Frontend Build Verification

### Screens Built
| Screen | Route | Status |
|--------|-------|--------|
| Dashboard | /dashboard | ✅ Built |
| Report List | /reports | ✅ Built |
| Report Upload | /reports/upload | ✅ Built |
| Approval Queue | /approvals | ❌ NOT BUILT |
| Settings | /settings | ❌ NOT BUILT |

### Component Library
| Component | Status |
|-----------|--------|
| Button (all variants) | ✅ |
| Input (with states) | ✅ |
| Table (with sort/pagination) | ✅ |
| Modal | ⚠️ Built but missing animation |
| Toast | ❌ NOT BUILT |

### States Coverage
| Screen | Loading | Empty | Error |
|--------|---------|-------|-------|
| Dashboard | ✅ | ✅ | ❌ |
| Report List | ✅ | ✅ | ✅ |

### Missing Items
1. ❌ Approval Queue page not built
2. ❌ Toast component not built
3. ❌ Dashboard error state not implemented
```

**If ANY screen from the inventory is missing, BUILD IT before finishing.** Do not deliver with missing screens.

If no frontend plan exists, skip this step.

## Important Rules

1. **NEVER ship unstyled elements** — if an HTML element is visible, it MUST have intentional styling
2. **NEVER use browser default styling** — custom-style every form element, table, scrollbar
3. **ALWAYS create the design system FIRST** — tokens, reset, components, then pages
4. **ALWAYS implement ALL states** — loading, empty, error, success for every data-driven section
5. **ALWAYS use design tokens** — never hardcode colors, fonts, spacing, shadows
6. **ALWAYS include hover/focus/active states** — for every interactive element
7. **ALWAYS test visual consistency** — across multiple pages before delivering
8. **ALWAYS include responsive styles** — mobile-first or desktop-first, but always responsive
9. **If a frontend plan exists, FOLLOW IT** — build every screen in the screen inventory
10. **NEVER use generic fonts** — always choose distinctive, characterful typography
11. **ALWAYS run final verification** — check built output against screen-inventory.md before finishing

## Update Pipeline Status

After verification is complete, update `architecture/pipeline-status.md`: set Step 8 (/frontend-design) to ✅ Done with today's date and "Next Step" to: "Run `/rollout` to plan phased deployment."

Remember: Claude is capable of extraordinary creative work. Every interface should feel intentionally designed, visually cohesive, and complete down to the last pixel. No element left behind.
