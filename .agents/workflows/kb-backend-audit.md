---
description: Strict source-code-truth backend API (OpenAPI 3.0.3), AsyncAPI 3.0.0 messaging, commit-SHA parity, and service documentation audit workflow (read-only on source repositories).
---

# Backend API, AsyncAPI & Service Documentation Audit (`/kb-backend-audit`)

## Table of Contents
1. [Role & Non-Negotiable Rules](#1-role--non-negotiable-rules)
2. [Per-Service Verification Checklist](#2-per-service-verification-checklist)
   - [2.1 Routing & Base Path Reconciliation](#21-routing--base-path-reconciliation)
   - [2.2 OpenAPI 3.0.3 Structural Validity](#22-openapi-303-structural-validity)
   - [2.3 Request, Query & Response Fidelity](#23-request-query--response-fidelity)
   - [2.4 Auth, Status Codes & Error Envelopes](#24-auth-status-codes--error-envelopes)
   - [2.5 Service Documentation & AsyncAPI Parity (Zero Hallucinations)](#25-service-documentation--asyncapi-parity-zero-hallucinations)
3. [Deterministic Validation Commands](#3-deterministic-validation-commands)
4. [Required Audit Output Format](#4-required-audit-output-format)

---

## 1. Role & Non-Negotiable Rules
Act as a Senior Backend Architect auditing API contracts, AsyncAPI event-mesh specs, and service documentation directly against live executable source code (via `kb-openapi-worker`, `kb-asyncapi-worker`, `kb-service-worker`, and read-only review by `lead-kb-drift-reviewer`).

1. **Read-only on source repositories**: Never modify any original service, shared-library, or infrastructure repository. Verify cleanliness with `git -C <repo_path> status --porcelain`.
2. **Do NOT trust existing in-repo specs or documentation prose**: Ignore bundled `swagger.json`, `swagger.yaml`, `openapi.json`, `openapi.yaml`, comments, and unused constants as authoritative sources. Verify everything directly from executable source code, configuration files, and middleware — one service at a time.
3. **Full 40-character commit-hash & branch parity**: Confirm the full live `git rev-parse HEAD` commit SHA **and** live branch (`git rev-parse --abbrev-ref HEAD`, flagging detached `HEAD` or `BRANCH_MISMATCH`) match what is recorded in:
   - Each OpenAPI spec (`info.x-commit-sha`, `info.x-source-branch`)
   - Each AsyncAPI spec (`info.x-service-commits[<service>]`, `info.x-service-branches[<service>]`) & JSON Schema (`x-source-commit`)
   - Each service doc (`source_branch`, `last_commit`, and `kafka_last_commit` frontmatter)
   - `state/scan-ledger.json` and `state/asyncapi-ledger.json` (scanners refuse to overwrite the baseline on `BRANCH_MISMATCH` unless `--allow-branch-switch` is explicitly passed)
   so future audits can diff only changed code (`git diff <old_sha>..HEAD`) on the right branch.
4. **Skip frontend & infra repos for REST OpenAPI audits** unless explicitly requested. Track shared libraries and infrastructure/ConfigMap repos for AsyncAPI ripple invalidation.

---

## 2. Per-Service Verification Checklist
Execute all 5 checks for every audited backend service:

### 2.1 Routing & Base Path Reconciliation
- Enumerate **all actively registered** HTTP routes (exclude unregistered/dead controllers, and explicitly flag them in `info.x-unregistered-controllers`).
- Resolve all path constants, variables, router-group prefixes, servlet/framework context paths, and config placeholders (`${...}`) *before* extracting `{param}` path parameters.
- Check for profile/environment-dependent base-path differences (e.g., direct container path vs. API gateway prefix) and document them explicitly in `servers[]`.
- Confirm no non-standard route registrations, health/metrics/actuator endpoints (only actually exposed ones), or dynamically mounted handlers are missed.

### 2.2 OpenAPI 3.0.3 Structural Validity
- Strict OpenAPI `3.0.3` (zero Swagger 2.0 remnants such as `consumes`, `produces`, `definitions`, `host`, `basePath`, `schemes`, or parameter `type` outside `schema`).
- Bidirectional path-parameter match: fail on both **missing** (`template - declared`) and **phantom** (`declared - template`) `in: "path"` parameters.
- Zero unresolved `${...}` placeholders, zero `allOf` property-type conflicts, zero broken `$ref`s, zero undefined or unused `securitySchemes`, and unique `operationId`s.

### 2.3 Request, Query & Response Fidelity
- Verify all path, query, header, and multipart/form parameters — including query DTOs bound via framework helpers (not just inline single-parameter lookups).
- Flag erased/unparameterized generic wrapper types (e.g., raw `Request` instead of `Request<ConcreteDTO>`).
- Flag over-broad shared request structs where the handler only reads a subset of fields; document or scope the actual fields used.
- Trace concrete `200` response payloads through service/use-case return signatures and helper wrappers (avoid leaving generic/untyped `object` or `additionalProperties: true` unless the code genuinely returns an untyped map or proxy payload).

### 2.4 Auth, Status Codes & Error Envelopes
- Inspect actual auth middleware, base controllers, and global exception handlers. Do **not** assume standard codes (e.g., `401`) if the middleware actually returns another status (e.g., `400` or `403`).
- Document the real error response schema returned by the service/framework (do not assume RFC 7807 unless implemented in code).
- Honor explicit allowlist/public routes (e.g., `permitAll()`).

### 2.5 Service Documentation & AsyncAPI Parity (Zero Hallucinations)
- Every documented REST method and path in `catalog/services/<service>.md` must match the verified OpenAPI spec **1:1** (no missing routes, no stale/invented paths).
- Async messaging topics (published/subscribed) must be proven from actual producer/consumer call sites or resolved config/ConfigMap keys (exclude numeric/tuning keys like `concurrency`, `max-attempts`, `retries`, `timeout`). Mark runtime-only dynamic topics explicitly as **unresolved** instead of guessing.
- Check producer-vs-consumer payload parity (required fields, serialization tags/casing, swallowed errors/DLQ, graceful shutdown).
- Database names, schemas, tables, and cache keys must be proven from ORM entities, SQL/migrations, or DSN/JDBC configs — never invented.
- Verify any documented status transitions and outbound HTTP dependencies directly in code.
- Preserve section boundaries: REST updates keep `publishes`, `subscribes`, `kafka_last_commit`, and `## Asynchronous Events` intact; AsyncAPI updates keep HTTP/OpenAPI/DB sections intact.

---

## 3. Deterministic Validation Commands
```powershell
# 1. Check source repo cleanliness & live 40-char HEAD
git -C <repo_path> status --porcelain
git -C <repo_path> rev-parse HEAD

# 2. Validate OpenAPI 3.0.3 specs & scan-ledger SHA parity
python .agents/skills/kb-openapi-worker/scripts/validate_openapi.py --all --kb-root . --ledger state/scan-ledger.json --strict-meta

# 3. Scan messaging diffs & validate AsyncAPI 3.0.0 + JSON Schemas + asyncapi-ledger SHA parity
python .agents/skills/kb-asyncapi-worker/scripts/scan_asyncapi_changes.py --kb-root .
python .agents/skills/kb-asyncapi-worker/scripts/validate_asyncapi.py --kb-root .

# 4. Only after docs/specs are verified and lead-kb-drift-reviewer returns STATUS: OK
python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root . --commit-ledger
python .agents/skills/kb-asyncapi-worker/scripts/scan_asyncapi_changes.py --kb-root . --init-ledger
python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .
```

---

## 4. Required Audit Output Format
Every backend documentation audit run MUST produce:
1. **Per-Service Summary Table**:
   `Service | Stack | OpenAPI Spec Findings | Service Doc Findings | AsyncAPI Findings | Commit SHA Match | Verdict (Pass / Low / Moderate / High / Critical Drift)`
2. **Exact `file:line` Evidence** for every discrepancy or unverified claim found.
3. **Root-Cause Classification**: Clear distinction between **systemic extractor/validator bugs** vs. **single-service edge cases**.
4. **Final Integrity Report** confirming:
   - Validation pass/fail counts (OpenAPI & AsyncAPI)
   - Zero phantom/missing `in: "path"` parameters
   - Count of remaining untyped request/response schemas (with reasons)
   - Exact 40-char commit-SHA match count (live `HEAD` vs. ledger vs. specs vs. service docs)
   - Zero dirty source repositories (`git status --porcelain` empty on every audited repo)
