---
name: kb-orchestrator
description: Master orchestrator for the Dual-Process Knowledge Base (Forward-Engineering AIDLC + Reverse-Engineering Code Discovery). Coordinates 3-tier incremental git-diff scanning, non-destructive contract protection, AIDLC lineage gates, cross-layer graph assembly, and offline viewer bundling.
degrees_of_freedom: low
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
---

# Knowledge Base Orchestrator (`kb-orchestrator`)

## Contents & Quick Index
1. [Purpose & Dual-Process Architecture](#1-purpose--dual-process-architecture)
2. [Degrees of Freedom & Operational Guardrails](#2-degrees-of-freedom--operational-guardrails)
3. [Environment Pre-Flight Verification](#3-environment-pre-flight-verification)
4. [Execution Pipeline & Deterministic Scripts](#4-execution-pipeline--deterministic-scripts)
5. [Document Lifecycle State Machine & Non-Destructive Protection](#5-document-lifecycle-state-machine--non-destructive-protection)
6. [Agent-First Markdown & Mandatory TOC Standard](#6-agent-first-markdown--mandatory-toc-standard)
7. [Self-Verification & Quality Checklist](#7-self-verification--quality-checklist)

---

## 1. Purpose & Dual-Process Architecture
The `kb-orchestrator` skill governs the **Platform Knowledge Base** in BOTH supported repository topologies:
- **Multi-Repo Control Plane (`workspace.repo_topology: "multi_repo"`, `kb_root: "."`)**: Dedicated KB repo (`catalog/`, `state/`, `graph/` at root) alongside sibling application, microservice, library, and infra repos in `../`.
- **Single-Repo / Monorepo Embedded KB (`workspace.repo_topology: "single_repo"`, `kb_root: "docs"`)**: Only `.agents/` and `docs/` live at the app root — all KB folders sit cleanly inside `docs/` (`docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`, `docs/llms.txt`, `docs/viewer.html`). All scripts (`scan_workspace.py`, `validate_aidlc_gate.py`, `build_master_graph.py`, `bundle_viewer_data.py`) auto-detect `docs/` when `docs/state/project-config.json` or `docs/catalog/` exists, scan **only the current repo**, ignore `docs/` KB folders in code diffs, and NEVER scan `../` sibling folders.

It bridges two continuous engineering streams:
- **Forward-Engineering (AIDLC Phase 1 & Phase 2)**: Product Managers, Business Analysts, Product Designers, and Principal Architects author `PROPOSED` artifacts in `catalog/inception/`, `catalog/change-requests/`, `catalog/domains/`, `catalog/frontend/`, `catalog/database/`, and `catalog/openapi/`. The orchestrator validates end-to-end lineage via `validate_aidlc_gate.py` and promotes complete sets to `APPROVED`.
- **Reverse-Engineering & Drift Reconciliation (AIDLC Phase 3)**: Extracts actual routes, components, services, database tables, and OpenAPI endpoints from either the embedded app repo (`single_repo`) or sibling repos (`multi_repo`), compares them against `APPROVED`/`IMPLEMENTED` contracts, logs drift to `state/diffs/<repo_name>.patch`, and assembles `graph/system-graph.json` and `viewer.html`.

---

## 2. Degrees of Freedom & Operational Guardrails
- **Degree of Freedom**: **LOW**
- **Strict Script Execution**: Always run the deterministic Python 3 standard-library scripts in `.agents/skills/kb-orchestrator/scripts/` (`install_into_repo.py`, `scan_workspace.py`, `validate_aidlc_gate.py`, `build_master_graph.py`, `bundle_viewer_data.py`, `sync_models.py`) rather than improvising ad-hoc shell regexes or manually editing `graph/system-graph.json`.
- **Zero External Dependencies**: All scripts in `skills/kb-orchestrator/scripts/` use **100% Python 3 standard library** (`os`, `sys`, `json`, `re`, `subprocess`, `hashlib`, `datetime`, `pathlib`) so they execute reliably in air-gapped or fresh environments.
- **Non-Destructive Contract Protection**: NEVER overwrite a `PROPOSED` or `APPROVED` specification in `catalog/` when source code has not yet implemented the feature.

---

## 3. Environment Pre-Flight Verification
Before running any Knowledge Base orchestration step, verify Python 3 availability:

```powershell
# PowerShell Pre-Flight Check
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "Python 3 is required to run kb-orchestrator scripts."
    exit 1
}
python --version
```

---

## 4. Execution Pipeline & Deterministic Scripts

### Step 1: 3-Tier Incremental Git-Diff & Lifecycle-Aware Scan
Run [`scripts/scan_workspace.py`](scripts/scan_workspace.py) to inspect sibling/target repositories and `catalog/` specs:
```powershell
python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root .
```
- **Tier 1 (Git Commit Hash Check)**: Compares `git rev-parse HEAD` against `last_indexed_commit` in `state/work-queue.json`. If identical and no lifecycle changes exist, sets `status: "UP_TO_DATE"`.
- **Tier 2 (Targeted `git diff --name-status` Filter)**: Maps modified files to `affected_targets`:
  - `*.sql`, `*.prisma`, `*migration*`, `*entity*` -> `["database", "service"]`
  - `*controller*`, `*route*`, `*api*`, `*openapi*`, `*swagger*` -> `["openapi", "service"]`
  - `*.component.ts`, `*.component.html`, `*.dart`, `*.tsx`, `*.scss`, `*theme*` -> `["frontend"]`
  - `Dockerfile`, `docker-compose*`, `*.tf`, `k8s/*`, `helm/*` -> `["infra"]`
- **Tier 3 (Non-Destructive Contract Protection)**: Scans `catalog/**` for `status: PROPOSED` or `status: APPROVED` (`info.x-lifecycle-status` in OpenAPI JSON, `-- @status:` in SQL) and populates `protected_contracts` so worker skills never overwrite unimplemented forward-engineering specs.

### Step 2: Automated AIDLC Lineage Gate Verification
Before transitioning from Phase 1 (Inception) to Phase 2 (Construction), run [`scripts/validate_aidlc_gate.py`](scripts/validate_aidlc_gate.py):
```powershell
python .agents/skills/kb-orchestrator/scripts/validate_aidlc_gate.py --kb-root . --promote
```
- Verifies that every `PROPOSED` feature has a complete, unbroken `upstream_refs` chain (`PRD -> BRD -> UI Route/Screen -> DB Schema -> OpenAPI Contract`).
- Writes `state/aidlc-gate-status.json` (`PASS` or `BLOCKED` with missing link diagnostics).
- When `--promote` is passed and status is `PASS`, automatically transitions validated `PROPOSED` artifacts to `APPROVED`.

### Step 3: Worker Dispatch (Incremental Only & Read-Only Source Guard)
Dispatch specialized worker skills (`kb-service-worker`, `kb-frontend-worker`, `kb-openapi-worker`, `kb-asyncapi-worker`, `kb-infra-worker`, `kb-sad-generator`) **only** for repositories in `state/work-queue.json` with `status` in `["FULL_SCAN", "DELTA_SCAN", "CONTRACT_AUDIT_ONLY"]` and only for domains listed in `affected_targets`.
- Confirm every original source repository remains **strictly read-only** (`git status --porcelain` empty).
- Never trust in-repo `swagger.json`/`openapi.yaml` or stale prose docs — verify strictly against live executable source code and resolved config/ConfigMaps.
- After workers finish and pass validation (`validate_openapi.py` and `validate_asyncapi.py`), commit verified 40-char SHAs with:
  ```powershell
  python .agents/skills/kb-openapi-worker/scripts/validate_openapi.py --all --kb-root . --ledger state/scan-ledger.json
  python .agents/skills/kb-asyncapi-worker/scripts/validate_asyncapi.py --kb-root .
  python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root . --commit-ledger
  ```
  *(Note: `scan_workspace.py` intentionally does **not** advance `last_commit` on non-trivial changes until `--commit-ledger` is passed after verification so failed runs are never silently skipped.)*

### Step 4: Master Graph Assembly, Auto-TOC & Offline Viewer Bundling
After workers emit their fragments in `graph/fragments/`, execute [`scripts/build_master_graph.py`](scripts/build_master_graph.py):
```powershell
python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .
```
This script:
1. Parses YAML frontmatter across `catalog/**/*.md`, `catalog/openapi/*.json`, and `catalog/database/*.sql` to emit `graph/fragments/requirements-trace.json`.
2. Merges all `graph/fragments/*.json` into `graph/system-graph.json` with all 7 cross-layer edge types (`satisfies_requirement`, `maps_to_ui_route`, `renders_component`, `calls_endpoint`, `implemented_by`, `reads_writes_table`, `publishes_Consumes_event`).
3. Enforces and auto-injects the mandatory `## Table of Contents` at the top of every `catalog/**/*.md` file.
4. Generates `llms.txt`, `catalog/SYSTEM_MAP.md`, `catalog/database/ER_DIAGRAMS.md`, and `catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`.
5. Invokes [`scripts/bundle_viewer_data.py`](scripts/bundle_viewer_data.py) to compile `graph/viewer-bundle.js` (`window.__KB_DATA__`) and ensure the self-contained 5-Tab `viewer.html` portal is up to date (pass `--refresh-viewer` to `bundle_viewer_data.py` whenever upgrading `viewer.html` to the latest node-driven template).

### Mandatory `viewer.html` Main Page (Tab 1: System Graph) Standard
Whenever generating, refreshing, or auditing `viewer.html`, Tab 1 (**Interactive System Graph**) MUST be **100% node-driven from the project's actual `graph/system-graph.json` (`nodes[]` and `edges[]`)**:
- **Dynamic Categorization & Counts**: Derive node-type filter controls, live counts (`visible / total`), Cytoscape node colors/shapes, and layer-based group presets dynamically at runtime from the project's actual `node.type` and `node.layer` schema — NEVER hardcode fixed generic archetypes or static filter lists.
- **Real-Property Search & Edge-Driven Lineage**: Search across every real property and custom schema field on each node object, and compute upstream/downstream lineage highlighting directly from real `system-graph.json` edges (with `edge.type` visibility and `1-hop` vs. `full-lineage` toggle).
- **Schema-Driven Node Inspector & Neighbours**: Render the Node Inspector strictly from the selected node's actual keys/values (zero hardcoded placeholder rows) plus clickable **Incoming (Upstream)** and **Outgoing (Downstream)** connected neighbours grouped by real `edge.type` and cross-tab links to bundled Markdown/OpenAPI/SQL artifacts.

---

## 5. Document Lifecycle State Machine & Non-Destructive Protection
Every artifact in `catalog/` and `state/` is governed by five states:
- `PROPOSED`: Drafted during Phase 1 (Inception) by PM, BA, Designer, or Architect.
- `APPROVED`: Verified by `validate_aidlc_gate.py` with 100% traceability and Lead Reviewer `STATUS: OK`.
- `IMPLEMENTED`: Verified by `kb-drift-auditor` / worker skills as 100% present in production code.
- `DRIFTED`: Production code diverged from an `APPROVED` or `IMPLEMENTED` contract; unified diff written to `state/diffs/<repo_name>.patch`.
- `DEPRECATED`: Superseded by a newer specification or retired service.

### Mandatory YAML Frontmatter Schema for Markdown Artifacts
```yaml
---
id: BRD-AUTH-001
type: BRD # PRD | BRD | ANALYTICS | WIREFRAME | DESIGN_TOKENS | FRONTEND_SPEC | DB_SCHEMA | OPENAPI | SAD | ADR | SERVICE_SPEC
status: PROPOSED # PROPOSED | APPROVED | IMPLEMENTED | DRIFTED | DEPRECATED
owner_role: business-analyst
upstream_refs:
  - PRD-AUTH-001
downstream_services:
  - identity-service
last_verified: 2026-10-25
---
```

---

## 6. Agent-First Markdown & Mandatory TOC Standard
To enable O(1) token-efficient reading by subagents (`read_file` with `StartLine`/`EndLine`), **every** Markdown document in `catalog/` MUST contain an explicit `## Table of Contents` immediately after its YAML frontmatter and H1 title. `build_master_graph.py` automatically validates and repairs missing TOC blocks.

---

## 7. Self-Verification & Quality Checklist
Copy and tick this checklist before completing any `kb-orchestrator` run:

```markdown
- [ ] Pre-flight Python 3 check passed (`python --version`).
- [ ] `scan_workspace.py` executed; `state/stack-profiles.json`, `state/work-queue.json`, and `state/feature-lifecycle-ledger.json` updated.
- [ ] No `PROPOSED` or `APPROVED` contracts in `protected_contracts` were overwritten by unimplemented code scans.
- [ ] `validate_aidlc_gate.py` executed; `state/aidlc-gate-status.json` verified.
- [ ] Source repositories remained strictly read-only (`git status --porcelain` empty) and live source code (not stale in-repo specs/docs) was used as ground truth.
- [ ] `validate_openapi.py` and `validate_asyncapi.py` passed with 0 errors and full 40-char commit-SHA parity (`scan-ledger.json`, `asyncapi-ledger.json`, OpenAPI `info.x-commit-sha`, AsyncAPI `info.x-service-commits`, and service doc `last_commit`/`kafka_last_commit`).
- [ ] `build_master_graph.py` & `bundle_viewer_data.py` executed with 0 errors.
- [ ] Every Markdown file in `catalog/` contains valid YAML frontmatter and a `## Table of Contents` section.
- [ ] `graph/system-graph.json`, `graph/viewer-bundle.js`, `viewer.html`, and `llms.txt` are generated and synchronized.
- [ ] `viewer.html` Tab 1 System Graph derives filters, live counts, Cytoscape colors/shapes, group presets, search, lineage highlighting, and node inspector + connected neighbours dynamically from `system-graph.json` (zero hardcoded generic archetypes or placeholders).
```
