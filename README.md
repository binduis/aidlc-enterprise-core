---
id: doc:platform-knowledge-base-readme
type: domain
status: IMPLEMENTED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: 2026-11-08
---

# Platform Knowledge Base & V10.1 Autonomous AIDLC Control Plane (`README.md`)

## Table of Contents
- [1. Repository Purpose & Multi-Repo Parent Folder Model](#1-repository-purpose--multi-repo-parent-folder-model) — How this repository acts as the centralized Knowledge Base alongside sibling code repositories
- [2. Step-by-Step Guide: How to Use `KB_PLAYBOOK.md` with an AI Tool to Generate the Knowledge Base](#2-step-by-step-guide-how-to-use-kb_playbookmd-with-an-ai-tool-to-generate-the-knowledge-base) — Complete instructions for generating and maintaining the KB across all parent-folder repositories
- [3. How to Use `AIDLC_BLUEPRINT.md` for Forward Specification & Autonomous Delivery](#3-how-to-use-aidlc_blueprintmd-for-forward-specification--autonomous-delivery) — Running the 3-Phase Closed-Loop AIDLC (`/sdlc-orchestration`)
- [4. Full Annotated Directory Hierarchy](#4-full-annotated-directory-hierarchy) — Complete directory tree of `.agents/`, `state/`, `catalog/`, `graph/`, and root playbooks
- [5. Document Lifecycle & Non-Destructive Contract Protection](#5-document-lifecycle--non-destructive-contract-protection) — `PROPOSED -> APPROVED -> IMPLEMENTED -> DRIFTED` governance
- [6. Declarative Agent Personas & Paired Reviewers (21 Personas, 49 Skills)](#6-declarative-agent-personas--paired-reviewers-21-personas-49-skills) — Full agent roster and paired adversarial reviewers
- [7. Framework Release History & Versioning](#7-framework-release-history--versioning) — Version progression and release notes

---

## 1. Repository Purpose & Multi-Repo Parent Folder Model
This repository is the **Authoritative Platform Knowledge Base & V10.1 AIDLC Control Plane**. No application source code lives inside this repository. Instead, **you place this repository inside a parent workspace folder alongside all of your application, microservice, frontend, workflow, and infrastructure repositories**:

```text
<Parent-Workspace-Folder>/                  <-- Contains all your project repositories
├── platform-knowledge-base/                <-- THIS REPOSITORY (updated with the generated KB)
│   ├── .agents/                            <-- 21 Personas, 49 Skills, Workflows, Rules & Python Scripts
│   ├── state/                              <-- Incremental Git-Diff Ledgers, Work Queue & Drift Patches
│   ├── catalog/                            <-- Generated & Forward-Authored Docs, OpenAPI, DB Schemas & 4-Tier UI
│   ├── graph/                              <-- Stitched Cross-Layer System Graph & Offline Bundle
│   ├── AIDLC_BLUEPRINT.md                  <-- V10.1 Multi-Agent Software Factory Blueprint
│   ├── KB_PLAYBOOK.md                      <-- 9-Step Prompt Playbook to Generate & Sync the Knowledge Base
│   ├── viewer.html                         <-- Self-Contained 5-Tab Offline Interactive Portal
│   └── llms.txt                            <-- Root AI Context Index
├── customer-portal-ui/                     <-- Sibling Repo 1 (e.g., Angular / Flutter Frontend)
├── mobile-app-flutter/                     <-- Sibling Repo 2 (e.g., Flutter Mobile/Web App)
├── identity-service/                       <-- Sibling Repo 3 (e.g., Go / Java / Python / Node Microservice)
├── billing-service/                        <-- Sibling Repo 4 (e.g., Backend Microservice)
├── data-workflows-stepfuncs/               <-- Sibling Repo 5 (e.g., AWS Step Functions / Batch DAGs)
└── platform-infra/                         <-- Sibling Repo 6 (Optional: Terraform / K8s / Helm / CI-CD)
```

Whenever your AI coding tool (Antigravity, Claude Code, Cursor, etc.) runs inside this repository, it scans the sibling repositories in the **parent folder (`../`)** read-only and writes all generated architecture catalogs, OpenAPI 3.x specs, SQL DDL schemas, 4-Tier Frontend maps, drift patches, and interactive graphs **directly into this repository** (`catalog/`, `state/`, `graph/`, `viewer.html`, `llms.txt`).

---

## 2. Step-by-Step Guide: How to Use `KB_PLAYBOOK.md` with an AI Tool to Generate the Knowledge Base

[`KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md) contains **copy-paste-ready prompts** (Prompts 1 through 9) and automated workflows (`/kb-dual-process-playbook`) that drive any AI coding assistant to reverse-engineer all sibling repositories in `../` and reconcile them with forward specifications in `catalog/`.

### Prerequisites
1. Clone or place this repository inside the parent folder that holds all your service and frontend Git repositories.
2. Open **this repository** (or the parent workspace root) in your AI IDE/tool (e.g., Google Antigravity).
3. Ensure `python` (Python 3 standard library only — zero `pip` packages required) and `git` are available in your terminal.

---

### Option A: One-Command Automated Execution (Antigravity Slash Workflow)
In Antigravity Chat, simply trigger the built-in workflow:
```text
/kb-dual-process-playbook
```
Or ask the agent directly:
> *"Follow [`KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md) and `.agents/skills/kb-orchestrator/SKILL.md` to scan all sibling repositories in `../`, generate the full catalog and 4-tier frontend/backend/OpenAPI/DB specs, and bundle the offline viewer."*

---

### Option B: Step-by-Step Guided Execution Using `KB_PLAYBOOK.md` Prompts
Open [`KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md) and copy-paste each prompt sequentially into your AI tool:

1. **Step 1 — Workspace Discovery & Tech-Stack Inventory ([Prompt 1 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#2-step-1-workspace-discovery-dual-process-bootstrap--tech-stack-profiling))**:
   - The AI tool inspects all sibling folders in `../` without modifying them, classifies each repository by Archetype (`microservice`, `frontend`, `step-functions-monorepo`, `infra`, `shared-library`) and Tech Stack (`golang`, `java`, `python`, `angular`, `flutter`, `php`, `infra`), and writes [`state/workspace-inventory.md`](file:///c:/Projects/AG/AG_Skills_Rules/state/workspace-inventory.md).

2. **Step 2 — Run the Incremental Scanner ([Prompt 2 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#3-step-2-lifecycle-aware-incremental-scanner--master-graph-scripts))**:
   - Runs [`scan_workspace.py`](file:///c:/Projects/AG/AG_Skills_Rules/.agents/skills/kb-orchestrator/scripts/scan_workspace.py):
     ```powershell
     python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root .
     ```
   - Compares each sibling repository's `git rev-parse HEAD` against [`state/scan-ledger.json`](file:///c:/Projects/AG/AG_Skills_Rules/state/scan-ledger.json), protects any `PROPOSED` or `APPROVED` specs in [`state/feature-lifecycle-ledger.json`](file:///c:/Projects/AG/AG_Skills_Rules/state/feature-lifecycle-ledger.json), and queues repositories needing `FULL_SCAN`, `DELTA_SCAN`, or `CONTRACT_AUDIT_ONLY` in [`state/work-queue.json`](file:///c:/Projects/AG/AG_Skills_Rules/state/work-queue.json).

3. **Step 3 — Verify Modular Skills ([Prompt 3 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#4-step-3-modular-agent--sub-agent-skill-definitions))**:
   - Confirms the 6 Knowledge Base skills in `.agents/skills/` (`kb-orchestrator`, `kb-service-worker`, `kb-frontend-worker`, `kb-openapi-worker`, `kb-infra-worker`, `kb-sad-generator`) are loaded.

4. **Step 4 — Batch Repository Scan & Catalog Generation ([Prompt 4 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#5-step-4-execute-baseline-scan-non-destructive-contract-audit--catalog-generation))**:
   - Paste **Prompt 4** into your AI tool. The AI processes queued sibling repositories in clean batches of up to 8 repos at a time:
     - **Frontend Repos (Angular / Flutter)**: Uses `kb-frontend-worker` to extract the **4-Tier Frontend Hierarchy** (`Tier 1 Route -> Tier 2 Page/Screen -> Tier 3 Feature Component -> Tier 4 Shared Atomic Component`), resolves **2-Hop State-to-HTTP API calls**, and writes:
       - `catalog/frontend/<repo>-PAGES_AND_ROUTING.md`
       - `catalog/frontend/<repo>-REUSABLE_COMPONENTS.md`
       - `catalog/frontend/DESIGN.md`
       - `graph/fragments/<repo>.json`
     - **Backend & Workflow Repos**: Uses `kb-service-worker` and `kb-openapi-worker` to extract controllers, domain modules, Step Function DAGs, SQL schemas, and OpenAPI 3.0.3 specs into:
       - `catalog/services/<repo>.md`
       - `catalog/database/schemas/<repo>.sql`
       - `catalog/openapi/<repo>.openapi.json`
       - `catalog/workflows/<workflow>.md`
       - `graph/fragments/<repo>.json`
     - **Non-Destructive Contract Audit**: If a `PROPOSED` or `APPROVED` contract already exists for a repo, the AI **never overwrites it**—it logs missing endpoints or schema drift to `state/diffs/<repo>.patch` and only transitions status to `IMPLEMENTED` when the code 100% matches.
   - Reply **"Continue with the next batch"** until all sibling repositories in `state/work-queue.json` are processed.

5. **Step 5 (Optional) — Infrastructure Scan ([Prompt 5 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#6-step-5-optional-infrastructure-repository-scan--cross-service-reconciliation))**:
   - Parses Terraform, Helm, K8s, Ingress, and observability configs in your infra repo into `catalog/infrastructure/*.md` and [`catalog/MISSING_SERVICES_AUDIT.md`](file:///c:/Projects/AG/AG_Skills_Rules/catalog/MISSING_SERVICES_AUDIT.md).

6. **Step 6 — Synthesize Platform Architecture, ER Diagrams & OpenAPI Guide ([Prompt 6 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#7-step-6-synthesize-master-architecture-er-diagrams--openapi-portal))**:
   - Populates [`catalog/FULL_PLATFORM_ARCHITECTURE.md`](file:///c:/Projects/AG/AG_Skills_Rules/catalog/FULL_PLATFORM_ARCHITECTURE.md) (6 master Mermaid diagrams), [`catalog/database/ER_DIAGRAMS.md`](file:///c:/Projects/AG/AG_Skills_Rules/catalog/database/ER_DIAGRAMS.md), and [`catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`](file:///c:/Projects/AG/AG_Skills_Rules/catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md).

7. **Step 7 — Corporate SAD & Resumable 4-Question Interview ([Prompts 7A & 7B in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#8-step-7-corporate-software-architecture-document-sad--resumable-interview))**:
   - Synthesizes [`catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`](file:///c:/Projects/AG/AG_Skills_Rules/catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md) (~70% automated system facts) and interviews you in batches of **at most 4 questions at a time** (persisted in [`state/sad-questionnaire.json`](file:///c:/Projects/AG/AG_Skills_Rules/state/sad-questionnaire.json)) for the remaining ~30% business, SLA, and compliance context.

8. **Step 8 — Routine Incremental Delta Sync ([Prompt 8 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#9-step-8-routine-incremental-delta-scan--contract-drift-audit))**:
   - Whenever developers push new Git commits to any sibling repository in `../` or architects add new `PROPOSED`/`APPROVED` specs in `catalog/`, run **Prompt 8** (or `scan_workspace.py` + `build_master_graph.py`) to perform a fast delta-only update.

9. **Step 9 — Bundle & Open the 5-Tab Offline Viewer ([Prompt 9 in `KB_PLAYBOOK.md`](file:///c:/Projects/AG/AG_Skills_Rules/KB_PLAYBOOK.md#10-step-9-interactive-5-tab-architecture-reader-openapi-4-tier-ui--drift-viewer))**:
   - Run:
     ```powershell
     python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .
     ```
   - This automatically runs [`bundle_viewer_data.py`](file:///c:/Projects/AG/AG_Skills_Rules/.agents/skills/kb-orchestrator/scripts/bundle_viewer_data.py), compiling [`graph/viewer-bundle.js`](file:///c:/Projects/AG/AG_Skills_Rules/graph/viewer-bundle.js) (`window.__KB_DATA__`) and updating [`viewer.html`](file:///c:/Projects/AG/AG_Skills_Rules/viewer.html). Double-click `viewer.html` in any browser (works 100% offline via `file://` with zero CORS errors).

---

## 3. How to Use `AIDLC_BLUEPRINT.md` for Forward Specification & Autonomous Delivery
[`AIDLC_BLUEPRINT.md`](file:///c:/Projects/AG/AG_Skills_Rules/AIDLC_BLUEPRINT.md) defines the **3-Phase Closed-Loop Agent-Driven Software Factory** orchestrated via `/sdlc-orchestration` ([`.agents/workflows/sdlc-orchestration.md`](file:///c:/Projects/AG/AG_Skills_Rules/.agents/workflows/sdlc-orchestration.md)):
1. **Phase 1: Forward Specification (`PROPOSED` -> `APPROVED`)**:
   - `product-manager` (reviewed by `lead-product-reviewer`) authors PRDs in `catalog/inception/prd/`.
   - `business-analyst` (reviewed by `lead-ba-reviewer`) authors BRDs & NFRs in `catalog/inception/brd/` and analytics in `catalog/inception/analytics/`.
   - `principal-architect` (reviewed by `lead-architect-reviewer`) performs **Stage 1 Unit Segregation** (`catalog/domains/`), followed by `product-designer` (reviewed by `lead-design-reviewer`, with a mandatory **2-Screen User Checkpoint** and Stitch MCP integration) authoring `catalog/frontend/DESIGN.md` and 4-Tier UI specs, and **Stage 2 Technical Design** (9-Pattern Evaluation Matrix, OpenAPI contracts, DB schemas, and Corporate SAD).
   - **Automated Verification Gate**: [`validate_aidlc_gate.py`](file:///c:/Projects/AG/AG_Skills_Rules/.agents/skills/kb-orchestrator/scripts/validate_aidlc_gate.py) verifies 100% lineage (`PRD -> BRD -> UI -> DB -> OpenAPI`) and promotes `PROPOSED` specs to `APPROVED`.
2. **Phase 2: Parallel Execution (Target Code Repositories in `../`)**:
   - `agile-planner`, `backend-developer`, `frontend-developer`, `qa-sdet`, and `devops-engineer` (each paired with their `lead-*-reviewer`) implement and test the `APPROVED` specifications in the target repositories.
3. **Phase 3: Continuous Drift Reconciliation**:
   - `kb-drift-auditor` (reviewed by `lead-kb-drift-reviewer`) scans the target repositories in `../`, promotes accurately implemented contracts from `APPROVED` to `IMPLEMENTED`, or flags divergences as `DRIFTED` in `state/diffs/<repo>.patch`.

---

## 4. Full Annotated Directory Hierarchy
```text
platform-knowledge-base/
├── .agents/                                        # Reusable Antigravity V10.1 Agent & Skill Control Plane
│   ├── aas-stack.json                              # Master V10.1 Registry (21 Personas, 49 Skills)
│   ├── agents/                                     # 21 Declarative Agent-Level Personas + Paired Reviewers
│   ├── skills/                                     # 49 Centralized Skills (Isolated per Agent)
│   │   ├── kb-orchestrator/scripts/                # scan_workspace.py, validate_aidlc_gate.py, build_master_graph.py, bundle_viewer_data.py
│   │   ├── kb-service-worker/
│   │   ├── kb-frontend-worker/
│   │   ├── kb-openapi-worker/
│   │   ├── kb-infra-worker/
│   │   └── kb-sad-generator/
│   ├── workflows/                                  # sdlc-orchestration.md & kb-dual-process-playbook.md
│   └── rules/                                      # autonomous-sdlc.md & qa-agent.md
├── state/                                          # Execution Ledgers & Drift Tracking
│   ├── stack-profiles.json
│   ├── scan-ledger.json
│   ├── work-queue.json
│   ├── feature-lifecycle-ledger.json
│   ├── aidlc-gate-status.json
│   ├── workspace-inventory.md
│   ├── sad-questionnaire.json
│   └── diffs/
├── catalog/                                        # Single Source of Truth (Specs + Reality)
│   ├── SYSTEM_MAP.md
│   ├── FULL_PLATFORM_ARCHITECTURE.md
│   ├── SOFTWARE_ARCHITECTURE_DOCUMENT.md
│   ├── MISSING_SERVICES_AUDIT.md
│   ├── inception/{prd,brd,analytics}/
│   ├── domains/
│   ├── database/{ER_DIAGRAMS.md,schemas/}
│   ├── openapi/OPENAPI_SPECIFICATION_GUIDE.md
│   ├── services/
│   ├── frontend/DESIGN.md
│   ├── workflows/
│   └── infrastructure/
├── graph/                                          # Full-Lineage Traceability Engine
│   ├── system-graph.json
│   ├── viewer-bundle.js
│   └── fragments/{requirements-trace.json,inception-lineage.json}
├── AIDLC_BLUEPRINT.md                              # V10.1 Multi-Agent Software Factory Blueprint (with TOC)
├── KB_PLAYBOOK.md                                  # 9-Step Dual-Process Knowledge Base Prompt Playbook (with TOC)
├── plan.md                                         # Dual-Process Checklist & Execution Plan
├── llms.txt                                        # AI-Optimized Context Index
├── viewer.html                                     # Interactive 5-Tab Architecture & Lineage Visualizer
└── README.md
```

---

## 5. Document Lifecycle & Non-Destructive Contract Protection
Every Markdown document in `catalog/` and `state/` starts with standardized YAML frontmatter followed immediately by `## Table of Contents`:
```yaml
---
id: SPEC-AUTH-004
type: domain # prd | brd | tracking | domain | service | frontend | database | openapi | workflow
status: PROPOSED # PROPOSED | APPROVED | IMPLEMENTED | DRIFTED | DEPRECATED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: 2026-11-08
---
```
- **Non-Destructive Protection**: `PROPOSED` and `APPROVED` specifications in `catalog/` are listed under `protected_contracts` in `state/work-queue.json` and are **never** overwritten by unimplemented code scans.

---

## 6. Declarative Agent Personas & Paired Reviewers (21 Personas, 49 Skills)
| Persona (`.agents/agents/*.md`) | Paired Read-Only Reviewer | Primary Scope |
| :--- | :--- | :--- |
| `sdlc-coordinator` | *(Master Orchestrator)* | Runs KB gate scripts; delegates all domain work |
| `product-manager` | `lead-product-reviewer` | `catalog/inception/prd/**` |
| `business-analyst` | `lead-ba-reviewer` | `catalog/inception/brd/**`, `catalog/inception/analytics/**` |
| `principal-architect` | `lead-architect-reviewer` | Stage 1 Unit Segregation & Stage 2 9-Pattern Matrix, OpenAPI, DB, SAD |
| `product-designer` | `lead-design-reviewer` | `catalog/frontend/**`, Stitch MCP, 2-Screen User Checkpoint, Two-Pillar UI/UX & Enterprise Security Invariants, 7-Probe Adversarial Reviews |
| `agile-planner` | `lead-agile-reviewer` | `state/agile-backlog.json`, Jira MCP |
| `backend-developer` | `lead-backend-reviewer` | Go/Backend services, TDD suites, `catalog/services/**`, `catalog/database/**` |
| `frontend-developer` | `lead-frontend-reviewer` | Flutter/Angular 4-Tier UI, `catalog/frontend/**` |
| `qa-sdet` | `lead-qa-reviewer` | Playwright E2E suites, Bug reproduction tests |
| `devops-engineer` | `lead-devops-reviewer` | IaC, Dockerfiles, CI/CD, `catalog/infrastructure/**` |
| `kb-drift-auditor` | `lead-kb-drift-reviewer` | Phase 3 Continuous Drift Reconciliation (`state/**`, `catalog/**`, `graph/**`) |

---

## 7. Framework Release History & Versioning
| Version | Release Date | Description / Key Capabilities |
| :--- | :--- | :--- |
| **v10.1.0** | 2026-11-08 | **Enterprise UI/UX Invariants & Adversarial Design Auditing Upgrade**:<br>• Introduced **Two Mandatory Pillars** for UI reviews: **Pillar A** (7 Core UI/UX Foundations: goal clarity, information architecture, interaction heuristics, visual hierarchy, accessibility, performance, feedback) & **Pillar B** (Mandatory Adversarial Security & Enterprise Invariants: Zero Pre-Auth Leakage, Federated SSO standards with zero vendor shouting, Zero Feature Hallucination, Cross-Device Visual Parity / Anti-Dullness).<br>• Expanded `lead-design-reviewer` with **7 adversarial negative probes** and a standardized evaluation rubric and report format.<br>• Integrated `skills/mobile-design` and pre-delivery verification checklists into `product-designer` and `.agents/rules/autonomous-sdlc.md`.<br>• Updated stack registry (`.agents/aas-stack.json`) to v10.1.0 with enriched agent descriptions and role definitions. |
| **v10.0.0** | 2026-10-25 | Initial release of the Closed-Loop Autonomous AIDLC & Dual-Process Knowledge Base architecture: 21 Declarative Agent Personas (1 Master Coordinator + 10 Builders + 10 Paired Read-Only Adversarial Reviewers), 49 isolated skills, 3-Phase Software Factory orchestration (`/sdlc-orchestration`), and 9-Step prompt playbook (`KB_PLAYBOOK.md`). |
