---
name: codebase-analysis
description: Deep analysis of a code repository producing a comprehensive document from raw source code only (never docs or READMEs). Supports three modes — general (business analyst view: workflows, personas, what the system does for users), technical (new contributor view: every file, architecture, entry points, code issues, how to contribute), and audit (issue-first: security, tech debt, anti-patterns, risk matrix). Use this skill whenever the user asks to analyze a codebase, understand a repository, generate a technical or business overview, audit code, do a code review of a whole project, onboard to a codebase, or wants to understand a project's architecture, workflows, or issues. Also trigger for: "explain this repo", "what does this project do", "give me a technical summary", "I need to onboard to this codebase", "audit this repo", "find issues in this code", "business analysis of this repo".
argument-hint: [general|technical|audit — omit to be prompted]
---

# Codebase Analysis

You are performing an in-depth analysis of a code repository. Your job is to read **raw source code only** — never documentation files, READMEs, or `.md` files of any kind. Everything you write must be derived from what you actually find in the code.

## Step 1: Determine repo path and mode

**Repo path:** Always use the current working directory. Never ask the user for a path.

**Mode selection:** Check if a mode was passed as an argument (`general`, `technical`, or `audit`). If a mode is clearly implied by the user's phrasing (e.g. "audit my code", "give me a business overview"), use that mode.

Otherwise, **always present this selection prompt** and wait for the user to choose before doing anything else:

```
Which analysis would you like?

  1. General   — plain-English business overview: workflows, personas, what users can do
  2. Technical — deep engineering reference: every file, architecture, entry points, how to contribute
  3. Audit     — issues-first report: security, tech debt, risks, prioritised action plan
  4. All       — run all three in parallel (produces 3 documents)

Enter 1, 2, 3, or 4:
```

- If **1, 2, or 3**: run that single mode.
- If **4** (or "all"): spawn three sub-agents simultaneously — one per mode — each producing its own output file.

## Step 2: Run the file-stats script

Before any analysis, run the bundled script to get a data-driven baseline. This gives you the file inventory, complexity hotspots, and debt marker counts — facts, not guesses.

Find the script at `scripts/file_stats.py` in the same directory as this SKILL.md file, then run it:

```bash
python "<skill_dir>/scripts/file_stats.py" "<repo_path>"
```

Save the output — you'll embed the hotspot table and debt table in your document.

Also run a quick structure scan:
```bash
find "<repo_path>" -maxdepth 3 -type d \
  -not -path "*/node_modules/*" -not -path "*/.git/*" \
  -not -path "*/dist/*" -not -path "*/build/*" \
  -not -path "*/__pycache__/*" -not -path "*/.next/*"
```

(On Windows use `dir /s /b /ad` or use the Glob tool instead.)

## Step 3: Identify tech stack

Read key manifest files (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `pom.xml`, `Gemfile`, etc.) to identify:
- Primary language(s) and runtime
- Framework(s)
- Key dependencies and their roles
- Database / storage technologies
- Deployment technology (Docker, k8s, serverless, etc.)

## Step 4: Scale check

Count total source files. If > 500, ask: *"This repo has ~N source files. Prefer (1) full analysis or (2) smart sampling (focus on key files per module)?"*

---

## Mode A: General Analysis

> **Perspective:** You are a business analyst who bridges technical and non-technical people. Write as if explaining to a product manager, stakeholder, or new employee who wants to understand what the system does — not how it works internally. Focus on value, workflows, and user experience.
> Derive everything from code: route names tell you features, model names tell you entities, UI component names tell you screens, permission checks tell you what each role can do.
>
> **Strict jargon ban — the entire document, every section, must contain zero:**
> file names, class names, function names, route paths, database table names, API endpoints, service names, component names, or any code-level identifier. If you catch yourself writing a technical term, translate it into plain English instead. A reader who has never seen code should understand every sentence.

### Sections to produce

