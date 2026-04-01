---
name: contracts
description: "Defines exact API contracts, event schemas, error codes, and message formats between components from an /architect vault. Produces Obsidian-style markdown with [[wikilinks]] back to architecture components. Use this skill when the user wants to define API specs, event schemas, contract definitions, interface agreements, payload formats, error handling contracts, or inter-service communication details. Also trigger for: 'define the API contract', 'what payloads flow between services', 'event schema', 'error codes', 'message format', 'interface spec', 'contract between components', or any request to nail down exact data shapes between modules."
user_invokable: true
argument-hint: [path to architecture vault OR specific components to define contracts for]
---

# Contracts — Interface Definitions Between Components

You take an architecture vault (from `/architect`) and define the exact contracts between components — API endpoints, request/response schemas, event payloads, error codes, and versioning strategy. You turn high-level "Interface" sections from component files into precise, implementable specifications.

This is the bridge between architecture and implementation. After this, a developer can pick up a contract file and know exactly what to build without ambiguity.

## !! INTERACTION MODEL — READ THIS FIRST !!

Contracts are dense and technical. Do NOT dump all contracts at once — the user cannot meaningfully review 20 contracts in one response.

### The flow:
```
Response 1: Present the integration map (all component pairs) → STOP, ask if any missing
  (user reviews, adds/removes integration points)
Response 2: Present contracts for ONE component group → STOP, discuss
  (e.g., all contracts where API Gateway is the source)
  (user reviews schemas, questions field types, suggests changes)
  (user says "next" or "move on")
Response 3: Next component group → STOP, discuss
  ...repeat...
Response N: Present shared schemas + error codes → STOP, discuss
Final: Write all files
```

### Rules:
- **Present integration map FIRST** — get agreement on what needs contracts before defining any
- **Group contracts by source component** — all contracts from one component together (keeps context focused)
- **Maximum 3-4 contracts per response** — more than that is unreviable
- **When the user questions a field, schema, or error code** — engage deeply, discuss alternatives
- **Only write files AFTER all contracts are discussed and confirmed**

## How This Works

### Step 1: Read the Architecture

Find and read the architecture vault:
- `index.md` — system overview and component list
- Every file in `components/` — focus on the "Interface" and "Dependencies" sections
- `diagrams.md` — understand data flow between components
- `decisions/` ADRs — especially any that affect API style, protocol choices, or data formats
- `tech-stack.md` — what protocols and formats are in play (REST, gRPC, GraphQL, message queues, etc.)
- If actor files exist in `actors/` and `flows/`, read them to understand what data each actor flow requires
- **If `architecture/frontend/` exists, read it — especially:**
  - `frontend/screen-api-mapping.md` — lists every API endpoint the frontend needs. **Every endpoint listed here MUST have a contract defined.** If it doesn't exist as a component-to-component contract, create it as a frontend-to-backend contract.
  - `frontend/screen-inventory.md` — understand what screens exist
  - `frontend/pages/*.md` — each page file lists data requirements and API endpoints it calls

If no architecture vault exists, tell the user clearly:

```
⚠️ Prerequisites missing. I need an architecture vault to define contracts.

Required (run these first):
  /architect → creates architecture/components/ (REQUIRED)

Recommended (for better contracts):
  /act-as P2 → validates architecture against actors
  /frontend-plan → identifies frontend-facing API endpoints

Current pipeline status:
  ✅ or ❌ architecture/concept.md
  ✅ or ❌ architecture/actors/
  ✅ or ❌ architecture/tech-brief.md
  ✅ or ❌ architecture/components/   ← REQUIRED
  ✅ or ❌ architecture/frontend/
```

Check each file/folder and show its actual status. Then stop — do not attempt to create contracts without components.

### Step 2: Identify All Integration Points

Map every place where one component talks to another. For each integration point:
- **Source** → **Target** component
- **Communication type**: synchronous (REST, gRPC, GraphQL) or asynchronous (events, queues, webhooks)
- **Direction**: request-response, publish-subscribe, fire-and-forget

Present this integration map to the user: "Here are all the integration points I found. Any missing or any you want to skip?"

