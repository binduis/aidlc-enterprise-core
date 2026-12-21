---
description: Interactive onboarding and project setup workflow (/project-setup) that captures user persona (solo full-project vs. team role), team composition, BRD/FRS preferences, project design criteria, Jira/repo task tracker settings, and workspace library repositories, then tailors workflow priorities accordingly.
---

# Project Setup & Persona Alignment Workflow (`/project-setup`)

## Contents & Quick Index
- [1. Purpose & Default Behavior](#1-purpose--default-behavior)
- [2. Step 1: Interactive Discovery Interview (Batched, Resumable)](#2-step-1-interactive-discovery-interview-batched-resumable)
- [3. Step 2: Persist Configuration (`<kb_root>/state/project-config.json`, `PROJECT_PROFILE.md` & Two-Part `README.md`)](#3-step-2-persist-configuration-kb_rootstateproject-configjson-project_profilemd--two-part-readmemd)
- [4. Step 3: Persona-Driven Workflow Prioritization & Customization](#4-step-3-persona-driven-workflow-prioritization--customization)
- [5. Step 4: Re-Running or Updating Setup Anytime](#5-step-4-re-running-or-updating-setup-anytime)

---

## 1. Purpose & Default Behavior
This workflow configures the Platform Knowledge Base & V10.2 AIDLC framework for your exact project context.
- **Default Mode (Zero-Config Fallback)**: If `state/project-config.json` does not exist yet, all agents and workflows default to **`solo_full_project`** (a single user running the entire project end-to-end), **`BRD`** format, **`kanban`**, and **`tool-repo-task-tracker`** (with automatic Jira integration whenever Jira MCP is configured).
- **Dynamic Customization**: When you run `/project-setup` (or ask the assistant to *"set up the workflows to match my role/team"*), the assistant saves your profile to `state/project-config.json` and adapts workflow priorities, entry points, and agent prompts accordingly.

---

## 2. Step 1: Interactive Discovery Interview (Batched, Resumable)
Inspect `state/project-config.json` (or initialize from `state/project-config.template.json`). Ask the user in concise, grouped batches (max 4 questions per turn) to gather any unconfigured settings:

### Batch A — User Persona & Team Composition
1. **Operating Mode & Primary Persona**: Are you a **single user running the full project** *(default)*, or **part of a team**? If part of a team, what is your primary persona?
   - `solo-builder` *(default — full end-to-end SDLC)*
   - `product-manager` | `project-manager` | `business-analyst` | `ui-ux-designer` | `principal-architect` | `dev-lead` | `backend-developer` | `frontend-developer` | `android-developer` | `qa-sdet` | `devops-engineer`
2. **Team Size & Composition**: How many people are on the team and in which roles (e.g., `1 Dev Lead, 2 BE Devs, 2 FE Devs, 1 QA, 1 PM/BA`)? Are developers using AI coding tools (`ai_assisted_dev: true/false`)?
3. **Requirements Format (`BRD` vs. `FRS`)**: Do you prefer **BRD** *(default)*, **FRS** (for external client delivery/sign-off), or **BOTH**? Which Change Request deliverables do you routinely need (`01-PRD`, `02-BRD/FRS`, `03-SDD`, `04-HLE`, `05-WBS`, `06-Executive-Solution-Deck`, `07-Solution-Proposal`)?
4. **Task Tracker & Agile Methodology**:
   - Which task tracker adapter should be primary?
     - `jira-automation` (Jira via Atlassian MCP / Rube MCP / CLI — falls back to `tool-repo-task-tracker` when offline)
     - `tool-repo-task-tracker` *(default for single users or teams managing tasks directly in Git via `state/agile-backlog.json` & `state/TASKS.md`)*
   - What is your **Project Key** (e.g., `PROJ`) and workflow methodology (**`kanban`** or **`scrum`**)?

### Batch B — Repository Topology, KB Root (`docs/` vs `.`), Design Criteria, Tools & Workspace Repositories
5. **Repository Topology & KB Root (`single_repo` vs. `multi_repo`)**:
   - **`single_repo`** *(Embedded KB inside an app or monorepo)*: Only `.agents/` and `docs/` are added at the repository root — all KB folders live cleanly under **`docs/`** (`workspace.kb_root: "docs"` -> `docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`, `docs/llms.txt`, `docs/viewer.html`). `scan_workspace.py` scans **only this repository** (ignoring `docs/` KB folders) and NEVER scans sibling folders in `../`.
   - **`multi_repo`** *(Dedicated Platform KB Control Plane)*: `workspace.kb_root: "."` (`catalog/`, `state/`, `graph/` at repo root); sibling microservice/frontend/library/infra repos sit in `../`.
   - Capture `workspace.repo_topology`, `workspace.kb_root` (`"docs"` for `single_repo`, `"."` for `multi_repo`), `workspace.app_source_roots` (for `single_repo`), `workspace.parent_workspace_path` (`"."` for `single_repo`, `".."` for `multi_repo`), and any shared **Frontend / Backend Library Repositories** (`frontend_library_repos`, `backend_library_repos`).
6. **Project Design Criteria**: Are there any specific **UI/UX design criteria** to store for this project (brand guidelines, color palette, typography, dark/light theme, target devices/breakpoints, WCAG accessibility level, layout density / progressive-disclosure rules, or existing design system references)?
   - Store all responses under `design_criteria` in `<kb_root>/state/project-config.json` and seed `<kb_root>/catalog/frontend/DESIGN.md` so `product-designer` and `lead-design-reviewer` enforce them automatically.
7. **UI Design Tool Adapter**: Will you use **Google Stitch MCP** (`tool-stitch-mcp`, default), **Markdown Wireframes** (`markdown-wireframes`), or another pluggable adapter (e.g., Figma)?
8. **Legacy Constraints, Baseline TPS & QA/Release Profile (`qa_and_release`)**:
   - Are there legacy architecture constraints or baseline system TPS / SLA floors that must never degrade?
   - For mobile/Android projects (optional), capture `qa_and_release`: target emulator AVD (e.g., `Pixel_9_Pro`), project QA Plan document path (`catalog/qa/QA-001-*.md`), predefined shared QA accounts reference, mandatory disposable-account teardown suite (e.g., `Suite Z (Delete Account)`), `application_id`, distribution folder, codegen commands (`build_runner`, `gen-l10n`), and APK inspection tools (`aapt2`, `apksigner`).

---

## 3. Step 2: Persist Configuration (`<kb_root>/state/project-config.json`, `PROJECT_PROFILE.md` & Two-Part `README.md`)
1. Write the validated configuration to **`<kb_root>/state/project-config.json`** (`docs/state/project-config.json` in `single_repo`; `state/project-config.json` in `multi_repo`).
2. Generate or update a human-readable summary in **`<kb_root>/state/PROJECT_PROFILE.md`** (with YAML frontmatter and `## Table of Contents`) summarizing topology, `kb_root`, persona, team mix, design criteria, tracker adapter, and shared library repos.
3. If `design_criteria.defined == true`, initialize or update the Design Criteria section of `<kb_root>/catalog/frontend/DESIGN.md`.
4. If `tracker.provider == "repo-task-list"`, initialize `<kb_root>/state/agile-backlog.json` and `<kb_root>/state/TASKS.md` if they do not exist yet.
5. **Two-Part `README.md`, Manual QA Playbook (`catalog/qa/`) & Additional KB Docs**:
   - NEVER overwrite an existing application `README.md` or `.gitignore`.
   - Keep **Part 1 (Top of `README.md`)** strictly focused on **Developers, QA & Contributors**: project overview, prerequisites, environment setup, running the app, running automated tests, and **Manual Testing Steps** linking directly to `<kb_root>/catalog/qa/QA-001-<project>-test-scenarios.md` (interactive Android Simulator/Emulator & Live Browser screenshot QA).
   - Add **Part 2 (Bottom of `README.md`)** for **Knowledge Base & Autonomous Development Workflow**: linking to `<kb_root>/catalog/` (including `qa/`, `guides/`, `runbooks/`), `<kb_root>/state/TASKS.md`, `<kb_root>/framework/`, `/project-setup`, `/sdlc-orchestration`, `/cr-orchestration`, and `<kb_root>/viewer.html`.

---

## 4. Step 3: Persona-Driven Workflow Prioritization & Customization
Update `workflow_priorities` in `state/project-config.json` and confirm with the user if they want `.agents/workflows/` entry-point priority notes updated to match their persona:

| User Persona | Prioritized Workflows & Agents | Default Mode / Focus |
| :--- | :--- | :--- |
| **`solo-builder`** *(Default)* | 1. `/sdlc-orchestration` (Full 3-Phase) -> 2. `/cr-orchestration` -> 3. `/kb-dual-process-playbook` | All 21 personas active; streamlined ceremonies; `tool-repo-task-tracker` or Jira. |
| **`principal-architect` / `dev-lead`** | 1. `/cr-orchestration` (`03-SDD`, Adversarial Review, `04-HLE`, `05-WBS`) -> 2. `/kb-dual-process-playbook` -> 3. Stage 1/2 Architecture & SAD | Prioritizes architecture impact, shared library checks, TPS non-degradation, OpenAPI/DB contracts, and drift reconciliation. |
| **`product-manager` / `business-analyst`** | 1. Phase 1 Discovery (`product-manager`, `business-analyst`) -> 2. `/cr-orchestration` (`01-PRD`, `02-BRD/FRS`, `04-HLE`, `06-Executive-Solution-Deck`, `07-Solution-Proposal`) | Prioritizes requirements, Gherkin acceptance criteria, external FRS, HLE, executive decks, and client proposals. |
| **`project-manager`** | 1. `/cr-orchestration` (`04-HLE`, `05-WBS`, Jira/Repo Task Sync) -> 2. `agile-planner` -> 3. Progress & Drift Dashboards | Prioritizes Scrum/Kanban planning, Day-1 team allocation, Dev Lead/BE/FE tracking, and stakeholder reporting. |
| **`ui-ux-designer`** | 1. `product-designer` + `lead-design-reviewer` -> 2. `tool-stitch-mcp` -> 3. 4-Tier `catalog/frontend/` | Prioritizes stored `design_criteria`, progressive disclosure, Post-Stitch Field Fidelity audits, and 2-screen checkpoints. |
| **`backend-developer` / `frontend-developer`** | 1. Ticket Intake (`jira-automation` / `tool-repo-task-tracker`) -> 2. `development-workflow` (Branch -> Plan -> TDD -> Review) -> 3. Phase 3 Drift Check | Starts directly from assigned ticket + `05-WBS.md` AI Context Pack + `APPROVED` OpenAPI/DB/UI contracts without re-running discovery. |
| **`qa-sdet` / `devops-engineer`** | 1. Ticket Intake -> 2. `qa-sdet` (E2E/Regression) or `devops-engineer` (IaC/CMP/Site Survey) -> 3. Phase 3 Drift Check | Prioritizes Gherkin verification, bug reproduction tests, CI/CD, and multi-env cloud governance. |

---

## 5. Step 4: Re-Running or Updating Setup Anytime
Whenever team size changes, a new shared library repo is added, design criteria evolve, or you switch between `tool-repo-task-tracker` and `jira-automation`, re-run `/project-setup` (or ask the assistant directly) to update `state/project-config.json` and refresh workflow priorities non-destructively.