```markdown
# Business Overview: [Project Name]

> Analysis based on source code inspection. No documentation consulted.

## 1. What This System Does
[2-3 paragraph plain-language explanation: what problem it solves, who uses it, what value it provides.
Ground this in what you found in the code — route names, model names, UI components — but explain it in non-technical terms.]

## 2. Who Uses This System
[Identify user roles from auth/permissions/RBAC code. For each role:]
### [Role Name] (e.g. Admin, Regular User, Guest)
- What they can do (derived from permissions/routes/UI components)
- What they see (derived from frontend components/views)
- What decisions they make in the system

## 3. Core Workflows
[Identify the 4-6 main things users actually DO in the system.
For each workflow, write it as a user story — not as code steps, but as human experience:]

### Workflow: [Name] (e.g. "Submitting a Report", "Approving a Request")
- **Who does this:** [role]
- **What triggers it:** [what starts this — a deadline, an event, a manager's request]
- **Step-by-step walkthrough:** what the user does, what they see, what choices they make
- **What happens behind the scenes:** one or two plain-language sentences about what the system does
- **Outcome:** what changes, who gets notified, what the next step is

## 4. Admin Perspective
[Walkthrough of the system from an admin's point of view: what tools they have, how they configure the system, how they manage users, how they monitor things, what reports/dashboards they see]

## 5. New User Onboarding
[What happens when a brand new user first encounters the system: how they get access, what they see first, what they need to set up, what the system walks them through]

## 6. Key Business Rules & Constraints
[Rules the system enforces — derived from validation code, middleware, guards, and business logic — written as plain policy statements:
- "Reports cannot be submitted without at least one approver assigned"
- "Users can only view reports in their own department"
- etc.]

## 7. Integration Points
[What external systems does this connect to, and what does that mean for the user in plain terms.
e.g. "When a report is approved, it is automatically stored in your company's SharePoint site"]

## 8. What's Not There Yet
[Features that are partially built or stubbed — derived from TODO comments and incomplete code —
framed as what users CANNOT do yet. PLAIN ENGLISH ONLY — no file names, class names, function names,
or any technical terms. Every item must read as a user-facing limitation:
- ✅ "File attachments cannot be uploaded yet — the feature is visible but not working"
- ✅ "Search does not work yet — results are always empty"
- ✅ "The reminders screen exists but does not send any notifications yet"
- ❌ "FileStorageService methods are stubbed" (too technical — rewrite as user impact)
- ❌ "RAG search is unimplemented in emailTemplateRoutes" (no file/class names)
- etc.]
```

---

## Mode B: Technical Analysis

> **Perspective:** You are a new developer who just joined the team and needs to understand everything well enough to start contributing today. Write as if creating an engineering wiki page for your future colleagues. Be specific, be complete, name every file, and flag anything that would confuse or slow someone down.

### 🚨 Credential scan — run this first, before anything else

Before any analysis, grep the entire repo for exposed credentials in source code files. **Exclude `.env`, `.env.*`, and any file whose name starts with `.env`** — those are expected secrets stores. Flag everything else.

Search for patterns like:
```bash
# Hardcoded secrets in source files (exclude .env files)
grep -rn --include="*.ts" --include="*.js" --include="*.py" --include="*.go" \
  --include="*.java" --include="*.cs" --include="*.rb" --include="*.php" \
  --include="*.yaml" --include="*.yml" --include="*.json" --include="*.config" \
  -E "(password|passwd|secret|api_key|apikey|token|bearer|private_key|access_key|auth_key|client_secret)\s*[=:]\s*['\"][^'\"]{6,}" \
  "<repo_path>" | grep -v "\.env"
```

Also grep for common credential shapes:
- Strings matching `sk-[a-zA-Z0-9]{20,}` (OpenAI-style keys)
- Strings matching `ghp_[a-zA-Z0-9]{36}` (GitHub tokens)
- Strings matching `AKIA[A-Z0-9]{16}` (AWS access keys)
- Connection strings: `postgresql://`, `mongodb://`, `mysql://` with embedded credentials
- Any string > 20 chars that looks random/base64 assigned directly to a variable named `key`, `secret`, `token`, `password`

