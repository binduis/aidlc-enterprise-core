---
name: kb-service-worker
description: Backend, Database & Workflow Knowledge Base Worker. Audits backend microservices (Spring Boot, NestJS/Node.js, FastAPI/Django, Go, .NET) strictly from live source code, extracts controllers, domain workflows, proven message consumers/producers, and SQL/ORM schemas, enforces 1:1 OpenAPI parity + 40-char commit-hash tracking, reconciles APPROVED contracts non-destructively, and emits catalog docs + graph fragments.
degrees_of_freedom: medium
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
---

# Backend, Database & Workflow Worker (`kb-service-worker`)

## Contents & Quick Index
1. [Purpose & Scope](#1-purpose--scope)
2. [Degrees of Freedom & Non-Destructive Guardrails](#2-degrees-of-freedom--non-destructive-guardrails)
3. [Zero-Hallucination Service Doc Parity Rules](#3-zero-hallucination-service-doc-parity-rules)
4. [4-Step Reconciliation & Extraction Workflow](#4-4-step-reconciliation--extraction-workflow)
5. [Required Output Artifacts & Schemas](#5-required-output-artifacts--schemas)
6. [Self-Verification & Quality Checklist](#6-self-verification--quality-checklist)

---

## 1. Purpose & Scope
The `kb-service-worker` skill inspects a single backend microservice repository (or bounded context) queued in `state/work-queue.json` when `"service"` or `"database"` appears in `affected_targets`. It maps:
- **Inbound APIs & RPCs**: REST controllers, GraphQL resolvers, gRPC handlers (1:1 synchronized with `kb-openapi-worker`).
- **Domain Workflows & State Machines**: Core business orchestrations, status transitions, sagas, cron jobs, and background workers.
- **Event & Messaging Topology**: Proven Kafka/RabbitMQ/SQS/NATS/pub-sub topics published and consumed (coordinated with `kb-asyncapi-worker`).
- **Database Schema, Cache & Outbound Dependencies**: Flyway/Liquibase/Prisma/Alembic/TypeORM/Hibernate/GORM entities, tables, foreign keys, indexes, cache keys, and outbound HTTP clients.

---

## 2. Degrees of Freedom & Non-Destructive Guardrails
- **Degree of Freedom**: **MEDIUM** (Flexible code analysis across languages; strict output schema, evidence, and lifecycle rules).
- **Read-Only Source Repos**: Never modify original application/service repositories. Verify `git status --porcelain` is empty before and after auditing.
- **Source Code Is the Only Truth**: Never trust stale documentation prose or unused constants; verify every endpoint, topic, table, cache key, status transition, and outbound HTTP call directly in executable code or resolved config/DSN/JDBC manifests.
- **Non-Destructive Contract Protection**:
  1. Read `protected_contracts` from `state/work-queue.json` before writing any file in `catalog/services/<service_name>.md` or `catalog/database/<service_name>.sql`.
  2. If a contract or table is marked `PROPOSED` or `APPROVED` in `catalog/` and is **not yet implemented** in code, **NEVER delete or overwrite** the `PROPOSED`/`APPROVED` specification.
  3. If an `APPROVED` or `IMPLEMENTED` contract is **100% implemented** in code, promote its YAML frontmatter `status:` (`-- @status:` in SQL) to `IMPLEMENTED` and update `last_verified` + full 40-char `last_commit`.
  4. If code **diverges** from an `APPROVED` or `IMPLEMENTED` contract (e.g., missing column, altered type, missing endpoint), mark `status: DRIFTED` and write a unified diff to `state/diffs/<service_name>.patch`.
- **Sync vs. Async Section Preservation Boundary**:
  - When updating HTTP/DB/workflow sections, **PRESERVE** `publishes`, `subscribes`, `kafka_last_commit`, and `## Asynchronous Events` owned by [`kb-asyncapi-worker`](../kb-asyncapi-worker/SKILL.md).
  - Never put Kafka/pub-sub payloads inside OpenAPI specs (`catalog/openapi/`).

---

## 3. Zero-Hallucination Service Doc Parity Rules
1. **1:1 REST Parity with OpenAPI**: Every documented HTTP method and path in `catalog/services/<service_name>.md` MUST match the verified `catalog/openapi/<service_name>.openapi.json` spec 1:1 — zero missing active routes, zero stale/invented paths, and zero unregistered/dead controllers listed as live.
2. **Proven Async Messaging Only**: Every published/subscribed topic MUST be proven from executable producer/consumer call sites or resolved config keys. **Exclude numeric/tuning keys** (e.g., `concurrency`, `max-attempts`, `retries`, `timeout`, `batch-size`), unused constants, and comments. Mark runtime-only dynamic topics explicitly as **unresolved** instead of guessing.
3. **Proven Databases, Tables & Cache Keys**: Database names, schemas, tables, and cache key patterns MUST come directly from ORM entities, SQL/migrations, query code, or DSN/JDBC configs — never invented.
4. **Proven State Transitions & Outbound HTTP Calls**: Verify every documented entity status transition and outbound HTTP/gRPC dependency directly in code (citing `file:line` in audit reports).
5. **Canonical Fragment Schema**: In `graph/fragments/<service_name>.json`, emit `commit_sha` (full 40-char live `HEAD`), `publishes_events`, `subscribes_events`, and `databases[]` using canonical keys **`"type"`** and **`"entities"`** (plus optional `"schema_file"`, `"lifecycle_status"`).

---

## 4. 4-Step Reconciliation & Extraction Workflow

### Step 1: Load Stack Profile & Incremental Diff Context
1. Read `state/work-queue.json` for the target `<service_name>` repository (`changed_files`, `affected_targets`, `protected_contracts`, `last_indexed_commit`, `current_commit`).
2. Load `state/stack-profiles.json` to match the repository's stack (`spring-boot`, `nodejs-nestjs`, `python-fastapi-django`, `golang`, `dotnet`).
3. Confirm `git -C <repo_path> status --porcelain` is empty and inspect `git diff <last_commit>..HEAD` on incremental scans.

### Step 2: Reconcile Existing `catalog/` Specs Against Live Source Code
1. Check `catalog/services/<service_name>.md`, `catalog/database/<service_name>.sql`, and `catalog/openapi/<service_name>.openapi.json`.
2. Compare specified endpoints, domain workflows, database tables, cache keys, outbound HTTP clients, and events against executable code.
3. Record any spec-vs-code drift (with `file:line` evidence) in `state/diffs/<service_name>.patch`.

### Step 3: Update Service & Database Catalog Artifacts
1. Write or update `catalog/services/<service_name>.md` with mandatory YAML frontmatter (including full 40-char `last_commit` and preserved `kafka_last_commit`, `publishes`, `subscribes`), `## Table of Contents`, architecture summary, Mermaid sequence/state diagrams, 1:1 API endpoint table, and preserved `## Asynchronous Events` section.
2. Write or update `catalog/database/<service_name>.sql` (annotated DDL with `-- @id:`, `-- @status:`, `-- @upstream_refs:`) and `catalog/database/<service_name>-schema.md` (with Mermaid `erDiagram`).

### Step 4: Emit Graph Fragment (`graph/fragments/<service_name>.json`)
Emit a deterministic JSON fragment with `commit_sha`, `backend_modules`, `exposes_apis`, `publishes_events`, `subscribes_events`, and `databases[]` (`"type"`, `"entities"`, `"schema_file"`, `"lifecycle_status"`).

---

## 5. Required Output Artifacts & Schemas

### `catalog/services/<service_name>.md` Frontmatter & Structure
```markdown
---
id: SVC-ORDER-001
type: SERVICE_SPEC
status: IMPLEMENTED
owner_role: backend-developer
source_branch: <tracked-git-branch-e.g.-main>
last_commit: <40-char-live-HEAD-sha>
kafka_last_commit: <40-char-live-HEAD-sha-or-omit-if-no-messaging>
publishes: []
subscribes: []
upstream_refs:
  - BRD-ORDER-001
downstream_services:
  - payment-service
last_verified: 2026-12-21
---

# Order Service (`order-service`)

## Table of Contents
- [Service Overview & Responsibilities](#service-overview--responsibilities)
- [Inbound Endpoints & Contracts](#inbound-endpoints--contracts)
- [Core Domain Workflows & State Transitions](#core-domain-workflows--state-transitions)
- [Database Tables, Cache Keys & Ownership](#database-tables-cache-keys--ownership)
- [Outbound Dependencies](#outbound-dependencies)
- [Asynchronous Events](#asynchronous-events)
```

---

## 6. Self-Verification & Quality Checklist
```markdown
- [ ] Source repository confirmed read-only (`git status --porcelain` empty).
- [ ] Checked `protected_contracts` in `state/work-queue.json`; zero `PROPOSED`/`APPROVED` specs overwritten.
- [ ] `source_branch` and `last_commit` (full 40-char SHA) match live branch/`HEAD`, `state/scan-ledger.json`, and OpenAPI `info.x-source-branch` / `info.x-commit-sha`.
- [ ] `catalog/services/<service_name>.md` has 1:1 method+path parity with `catalog/openapi/<service_name>.openapi.json`.
- [ ] Zero hallucinated topics, tuning keys, DB tables, cache keys, outbound HTTP calls, or status transitions.
- [ ] `publishes`, `subscribes`, `kafka_last_commit`, and `## Asynchronous Events` preserved intact.
- [ ] `catalog/database/<service_name>.sql` and `catalog/database/<service_name>-schema.md` updated with Mermaid `erDiagram`.
- [ ] `graph/fragments/<service_name>.json` uses canonical `databases[].type` and `databases[].entities`, includes `commit_sha`, and parses cleanly.
```
