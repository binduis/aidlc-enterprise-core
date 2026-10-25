---
name: kb-service-worker
description: Backend, Database & Workflow Knowledge Base Worker. Audits backend microservices (Spring Boot, NestJS/Node.js, FastAPI/Django, Go, .NET), extracts controllers, domain workflows, message consumers/producers, and SQL/ORM schemas, reconciles against APPROVED contracts non-destructively, and emits catalog docs + graph fragments.
degrees_of_freedom: medium
target_models:
  - claude-3-7-sonnet
  - claude-3-5-sonnet
  - claude-3-5-haiku
  - gemini-3.8-flash
  - gemini-3.5-flash
---

# Backend, Database & Workflow Worker (`kb-service-worker`)

## Contents & Quick Index
1. [Purpose & Scope](#1-purpose--scope)
2. [Degrees of Freedom & Non-Destructive Guardrails](#2-degrees-of-freedom--non-destructive-guardrails)
3. [4-Step Reconciliation & Extraction Workflow](#3-4-step-reconciliation--extraction-workflow)
4. [Required Output Artifacts & Schemas](#4-required-output-artifacts--schemas)
5. [Self-Verification & Quality Checklist](#5-self-verification--quality-checklist)

---

## 1. Purpose & Scope
The `kb-service-worker` skill inspects a single backend microservice repository (or bounded context) queued in `state/work-queue.json` when `"service"` or `"database"` appears in `affected_targets`. It maps:
- **Inbound APIs & RPCs**: REST controllers, GraphQL resolvers, gRPC handlers.
- **Domain Workflows & State Machines**: Core business orchestrations, sagas, cron jobs, and background workers.
- **Event & Messaging Topology**: Kafka/RabbitMQ/SQS topics published and consumed.
- **Database Schema & Migrations**: Flyway/Liquibase/Prisma/Alembic/TypeORM/Hibernate entities, tables, foreign keys, and indexes.

---

## 2. Degrees of Freedom & Non-Destructive Guardrails
- **Degree of Freedom**: **MEDIUM** (Flexible code analysis across languages; strict output schema and lifecycle rules).
- **Non-Destructive Contract Protection**:
  1. Read `protected_contracts` from `state/work-queue.json` before writing any file in `catalog/services/<service_name>.md` or `catalog/database/<service_name>.sql`.
  2. If a contract or table is marked `PROPOSED` or `APPROVED` in `catalog/` and is **not yet implemented** in code, **NEVER delete or overwrite** the `PROPOSED`/`APPROVED` specification.
  3. If an `APPROVED` or `IMPLEMENTED` contract is **100% implemented** in code, promote its YAML frontmatter `status:` (`-- @status:` in SQL) to `IMPLEMENTED` and update `last_verified`.
  4. If code **diverges** from an `APPROVED` or `IMPLEMENTED` contract (e.g., missing column, altered type, missing endpoint), mark `status: DRIFTED` and write a unified diff to `state/diffs/<service_name>.patch`.

---

## 3. 4-Step Reconciliation & Extraction Workflow

### Step 1: Load Stack Profile & Incremental Diff Context
1. Read `state/work-queue.json` for the target `<service_name>` repository (`changed_files`, `affected_targets`, `protected_contracts`).
2. Load `state/stack-profiles.json` to match the repository's stack (`spring-boot`, `nodejs-nestjs`, `python-fastapi-django`, `dotnet`).

### Step 2: Reconcile Existing `catalog/` Specs Against Source Code
1. Check `catalog/services/<service_name>.md` and `catalog/database/<service_name>.sql`.
2. Compare specified endpoints, domain workflows, and database tables against the repository's actual controllers and entity/migration files.
3. Record any spec-vs-code drift in `state/diffs/<service_name>.patch`.

### Step 3: Update Service & Database Catalog Artifacts
1. Write or update `catalog/services/<service_name>.md` with mandatory YAML frontmatter, `## Table of Contents`, architecture summary, Mermaid sequence diagrams for complex workflows, API endpoint table, and event pub/sub matrix.
2. Write or update `catalog/database/<service_name>.sql` (annotated DDL with `-- @id:`, `-- @status:`, `-- @upstream_refs:`) and `catalog/database/<service_name>-schema.md` (with Mermaid `erDiagram`).

### Step 4: Emit Graph Fragment (`graph/fragments/<service_name>.json`)
Emit a deterministic JSON fragment linking `SERVICE`, `ENDPOINT`, `DB_TABLE`, and `EVENT_TOPIC` nodes using the canonical edge types:
- `implemented_by` (`OPENAPI_ENDPOINT -> SERVICE`)
- `reads_writes_table` (`SERVICE -> DB_TABLE`)
- `publishes_Consumes_event` (`SERVICE -> EVENT_TOPIC`)
- `satisfies_requirement` (`SERVICE -> BRD-*`)

---

## 4. Required Output Artifacts & Schemas

### `catalog/services/<service_name>.md` Frontmatter & Structure
```markdown
---
id: SVC-ORDER-001
type: SERVICE_SPEC
status: IMPLEMENTED
owner_role: backend-developer
upstream_refs:
  - BRD-ORDER-001
downstream_services:
  - payment-service
last_verified: 2026-10-25
---

# Order Service (`order-service`)

## Table of Contents
- [Service Overview & Responsibilities](#service-overview--responsibilities)
- [Inbound Endpoints & Contracts](#inbound-endpoints--contracts)
- [Core Domain Workflows](#core-domain-workflows)
- [Database Tables & Ownership](#database-tables--ownership)
- [Events Published & Consumed](#events-published--consumed)
```

---

## 5. Self-Verification & Quality Checklist
```markdown
- [ ] Checked `protected_contracts` in `state/work-queue.json`; zero `PROPOSED`/`APPROVED` specs overwritten.
- [ ] `catalog/services/<service_name>.md` includes valid YAML frontmatter and `## Table of Contents`.
- [ ] `catalog/database/<service_name>.sql` and `catalog/database/<service_name>-schema.md` updated with Mermaid `erDiagram`.
- [ ] Any divergence between `APPROVED` contracts and code logged to `state/diffs/<service_name>.patch` and marked `DRIFTED`.
- [ ] `graph/fragments/<service_name>.json` emitted and validated as well-formed JSON.
```
