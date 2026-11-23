---
name: kb-openapi-worker
description: OpenAPI 3.0/3.1 Specification & Contract Audit Worker. Extracts, validates, and reconciles machine-readable OpenAPI JSON contracts and Markdown API guides from backend controllers, annotations, or spec files while enforcing non-destructive contract protection.
degrees_of_freedom: low
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
---

# OpenAPI Specification & Contract Audit Worker (`kb-openapi-worker`)

## Contents & Quick Index
1. [Purpose & Contract-First Governance](#1-purpose--contract-first-governance)
2. [Degrees of Freedom & Lifecycle Metadata Standard](#2-degrees-of-freedom--lifecycle-metadata-standard)
3. [Extraction & Drift Reconciliation Workflow](#3-extraction--drift-reconciliation-workflow)
4. [Required Output Artifacts](#4-required-output-artifacts)
5. [Self-Verification & Quality Checklist](#5-self-verification--quality-checklist)

---

## 1. Purpose & Contract-First Governance
The `kb-openapi-worker` skill maintains the single source of truth for REST/HTTP API contracts in `catalog/openapi/<service_name>.openapi.json` and `catalog/openapi/<service_name>-api.md`. It bridges:
- **Forward-Engineering**: Principal Architects author `PROPOSED` OpenAPI 3.0/3.1 specs during Phase 1 (Inception), which are promoted to `APPROVED` by `validate_aidlc_gate.py`.
- **Reverse-Engineering & Contract Audit**: Audits backend controllers (`@RestController`, `@Controller`, `APIRouter`, `[ApiController]`), DTOs/schemas, and security guards against the catalog spec.

---

## 2. Degrees of Freedom & Lifecycle Metadata Standard
- **Degree of Freedom**: **LOW** (Strict adherence to OpenAPI 3.0.3 / 3.1.0 JSON schema and lifecycle extension fields).
- **Mandatory OpenAPI `info` Extensions**:
  Every `catalog/openapi/<service_name>.openapi.json` file MUST include:
  ```json
  {
    "openapi": "3.0.3",
    "info": {
      "title": "Order Service API",
      "version": "1.0.0",
      "x-contract-id": "OPENAPI-ORDER-001",
      "x-lifecycle-status": "APPROVED",
      "x-upstream-refs": ["BRD-ORDER-001", "UI-CHECKOUT-001"],
      "x-last-verified": "2026-10-25"
    }
  }
  ```

---

## 3. Extraction & Drift Reconciliation Workflow

### Step 1: Check `protected_contracts`
Inspect `state/work-queue.json`. If `catalog/openapi/<service_name>.openapi.json` is in `protected_contracts` (`PROPOSED` or `APPROVED`):
- Do **NOT** delete unimplemented paths or schemas when scanning code.
- Compare each path/method/DTO in code against the contract:
  - If 100% of paths, status codes, and request/response schemas are implemented in code, update `info.x-lifecycle-status` to `"IMPLEMENTED"`.
  - If code modifies a path, HTTP method, required property, or auth scheme incompatibly with the `APPROVED` contract, set `info.x-lifecycle-status` to `"DRIFTED"` and append a unified diff to `state/diffs/<service_name>.patch`.

### Step 2: Generate/Update Markdown API Companion (`catalog/openapi/<service_name>-api.md`)
Create or update the human- and agent-readable companion doc with YAML frontmatter, `## Table of Contents`, authentication matrix, endpoint summary table, and error code catalog.

### Step 2B: External API Documentation & Soft-404 Verification
Whenever an OpenAPI contract or companion doc references an external third-party API URL:
- **Never trust HTTP `200 OK` alone** — inspect the actual page content to confirm it is NOT a Soft-404 (`"404"`, `"Page not found"`, login wall, generic redirect, or empty SPA shell) and that the exact endpoint path, HTTP method, version, auth scheme, and schema exist on the page.
- Record the verified URL, API version, and verification date (`last_verified`). If verification fails, halt and ask the user rather than guessing schemas.

### Step 3: Emit OpenAPI Graph Nodes (`graph/fragments/<service_name>-openapi.json`)
Emit `OPENAPI_ENDPOINT` nodes for each `(method, normalized_path)` pair and link them:
- `satisfies_requirement` (`OPENAPI_ENDPOINT -> BRD-*`)
- `implemented_by` (`OPENAPI_ENDPOINT -> SERVICE`)

---

## 4. Required Output Artifacts
1. `catalog/openapi/<service_name>.openapi.json` (Valid OpenAPI 3.0/3.1 JSON).
2. `catalog/openapi/<service_name>-api.md` (Markdown companion with `## Table of Contents`).
3. `graph/fragments/<service_name>-openapi.json` (Endpoint nodes and cross-layer edges).

---

## 5. Self-Verification & Quality Checklist
```markdown
- [ ] `catalog/openapi/<service_name>.openapi.json` parses as valid JSON with `openapi: "3.0.3"` or `"3.1.0"`.
- [ ] `info.x-contract-id`, `info.x-lifecycle-status`, and `info.x-upstream-refs` are populated.
- [ ] No `PROPOSED` or `APPROVED` endpoints were removed when scanning partially implemented code.
- [ ] All endpoint paths in `graph/fragments/<service_name>-openapi.json` use normalized `{param}` placeholders.
- [ ] `catalog/openapi/<service_name>-api.md` includes YAML frontmatter and `## Table of Contents`.
```
