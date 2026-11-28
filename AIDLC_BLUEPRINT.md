---
id: doc:aidlc-v10-blueprint
type: domain
status: IMPLEMENTED
owner_agent: sdlc-coordinator
upstream_refs: []
downstream_services: []
last_verified: 2026-11-23
---

# Blueprint for an Agent-Driven Software Factory: Governing Multi-Agent Development Lifecycles (V10.2)

## Table of Contents
- [1. End-to-End Bidirectional AIDLC Topology](#1-end-to-end-bidirectional-aidlc-topology) — Closed-loop Phase 1 Forward Specification, CR Delivery, Phase 2 Parallel Execution, and Phase 3 Drift Reconciliation
  - [1.1 Scope, Tool Portability & Pluggable Adapter Architecture](#11-scope-tool-portability--pluggable-adapter-architecture)
- [2. Unified Repository Architecture (`platform-knowledge-base`)](#2-unified-repository-architecture-platform-knowledge-base) — Authoritative control plane directory layout (`.agents/`, `state/`, `catalog/`, `graph/`)
- [3. Lifecycle State Machine & Document Governance](#3-lifecycle-state-machine--document-governance) — YAML frontmatter schema and `PROPOSED -> APPROVED -> IMPLEMENTED -> DRIFTED` state transitions
  - [3.1 State Transitions](#31-state-transitions)
- [4. Declarative Agent Manifests (Agent-Level Skill Isolation)](#4-declarative-agent-manifests-agent-level-skill-isolation) — Copy-ready agent manifests with scoped skills, tools, and path permissions per persona
  - [4.1 Master Orchestrator (`sdlc-coordinator.md`)](#41-master-orchestrator-sdlc-coordinatormd)
  - [4.2 Forward Specification Agents](#42-forward-specification-agents)
    - [Product Manager (`product-manager.md`)](#product-manager-product-managermd)
    - [Business Analyst (`business-analyst.md`)](#business-analyst-business-analystmd)
    - [Product Designer (`product-designer.md`)](#product-designer-product-designermd)
    - [Principal Architect (`principal-architect.md`)](#principal-architect-principal-architectmd)
    - [Agile Planner (`agile-planner.md`)](#agile-planner-agile-plannermd)
  - [4.3 Execution & Engineering Agents (Cross-Workspace Execution)](#43-execution--engineering-agents-cross-workspace-execution)
  - [4.4 Continuous Reconciliation Agent (`kb-drift-auditor.md`)](#44-continuous-reconciliation-agent-kb-drift-auditormd)
- [5. Orchestration Scripts & Gate Governance](#5-orchestration-scripts--gate-governance) — How `validate_aidlc_gate.py`, `scan_workspace.py`, `build_master_graph.py`, `bundle_viewer_data.py`, and `sync_models.py` govern the factory

---

The software engineering paradigm has evolved beyond single-threaded AI coding assistants and fragmented, workspace-bound configurations. In earlier versions (V7–V8), organizations either relied on brittle multi-root IDE workspaces to isolate personas or treated documentation as a static byproduct rather than an executable contract.

**V10 establishes a Closed-Loop, Bidirectional AI-Driven Development Lifecycle (AIDLC).** It combines two foundational pillars:

1. **Strict Agent-Level Skill Isolation:** Eliminating workspace-folder compartmentalization in favor of declarative `.agents/agents/<persona>.md` manifests that restrict skills, tools, and file path permissions per agent, paired with read-only adversarial `lead-*-reviewer` agents.
2. **A Dual-Mode Platform Knowledge Base (`platform-knowledge-base`):** Separating the *Specification & Architecture Nervous System* from *Implementation Repositories*, while continuously reconciling forward-authored designs (`PROPOSED -> APPROVED`) against reverse-engineered codebase and multi-environment cloud reality (`IMPLEMENTED -> DRIFTED`).

---

## 1. End-to-End Bidirectional AIDLC Topology

The V10 lifecycle operates as a continuous feedback loop between the **Central Knowledge Base** (where intent, design, and contracts live) and **Target Code & Infrastructure Repositories** (where services, apps, and cloud environments execute).

```text
====================================================================================================
                        PHASE 1: FORWARD SPECIFICATION (platform-knowledge-base)
====================================================================================================

[Product Manager Agent] -----> (PRDs: catalog/inception/prd/) [Reviewed by: lead-product-reviewer]
                                |
                                v
[Business Analyst Agent] ----> (BRDs & Analytics: catalog/inception/brd/, analytics/) [Reviewed by: lead-ba-reviewer]
                                |
                                +--> [Product Designer Agent] --> (Stitch UI: catalog/frontend/DESIGN.md) [Reviewed by: lead-design-reviewer]
                                |                                  |
                                v                                  v
[Business Analyst Agent] ----> (Links UI Flows to BRDs & catalog/frontend/*-PAGES_AND_ROUTING.md)
                                |
                                v
[Principal Architect Agent] -> (Domains, DB, OpenAPI & SAD: catalog/domains/, database/, openapi/, SOFTWARE_ARCHITECTURE_DOCUMENT.md)
                               [Reviewed by: lead-architect-reviewer]
                                |
                                v
          [ AUTOMATED VERIFICATION GATE: validate_aidlc_gate.py ]
          (Verifies Frontmatter Status == APPROVED & Complete Traceability Graph)
                                |
                                v
[Agile Planner Agent] -------> (Extracts Approved Specs -> Pushes Epics/Stories via Jira MCP) [Reviewed by: lead-agile-reviewer]

====================================================================================================
                        PHASE 2: PARALLEL EXECUTION (Target Code Repositories)
====================================================================================================
                                |
        +-----------------------+-----------------------+
        |                                               |
        v                                               v
[Backend Dev Agent (Go)]                        [Frontend Dev Agent (Flutter/Angular)]
(Consumes catalog/openapi/ & database/          (Consumes catalog/frontend/DESIGN.md & openapi/
 -> Builds Services & TDD Suites)                -> Builds Clean Arch App & Widget Tests)
[Reviewed by: lead-backend-reviewer]            [Reviewed by: lead-frontend-reviewer]
        |                                               |
        +-----------------------+-----------------------+
                                |
                                v
                   [QA / SDET Agent (Playwright)]
                   (Validates against catalog/inception/brd/ -> Runs E2E Suite)
                   [Reviewed by: lead-qa-reviewer]
                                |
                                v
                         [DevOps Agent]
                   (Updates CI/CD & IaC or Scans Live Cloud Envs via Read-Only Keys
                    -> Syncs catalog/infrastructure/, CONFIGURATION_MANAGEMENT_PLAN.md & DEPLOYMENT_SITE_SURVEY.md)
                   [Reviewed by: lead-devops-reviewer]

====================================================================================================
                        PHASE 3: CONTINUOUS DRIFT RECONCILIATION (Closed-Loop)
====================================================================================================
                                |
                                v
                   [KB Drift Auditor Agent]
                   (Scans Code Repos -> Compares with APPROVED Specs in catalog/
                    -> Marks IMPLEMENTED or flags DRIFTED in state/diffs/<repo>.patch
                    -> Rebuilds graph/system-graph.json & viewer.html)
                   [Reviewed by: lead-kb-drift-reviewer]
```

---

### 1.1 Scope, Tool Portability & Pluggable Adapter Architecture

- **Reference Stack & Limitations**: The default configuration targets **Google Antigravity**, **Google Stitch MCP**, and **Jira**, while keeping every domain persona and catalog standard tool-agnostic so teams can adopt the same `.agents/` control plane in other AI coding tools, design platforms, or issue trackers.
- **Separated Tool-Adapter Skills (`category: "tool-adapter"`)**:
  - **UI Design Adapter (`tool-stitch-mcp`)**: Encapsulates Stitch MCP operations, Progressive Disclosure / Screen Decomposition rules, and Post-Stitch Field Fidelity verification. Easily swapped for Figma or Markdown wireframes.
  - **Task Tracker Adapters (`jira-automation` & `tool-repo-task-tracker`)**: Implement one bidirectional interface (generate tasks outbound + pull/transition tasks inbound, supporting both `scrum` and `kanban`). `tool-repo-task-tracker` (`state/agile-backlog.json` + `state/TASKS.md`) acts both as a first-class tracker for single users / Git-native teams and as an automatic offline fallback when Jira MCP is unavailable.
- **Supported Repository Topologies (`workspace.repo_topology`)**:
  - **`single_repo`** *(Embedded KB inside an Application or Monorepo)*: Installed non-destructively via `install_into_repo.py --mode single-repo` — keeps app root clean with only `.agents/` and `docs/` (`docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`, `docs/viewer.html`, `docs/llms.txt`) without touching existing `README.md`, `.gitignore`, or source folders. All scripts auto-detect `kb_root = "docs"`, scan only the current repo (ignoring `docs/` KB folders), and never scan `../` siblings. App `README.md` follows the Two-Part Standard (Part 1: Developer/QA Setup & Testing; Part 2: KB & Development Workflow).
  - **`multi_repo`** *(Dedicated Platform KB Control Plane)*: Dedicated KB repo sitting alongside sibling microservice, frontend, shared library, and infrastructure repos in `../`.
- **Project Setup & Persona Prioritization (`/project-setup`)**: Persists `operating_mode` (default: `solo_full_project`), `user_persona`, `repo_topology`, `app_source_roots`, `team_composition`, `BRD`/`FRS` preference (BRD = FRS; emit FRS for external client sign-off), stored `design_criteria`, shared FE/BE library repos, legacy constraints, and baseline TPS floors inside `state/project-config.json`.
- **Change Request (CR) Flow (`/cr-orchestration`)**: Co-locates all 7 CR documents inside `catalog/change-requests/<CR-ID>-<slug>/`: `01-PRD.md` *(mandatory)*, `02-BRD.md` *(or `02-FRS.md`)*, `03-SDD.md` *(+ chat-only Adversarial Solution Review)*, `04-HLE.md` *(non-technical, 1:1 BRD/FRS aligned)*, `05-WBS.md` *(BE microservice-level with AI context packs, FE UI-level, Dev Lead)*, `06-Executive-Solution-Deck.md`, and `07-Solution-Proposal.md`.

---

## 2. Unified Repository Architecture (`platform-knowledge-base`)

No application source code lives inside the knowledge base repository. Instead, it acts as the authoritative control plane, housing all agent definitions, centralized skills, forward specifications, reverse-scan ledgers, and interactive traceability graphs.

```text
platform-knowledge-base/
├── .agents/
│   ├── aas-stack.json                              # Master V10 Agent & Skill Stack Manifest
│   ├── agents/                                     # Declarative Agent-Level Personas + Paired Reviewers
│   │   ├── sdlc-coordinator.md                     # Master Orchestrator (mainAgent: true)
│   │   ├── product-manager.md                      # Forward: PRDs & Scope
│   │   ├── lead-product-reviewer.md                # Reviewer: PRD & Scope Audit
│   │   ├── business-analyst.md                     # Forward: BRDs & Analytics
│   │   ├── lead-ba-reviewer.md                     # Reviewer: BRD, Gherkin & Telemetry Audit
│   │   ├── product-designer.md                     # Forward: Stitch UI & Design Tokens
│   │   ├── lead-design-reviewer.md                 # Reviewer: 4-Tier UI & Stitch Token Audit
│   │   ├── principal-architect.md                  # Forward: Domains, Schemas, OpenAPI, Corporate SAD
│   │   ├── lead-architect-reviewer.md              # Reviewer: Stage 1/2 Architecture & SAD Audit
│   │   ├── agile-planner.md                        # Forward: Spec-to-Jira Decomposition
│   │   ├── lead-agile-reviewer.md                  # Reviewer: Backlog & Dependency Audit
│   │   ├── backend-developer.md                    # Execution: Go/Polyglot Microservices (Cross-Repo)
│   │   ├── lead-backend-reviewer.md                # Reviewer: TDD, Hexagonal DAL & OpenAPI Audit
│   │   ├── frontend-developer.md                   # Execution: Flutter/Angular Apps (Cross-Repo)
│   │   ├── lead-frontend-reviewer.md               # Reviewer: 4-Tier UI & Clean Arch Audit
│   │   ├── qa-sdet.md                              # Execution: Playwright E2E (Cross-Repo)
│   │   ├── lead-qa-reviewer.md                     # Reviewer: E2E Determinism & Bug Regression Audit
│   │   ├── devops-engineer.md                      # Execution: IaC, Multi-Env Cloud Scan & CMP/Site Survey
│   │   ├── lead-devops-reviewer.md                 # Reviewer: IaC Security, CMP & Site Survey Audit
│   │   ├── kb-drift-auditor.md                     # Reverse: Codebase Scanner & Drift Detector
│   │   └── lead-kb-drift-reviewer.md               # Reviewer: Non-Destructive Contract & Graph Audit
│   ├── skills/                                     # Centralized Skill Registry (Isolated per Agent)
│   │   ├── brainstorming/
│   │   ├── product-manager-toolkit/
│   │   ├── business-analyst/
│   │   ├── startup-metrics-framework/
│   │   ├── ui-ux-pro-max/
│   │   ├── ai-agents-architect/
│   │   ├── api-patterns/
│   │   ├── database-architect/
│   │   ├── jira-automation/
│   │   ├── golang-pro/
│   │   ├── flutter-expert/
│   │   ├── browser-automation/
│   │   ├── docker-expert/
│   │   ├── kb-orchestrator/                        # Graph, Gate & Model Sync Scripts
│   │   │   ├── SKILL.md
│   │   │   └── scripts/
│   │   │       ├── scan_workspace.py
│   │   │       ├── validate_aidlc_gate.py
│   │   │       ├── build_master_graph.py
│   │   │       ├── bundle_viewer_data.py
│   │   │       └── sync_models.py
│   │   ├── cr-solution-delivery/                   # 7-Document CR Suite & Adversarial Review
│   │   ├── tool-stitch-mcp/                        # Tool Adapter: Google Stitch MCP
│   │   ├── tool-repo-task-tracker/                 # Tool Adapter: In-Repo Task List (Primary & Fallback)
│   │   ├── jira-automation/                        # Tool Adapter: Jira Scrum/Kanban
│   │   ├── kb-service-worker/
│   │   ├── kb-frontend-worker/
│   │   ├── kb-openapi-worker/
│   │   ├── kb-infra-worker/
│   │   └── kb-sad-generator/
│   ├── workflows/
│   │   ├── project-setup.md
│   │   ├── sdlc-orchestration.md
│   │   ├── cr-orchestration.md
│   │   └── kb-dual-process-playbook.md
│   └── rules/
│       ├── autonomous-sdlc.md
│       └── qa-agent.md
├── state/                                          # Project Config, Task Boards, Ledgers & Drift Tracking
│   ├── project-config.template.json                # Schema/template for state/project-config.json (/project-setup)
│   ├── agile-backlog.json                          # Structured Task Backlog (Jira / tool-repo-task-tracker)
│   ├── TASKS.md                                    # Human-Readable Kanban/Scrum Task Board
│   ├── stack-profiles.json
│   ├── scan-ledger.json
│   ├── work-queue.json
│   ├── feature-lifecycle-ledger.json
│   ├── aidlc-gate-status.json                      # Gate sign-off state per feature/epic
│   ├── workspace-inventory.md
│   ├── sad-questionnaire.json                      # Resumable 4-question Corporate SAD interview state
│   ├── infra-survey-questionnaire.json             # Resumable 4-question Cloud CMP & Site Survey state
│   └── diffs/
│       └── <repo_name>.patch                       # Spec-vs-Implementation drift reports
├── catalog/                                        # Single Source of Truth (Specs + CRs + Reality)
│   ├── SYSTEM_MAP.md
│   ├── FULL_PLATFORM_ARCHITECTURE.md
│   ├── SOFTWARE_ARCHITECTURE_DOCUMENT.md
│   ├── MISSING_SERVICES_AUDIT.md
│   ├── inception/                                  # Upstream Product & Business Specs
│   │   ├── prd/
│   │   │   └── <feature_slug>.prd.md
│   │   ├── brd/
│   │   │   └── <feature_slug>.brd.md
│   │   └── analytics/
│   │       └── <feature_slug>.events.md
│   ├── change-requests/                            # Self-Contained Change Request Suites
│   │   └── <CR-ID>-<slug>/                         # 01-PRD, 02-BRD/FRS, 03-SDD, 04-HLE, 05-WBS, 06-Executive-Solution-Deck, 07-Solution-Proposal
│   ├── domains/                                    # DDD Bounded Contexts
│   │   └── <domain_name>.md
│   ├── database/                                   # Target & Actual Data Models
│   │   ├── ER_DIAGRAMS.md
│   │   └── schemas/
│   │       └── <service_repo>.sql
│   ├── openapi/                                    # Target & Actual API Contracts
│   │   ├── OPENAPI_SPECIFICATION_GUIDE.md
│   │   └── <service_repo>.openapi.json
│   ├── services/                                   # Microservice Architecture Specs
│   │   └── <repo_name>.md
│   ├── frontend/                                   # Design System, Routing & Component Specs
│   │   ├── DESIGN.md                               # Generated via Google Stitch MCP / UI Token Extraction
│   │   ├── <frontend_repo>-PAGES_AND_ROUTING.md
│   │   └── <frontend_repo>-REUSABLE_COMPONENTS.md
│   ├── workflows/                                  # Sequence & Cross-Service Flows
│   │   └── <workflow_name>.md
│   └── infrastructure/                             # Cloud Topology, Observability & Governance Docs
│       ├── CONFIGURATION_MANAGEMENT_PLAN.md        # Reviewed & maintained Cloud Configuration Management Plan
│       ├── DEPLOYMENT_SITE_SURVEY.md               # Multi-environment Cloud Deployment Site Survey
│       ├── COMPUTE_AND_NETWORKING.md
│       ├── WORKFLOWS_EVENTS_AND_STREAMING.md
│       ├── DATA_STORAGE_AND_BACKUPS.md
│       └── OBSERVABILITY_STACK.md
├── graph/                                          # Full-Lineage Traceability Engine (Populated on Build)
│   ├── system-graph.json
│   ├── viewer-bundle.js
│   └── fragments/
│       ├── <repo_name>.json
│       ├── inception-lineage.json                  # Maps PRD -> BRD -> OpenAPI -> Service
│       └── infra-topology.json
├── AIDLC_BLUEPRINT.md                              # V10 Multi-Agent Software Factory Blueprint
├── KB_PLAYBOOK.md                                  # 9-Step Dual-Process Knowledge Base Prompt Playbook
├── llms.txt                                        # AI-Optimized Context Index
└── README.md
```

---

## 3. Lifecycle State Machine & Document Governance

To prevent automated codebase scanners from overwriting forward-authored designs before engineers write the code, every document and contract inside `catalog/` enforces a strict YAML frontmatter state machine:

```yaml
---
id: SPEC-AUTH-004
title: Multi-Tenant OAuth2 Token Exchange
type: domain
status: APPROVED # Enum: PROPOSED | APPROVED | IMPLEMENTED | DRIFTED | DEPRECATED
owner_agent: principal-architect
upstream_refs:
  - catalog/inception/prd/enterprise-sso.prd.md
  - catalog/inception/brd/enterprise-sso.brd.md
downstream_services:
  - auth-service
target_repo: auth-service
last_verified: 2026-11-08
last_verified_commit: null
---
```

### 3.1 State Transitions

1. **`PROPOSED`**: Authored by forward-planning agents (`product-manager`, `business-analyst`, `product-designer`, `principal-architect`). Mutable during design iteration and peer review.
2. **`APPROVED`**: Locked via `validate_aidlc_gate.py` once PRD, BRD, UI Design, Database Schema, and OpenAPI specs achieve cross-agent alignment and reviewer sign-off (`STATUS: OK`). Triggers `agile-planner` and unlocks implementation.
3. **`IMPLEMENTED`**: Set automatically by `kb-drift-auditor` when the target repository's deployed code matches the `APPROVED` contract.
4. **`DRIFTED`**: Flagged by `kb-drift-auditor` if production code diverges from an `APPROVED` or `IMPLEMENTED` specification. Instead of blindly overwriting the spec, the auditor writes the delta to `state/diffs/<repo_name>.patch` for architectural triage.

---

## 4. Declarative Agent Manifests (Agent-Level Skill Isolation)

By explicitly declaring `skills:` and `permissions:` in `.agents/agents/*.md`, Antigravity strips out all unreferenced workspace skills for that agent's runtime session. Every copy-ready manifest below is enclosed in a single fenced block.

### 4.1 Master Orchestrator (`sdlc-coordinator.md`)

````markdown
---
name: sdlc-coordinator
description: Primary orchestrator managing AIDLC phase transitions, verification gates, and subagent delegation.
mainAgent: true
subagent: false
tools:
  - dispatch_agent
  - read_file
  - run_command
skills:
  - skills/kb-orchestrator
permissions:
  allowed_paths:
    - state/**
    - catalog/**
    - graph/**
---

You are the Master AIDLC Coordinator.
Decompose high-level product initiatives into sequential and parallel subagent dispatches.
Never author specifications or application code directly; delegate to specialized subagents, enforce paired `lead-*-reviewer` sign-off (`STATUS: OK`), and run `validate_aidlc_gate.py` before transitioning from Phase 1 (Specification) to Phase 2 (Execution).
````

### 4.2 Forward Specification Agents

#### Product Manager (`product-manager.md`)

````markdown
---
name: product-manager
description: Translates business objectives into structured PRDs, user personas, and RICE prioritization matrices.
subagent: true
mainAgent: false
tools:
  - read_file
  - write_file
  - file_search
skills:
  - skills/brainstorming
  - skills/product-manager-toolkit
permissions:
  allowed_paths:
    - catalog/inception/prd/**
    - catalog/SYSTEM_MAP.md
---

You are the Principal Product Manager.
Author PRDs in `catalog/inception/prd/<feature_slug>.prd.md` with initial frontmatter `status: PROPOSED` and mandatory `## Table of Contents`.
Always get your PRD reviewed by `lead-product-reviewer` until it returns `STATUS: OK`. Never modify technical schemas, OpenAPI specs, or service catalogs.
````

#### Business Analyst (`business-analyst.md`)

````markdown
---
name: business-analyst
description: Converts PRDs into testable acceptance criteria, edge-case rules, and telemetry event contracts.
subagent: true
mainAgent: false
tools:
  - read_file
  - write_file
  - file_search
skills:
  - skills/business-analyst
  - skills/startup-metrics-framework
permissions:
  allowed_paths:
    - catalog/inception/prd/**
    - catalog/inception/brd/**
    - catalog/inception/analytics/**
    - catalog/frontend/*-PAGES_AND_ROUTING.md
---

You are the Lead Business Analyst.
Ingest PRDs from `catalog/inception/prd/` and author deterministic acceptance criteria in `catalog/inception/brd/` and event schemas in `catalog/inception/analytics/`.
Every BRD must include `upstream_refs` pointing to its parent PRD and receive `STATUS: OK` from `lead-ba-reviewer`.
````

#### Product Designer (`product-designer.md`)

````markdown
---
name: product-designer
description: Generates UI/UX design tokens, screen specifications, and component hierarchies using Stitch MCP.
subagent: true
mainAgent: false
tools:
  - read_file
  - write_file
  - stitch_mcp
skills:
  - skills/ui-ux-pro-max
  - skills/mobile-design
  - skills/kb-frontend-worker
permissions:
  allowed_paths:
    - catalog/inception/**
    - catalog/frontend/**
---

You are the Lead UI/UX Product Designer.
Use Google Stitch MCP to translate PRDs and BRDs into design tokens in `catalog/frontend/DESIGN.md`, route maps in `<frontend_repo>-PAGES_AND_ROUTING.md`, and component specs in `<frontend_repo>-REUSABLE_COMPONENTS.md`.
Enforce non-negotiable enterprise UI invariants (Strict Zero Pre-Auth Leakage, enterprise federated SSO/email standards with zero vendor shouting, zero feature hallucination, and cross-device visual parity so tablet/mobile layouts never become dull or stripped-down).
Enforce the 2-Screen User Checkpoint and obtain `STATUS: OK` from `lead-design-reviewer`.
````

#### Principal Architect (`principal-architect.md`)

````markdown
---
name: principal-architect
description: Designs bounded contexts, database schemas, service blueprints, OpenAPI specifications, and the Corporate SAD.
subagent: true
mainAgent: false
tools:
  - read_file
  - write_file
  - file_search
skills:
  - skills/ai-agents-architect
  - skills/api-patterns
  - skills/database-architect
  - skills/kb-sad-generator
  - skills/kb-openapi-worker
permissions:
  allowed_paths:
    - catalog/**
    - state/sad-questionnaire.json
---

You are the Principal Software Architect.
Translate approved PRDs and BRDs into DDD domain models (`catalog/domains/`), database schemas (`catalog/database/`), service architectures (`catalog/services/`), OpenAPI contracts (`catalog/openapi/`), and the Corporate SAD (`catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`).
Ensure every artifact links back to its upstream BRD via `upstream_refs` and obtains `STATUS: OK` from `lead-architect-reviewer`.
````

#### Agile Planner (`agile-planner.md`)

````markdown
---
name: agile-planner
description: Decomposes APPROVED catalog specifications into Jira Epics, Stories, and atomic developer tasks.
subagent: true
mainAgent: false
tools:
  - read_file
  - jira_mcp
skills:
  - skills/jira-automation
permissions:
  allowed_paths:
    - catalog/**
    - state/aidlc-gate-status.json
    - state/agile-backlog.json
---

You are the Agile Delivery Lead.
Only process specifications that have passed `validate_aidlc_gate.py` with `status: APPROVED`.
Generate Jira tickets via `jira_mcp` containing explicit links to the target OpenAPI contract, DB schema, and BRD acceptance criteria, and obtain `STATUS: OK` from `lead-agile-reviewer`.
````

### 4.3 Execution & Engineering Agents (Cross-Workspace Execution)

When engineering agents are invoked, they read contracts from `platform-knowledge-base/catalog/` (read-only) and execute code changes inside their designated service, frontend, or infrastructure repositories (`../<repo>`), iterating with their paired `lead-*-reviewer` until `STATUS: OK`.

| Agent Manifest | Paired Reviewer | Isolated Skills | Read-Only Inputs (`catalog/`) | Write Scope (Target Repo & KB) |
| :--- | :--- | :--- | :--- | :--- |
| **`backend-developer.md`** | `lead-backend-reviewer` | `golang-pro`, `test-driven-development`, `kb-service-worker`, `kb-openapi-worker` | `openapi/`, `database/`, `services/` | `../<service_repo>/**` (Go services & TDD tests) |
| **`frontend-developer.md`** | `lead-frontend-reviewer` | `flutter-expert`, `ui-ux-pro-max`, `kb-frontend-worker` | `frontend/DESIGN.md`, `frontend/*`, `openapi/` | `../<frontend_repo>/**` (Flutter Web/Angular Clean Arch & 4-Tier UI) |
| **`android-developer.md`** | `lead-android-reviewer` | `android-development-standards`, `android-build-release-packaging`, `tool-android-qa-release`, `flutter-expert`, `mobile-design` | `frontend/DESIGN.md`, `inception/brd/`, `change-requests/`, `database/` | `lib/**`, `android/**`, `app/**`, `test/**` (Native Kotlin/Compose & Flutter-Android + Release APK/AAB & 6-Step QA Loop) |
| **`qa-sdet.md`** | `lead-qa-reviewer` | `tool-android-qa-release`, `browser-automation`, `e2e-testing-patterns`, `qa-agent` | `inception/brd/`, `frontend/*`, `workflows/`, `qa/*` | `test/**`, `tests/**`, `integration_test/**` (Playwright Web + Android Emulator QA & Suite Z Teardown) |
| **`devops-engineer.md`** | `lead-devops-reviewer` | `docker-expert`, `github-actions-templates`, `kb-infra-worker`, `gcp-devops-agent` | `infrastructure/*`, `services/*` | `../<infra_repo>/**`, `catalog/infrastructure/**`, `state/infra-survey-questionnaire.json` |

### 4.4 Continuous Reconciliation Agent (`kb-drift-auditor.md`)

````markdown
---
name: kb-drift-auditor
description: Scans target code repositories, reconciles actual implementation against catalog specs, and updates the master traceability graph.
subagent: true
mainAgent: false
tools:
  - read_file
  - write_file
  - run_command
  - file_search
skills:
  - skills/kb-orchestrator
  - skills/kb-service-worker
  - skills/kb-frontend-worker
  - skills/kb-openapi-worker
  - skills/kb-infra-worker
permissions:
  allowed_paths:
    - state/**
    - catalog/**
    - graph/**
    - llms.txt
---

You are the Knowledge Base Drift Auditor.
Execute `scan_workspace.py` to inspect implementation repositories.
- If a catalog document is `PROPOSED` or `APPROVED` and unimplemented in code, DO NOT overwrite it.
- If code implements an `APPROVED` spec accurately, transition its frontmatter to `IMPLEMENTED` and record the commit SHA.
- If code diverges from an `APPROVED` or `IMPLEMENTED` spec, set status to `DRIFTED` and output the discrepancy to `state/diffs/<repo_name>.patch`.
Always run `build_master_graph.py` and `bundle_viewer_data.py` after completing a scan, and obtain `STATUS: OK` from `lead-kb-drift-reviewer`.
````

---

## 5. Orchestration Scripts & Gate Governance

The Python tooling inside `.agents/skills/kb-orchestrator/scripts/` powers automated governance across the repository using only the Python 3 standard library:

1. **`validate_aidlc_gate.py`**:
   - Parses YAML frontmatter across `catalog/inception/`, `catalog/change-requests/`, `catalog/domains/`, `catalog/openapi/`, `catalog/database/`, `catalog/services/`, and `catalog/frontend/`.
   - Verifies that every `PROPOSED` feature or CR has a valid lineage chain (`PRD -> BRD/FRS -> UI/SDD -> DB Schema -> OpenAPI Contract`).
   - Promotes all validated `PROPOSED` specifications under `catalog/` to `status: APPROVED` and updates `state/aidlc-gate-status.json`.
2. **`scan_workspace.py`**:
   - Compares each sibling repository's `git rev-parse HEAD` against `state/scan-ledger.json` and classifies repositories into `FULL_SCAN`, `DELTA_SCAN`, `CONTRACT_AUDIT_ONLY`, or `SKIP`.
   - Respects frontmatter lock states (`protected_contracts`) so forward-authored `PROPOSED` and `APPROVED` specs are protected from premature reverse-scan overwrites.
3. **`build_master_graph.py` & `bundle_viewer_data.py`**:
   - Merges `graph/fragments/inception-lineage.json` and `requirements-trace.json` with service, frontend, OpenAPI, and infrastructure fragments into `graph/system-graph.json`.
   - Compiles `graph/viewer-bundle.js` (`window.__KB_DATA__`) and renders full end-to-end impact analysis in `viewer.html`.
4. **`sync_models.py`**:
   - Reads the single-source-of-truth `model_tiers` from `.agents/aas-stack.json` and keeps `target_models` synchronized across `.agents/aas-stack.json`, all 21 `.agents/agents/*.md`, and all 52 `.agents/skills/*/SKILL.md` (`--apply` / `--check`).
5. **`install_into_repo.py`**:
   - Non-destructively installs `.agents/`, `catalog/`, `graph/`, `state/project-config.template.json`, and `docs/framework/` into any `single-repo` app/monorepo or `multi-repo` KB without modifying existing `README.md`, `.gitignore`, or source code (`--dry-run` and `--update-agents` supported).
