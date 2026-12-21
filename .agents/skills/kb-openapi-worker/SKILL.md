---
name: kb-openapi-worker
description: Verifies and synthesizes strictly compliant OpenAPI 3.0.3 JSON specifications directly from live backend source code (Go, Java/Spring Boot, Node/NestJS, Python FastAPI/Django, .NET) — never trusting in-repo Swagger/OpenAPI files or stale docs — with full 40-character commit-hash tracking and non-destructive protection for PROPOSED/APPROVED contracts.
degrees_of_freedom: low
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
---

# OpenAPI 3.0.3 Verification & Synthesis Worker (`kb-openapi-worker`)

## Table of Contents
1. [Purpose, Scripts & Contract-First Governance](#1-purpose-scripts--contract-first-governance)
2. [Core Principles (Non-Negotiable)](#2-core-principles-non-negotiable)
3. [Mandatory `info` Metadata & Lifecycle Standard](#3-mandatory-info-metadata--lifecycle-standard)
4. [Execution Workflow & Script Suite](#4-execution-workflow--script-suite)
5. [Routing, Base Path, Request/Response & Auth Verification Rules](#5-routing-base-path-requestresponse--auth-verification-rules)
   - [Stack-Specific Verification Conventions](#stack-specific-verification-conventions)
6. [Post-Extraction Manual Review Checklist](#6-post-extraction-manual-review-checklist)
7. [Async Contract Boundary & Required Output Artifacts](#7-async-contract-boundary--required-output-artifacts)
8. [Self-Verification & Validation Checklist](#8-self-verification--validation-checklist)

---

## 1. Purpose, Scripts & Contract-First Governance
The `kb-openapi-worker` skill maintains the single source of truth for **synchronous REST/HTTP API contracts** in `catalog/openapi/<service_name>.openapi.json` and `catalog/openapi/<service_name>-api.md`.
- **Scripts** handle deterministic validation across all backend repositories (strict OpenAPI 3.0.3 checks, bidirectional path-parameter matching, unresolved `${...}` placeholders, `allOf` property type conflicts, `$ref` resolution, duplicate `operationId`s, and 40-character commit-SHA parity) — plus optional project-specific extractor hooks (`scripts/extract_<stack>_openapi.py`).
- **This Skill** governs what scripts cannot safely assume alone: live source-code verification, semantic domain constraints (`value > 0`, `anyOf` required-one-of, enums/date layouts), unused/deprecated DTO fields, dead/debug routes, real auth/error envelopes, and non-destructive audits of `PROPOSED`/`APPROVED` forward specs.

---

## 2. Core Principles (Non-Negotiable)
1. **Source Code Is the Only Truth**: **NEVER** trust or blindly upgrade in-repo `swagger.json`, `swagger.yaml`, `openapi.json`, `openapi.yaml`, or pre-existing prose documentation as authoritative. Verify every route, parameter, DTO, auth rule, and status code directly from executable routers, controllers, services, middleware, exception handlers, and resolved config files — one service at a time.
2. **Read-Only on Original Source Repositories**: Never modify any application or microservice repository during documentation/audit runs. Confirm cleanliness with `git status --porcelain` before and after auditing each repository.
3. **Skip Non-Backend Repositories**: Skip frontend, mobile UI, infrastructure-only, and pure shared-library repositories during backend OpenAPI synthesis unless explicitly requested. Classify stubs and metrics-only/event-only workers explicitly with `x-service-type` so curated classifications are preserved.
4. **Full 40-Character Commit-Hash Parity**: Every `.openapi.json` MUST record the live `git rev-parse HEAD` SHA in `info.x-commit-sha` and stay synced with `state/scan-ledger.json` (`last_commit`) and `catalog/services/<service_name>.md` (`last_commit`). On incremental scans, run `git diff <last_commit>..HEAD` and inspect only changed API-level files.
5. **Non-Destructive Contract Protection**:
   - Inspect `state/work-queue.json` and `info.x-lifecycle-status`. If `catalog/openapi/<service_name>.openapi.json` is `"PROPOSED"` or `"APPROVED"`, **NEVER** delete unimplemented endpoints or overwrite planned schemas from partial code scans. Log gaps to `state/diffs/<service_name>.patch` under `### [CONTRACT GAP AUDIT: <timestamp>]`.
   - Promote `"APPROVED"` to `"IMPLEMENTED"` only when 100% of paths, methods, parameters, schemas, and auth rules are verified in live source code.
   - If an `"IMPLEMENTED"` contract diverges from live code, mark `"DRIFTED"` (or re-verify & sync docs/ledger if the code change is intentional and approved) and log a unified diff to `state/diffs/<service_name>.patch`.
6. **External API Soft-404 Verification**: Whenever referencing an external third-party API URL, **never trust HTTP `200 OK` alone** — inspect the returned page content to rule out Soft-404s (`"404"`, `"Page not found"`, login walls, generic redirects, empty SPA shells) and verify exact endpoint paths, HTTP methods, versions, auth schemes, and schemas. Record verified URL, API version, and `last_verified` date.

---

## 3. Mandatory `info` Metadata & Lifecycle Standard
- **Degree of Freedom**: **LOW** (Strict OpenAPI `3.0.3` JSON; pass `--allow-31` only if a project explicitly mandates OpenAPI `3.1.0`).
- Every `catalog/openapi/<service_name>.openapi.json` MUST include:
  ```json
  {
    "openapi": "3.0.3",
    "info": {
      "title": "Order Service API",
      "version": "1.0.0",
      "x-contract-id": "OPENAPI-ORDER-001",
      "x-lifecycle-status": "IMPLEMENTED",
      "x-owning-service": "order-service",
      "x-service-name": "Order Service",
      "x-domain": "orders",
      "x-commit-sha": "<40-char-live-git-rev-parse-HEAD>",
      "x-source-branch": "<tracked-git-branch-e.g.-main>",
      "x-upstream-refs": ["BRD-ORDER-001"],
      "x-last-verified": "2026-12-21",
      "x-unregistered-controllers": []
    }
  }
  ```

---

## 4. Execution Workflow & Script Suite
All scripts in `scripts/` use **100% Python 3 standard library** (zero external dependencies):

| Script | Responsibility |
| :--- | :--- |
| `scripts/validate_openapi.py` | Hard-fails on invalid JSON, non-`3.0.3` version, Swagger 2.0 remnants (`consumes`, `produces`, `definitions`, `host`, `basePath`, `schemes`, inline `parameter.type`), **missing AND phantom** `in: "path"` parameters, unresolved `${...}` placeholders, **`allOf` property-type conflicts**, broken `$ref`s, undefined/unused `securitySchemes`, duplicate `operationId`s, missing `info.x-*` metadata, and non-40-char or out-of-sync `info.x-commit-sha` vs. `state/scan-ledger.json` (`--check-ledger`). Reports warnings for `untyped_req`, `untyped_resp`, erased generic wrappers (`Request`), and assumed `401` responses. |
| `scripts/extract_<stack>_openapi.py` *(optional project hook)* | Teams may add stack-specific deterministic extractors (e.g., Go Fiber/net-http, Java Spring Boot, FastAPI, NestJS) and always feed their output through `validate_openapi.py`. |

```powershell
# 1. Check source repo cleanliness (read-only invariant)
git -C <repo_path> status --porcelain
git -C <repo_path> rev-parse HEAD

# 2. Incremental diff from recorded commit SHA
git -C <repo_path> diff <last_commit>..HEAD --stat

# 3. Validate a single OpenAPI spec (with ledger SHA sync check)
python .agents/skills/kb-openapi-worker/scripts/validate_openapi.py --spec catalog/openapi/<service_name>.openapi.json --ledger state/scan-ledger.json --service <service_name>

# 4. Validate all OpenAPI specs in catalog/openapi/
python .agents/skills/kb-openapi-worker/scripts/validate_openapi.py --all --kb-root . --ledger state/scan-ledger.json
```

---

## 5. Routing, Base Path, Request/Response & Auth Verification Rules
Verify all four dimensions directly in executable code for every backend service:

1. **Routing & Base Path Reconciliation**
   - Enumerate **only actively registered** HTTP routes (exclude dead/unregistered controllers and list them in `info.x-unregistered-controllers`).
   - Resolve all path constants, variables, router-group prefixes, servlet/framework context paths, and config placeholders (`${...}`) *before* extracting `{param}` path parameters.
   - Document environment/profile base-path differences (e.g., direct container path vs. API gateway prefix) explicitly in `servers[]`.
   - Confirm health, metrics, actuator (only actually exposed endpoints), and dynamically mounted routes are not missed.
2. **OpenAPI 3.0.3 Structural Validity**
   - Zero Swagger 2.0 remnants (`consumes`, `produces`, `definitions`, `host`, `basePath`, `schemes`, parameter `type` outside `schema`).
   - **Bidirectional path-parameter match:** fail on both **missing** (`template - declared`) and **phantom** (`declared - template`) `in: "path"` parameters.
   - Zero unresolved `${...}`, zero broken `$ref`s, zero `allOf` property-type conflicts, zero undefined or unused `securitySchemes`, and unique `operationId`s.
3. **Request, Query & Response Fidelity**
   - Verify all path, query, header, and multipart/form parameters — including query DTOs bound via framework helpers (not just single inline lookups).
   - Flag erased/unparameterized generic wrapper types (e.g., raw `Request` instead of `Request<ConcreteDTO>`).
   - Flag over-broad shared request structs where a handler only reads a subset of fields; scope or document the actual fields used.
   - Trace concrete `200` response payloads through service/use-case return signatures and helper wrappers (avoid generic/untyped `object` or `additionalProperties: true` unless the code genuinely returns an untyped map or proxy payload).
4. **Auth, Status Codes & Error Envelopes**
   - Inspect actual auth middleware, base controllers, and global exception handlers. **Never assume `401`** if the middleware actually returns `400` or `403`.
   - Document the real error response schema returned by the service/framework (**never assume RFC 7807** unless implemented in code).
   - Honor explicit public/allowlist routes (e.g., `permitAll()`, middleware bypass lists).

### Stack-Specific Verification Conventions
- **Go (Fiber / Echo / Gin / `net/http` / custom wrappers)**:
  - Check controller registration calls in `main.go`/bootstrap before documenting a controller; flag unregistered controller files in `info.x-unregistered-controllers`.
  - Compose typed wrapper responses with `allOf` against a base envelope schema **without** a conflicting `data` property type (`object` vs `boolean`/`array`).
  - Verify whether coded error helpers / auth guards return HTTP `400` instead of `401`; do **not** wrap raw JSON responses (e.g., plain `true`/`pong` health checks) inside standard envelope schemas.
  - Resolve import aliases (e.g., `common.*`) to the actual root package name in shared libraries, and strip comments before scanning handler signatures.
- **Java (Spring Boot / Spring Security)**:
  - Resolve `${...}` placeholders (e.g., servlet context paths) *before* extracting `{param}` path parameters; keep nested `public static class` DTOs as distinct child schemas (`Outer_Inner`), never flattened.
  - Omit `@JsonIgnore` fields, preserve `@Deprecated`, and strip comments before reading validation annotations (`@NotNull`, `@NotBlank`, `@NotEmpty`).
  - Document the actual `ErrorResponse` / custom error-attributes wrapper; only emit `401` if an `AuthenticationEntryPoint` is explicitly configured (default unauthenticated Spring Security status is often `403`).
  - Honor `SecurityConfig` `permitAll()` matchers and include only Actuator endpoints listed in `management.endpoints.web.exposure.include`.
- **Node/NestJS, Python FastAPI/Django, .NET**:
  - Verify global prefixes (`setGlobalPrefix`, `root_path`, `UsePathBase`), router decorators, Pydantic/Zod/DTO validators, exception filters/handlers, and exposed OpenAPI/health routes strictly from executable registration code.

---

## 6. Post-Extraction Manual Review Checklist
After synthesizing or updating any service spec, verify manually in live source code:
1. Domain validation rules not expressed via annotations (e.g., `value > 0`, `anyOf` required-one-of, enum literals, date/time parsing layouts).
2. Unused/legacy DTO fields (`deprecated: true`) and untyped `interface{}` / `any` / `Object` payloads (document concrete shape or `oneOf` hint when a standard shape exists).
3. Delegated service-layer responses where a controller directly returns `service.method(...)`.
4. Every `untyped_req`, `untyped_resp`, `generic_Request`, and `assumed_401` warning emitted by `validate_openapi.py`.
5. Security hygiene: flag unauthenticated debug/test/profiling routes (`pprof`, test onboarding endpoints, open admin endpoints).
6. Exact `file:line` evidence for every discrepancy or finding reported in audit mode.
7. Sync `catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`, `catalog/services/<service_name>.md` (`last_commit`), `state/scan-ledger.json`, `state/feature-lifecycle-ledger.json`, and `graph/viewer-bundle.js`.

---

## 7. Async Contract Boundary & Required Output Artifacts
- **Async Contract Boundary**: Do **NOT** place Kafka, RabbitMQ, SQS, NATS, or pub/sub contracts inside OpenAPI specs — those live under `catalog/asyncapi/` and are owned by [`kb-asyncapi-worker`](../kb-asyncapi-worker/SKILL.md). When updating `catalog/services/<service_name>.md`, **PRESERVE** its verified `publishes`, `subscribes`, `kafka_last_commit`, and `## Asynchronous Events` section intact.
- **Required Output Artifacts**:
  1. `catalog/openapi/<service_name>.openapi.json` (Valid OpenAPI `3.0.3` JSON with 40-char `info.x-commit-sha`).
  2. `catalog/openapi/<service_name>-api.md` (Markdown companion with YAML frontmatter, `## Table of Contents`, verified auth matrix, 1:1 endpoint table, and real error envelope catalog).
  3. `graph/fragments/<service_name>-openapi.json` (Per-service scoped endpoint nodes with normalized `{param}` paths and cross-layer edges).

---

## 8. Self-Verification & Validation Checklist
```markdown
- [ ] Source repository confirmed unmodified (`git status --porcelain` empty); zero trust placed in in-repo Swagger/OpenAPI files or stale prose.
- [ ] `validate_openapi.py` passed with 0 hard errors (`openapi: "3.0.3"`, zero Swagger 2.0 keys, zero missing/phantom path params, zero `${...}`, zero `allOf` conflicts, valid `$ref`s, valid `security`, unique `operationId`s).
- [ ] `info` contains `title`, `version`, `x-contract-id`, `x-lifecycle-status`, `x-owning-service`, `x-service-name`, `x-domain`, `x-commit-sha` (full 40-char live `HEAD`), `x-source-branch`, `x-upstream-refs`, and `x-last-verified`.
- [ ] `info.x-commit-sha` and `info.x-source-branch` match live `HEAD`/branch, `state/scan-ledger.json`, and `catalog/services/<service_name>.md` (`last_commit`, `source_branch`).
- [ ] Every operation declares `x-backend-module`, `x-handler-function`, and code-verified `security` / `x-auth`; `components.securitySchemes` contains only referenced schemes.
- [ ] `PROPOSED`/`APPROVED` endpoints were never deleted or overwritten during partial code scans.
- [ ] Async sections (`publishes`, `subscribes`, `kafka_last_commit`, `## Asynchronous Events`) in `catalog/services/<service_name>.md` preserved intact.
- [ ] `catalog/openapi/<service_name>-api.md` includes YAML frontmatter, `## Table of Contents`, and 1:1 method+path parity with the OpenAPI spec.
```