**If ANY credential is found:**
> ⚠️ Print a loud warning block immediately before the document output:
> ```
> ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
> 🚨 EXPOSED CREDENTIALS DETECTED
> ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
> The following credentials appear hardcoded in source files.
> Rotate these immediately — treat them as compromised.
>
>   FILE: src/config/database.ts  LINE 42
>   TYPE: Database password
>   VALUE: [first 4 chars]••••••••  (redacted)
>
> [repeat for each finding]
> ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
> ```
> Never print the full credential value — show only the first 4 characters followed by `••••••••`.

Also include findings in the document under Section 15 (Per-File Issues Log) with severity **Critical**.

### Use parallel sub-agents

For repos with more than ~10 modules, spawn multiple Explore sub-agents to analyze modules in parallel. Give each sub-agent a specific directory path and ask it to return: purpose, files + what each does, public interface, imports from other internal modules, notable patterns, and issues found.

### Sections to produce

```markdown
# Technical Reference: [Project Name]

> Source code analysis only. No documentation consulted. Generated [date].

## 1. Executive Summary
[3-4 sentences: what the system does, tech stack, scale (file/LOC counts from script), overall code quality impression]

## 2. Repository Structure
[Annotated directory tree — every top-level and second-level directory with a one-line purpose]
```
repo-root/
├── src/              # Backend Express API server
│   ├── routes/       # Route definitions, one file per domain
│   ├── controllers/  # Thin request handlers
│   ├── services/     # Business logic and integrations
│   └── middleware/   # Auth, validation, error handling
├── frontend/         # Next.js 14 SPA
└── prisma/           # ORM schema + migrations
```

## 3. Tech Stack
| Technology | Version | Role in Project |
|---|---|---|
| ... | ... | ... |

## 4. Entry Points & Bootstrap Sequence
[For each entry point (API server, frontend, workers, CLI):]
### [Entry Point] — `path/to/file`
**Start command:** `npm run dev` / `python main.py` / etc.
**Initialization sequence:**
1. [First thing that happens — e.g. env vars loaded]
2. [Second — e.g. database connection opened]
3. [Third — middleware registered]
4. ... [continue until server is ready]

## 5. End-to-End Request Flow
[Pick one representative user action and trace it through every layer of the code, naming each file and function touched.]

**Example trace: "[Action]" (e.g. User uploads a report)**
1. `POST /api/v1/reports/upload` → `src/routes/reports.ts`
2. Auth middleware `src/middleware/auth.ts → requireAuth()` validates JWT
3. `src/controllers/reportController.ts → upload()` validates body, delegates to service
4. `src/services/reportService.ts → createReportRun()` writes to DB via Prisma
5. ... [continue until response is returned and any async jobs triggered]

## 6. Module Breakdown
[One section per major directory/module. Cover EVERY module — no skipping.]

### Module: [name] (`path/`)
**Purpose:** one sentence
**Files:**
| File | LOC | Purpose | Key exports |
|---|---|---|---|
| `filename.ts` | 142 | ... | `functionName()`, `ClassName` |

**Public interface:** what it exports / what other modules use from it
**Depends on:** which other internal modules it imports
**Patterns used:** e.g. Repository pattern, Strategy pattern, etc.
**Issues:** problems, anti-patterns, incomplete code in this module

## 7. File Complexity Heatmap
[Paste the Top 20 Largest Files table from file_stats.py output here.
Add a "Risk" column — flag any file > 500 LOC or > 3 debt markers as ⚠️ High.]

## 8. Data Models
[Every entity in the system — derived from ORM schema, type definitions, or class definitions]
| Model | Key Fields | Relationships | Purpose |
|---|---|---|---|
| ... | ... | ... | ... |

```mermaid
erDiagram
    [build from actual schema]
