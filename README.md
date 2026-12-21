---
id: doc:platform-knowledge-base-readme
type: domain
status: IMPLEMENTED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: 2026-11-23
---

# Platform Knowledge Base & V10.2 Autonomous AIDLC Control Plane (`README.md`)

## Table of Contents
- **Part 1 — Developer, QA & Environment Setup (Start Here)**
  - [1. Overview & Prerequisites](#1-overview--prerequisites) — What this repo provides and required local tools
  - [2. Environment Setup & Installation for All Supported Scenarios](#2-environment-setup--installation-for-all-supported-scenarios) — Step-by-step setup for Single-Repo / Monorepo (`single_repo`) and Multi-Repo (`multi_repo`) projects, solo users, and teams
  - [3. Verification, Testing & QA Checks](#3-verification-testing--qa-checks) — Deterministic commands to validate registry integrity, model sync, lineage gates, and dry-run installs
  - [4. Universal AI Onboarding Prompts (Copy-Paste Ready)](#4-universal-ai-onboarding-prompts-copy-paste-ready) — Generalized prompts any user or AI agent can use to bootstrap any project safely
- **Part 2 — Knowledge Base & Autonomous Development Workflow**
  - [5. Scope, Tooling Portability & Pluggable Adapters](#5-scope-tooling-portability--pluggable-adapters) — Reference stack (Antigravity, Stitch MCP, Jira) vs. separated tool-adapter skills & repo-native fallback
  - [6. Project Setup & Persona Alignment (`/project-setup`)](#6-project-setup--persona-alignment-project-setup) — Configuring solo vs. team personas, design criteria, BRD/FRS preference, tracker adapters, and library repos
  - [7. Change Request (CR) Delivery Flow (`/cr-orchestration`)](#7-change-request-cr-delivery-flow-cr-orchestration) — Co-located 7-document CR suite (`01-PRD` through `07-Solution-Proposal`)
  - [8. Greenfield AIDLC (`/sdlc-orchestration`) & Knowledge Base Playbook (`KB_PLAYBOOK.md`)](#8-greenfield-aidlc-sdlc-orchestration--knowledge-base-playbook-kb_playbookmd) — 3-Phase software factory and reverse-engineering workflows
  - [9. Annotated Directory Hierarchy, Governance & Model Registry](#9-annotated-directory-hierarchy-governance--model-registry) — Layout, Soft-404 API checks, non-destructive protection, and centralized `model_tiers`
  - [10. Declarative Agent Personas & Paired Reviewers (23 Personas, 56 Skills)](#10-declarative-agent-personas--paired-reviewers-23-personas-56-skills) — Full agent roster
  - [11. Framework Release History & Versioning](#11-framework-release-history--versioning) — Version progression and release notes

---

# Part 1 — Developer, QA & Environment Setup

## 1. Overview & Prerequisites
This repository is the **V10.3 Multi-Agent AIDLC Control Plane & Dual-Process Knowledge Base Template**. It packages **23 declarative agent personas** (1 Master Coordinator, 11 Builders, 11 Paired Read-Only Reviewers), **55 isolated skills** (including pluggable tool adapters for UI design, task tracking, and Android live QA/release), orchestration workflows, governance rules, and zero-dependency Python 3 automation scripts.

### Local Prerequisites (Developers, Architects & QA)
| Requirement | Purpose | Verification Command |
| :--- | :--- | :--- |
| **Python 3.9+** *(stdlib only — zero `pip` packages)* | Runs installer, incremental scanner, lineage gate, graph builder, offline viewer bundler, and model registry sync | `python --version` |
| **Git 2.30+** | Powers 3-tier incremental diff scanning (`scan_workspace.py`) and ticket-linked branching | `git --version` |
| **AI Coding IDE / Agent Runtime** | Reference setup targets **Google Antigravity** (also portable to Claude Code, Cursor, Codex, etc.) | Open workspace root containing `.agents/` |
| **Optional MCP Servers** | Google Stitch MCP (`tool-stitch-mcp`) for UI mockups; Atlassian/Rube Jira MCP (`jira-automation`) for Jira sync *(repo-native `tool-repo-task-tracker` works 100% offline with zero MCP setup)* | Configured in your IDE's MCP settings |

---

## 2. Environment Setup & Installation for All Supported Scenarios

This framework natively supports **both repository topologies**, **solo or team personas**, **Jira or in-repo task tracking**, and **BRD or client-facing FRS**:

| Scenario | `repo_topology` | Default `kb_root` | Best For | Where KB Docs Live |
| :--- | :--- | :--- | :--- | :--- |
| **Scenario A: Single-Repo / Monorepo** *(Solo or Team)* | `single_repo` | **`docs/`** | Single mobile/web app (Flutter, Native Android, Angular, React, Go, Python) or monorepo where code & KB live in one Git repo | Unified inside **`docs/`** (`docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`, `docs/viewer.html`) with only `.agents/` & `docs/` added at app root — **never overwriting `README.md` or `.gitignore`** |
| **Scenario B: Multi-Repo Platform** *(Team or Solo)* | `multi_repo` | **`.`** | Microservice platforms with multiple sibling code, frontend, shared library, and infra repos in a shared parent folder (`../`) | Dedicated `platform-knowledge-base/` repo (`catalog/`, `state/`, `graph/`) sitting alongside sibling repos in `../` |

---

### Scenario A — Installing into an Existing Single-Repo / Monorepo Project (`single_repo`)
Use the non-destructive installer [`install_into_repo.py`](.agents/skills/kb-orchestrator/scripts/install_into_repo.py). In `single-repo` mode, it keeps your application root clean by adding **only `.agents/` and `docs/`** — placing `catalog/`, `state/`, `graph/`, and `framework/` (`AIDLC_BLUEPRINT.md`, `KB_PLAYBOOK.md`) cleanly inside **`docs/`** and seeding `docs/state/project-config.json` with `repo_topology: "single_repo"` and `kb_root: "docs"`. It **refuses to touch** existing `README.md`, `.gitignore`, or any app source/manifest files.

1. **Preview safely (dry-run):**
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/install_into_repo.py `
     --target "<PATH_TO_TARGET_APP_REPO>" `
     --mode single-repo `
     --dry-run
   ```
2. **Install into your target repository:**
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/install_into_repo.py `
     --target "<PATH_TO_TARGET_APP_REPO>" `
     --mode single-repo
   ```
   *(To upgrade `.agents/` later without touching your app code, `docs/catalog/`, or `docs/state/`, re-run with `--update-agents`. To use a different KB folder name, pass `--kb-dir <folder>`.)*
3. **Open `<PATH_TO_TARGET_APP_REPO>` in your AI IDE** and run `/project-setup` to record your persona (default: `solo-builder`), `design_criteria`, `tracker` (`tool-repo-task-tracker` or `jira-automation`), and `BRD`/`FRS` preference inside `docs/state/project-config.json`.
4. **Two-Part `README.md` Standard for App Repos**: Keep your application's **Part 1 (Developer/QA setup, build & test instructions)** at the top of `README.md`, and append a brief **Part 2 (Knowledge Base & Autonomous Development Workflow)** section at the bottom linking to `docs/catalog/`, `docs/state/TASKS.md`, `docs/framework/`, and `docs/viewer.html`.
5. **Run the initial single-repo scan & viewer build** (auto-detects `kb_root = "docs"`, scans ONLY your app repo, ignores `.agents/` and `docs/` KB folders, and NEVER touches `../` sibling folders):
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root . --mode single-repo
   python .agents/skills/kb-orchestrator/scripts/build_master_graph.py
   ```

---

### Scenario B — Setting Up a Multi-Repo Platform Knowledge Base (`multi_repo`)
1. Clone or copy this repository into the parent folder holding all your sibling service, frontend, shared library, and infrastructure repos:
   ```text
   <Parent-Workspace-Folder>/
   ├── platform-knowledge-base/   <-- This repo (or installed via install_into_repo.py --mode multi-repo)
   ├── shared-ui-kit/             <-- Optional Frontend shared library repo
   ├── shared-backend-sdk/        <-- Optional Backend shared library repo
   ├── web-portal-ui/             <-- Sibling frontend repo
   ├── orders-service/            <-- Sibling microservice repo
   └── platform-infra/            <-- Optional IaC / Terraform / K8s repo
   ```
2. Open `platform-knowledge-base/` in your AI IDE and run `/project-setup` (set `workspace.repo_topology: "multi_repo"`, list `frontend_library_repos` & `backend_library_repos`, set `team_composition`, Jira/repo tracker, and `design_criteria`).
3. Run the multi-repo scanner & viewer build:
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root . --mode multi-repo
   python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .
   ```

---

### Scenario C — Choosing Solo vs. Team, Task Tracker & Documentation Modes
All three axes are stored in `state/project-config.json` (template: [`state/project-config.template.json`](state/project-config.template.json)) and can be changed anytime via `/project-setup`:
- **Solo vs. Team Persona**: Defaults to `solo_full_project` (`solo-builder`). Team members pick their role (`principal-architect`, `dev-lead`, `product-manager`, `project-manager`, `business-analyst`, `ui-ux-designer`, `backend-developer`, `frontend-developer`, `qa-sdet`, `devops-engineer`) to prioritize matching workflows.
- **Task Tracker Adapter**: Use **`tool-repo-task-tracker`** (`state/agile-backlog.json` + `state/TASKS.md`) for single users, Git-native teams, or offline fallback; or **`jira-automation`** for Jira (`scrum` or `kanban`).
- **Requirements Format**: **`BRD`** (default internal) or **`FRS`** (external client delivery/sign-off — equivalent specification in this framework) or **`BOTH`**.

---

## 3. Verification, Testing & QA Checks
Run these deterministic checks from the repository root whenever modifying agents, skills, model tiers, or catalog specs:

```powershell
# 1. Verify centralized model registry matches all 21 agents & 52 skills (exits 0 when synced)
python .agents/skills/kb-orchestrator/scripts/sync_models.py --kb-root . --check

# 2. Validate catalog YAML frontmatter & upstream_refs lineage gate
python .agents/skills/kb-orchestrator/scripts/validate_aidlc_gate.py --kb-root .

# 3. Verify incremental workspace scanner (use --mode single-repo or --mode multi-repo)
python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root . --mode auto

# 4. Rebuild master graph, auto-inject TOCs, and refresh offline 5-tab viewer.html
python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .

# 5. Preview installing into another repo without modifying any files
python .agents/skills/kb-orchestrator/scripts/install_into_repo.py --target "<TARGET_REPO>" --mode single-repo --dry-run
```

---

## 4. Universal AI Onboarding Prompts (Copy-Paste Ready)
Any user or AI agent can paste these 3 generalized prompts inside a target project workspace to onboard cleanly:

### Prompt 1 — Safe Non-Destructive Framework Install
```markdown
Install the V10.2 AIDLC & Knowledge Base framework from `<PATH_TO_FRAMEWORK_REPO>` into this repository in `<single-repo | multi-repo>` mode WITHOUT modifying any existing app code, `README.md`, `.gitignore`, or existing specs:
1. Run `python "<PATH_TO_FRAMEWORK_REPO>/.agents/skills/kb-orchestrator/scripts/install_into_repo.py" --source "<PATH_TO_FRAMEWORK_REPO>" --target "." --mode <single-repo | multi-repo>`.
2. Confirm no existing root files (`README.md`, `.gitignore`, build manifests, source folders) were overwritten.
3. Show `git status --short`.
```

### Prompt 2 — Project Setup, Persona Alignment & Design Criteria
```markdown
Run `/project-setup` (`.agents/workflows/project-setup.md`) to configure `state/project-config.json` and `state/PROJECT_PROFILE.md`:
- `operating_mode`: `<solo_full_project | team>` | `user_persona`: `<solo-builder | principal-architect | backend-developer | ...>`
- `workspace.repo_topology`: `<single_repo | multi_repo>`
- `documentation.requirements_format`: `<BRD | FRS | BOTH>`
- `tracker.provider`: `<repo-task-list | jira>` | `project_key`: `<KEY>` | `methodology`: `<kanban | scrum>`
- `tools.ui_design_adapter`: `<tool-stitch-mcp | markdown-wireframes>`

Ask me for my **Project Design Criteria** (`design_criteria`), shared library repos (if any), and any legacy/TPS constraints before saving.
For `single_repo` projects, preserve Part 1 of `README.md` (Developer/QA setup & testing) and optionally append Part 2 (KB & Development Workflow) at the bottom.
```

### Prompt 3 — Baseline Code Discovery & Offline Viewer Generation
```markdown
Bootstrap the Knowledge Base for this project:
1. Run `python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root . --mode <single-repo | multi-repo>`.
2. If existing specification documents exist in this repo, read them (do NOT delete or overwrite them) and link/index them under `catalog/inception/`.
3. Run the relevant worker skills (`kb-frontend-worker`, `kb-service-worker`, `kb-openapi-worker`, `kb-infra-worker`) for all queued targets in `state/work-queue.json`.
4. Run `python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .` to generate `graph/system-graph.json`, `llms.txt`, and `viewer.html`.
```

---

# Part 2 — Knowledge Base & Autonomous Development Workflow

## 5. Scope, Tooling Portability & Pluggable Adapters
- **Reference Tooling Scope**: Out-of-the-box workflows and MCP integrations target **Google Antigravity**, **Google Stitch MCP**, and **Jira**.
- **Portability & Tool-Adapter Separation**: All core product, BA, architecture, CR delivery, testing, and drift-reconciliation skills are **tool-agnostic** and portable to Claude Code, Cursor, Codex, Figma, Markdown wireframes, GitHub Issues, Linear, or Git-native task lists.
- **Pluggable Tool-Adapter Skills (`category: "tool-adapter"` in [`.agents/aas-stack.json`](.agents/aas-stack.json))**:
  - **UI Design Adapter**: [`tool-stitch-mcp`](.agents/skills/tool-stitch-mcp/SKILL.md) encapsulates Stitch MCP mechanics, Progressive Disclosure / Screen Decomposition, and Post-Stitch Field Fidelity audits.
  - **Task Tracker Adapters**: [`jira-automation`](.agents/skills/jira-automation/SKILL.md) (Atlassian MCP / Rube MCP / CLI) and [`tool-repo-task-tracker`](.agents/skills/tool-repo-task-tracker/SKILL.md) (`state/agile-backlog.json` + `state/TASKS.md`) implement the same bidirectional ticket interface (`sync_outbound_tasks`, `get_task`, `list_ready_tasks`, `transition_task`).
  - **Mobile / Android QA & Release Adapter**: [`tool-android-qa-release`](.agents/skills/tool-android-qa-release/SKILL.md) (paired with [`android-development-standards`](.agents/skills/android-development-standards/SKILL.md) and [`android-build-release-packaging`](.agents/skills/android-build-release-packaging/SKILL.md)) encapsulates the 6-step Android post-change verification loop, `aapt2`/`apksigner` checks, live emulator QA, Suite Z disposable-account teardown, and host cache cleanup.

---

## 6. Project Setup & Persona Alignment (`/project-setup`)
[`project-setup.md`](.agents/workflows/project-setup.md) persists all project preferences in **`state/project-config.json`** and `state/PROJECT_PROFILE.md`:
- Solo full-project default (`solo_full_project`) or role-prioritized team workflows
- `repo_topology` (`single_repo` vs. `multi_repo`) & `app_source_roots`
- Stored **Project Design Criteria** (`design_criteria`) consumed by `product-designer` & `lead-design-reviewer`
- `BRD` vs. external-client `FRS` preference, active task tracker adapter, `project_key`, `scrum` vs. `kanban`, shared FE/BE library repos, legacy constraints, and baseline TPS floor.

---

## 7. Change Request (CR) Delivery Flow (`/cr-orchestration`)
For incremental features, Jira tickets, and Change Requests, trigger **[`/cr-orchestration`](.agents/workflows/cr-orchestration.md)** (`skills/cr-solution-delivery`). **Every CR or feature ticket MUST first pass the Mandatory Pre-Implementation Architect Triage Gate** (`principal-architect` evaluates `<kb_root>/catalog/` project docs -> `lead-architect-reviewer` returns explicit **`STATUS: OK`** BEFORE any developer writes code, even in single-session runs):
- **Track B (`ARCH_CHANGE = NO` — Fast-Track Cleared CR)**: No architecture/schema/API/privacy/TPS change -> `principal-architect` writes **`03-CR-Dev-Brief.md`** (`type: cr_brief`, KB docs checked + zero-impact clearance + **Detailed Development Instructions**) -> `lead-architect-reviewer` **`STATUS: OK`** -> pass straight downstream to implementation, 6-step verification & Phase 3 KB sync.
- **Track A (`ARCH_CHANGE = YES` — Full 7-Document CR Suite)**: Co-located under **`<kb_root>/catalog/change-requests/<CR-ID>-<slug>/`**:

| File | Industry-Standard Name | Purpose & Key Guardrails |
| :--- | :--- | :--- |
| **`01-PRD.md`** | **Product Requirements Document (PRD)** *(Mandatory)* | Required for every CR; captures business problem, KPIs, personas, scope, and domain/regional compliance. |
| **`02-BRD.md`** / **`02-FRS.md`** | **BRD / Functional Requirements Specification (FRS)** | Numbered business asks, Gherkin acceptance criteria, exact UI fields, and NFRs. **BRD and FRS are equivalent**; generate `02-FRS.md` whenever formal delivery/sign-off for an external client is required. |
| **`03-SDD.md`** | **Solution Design Document (SDD)** | Evaluates KB + codebase + FE/BE shared libraries; includes `## Table of Contents`, Overall Solution, Impacted Microservices/Libraries Matrix, complete UI Additions/Updates check, verified non-Soft-404 External API docs, Internal OpenAPI updates, Baseline TPS preservation, and **Microservice-Level Solution Updates**. |
| *(Chat-Only Audit)* | **Adversarial Solution Review** | Read-only Principal Architect critique in chat (no file edits): critical flaws first, UI & legacy/major-change check, TPS non-degradation check, and **good points listed last**. |
| **`04-HLE.md`** | **High-Level Effort Estimate (HLE)** | Strictly 1:1 aligned to every BRD/FRS section/subsection (single or multi-line sub-items). **Zero code-level words** (no microservice/queue/table names); tailored for internal & customer non-technical resource evaluation. |
| **`05-WBS.md`** | **Work Breakdown Structure (WBS)** | PM-readable with `## Table of Contents`; organized into **QA-Ready Waves** adapted to `single_repo` vs. `multi_repo` and `solo` vs. `team` (Day-1 parallel tracks + Dev Lead tasks + **Similar-Work Engineer Affinity**), using **AI Token-Saving Batching** (bundling related dev sub-tasks into QA-ready packages), AI-Tool Context Packs, and synced Jira / Repo Task Tracker IDs. |
| **`06-Executive-Solution-Deck.md`** | **Executive Solution Deck** | Slide-ready business briefing summarizing problem, conceptual solution, UI highlights, HLE effort/timeline, risks, and decision ask. |
| **`07-Solution-Proposal.md`** | **Solution-Proposal** | Client-ready Technical & Commercial proposal linking requirements, options evaluated, deliverables, HLE milestones, TPS/SLA guarantees, exclusions, and sign-off table. |

---

## 8. Greenfield AIDLC (`/sdlc-orchestration`) & Knowledge Base Playbook (`KB_PLAYBOOK.md`)
- **Greenfield 3-Phase AIDLC ([`AIDLC_BLUEPRINT.md`](AIDLC_BLUEPRINT.md) & [`sdlc-orchestration.md`](.agents/workflows/sdlc-orchestration.md))**:
  1. **Phase 1 (`PROPOSED` -> `APPROVED`)**: `product-manager` -> `business-analyst` (BRD/FRS) -> `principal-architect` Stage 1 -> `product-designer` (stored `design_criteria`, Progressive Disclosure, Post-Stitch Field Fidelity Audit, 2-Screen Gate, **7 adversarial probes**) -> `principal-architect` Stage 2 (9-Pattern Matrix, OpenAPI, DB, Corporate SAD) -> `validate_aidlc_gate.py --promote`.
  2. **Phase 2 (Ticket-Driven Execution)**: `agile-planner` syncs tasks to `jira-automation` or `tool-repo-task-tracker`; developers/QA/DevOps pull tickets, implement with strict TDD, obtain paired Lead Reviewer `STATUS: OK`, and transition tickets.
  3. **Phase 3 (Drift Reconciliation)**: `kb-drift-auditor` runs `scan_workspace.py` + `build_master_graph.py`, promoting verified contracts `APPROVED -> IMPLEMENTED` or logging divergences to `state/diffs/<repo>.patch`.
- **Reverse-Engineering Playbook**: Follow [`KB_PLAYBOOK.md`](KB_PLAYBOOK.md) (Prompts 1–9) or `/kb-dual-process-playbook` for both `single_repo` and `multi_repo` codebases.

---

## 9. Annotated Directory Hierarchy, Governance & Model Registry
```text
<kb-root>/                                          # Dedicated KB repo (multi_repo) OR App repo root (single_repo)
├── .agents/                                        # V10.2 Agent, Skill & Adapter Control Plane
│   ├── aas-stack.json                              # Master Registry (21 Personas, 52 Skills, Single-Source model_tiers)
│   ├── agents/                                     # 21 Declarative Agent Personas + Paired Reviewers
│   ├── skills/                                     # 52 Isolated Skills (Domain + Pluggable Tool Adapters)
│   │   ├── tool-stitch-mcp/                        # Tool Adapter: Google Stitch MCP + Field Fidelity Audit
│   │   ├── tool-repo-task-tracker/                 # Tool Adapter: Repo-Native Task List (Primary & Offline Fallback)
│   │   ├── jira-automation/                        # Tool Adapter: Jira Scrum/Kanban Bidirectional Sync
│   │   ├── cr-solution-delivery/                   # CR 7-Document Suite & Adversarial Solution Review
│   │   └── kb-orchestrator/scripts/                # install_into_repo.py, scan_workspace.py, validate_aidlc_gate.py, build_master_graph.py, bundle_viewer_data.py, sync_models.py
│   ├── workflows/                                  # project-setup.md, sdlc-orchestration.md, cr-orchestration.md, kb-dual-process-playbook.md
│   └── rules/                                      # autonomous-sdlc.md, qa-agent.md & semantic-versioning.md
├── state/                                          # Project Config, Task Boards, Scan Ledgers & Drift Tracking
│   ├── project-config.template.json                # Schema/template for state/project-config.json
│   ├── agile-backlog.json & TASKS.md               # Structured Backlog & Human-Readable Kanban/Scrum Board
│   └── diffs/
├── catalog/                                        # Single Source of Truth (Specs + CRs + QA + Custom KB + Reality)
│   ├── inception/{prd,brd,analytics}/
│   ├── change-requests/<CR-ID>-<slug>/             # Co-located CR Suite (01-PRD .. 07-Solution-Proposal)
│   ├── qa/                                         # Project-Level Manual & Visual QA Playbook (Android Simulator & Browser Screenshots)
│   ├── guides/ | runbooks/                         # Additional Project-Specific KB Docs (indexed into llms.txt & viewer.html)
│   └── domains/ | database/schemas/ | openapi/ | services/ | frontend/ | workflows/ | infrastructure/
└── graph/                                          # Stitched System Graph & Offline viewer-bundle.js
```

- **Non-Destructive Protection**: `PROPOSED` and `APPROVED` specifications in `catalog/` are never overwritten by unimplemented code scans.
- **External API Soft-404 Verification**: Agents must **never** trust HTTP `200 OK` alone—always inspect the response body to rule out Soft-404s and verify exact endpoints/schemas before citing them.
- **Centralized Model Registry (`sync_models.py`)**: Edit `model_tiers` once in `.agents/aas-stack.json` and run `python .agents/skills/kb-orchestrator/scripts/sync_models.py --kb-root . --apply`.

---

## 10. Declarative Agent Personas & Paired Reviewers (23 Personas, 56 Skills)
| Persona (`.agents/agents/*.md`) | Paired Read-Only Reviewer | Primary Scope |
| :--- | :--- | :--- |
| `sdlc-coordinator` | *(Master Orchestrator)* | Reads `state/project-config.json`; routes `/project-setup`, `/sdlc-orchestration`, `/cr-orchestration`; runs KB scripts |
| `product-manager` | `lead-product-reviewer` | `catalog/inception/prd/**`, CR `01-PRD.md` (mandatory), `06-Executive-Solution-Deck.md`, `07-Solution-Proposal.md` |
| `business-analyst` | `lead-ba-reviewer` | `catalog/inception/brd/**`, `catalog/inception/analytics/**`, CR `02-BRD.md` / client-facing `02-FRS.md`, `04-HLE.md` |
| `principal-architect` | `lead-architect-reviewer` | Stage 1 Unit Segregation, Stage 2 9-Pattern Matrix/OpenAPI/DB/SAD, CR `03-SDD.md` + Chat-Only Adversarial Review, `04-HLE.md`, Soft-404 API checks |
| `product-designer` | `lead-design-reviewer` | `catalog/frontend/**`, stored `design_criteria`, `tool-stitch-mcp`, Progressive Disclosure, Post-Stitch Field Fidelity Audit, 2-Screen Checkpoint, **7 Adversarial Probes** |
| `agile-planner` | `lead-agile-reviewer` | CR `05-WBS.md` (BE/FE/Android/DevLead + AI Context Packs), bidirectional sync via `jira-automation` or `tool-repo-task-tracker` (`state/agile-backlog.json`, `state/TASKS.md`) |
| `backend-developer` | `lead-backend-reviewer` | Ticket-driven microservices & single-repo backends, TDD suites, `catalog/services/**`, `catalog/database/**`, Soft-404 API check |
| `frontend-developer` | `lead-frontend-reviewer` | Ticket-driven Flutter Web/Angular 4-Tier UI (`apps/**`, `frontend/**`, `lib/**`), `catalog/frontend/**` |
| `android-developer` | `lead-android-reviewer` | Native Kotlin/Compose & Flutter-Android apps, local-first Isar/Room, Kotlin `MethodChannel`, Release APK/AAB (`aapt2`/`apksigner` + SemVer), **6-step post-change loop**, **8-probe Android audit** |
| `qa-sdet` | `lead-qa-reviewer` | Playwright E2E, Flutter/Android widget & live emulator QA (`tool-android-qa-release`), Suite Z disposable-account teardown, Bug reproduction tests |
| `devops-engineer` | `lead-devops-reviewer` | Ticket-driven IaC, Dockerfiles, CI/CD, `catalog/infrastructure/**` |
| `kb-drift-auditor` | `lead-kb-drift-reviewer` | Phase 3 Continuous Drift Reconciliation (`state/**`, `catalog/**`, `graph/**`) for both `single_repo` and `multi_repo` |

---

## 11. Framework Release History & Versioning
| Version | Release Date | Description / Key Capabilities |
| :--- | :--- | :--- |
| **v10.4.2** | 2026-12-21 | **Mobile App ID (Layman's Terms + Domain), Mandatory App Icon, UI Reference Sample Gate & Universal Multiple-Choice Questions**:<br>• Added **Universal Multiple-Choice + Custom Input** questioning standard across `autonomous-sdlc.md`, `sdlc-coordinator.md`, `product-manager.md`, `product-designer.md`, `android-developer.md`, `sdlc-orchestration.md`, `kb-sad-generator`, and `kb-infra-worker`.<br>• Added **Android `applicationId` Discovery Rule** (when missing from PRD: explain in layman's terms, ask if developer owns a domain to combine into `com.<domain>.<appname>`, MCQ + custom input).<br>• Added **Mandatory Custom App Icon Image** rule (master PNG + Android adaptive/`mipmap-*` launcher icons, verified by `lead-android-reviewer` & `lead-design-reviewer`).<br>• Added **UI Reference Check -> Sample Generation Confirmation Gate** (ask for references if missing from PRD; otherwise generate UI samples and obtain user confirmation before moving forward). |
| **v10.4.1** | 2026-12-21 | **Repository Branch + 40-Char Commit-Hash Parity & Service-Doc Validation**:<br>• Upgraded `scan_workspace.py` and `scan_asyncapi_changes.py` to capture live branch names (`git rev-parse --abbrev-ref HEAD` / `DETACHED`), configure expected branches via `state/project-config.json` (`workspace.tracked_branch` / `workspace.repo_branches`) or `--expected-branch`, flag **`BRANCH_MISMATCH`**, and refuse to overwrite ledgers unless `--allow-branch-switch` is explicitly passed.<br>• Upgraded `validate_openapi.py` (`info.x-source-branch` + `catalog/services/<svc>.md` `last_commit`/`source_branch` parity), `validate_asyncapi.py` (`info.x-service-branches` + `source_branch` parity), and `build_master_graph.py` (`branch` on `service:` nodes).<br>• Updated `state/project-config.template.json`, `kb-openapi-worker`, `kb-asyncapi-worker`, `kb-service-worker`, `/kb-backend-audit`, and `lead-kb-drift-reviewer` Probe 8. |
| **v10.4.0** | 2026-12-21 | **Source-Code-Truth Backend Audit, Strict OpenAPI 3.0.3 Validator & AsyncAPI 3.0.0 Event-Mesh Skill (56 Skills)**:<br>• Added client-neutral [`kb-asyncapi-worker`](.agents/skills/kb-asyncapi-worker/SKILL.md) with stdlib `scan_asyncapi_changes.py` & `validate_asyncapi.py` (AsyncAPI `3.0.0`, Draft `2020-12` schemas, `$ref` resolution, ConfigMap/broker parity, shared-lib/infra ripple invalidation, and 40-char `kafka_last_commit`/`x-service-commits` tracking).<br>• Upgraded [`kb-openapi-worker`](.agents/skills/kb-openapi-worker/SKILL.md) with stdlib `validate_openapi.py` (zero trust in in-repo Swagger/docs, read-only `git status --porcelain`, Swagger 2.0 ban, bidirectional missing/phantom path params, `${...}`, `allOf` conflicts, duplicate `operationId`, `untyped_req`/`untyped_resp`/`assumed_401` warnings, and 40-char `info.x-commit-sha` sync).<br>• Upgraded [`kb-service-worker`](.agents/skills/kb-service-worker/SKILL.md), [`kb-orchestrator`](.agents/skills/kb-orchestrator/SKILL.md), `scan_workspace.py` (`--commit-ledger`, `catalog/asyncapi/schemas/`, `asyncapi` target), `build_master_graph.py` (per-service endpoint IDs, `EVENT_TOPIC` edges, canonical `databases[].type`/`entities` with legacy alias fallback), and `bundle_viewer_data.py` (`asyncapiSpecs` + `eventSchemas`).<br>• Added reusable [`/kb-backend-audit`](.agents/workflows/kb-backend-audit.md) workflow and expanded `lead-kb-drift-reviewer.md` with **Negative Prompts 7–10** (`file:line` evidence, SHA parity, OpenAPI/AsyncAPI validity, zero-hallucination parity & section boundaries). |
| **v10.3.5** | 2026-12-03 | **100% Node-Driven `viewer.html` System Graph & Dynamic Schema Categorization**:<br>• Upgraded [`KB_PLAYBOOK.md`](KB_PLAYBOOK.md) (Step 9 / Prompt 9), [`kb-orchestrator/SKILL.md`](.agents/skills/kb-orchestrator/SKILL.md), [`kb-dual-process-playbook.md`](.agents/workflows/kb-dual-process-playbook.md), [`kb-drift-auditor.md`](.agents/agents/kb-drift-auditor.md), and [`lead-kb-drift-reviewer.md`](.agents/agents/lead-kb-drift-reviewer.md) (Probe 6) so `viewer.html` Tab 1 derives node type filters, live counts, Cytoscape colors/shapes, group presets, real-property search, lineage edge highlighting, and the node inspector + connected neighbours directly from `graph/system-graph.json` with zero hardcoded generic archetypes or placeholders.<br>• Upgraded [`build_master_graph.py`](.agents/skills/kb-orchestrator/scripts/build_master_graph.py) with live `schema` introspection (`node_types`, `node_layers`, `edge_types`, `statuses`, `node_fields`) and replaced [`bundle_viewer_data.py`](.agents/skills/kb-orchestrator/scripts/bundle_viewer_data.py)'s `VIEWER_HTML_TEMPLATE` with a full node-driven Cytoscape.js interactive portal (+ offline fallback & `--refresh-viewer`). |
| **v10.3.4** | 2026-12-03 | **Smart WBS Sizing, QA-Ready Waves, Token-Saving Batching & Engineer Affinity**:<br>• Upgraded [`cr-solution-delivery/SKILL.md`](.agents/skills/cr-solution-delivery/SKILL.md), [`cr-orchestration.md`](.agents/workflows/cr-orchestration.md), [`agile-planner.md`](.agents/agents/agile-planner.md), and [`lead-agile-reviewer.md`](.agents/agents/lead-agile-reviewer.md) with 5 WBS packaging rules: vertical **QA-Ready Waves** (testable after each wave), `single_repo` vs. `multi_repo` adaptation, `solo` sequential vs. `team` Day-1 parallel tracks, **AI Token-Saving Batching** (grouping related dev tasks into one QA-ready deliverable), and **Team Engineer Affinity** (clustering similar work onto the same engineer). |
| **v10.3.3** | 2026-12-01 | **Mandatory Two-Track Architect Triage Gate for All CRs & Feature Tickets**:<br>• Enforced a mandatory Pre-Implementation Architect Gate across [`autonomous-sdlc.md`](.agents/rules/autonomous-sdlc.md), [`cr-orchestration.md`](.agents/workflows/cr-orchestration.md), [`development-workflow/SKILL.md`](.agents/skills/development-workflow/SKILL.md), [`principal-architect.md`](.agents/agents/principal-architect.md), [`lead-architect-reviewer.md`](.agents/agents/lead-architect-reviewer.md), and [`sdlc-coordinator.md`](.agents/agents/sdlc-coordinator.md) — **100% of CRs & feature tickets** must be evaluated against the Knowledge Base (`<kb_root>/catalog/`) by `principal-architect` and approved (`STATUS: OK`) by `lead-architect-reviewer` BEFORE coding begins (even in single-session runs).<br>• Added **Track B Fast-Track Clearance (`03-CR-Dev-Brief.md`, `type: cr_brief`)** for non-architectural tickets (`ARCH_CHANGE = NO`), handing off concrete Detailed Development Instructions downstream after `lead-architect-reviewer` `STATUS: OK`, while routing `ARCH_CHANGE = YES` tickets through the full 7-document CR suite. |
| **v10.3.2** | 2026-11-28 | **Developer-Ready Low-Level Design Contracts in Corporate SAD & CR SDD**:<br>• Added **Section `3.6 Implementation & Low-Level Design Contracts`** (`3.6.1`–`3.6.6`: Sequence Flows & State Machines, Async Events/Queues/DLQ, Canonical Error Code & Retryability Catalog, RBAC & Data-Isolation Matrix, Concurrency/Idempotency/Caching/Zero-Downtime Migrations, and Runtime Config/Feature Flags/Secrets/External API Resilience) to [`kb-sad-generator/SKILL.md`](.agents/skills/kb-sad-generator/SKILL.md), [`KB_PLAYBOOK.md`](KB_PLAYBOOK.md), [`principal-architect.md`](.agents/agents/principal-architect.md), [`lead-architect-reviewer.md`](.agents/agents/lead-architect-reviewer.md), and CR `03-SDD.md` in [`cr-solution-delivery/SKILL.md`](.agents/skills/cr-solution-delivery/SKILL.md) so teams can start coding cleanly from FRS + SAD/SDD + Contracts + Tasks without maintaining a separate design document. |
| **v10.3.1** | 2026-11-28 | **Universal `> 50 Lines` TOC Rule, Stack-Wide Semantic Versioning & Visual QA / Custom KB Support**:<br>• Enforced mandatory `## Table of Contents` / `## Contents & Quick Index` on **every Markdown file > 50 lines** (including all `.agents/agents/*.md`, `.agents/skills/*/SKILL.md`, `.agents/rules/*.md`, `.agents/workflows/*.md`, and `catalog/`).<br>• Added universal [`.agents/rules/semantic-versioning.md`](.agents/rules/semantic-versioning.md) (`PATCH` bug fix / `MINOR` feature / user-confirmed `MAJOR`) wired across `backend-developer`, `frontend-developer`, `android-developer`, `devops-engineer`, and their paired Lead Reviewers.<br>• Added first-class scaffolding & orchestration governance for **`catalog/qa/`** (Project-Level Manual & Visual QA Playbook using live Android Simulator & Browser navigation with mandatory visual screenshot inspection) and **Additional Project KB Docs** (`catalog/guides/`, `catalog/runbooks/`, `type: qa | guide | runbook | playbook`). |
| **v10.3.0** | 2026-11-28 | **Dedicated Android Engineering, 8-Probe Android Review & 6-Step Post-Change QA/Release Loop**:<br>• Added paired **`android-developer`** & **`lead-android-reviewer`** personas (**23 personas**, **55 skills**) covering both Native Kotlin/Compose and Flutter-Android.<br>• Added 3 modular Android skills: [`android-development-standards`](.agents/skills/android-development-standards/SKILL.md), [`android-build-release-packaging`](.agents/skills/android-build-release-packaging/SKILL.md), and pluggable [`tool-android-qa-release`](.agents/skills/tool-android-qa-release/SKILL.md).<br>• Codified the **6-Step Post-Change Verification Loop** into `/cr-orchestration` Step 7, `autonomous-sdlc.md`, `qa-sdet`, and `qa_and_release` in `state/project-config.template.json` (Code+Docs co-update, conditional `build_runner`/`gen-l10n`, 0/0 `flutter analyze`, 100% tests incl. 6-language `360px` layout & privacy gates, SemVer + Release APK `aapt2`/`apksigner` checks, live emulator QA against project QA doc, Suite Z disposable-account teardown, and temp cache cleanup).<br>• Embedded battle-tested OEM/Android 15–16 protections (`category.LAUNCHER` check, `useLegacyPackaging` 4 KB/16 KB alignment, never distributing `--debug` APKs, `kDebugMode`-guarded atomic QA seeding, DatePicker focus-jump & notification watermark fixes, and Gradle `-Xmx2560m` heap tuning). |
| **v10.2.2** | 2026-11-23 | **Unified `docs/` KB Root for Single-Repo / Monorepo Projects**:<br>• Updated `install_into_repo.py` (`--kb-dir`, defaulting to `docs` in `single-repo` mode and `.` in `multi-repo` mode) so embedded single-repo apps only add `.agents/` and `docs/` (`docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`, `docs/viewer.html`).<br>• Added automatic `kb_root` detection across `scan_workspace.py`, `validate_aidlc_gate.py`, `build_master_graph.py`, and `bundle_viewer_data.py` (which also auto-writes `viewer.html` if missing), and added `docs/**` permissions across all 21 agent manifests. |
| **v10.2.1** | 2026-11-23 | **Single-Repo / Monorepo Mode, Safe Installer & Two-Part README Standard**:<br>• Upgraded `scan_workspace.py` with `repo_topology` (`single_repo` vs. `multi_repo`), `--mode` flag, KB-owned path exclusion during `single_repo` code diffs, and native `android` stack detection.<br>• Added non-destructive [`install_into_repo.py`](.agents/skills/kb-orchestrator/scripts/install_into_repo.py) installer (supports `--dry-run`, `--mode`, `--update-agents`; protects existing `README.md`, `.gitignore`, and app code).<br>• Expanded engineering/QA `allowed_paths` for root-level Flutter/Android/monorepo codebases (`lib/**`, `android/**`, `src/**`, `test/**`, `integration_test/**`, `pubspec.yaml`).<br>• Established the **Two-Part `README.md` Standard** (Part 1: Developer/QA Setup & Testing first; Part 2: Knowledge Base & Development Workflow second) and generalized onboarding prompts for all supported scenarios. |
| **v10.2.0** | 2026-11-23 | **Change Request (CR) Delivery Suite, Pluggable Tool Adapters, Project Setup & Centralized Model Registry**: Separated `tool-stitch-mcp`, `jira-automation`, and `tool-repo-task-tracker`; added `/project-setup` (with stored `design_criteria`), `/cr-orchestration` + 7-doc CR suite (`01-PRD` .. `07-Solution-Proposal`), Progressive Disclosure & Post-Stitch Field Fidelity Audit (Probe 7), Soft-404 external API verification, and single-source `model_tiers` + `sync_models.py`. |
| **v10.1.0** | 2026-11-08 | **Enterprise UI/UX Invariants & Adversarial Design Auditing Upgrade**: Introduced Two Mandatory Pillars for UI reviews, expanded `lead-design-reviewer`, integrated `skills/mobile-design`, and upgraded stack registry to v10.1.0. |
| **v10.0.0** | 2026-10-25 | Initial release of the Closed-Loop Autonomous AIDLC & Dual-Process Knowledge Base architecture: 21 Declarative Agent Personas, 49 isolated skills, `/sdlc-orchestration`, and `KB_PLAYBOOK.md`. |