### Step 3: Define Contracts

For each integration point, define the exact contract. Be precise — field names, types, required/optional, validation rules, error responses.

### Step 4: Produce the Output

Add files to the existing architecture vault:

```
architecture/
  ... (existing files)
  contracts/
    index.md                              # Overview of all contracts
    <source>-to-<target>.md               # One file per integration point
    ...
  schemas/
    <entity-name>.md                      # Shared data schemas referenced across contracts
    ...
  error-codes.md                          # Centralized error code registry
```

Update the architecture's `index.md` to link to the contracts section.

## File Formats

### contracts/index.md

```markdown
---
tags: [index, contracts]
date: {{YYYY-MM-DD}}
type: index
---

# {{System Name}} — Integration Contracts

> Exact specifications for how [[components]] communicate with each other.

## Synchronous Contracts (Request-Response)

| Contract | Source | Target | Protocol | Description |
|---|---|---|---|---|
| [[source-to-target]] | [[source]] | [[target]] | REST/gRPC | {{one-line}} |
| ... | ... | ... | ... | ... |

## Asynchronous Contracts (Events/Messages)

| Contract | Publisher | Subscribers | Channel | Description |
|---|---|---|---|---|
| [[source-to-target]] | [[source]] | [[target-a]], [[target-b]] | {{queue/topic}} | {{one-line}} |
| ... | ... | ... | ... | ... |

## Shared Schemas

- [[entity-name]] — {{one-line description}}
- ...

## Reference

- [[error-codes]] — Centralized error code registry
- [[tech-stack]] — Protocol and format decisions
```

### Contract File (contracts/source-to-target.md)

```markdown
---
tags: [contract, {{protocol-tag}}]
date: {{YYYY-MM-DD}}
type: contract
status: proposed
---

# {{Source}} → {{Target}} Contract

> {{One-line: what this integration does}}

## Overview

- **Source**: [[source-component]]
- **Target**: [[target-component]]
- **Protocol**: {{REST / gRPC / GraphQL / Event / Message Queue}}
- **Auth**: {{how the source authenticates — API key, JWT, mTLS, service account}}
- **Rate Limit**: {{if applicable}}

## Endpoints / Operations

### {{Operation Name}}

- **Method**: {{POST / GET / PUT / DELETE / Event}}
- **Path**: `{{/api/v1/resource}}`
- **Description**: {{What this operation does}}
- **Triggered by**: {{What actor flow or system event initiates this}} — see [[actor-name#flow-name]] or [[flow-name]]

#### Request

```json
{
  "field_name": "string (required) — description",
  "another_field": "integer (optional, default: 0) — description",
  "nested_object": {
    "sub_field": "string (required) — description"
  }
}
```

#### Response — Success ({{200/201/202}})

```json
{
  "id": "string — unique identifier",
  "status": "string — enum: [active, pending, completed]",
  "created_at": "ISO 8601 datetime"
}
```

#### Response — Errors

| Code | Error Key | Description | Resolution |
|---|---|---|---|
| 400 | `INVALID_INPUT` | {{when this happens}} | {{what caller should do}} |
| 404 | `NOT_FOUND` | {{when this happens}} | {{what caller should do}} |
| 409 | `CONFLICT` | {{when this happens}} | {{what caller should do}} |
| 500 | `INTERNAL_ERROR` | {{when this happens}} | See [[error-codes#INTERNAL_ERROR]] |

### {{Next Operation}}

...

## Versioning

- **Strategy**: {{URL path (/v1/), header (Accept-Version), or query param}}
- **Current version**: {{v1}}
- **Breaking change policy**: {{how breaking changes are handled — new version, deprecation period}}

## Logging Contract

What the source component logs for each operation. Feeds into [[observability]] strategy.

| Operation | Log Level | Structured Fields | On Failure |
|---|---|---|---|
| {{operation name}} | Info | `{EntityId}`, `{UserId}`, `{Status}` | Warning: `{ErrorCode}`, `{Reason}` |
| {{operation name}} | Info | `{EntityId}`, `{Action}` | Warning: `{ErrorCode}` |

**Correlation:** All logs include `{CorrelationId}` from request header.

## Test Cases

What tests must exist to verify this contract. Feeds into [[test-strategy]].

### Unit Tests (handler level)

| Handler | Test | Input | Expected |
|---|---|---|---|
| {{e.g., CreateFooHandler}} | Success path | Valid input | `Result.Success`, entity persisted |
| {{e.g., CreateFooHandler}} | Duplicate | Existing name | `Result.Failure(CONFLICT)` |
| {{e.g., CreateFooHandler}} | Not found dependency | Invalid parent ID | `Result.Failure(NOT_FOUND)` |

### Integration Tests (API edge cases)

| Test | Method + Path | Input | Expected Status | Expected Body |
|---|---|---|---|---|
| {{e.g., Missing auth}} | `{{POST /path}}` | No token | 401 | Error envelope |
| {{e.g., Wrong permission}} | `{{POST /path}}` | Token without `{{permission}}` | 403 | Error envelope |
| {{e.g., Validation failure}} | `{{POST /path}}` | Missing required field | 400 | `VALIDATION_FAILED` |
| {{e.g., Business rule}} | `{{POST /path}}` | {{trigger condition}} | 409 | `{{ERROR_CODE}}` |

### Smoke Test Steps

{{Which actor smoke test exercises this contract, and at what step.}}

| Actor | Smoke Test Step | What's Verified |
|---|---|---|
| [[actor-name]] | Step {{N}}: {{description}} | 200/201, response matches schema |

## Related

- [[source-component]] — source component details
- [[target-component]] — target component details
- [[diagrams#Sequence Name]] — flow diagram showing this interaction
- [[error-codes]] — full error code reference
- Relevant ADR: [[ADR-NNN-title]]
```