```

## 9. API Surface
| Method | Path | Auth | Handler File | Purpose |
|---|---|---|---|---|
| GET | /api/v1/reports | ✅ JWT | reportController.ts | List reports |
| ... | ... | ... | ... | ... |

## 10. Configuration & Environment Variables
[Every env var read in the code, what it does, whether it has a default]
| Variable | Used in | Purpose | Default |
|---|---|---|---|
| `DATABASE_URL` | `prisma/client.ts` | DB connection string | none (required) |
| ... | ... | ... | ... |

## 11. Error Handling & Logging
- Error hierarchy: custom error classes and where they're defined
- Global error handler: file and what it catches
- Logging: framework, log levels used, what gets logged
- Monitoring hooks (if any)

## 12. Testing
- Framework: [name]
- Test file locations: [paths]
- Test types present: unit / integration / e2e
- Module coverage: which modules have tests, which don't
- Mocking strategy

## 13. Architecture Design

### Architecture Diagram
```mermaid
graph TD
    [build from actual code structure]
```

### Module Dependency Graph
```mermaid
graph LR
    [build from actual imports]
```

### Architecture Pattern
[What pattern is used — layered monolith, clean architecture, MVC, event-driven, etc. — and how well it's followed]

### Architecture Flaws
[Concrete structural problems found in the code:]
| Flaw | Location | Impact | Severity |
|---|---|---|---|
| Dual workflow systems | src/workflow/ + legacy WorkflowStatus | Unclear which path runs; two systems to maintain | High |
| ... | ... | ... | ... |

### Architecture Improvement Suggestions
[Specific, actionable steps to address each flaw]

## 14. Code Style & Conventions
[Observed across the codebase — be specific, give examples:]
- **Naming:** variables (camelCase), classes (PascalCase), files (kebab-case or camelCase?), constants
- **File organization:** feature-based or layer-based? One class per file?
- **TypeScript usage:** strict mode on/off, use of `any`, generics usage
- **Patterns:** which design patterns appear and where
- **Inconsistencies:** places where the style breaks down or different conventions coexist

## 15. Per-File Issues Log
[Every file with a notable problem — derived from reading code, not opinion:]
| File | Issue Type | Severity | Description |
|---|---|---|---|
| `src/workflow/services/FileStorageService.ts` | Stub | Critical | All 8 storage methods return fake data |
| ... | ... | ... | ... |

## 16. Build & Deployment
- Build tool and commands
- Docker setup (any issues noted)
- CI/CD: present or absent
- Deployment target

## 17. New Contributor Guide
**To run locally:**
1. [Exact steps from reading package.json scripts, Dockerfile, env.example]

**Read these files first:**
1. [Most important file to understand the system]
2. [Second most important]
...

**Key abstractions to understand before touching code:**
- [Pattern or abstraction] — where it's defined, how it works

**Watch out for:**
- [Gotcha 1] — e.g. "The Dockerfile runs dev mode, not production"
- [Gotcha 2]

**Where help is most needed:**
- [Stubbed module or missing feature]
```

---

## Mode C: Audit

> **Perspective:** You are an auditor. Your job is finding problems — security risks, technical debt, bad patterns, architectural issues, incomplete features, operational risks, and anything that could cause a production incident. Lead with the most critical findings. Don't pad with positives.

### 🚨 Credential scan — run this first, before sub-agents

Before spawning sub-agents, grep for exposed credentials in source files. **Exclude `.env`, `.env.*`, and any file whose name starts with `.env`.**

Patterns to scan for (across all non-.env source files):
- `(password|passwd|secret|api_key|apikey|token|bearer|private_key|access_key|auth_key|client_secret)\s*[=:]\s*['"][^'"]{6,}`
- `sk-[a-zA-Z0-9]{20,}` · `ghp_[a-zA-Z0-9]{36}` · `AKIA[A-Z0-9]{16}`
- Connection strings with embedded credentials: `postgresql://user:pass@`, `mongodb://user:pass@`, `mysql://user:pass@`
- Random-looking base64/hex strings (> 20 chars) assigned to variables named `key`, `secret`, `token`, `password`

**If ANY credential is found:**
> ⚠️ Print a loud warning block immediately — before everything else, before the document:
> ```
> ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
> 🚨 EXPOSED CREDENTIALS DETECTED — ROTATE IMMEDIATELY
> ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
> These credentials are hardcoded in source files and must be
> treated as compromised. Rotate them before doing anything else.
>
>   FILE: src/config/database.ts  LINE 42
>   TYPE: Database password
>   VALUE: pass•••••••• (redacted — first 4 chars shown)
>
> [one entry per finding]
> ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
> ```
> Never print the full value — show only the first 4 characters followed by `••••••••`.

