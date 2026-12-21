---
description: Universal 9-Step Antigravity Playbook for bootstrapping, incrementally syncing, auditing, and bundling the Dual-Process Knowledge Base (Forward-Engineering AIDLC + Reverse-Engineering Code Discovery).
---

# Dual-Process Knowledge Base Playbook (`/kb-dual-process-playbook`)

## Contents & Quick Index
- [1. Overview & Dual-Process Directory Topology](#1-overview--dual-process-directory-topology)
- [2. Step 1: Bootstrap the Knowledge Base Workspace](#2-step-1-bootstrap-the-knowledge-base-workspace)
- [3. Step 2: Run the 3-Tier Incremental & Lifecycle Scanner](#3-step-2-run-the-3-tier-incremental--lifecycle-scanner)
- [4. Step 3: Forward-Engineering AIDLC Gate (`PROPOSED -> APPROVED`)](#4-step-3-forward-engineering-aidlc-gate-proposed---approved)
- [5. Step 4: Backend, Database & Workflow Extraction (`kb-service-worker`)](#5-step-4-backend-database--workflow-extraction-kb-service-worker)
- [6. Step 5: 4-Tier Frontend & Design Token Extraction (`kb-frontend-worker`)](#6-step-5-4-tier-frontend--design-token-extraction-kb-frontend-worker)
- [7. Step 6: OpenAPI 3.x Contract Audit (`kb-openapi-worker`) & AsyncAPI 3.0.0 (`kb-asyncapi-worker`)](#7-step-6-openapi-3x-contract-audit-kb-openapi-worker--asyncapi-300-kb-asyncapi-worker)
- [8. Step 7: Optional Infrastructure Extraction (`kb-infra-worker`)](#8-step-7-optional-infrastructure-extraction-kb-infra-worker)
- [9. Step 8: Corporate SAD & Resumable 4-Question Interview (`kb-sad-generator`)](#9-step-8-corporate-sad--resumable-4-question-interview-kb-sad-generator)
- [10. Step 9: Master Graph Assembly, Auto-TOC & Offline Portal Bundling](#10-step-9-master-graph-assembly-auto-toc--offline-portal-bundling)

---

## 1. Overview & Dual-Process Directory Topology
This playbook operationalizes the **V10 Dual-Process Knowledge Base** across any polyglot multi-repo or monorepo workspace:
```text
platform-knowledge-base/
├── .agents/                          # Reusable Antigravity V10 Agent & Skill Stack
├── state/
│   ├── stack-profiles.json           # Polyglot framework detection markers & globs
│   ├── work-queue.json               # Incremental git-diff queue & protected_contracts
│   ├── scan-ledger.json              # Full 40-char HEAD SHA baseline (advanced via --commit-ledger)
│   ├── asyncapi-ledger.json          # Full 40-char HEAD SHA baseline for messaging/ConfigMap diffs
│   ├── feature-lifecycle-ledger.json # Master lifecycle status ledger (PROPOSED..DEPRECATED)
│   ├── aidlc-gate-status.json        # Automated Phase 1 -> Phase 2 verification report
│   ├── sad-questionnaire.json        # Resumable 4-question Corporate SAD interview state
│   └── diffs/                        # Spec-vs-Code unified drift patches (<repo>.patch)
├── catalog/
│   ├── SYSTEM_MAP.md                 # Master cross-layer traceability matrix
│   ├── inception/{prd,brd,analytics} # Product & Business requirements
│   ├── architecture/{SAD.md,adr/}    # Corporate 15-section SAD & 9-Pattern ADRs
│   ├── services/                     # Backend service & workflow catalogs
│   ├── frontend/{wireframes,design-tokens} # 4-Tier UI hierarchy & design tokens
│   ├── openapi/                      # Machine-readable .openapi.json & API guides
│   ├── asyncapi/schemas/             # AsyncAPI 3.0.0 specs & Draft 2020-12 JSON Schemas
│   ├── database/{ER_DIAGRAMS.md,migrations} # Annotated SQL DDL & Mermaid ER diagrams
│   └── infrastructure/               # Docker, K8s, Terraform & CI/CD topology
├── graph/
│   ├── fragments/                    # Per-worker JSON graph fragments
│   ├── system-graph.json             # Master stitched 7-edge-type system graph
│   └── viewer-bundle.js              # Offline JS data bundle (window.__KB_DATA__)
├── viewer.html                       # Self-contained 5-Tab Offline Interactive Portal
└── llms.txt                          # Root AI context index
```

---

## 2. Step 1: Bootstrap the Knowledge Base Workspace
Copy this repository into `.agents/` inside your project or `platform-knowledge-base` root and initialize the directory tree and `state/stack-profiles.json` by running `scan_workspace.py`.

---

## 3. Step 2: Run the 3-Tier Incremental & Lifecycle Scanner
// turbo
```powershell
python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root .
```
- Inspects `git rev-parse HEAD` vs `last_indexed_commit`.
- Computes `affected_targets` (`service`, `database`, `openapi`, `frontend`, `infra`) via `git diff --name-status`.
- Populates `protected_contracts` so `PROPOSED` and `APPROVED` specs are never overwritten by unimplemented code scans.

---

## 4. Step 3: Forward-Engineering AIDLC Gate (`PROPOSED -> APPROVED`)
// turbo
```powershell
python .agents/skills/kb-orchestrator/scripts/validate_aidlc_gate.py --kb-root . --promote
```
- Verifies unbroken `PRD -> BRD -> UI Route/Design -> DB Schema -> OpenAPI Contract` lineage and promotes validated `PROPOSED` artifacts to `APPROVED`.

---

## 5. Step 4: Backend, Database & Workflow Extraction (`kb-service-worker`)
For each `PENDING` repository in `state/work-queue.json` with `"service"` or `"database"` in `affected_targets`, execute `skills/kb-service-worker` to update `catalog/services/<service>.md`, `catalog/database/<service>.sql`, `state/diffs/<service>.patch`, and `graph/fragments/<service>.json`.

---

## 6. Step 5: 4-Tier Frontend & Design Token Extraction (`kb-frontend-worker`)
For each `PENDING` repository with `"frontend"` in `affected_targets`, execute `skills/kb-frontend-worker` to extract the 4-Tier Frontend Hierarchy (`Route -> Page/Screen -> Feature Component -> Shared Atomic Component`), trace 2-Hop State-to-HTTP API calls (`triggers_api_calls`), and update `catalog/frontend/<app>.md`, `catalog/frontend/design-tokens/<app>-tokens.md`, and `graph/fragments/<app>-frontend.json`.

---

## 7. Step 6: OpenAPI 3.x Contract Audit (`kb-openapi-worker`) & AsyncAPI 3.0.0 (`kb-asyncapi-worker`)
For each queued repository with `"openapi"` in `affected_targets`, execute `skills/kb-openapi-worker` directly from live executable source code (never trusting in-repo Swagger/OpenAPI files), reconcile against `catalog/openapi/<service>.openapi.json`, run `validate_openapi.py --all --kb-root . --ledger state/scan-ledger.json`, and preserve async sections (`publishes`, `subscribes`, `kafka_last_commit`, `## Asynchronous Events`) in `catalog/services/<service>.md`.

For messaging/event-mesh changes (`"asyncapi"` in `affected_targets` or shared-library/ConfigMap repo updates), execute `skills/kb-asyncapi-worker` (`scan_asyncapi_changes.py` & `validate_asyncapi.py`) to keep `catalog/asyncapi/*.asyncapi.json`, `catalog/asyncapi/schemas/*.schema.json`, and `state/asyncapi-ledger.json` synced to full 40-char `HEAD` SHAs. For a full strict source-code audit report with `file:line` evidence, run `/kb-backend-audit`.

After workers and validators pass with 0 errors, advance ledgers explicitly:
```powershell
python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root . --commit-ledger
python .agents/skills/kb-asyncapi-worker/scripts/scan_asyncapi_changes.py --kb-root . --init-ledger
```

---

## 8. Step 7: Optional Infrastructure Extraction (`kb-infra-worker`)
When `"infra"` is in `affected_targets`, execute `skills/kb-infra-worker` to document Docker, Kubernetes, Terraform, and CI/CD configurations in `catalog/infrastructure/<repo>-infra.md` (with zero plaintext secrets).

---

## 9. Step 8: Corporate SAD & Resumable 4-Question Interview (`kb-sad-generator`)
Execute `skills/kb-sad-generator` (via `architect` / `principal-architect`) to synthesize the 15-section Corporate SAD in `catalog/architecture/SAD.md` (~70% automated system facts + ~30% human context via at most 4 questions per turn in `state/sad-questionnaire.json`).

---

## 10. Step 9: Master Graph Assembly, Auto-TOC & Offline Portal Bundling
// turbo
```powershell
python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .
```
- Generates `graph/fragments/requirements-trace.json`, merges all fragments into `graph/system-graph.json` (including a live `schema` summary of discovered `node.type`, `node.layer`, `edge.type`, and `node_fields`), enforces `## Table of Contents` across `catalog/**/*.md`, updates `llms.txt` and `catalog/SYSTEM_MAP.md`, and runs `bundle_viewer_data.py` to produce `graph/viewer-bundle.js` and the 5-Tab `viewer.html` portal.
- **Node-Driven Main Page (`viewer.html` Tab 1):** Ensure Tab 1 builds its Cytoscape graph, node-type filters, live counts, colors/shapes, group presets, real-property search, multi-hop lineage edge highlighting, and node inspector + connected neighbours dynamically from the project's actual `system-graph.json` `nodes[]` and `edges[]` (zero hardcoded generic archetypes or placeholder fields). Run `bundle_viewer_data.py --kb-root . --refresh-viewer` to upgrade an existing `viewer.html`.