### Event Contract (for async communication)

```markdown
---
tags: [contract, event, async]
date: {{YYYY-MM-DD}}
type: contract
status: proposed
---

# {{Event Name}} Event Contract

> {{One-line: what this event represents}}

## Overview

- **Publisher**: [[source-component]]
- **Subscribers**: [[target-a]], [[target-b]]
- **Channel**: {{topic/queue name}}
- **Delivery guarantee**: {{at-least-once / at-most-once / exactly-once}}
- **Ordering**: {{guaranteed within partition key / no ordering guarantee}}

## Event Schema

```json
{
  "event_id": "string (required) — unique event identifier, UUID v4",
  "event_type": "string (required) — e.g., 'report.submitted'",
  "timestamp": "ISO 8601 (required) — when the event occurred",
  "version": "string (required) — schema version, e.g., '1.0'",
  "payload": {
    "field_name": "string (required) — description",
    "another_field": "integer (optional) — description"
  }
}
```

## Subscriber Expectations

| Subscriber | Action on Receive | Idempotency Key | Failure Behavior |
|---|---|---|---|
| [[target-a]] | {{what it does}} | `event_id` | {{retry / dead-letter / ignore}} |
| [[target-b]] | {{what it does}} | `event_id` | {{retry / dead-letter / ignore}} |

## Related

- [[source-component]] — publisher details
- [[flow-name]] — actor flow that triggers this event
```

### Shared Schema (schemas/entity-name.md)

```markdown
---
tags: [schema, {{domain-tag}}]
date: {{YYYY-MM-DD}}
type: schema
---

# {{Entity Name}} Schema

> {{One-line: what this entity represents}}

## Used By

- [[contract-a]] — as request body
- [[contract-b]] — as response payload
- [[component-name]] — as owned data

## Schema

| Field | Type | Required | Description | Validation |
|---|---|---|---|---|
| `id` | string (UUID) | yes | Unique identifier | UUID v4 format |
| `name` | string | yes | Display name | 1-255 chars |
| `status` | enum | yes | Current state | `[draft, active, archived]` |
| `created_at` | datetime | yes | Creation timestamp | ISO 8601 |
| ... | ... | ... | ... | ... |

## State Transitions

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> active: submit
    active --> archived: archive
    archived --> active: restore
```
```

### Error Codes (error-codes.md)

```markdown
---
tags: [reference, errors]
date: {{YYYY-MM-DD}}
type: reference
---