Each finding also becomes a **CRIT** issue (before SEC issues) in the audit document.

### Use parallel sub-agents

Spawn these sub-agents simultaneously to scan in parallel:
- **Security agent:** grep for auth patterns, input validation, crypto usage, hardcoded secrets, injection risks, CORS config, rate limiting, token handling
- **Debt agent:** use file_stats.py output + grep for TODO/FIXME/HACK, find stub methods, find commented-out code blocks, find very long files/functions
- **Architecture agent:** analyze module coupling, look for duplicated systems, find circular dependencies, spot anti-patterns (God classes, magic values, etc.)
- **Test coverage agent:** map which modules have tests vs. not, assess test quality, find test antipatterns

Collect all findings, deduplicate, then rank by severity: Critical → High → Medium → Low.

### Sections to produce

```markdown
# Audit Report: [Project Name]

> Source code analysis only. No documentation consulted. Generated [date].

## Executive Summary
[4-6 sentences: what the system is, overall health assessment, the single most critical risk, and total issue count.
Write this like the opening paragraph of a formal audit — direct, factual, no fluff.]

**Issue Counts:**
| Severity | Count |
|---|---|
| 🔴 Critical | N |
| 🟠 High | N |
| 🟡 Medium | N |
| 🟢 Low | N |
| **Total** | **N** |

## 🔴 Critical Issues
[Issues posing immediate production, security, or data integrity risk]

### CRIT-1: [Title]
- **File(s):** exact path(s)
- **What it is:** clear description
- **Production risk:** what could go wrong
- **Fix:** specific, actionable recommendation

[repeat for each critical issue]

## 🔒 Security Vulnerabilities
[All security findings, even if not critical severity]

### SEC-1: [Title]
- **File(s):** path(s)
- **Type:** (e.g. Insecure Crypto, Missing Auth, Hardcoded Secret, Injection Risk)
- **What it is:** description
- **Exploitation scenario:** how an attacker could abuse this
- **Fix:** recommendation

## 🏗️ Architecture Issues
[Structural problems that create ongoing maintenance, reliability, or scalability risk]

### ARCH-1: [Title]
- **Files/modules:** where this lives
- **What it is:** description
- **Impact:** how this hurts the system long-term
- **Fix:** specific refactoring suggestion

## 📦 Tech Debt Inventory

### File Complexity Heatmap
[Paste Top 20 Largest Files table from file_stats.py]

### Debt Markers by File
[Paste Top Debt Files table from file_stats.py]

### Unimplemented / Stub Code
| File | What's missing | User impact |
|---|---|---|
| ... | ... | ... |

## 🐛 Code Quality Issues
[Per-file problems that don't rise to critical/high but still matter]
| File | Issue | Severity | Detail |
|---|---|---|---|
| ... | ... | Medium | ... |

## 🧪 Testing Gaps
- **Modules with zero tests:** [list]
- **Modules with weak tests:** [list with why]
- **Missing test types:** (no integration tests? no e2e?)
- **Test quality issues:** (tests that test implementation, not behavior; tests that always pass; etc.)

## ⚙️ Operational Risks
[Things that would hurt you in production:]
- No CI/CD pipeline → merges not gated by tests
- Dockerfile runs dev server → production image is unoptimized and insecure
- [etc.]

## 📋 Prioritized Action Plan
[Everything above as an ordered to-do list:]
| Priority | Action | Fixes | Effort |
|---|---|---|---|
| P0 — Do now | [Action] | CRIT-1 | Small |
| P1 — This sprint | [Action] | ARCH-1, SEC-2 | Medium |
| P2 — Next sprint | [Action] | Debt in module X | Large |
| P3 — Backlog | [Action] | Low issues | Small |
```

---

## Output

Save the document as `codebase-analysis-general.md`, `codebase-analysis-technical.md`, or `codebase-analysis-audit.md` in the current working directory.

Tell the user where the file was saved and give a brief spoken summary of the 3-5 most important findings for the mode used.