# Error Code Registry

> Centralized error codes used across all [[contracts]].

## Error Format

Every error response follows this structure:

```json
{
  "error": {
    "code": "ERROR_KEY",
    "message": "Human-readable description",
    "details": {}
  }
}
```

## Error Codes

| Code | HTTP Status | Description | Common Cause |
|---|---|---|---|
| `INVALID_INPUT` | 400 | Request validation failed | Missing required field, wrong type |
| `UNAUTHORIZED` | 401 | Authentication required or failed | Missing/expired token |
| `FORBIDDEN` | 403 | Insufficient permissions | Role doesn't have access — see [[permissions-matrix]] |
| `NOT_FOUND` | 404 | Resource doesn't exist | Wrong ID, deleted resource |
| `CONFLICT` | 409 | State conflict | Duplicate creation, concurrent edit |
| `RATE_LIMITED` | 429 | Too many requests | Exceeded rate limit |
| `INTERNAL_ERROR` | 500 | Unexpected server error | Bug, dependency failure |
| `SERVICE_UNAVAILABLE` | 503 | Downstream dependency down | See [[scalability#Failure Modes]] |
```

## Lessons Learned

After producing all contract files, append observations to `architecture/lessons-learned.md`:

- Ambiguities found in component interfaces that needed resolution
- Patterns that emerged across contracts (common pagination, auth, error handling)
- Suggestions for the architecture — e.g., "Component X's interface section was too vague to contract against — consider enriching it"
- Contracts that were harder than expected to define and why

Follow the format described in the Lessons Learned section below.

## Lessons Learned File Format

Append a section to `architecture/lessons-learned.md` (create if it doesn't exist):

```markdown
## Contracts Phase — {{YYYY-MM-DD}}

### What Worked Well
- {{observation}}

### Assumptions Made
- {{assumption that should be revisited}}

### Friction Points
- {{what was difficult and why}}

### Process Improvement Suggestions
- {{suggestion for next time}}
```

## Wikilink Conventions

| Entity | Link Format | Example |
|---|---|---|
| Contract | `[[source-to-target]]` | `[[auth-to-user-service]]` |
| Schema | `[[entity-name]]` | `[[report-schema]]` |
| Component | `[[component-name]]` | `[[auth-service]]` |
| Actor | `[[actor-name]]` | `[[report-uploader]]` |
| Error codes | `[[error-codes]]` | `[[error-codes#NOT_FOUND]]` |

Use lowercase-kebab-case for all filenames.

## What You Do NOT Do

- No application code — no OpenAPI YAML, no Protobuf files, no TypeScript interfaces. Contracts are in human-readable markdown with JSON examples.
- No modifying existing architecture files — only add new files and update `index.md`.
- No vague contracts — every field has a type, required/optional flag, and description.
- No "TBD" fields — if you're unsure about a field's type or validation, make the best call and note it in lessons learned.

## Quality Checklist

- [ ] Every component-to-component dependency has a contract file
- [ ] Every contract links back to both source and target components
- [ ] Every endpoint has request schema, success response, and error responses
- [ ] Shared entities are in `schemas/` and referenced (not duplicated) across contracts
- [ ] Error codes are centralized in `error-codes.md`
- [ ] Event contracts specify delivery guarantees and idempotency
- [ ] Every contract file has a "Logging Contract" section defining what gets logged per operation
- [ ] Every contract file has a "Test Cases" section with unit tests, integration edges, and smoke test steps
- [ ] Versioning strategy is defined for each contract
- [ ] Architecture `index.md` is updated with contracts section
- [ ] Lessons learned appended to `architecture/lessons-learned.md`
- [ ] All filenames use lowercase-kebab-case
- [ ] Pipeline status updated (Step 7: /contracts → ✅)

## Update Pipeline Status

After all files are written, update `architecture/pipeline-status.md`: set Step 7 (/contracts) to ✅ Done with today's date and "Next Step" to: "Run `/frontend-design` to implement the UI, or `/rollout` if frontend is already built."

$ARGUMENTS
