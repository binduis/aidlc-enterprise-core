---
description: Execute the V10.2 Autonomous AI-Driven Development Lifecycle (AIDLC) & Dual-Process Knowledge Base orchestration across specialized personas, paired Lead Reviewers, pluggable tool adapters, and automated lineage verification gates.
---

# V10.2 Autonomous SDLC & Dual-Process Knowledge Base Workflow (`/sdlc-orchestration`)

## Contents & Quick Index
1. [Core Orchestration Rules & Invariants](#1-core-orchestration-rules--invariants)
2. [Step 0: Project Config & Persona Priority Check](#2-step-0-project-config--persona-priority-check)
3. [Dynamic Lifecycle Scoping & Feature Evaluation](#3-dynamic-lifecycle-scoping--feature-evaluation)
4. [Phase 1: Inception (`PROPOSED` Specifications & Two-Stage Architecture)](#4-phase-1-inception-proposed-specifications--two-stage-architecture)
5. [Automated Verification Gate (`validate_aidlc_gate.py`: `PROPOSED -> APPROVED`)](#5-automated-verification-gate-validate_aidlc_gatepy-proposed---approved)
6. [Phase 2: Construction & Verification (`APPROVED` Specs -> Production Code)](#6-phase-2-construction--verification-approved-specs---production-code)
7. [Phase 3: Continuous Drift Reconciliation (`APPROVED -> IMPLEMENTED | DRIFTED`)](#7-phase-3-continuous-drift-reconciliation-approved---implemented--drifted)
8. [Bug Resolution & Regression Test Capture Protocol](#8-bug-resolution--regression-test-capture-protocol)

---

## 1. Core Orchestration Rules & Invariants
1. **Strict Delegation Policy**: `sdlc-coordinator` MUST NEVER write domain code, tests, UI components, or specifications directly, nor perform domain code reviews. Its only permitted direct terminal executions are the deterministic Knowledge Base gate/orchestration scripts in `.agents/skills/kb-orchestrator/scripts/` (`scan_workspace.py`, `validate_aidlc_gate.py`, `build_master_graph.py`).
2. **Paired Lead Reviewer Gate (`STATUS: OK`)**: Every builder subagent is paired with a read-only Lead Reviewer operating with an **adversarial negative prompt**. Builders must iterate with their Lead Reviewer until receiving explicit `STATUS: OK` before returning to `sdlc-coordinator`.
3. **Step-by-Step Execution & User Checkpoints (Multiple-Choice + Custom Input)**: Execute **one step at a time**. Whenever a subagent asks the user any question (clarifications, mobile Android App ID/domain discovery, UI reference requests, sample approvals, 2-screen UI approval, or resumable 4-question Corporate SAD answers), ALWAYS present **multiple-choice options plus a custom input option** and pause before advancing.
4. **Non-Destructive Contract Protection**: Code scanners and worker skills MUST NEVER overwrite or delete `PROPOSED` or `APPROVED` contracts in `catalog/` when code is not yet implemented.
5. **External API Soft-404 Check**: Never accept an HTTP `200` status code alone as proof an external API doc URL is valid; always inspect the returned body to rule out Soft-404s and verify exact endpoint/schema details.

---

## 2. Step 0: Project Config & Persona Priority Check
Before dispatching subagents, read `state/project-config.json` (if missing, default to `operating_mode: "solo_full_project"` and optionally suggest `/project-setup`):
- Prioritize workflow steps for the configured `user_persona` (e.g., solo full-stack vs. team Architect/BE/FE/BA/PM).
- Load `documentation.requirements_format` (`BRD` | `FRS` | `BOTH`), stored `design_criteria`, `workspace` (shared FE/BE library repos, legacy constraints, baseline TPS floor), and active tool adapters (`tool-stitch-mcp` vs. wireframes; `jira-automation` vs. `tool-repo-task-tracker`).

---

## 3. Dynamic Lifecycle Scoping & Feature Evaluation
Before dispatching subagents, `sdlc-coordinator` evaluates the scope of the request:
- **Greenfield Project / New Feature**: Execute the complete 3-Phase Closed-Loop AIDLC below (`Phase 1 Inception -> Automated Gate -> Phase 2 Construction -> Phase 3 Drift Reconciliation`).
- **Change Request (CR) / Incremental Enhancement**: Route to **[`/cr-orchestration`](cr-orchestration.md)** under `catalog/change-requests/<CR-ID>-<slug>/` (`01-PRD`, `02-BRD`/`02-FRS`, `03-SDD` + Adversarial Review, `04-HLE`, `05-WBS`, `06-Executive-Solution-Deck`, `07-Solution-Proposal`) followed by Gate Promotion, Execution, and Drift Reconciliation.
- **Bug Report / Defect**: Route directly through the [Bug Resolution & Regression Test Capture Protocol](#8-bug-resolution--regression-test-capture-protocol) followed by Phase 3 Drift Reconciliation.
- **Mandatory Bidirectional Task Tracker Sync (Pluggable Adapter)**:
  - **Jira Adapter (`jira-automation`)**: Sync outbound Epics/Stories/Sub-tasks to Jira (`scrum` or `kanban`) and intake existing Jira tickets directly.
  - **Repo Task Tracker Adapter (`tool-repo-task-tracker`)**: First-class in-repo task list (`state/agile-backlog.json` + `state/TASKS.md`) for single users, repo-native teams, and automatic offline fallback when Jira MCP is disconnected.

---

## 4. Phase 1: Inception (`PROPOSED` Specifications & Two-Stage Architecture)

### Step 1.1: Product Discovery (`product-manager` -> `lead-product-reviewer`)
1. Dispatch `product-manager` to author `PROPOSED` PRDs in `catalog/inception/prd/<feature_slug>.prd.md` with YAML frontmatter (`id`, `type: prd`, `status: PROPOSED`, `owner_agent: product-manager`, `downstream_services`), `## Table of Contents`, industry best practices, regional compliance, and RICE scoring.
   - **Mobile App PRD Check**: If the PRD omits the Android `applicationId`, pause and ask the developer in **layman's terms** (permanent unique ID/fingerprint on phones and Play Store) whether they have a **domain name** to combine with the app name (`com.<domain>.<appname>`), using multiple-choice options + custom input. Flag UI reference status and include a **custom app icon image** deliverable.
2. `product-manager` iterates with `lead-product-reviewer` (5 adversarial negative prompts) until `STATUS: OK`.

### Step 1.2: Business Analysis, BRD/FRS, Gherkin & NFRs (`business-analyst` -> `lead-ba-reviewer`)
1. Dispatch `business-analyst` to author `PROPOSED` BRDs in `catalog/inception/brd/<feature_slug>.brd.md` (and client-facing FRS if `documentation.external_client_frs == true` — BRD and FRS are equivalent in this framework) with `upstream_refs: [PRD-*]` and telemetry plans in `catalog/inception/analytics/<feature_slug>.events.md`, complete with Gherkin scenarios, exact UI field lists, and quantified NFRs (including baseline TPS preservation).
2. `business-analyst` iterates with `lead-ba-reviewer` until `STATUS: OK`.

### Step 1.3: Architect Stage 1 — Unit Segregation (`principal-architect` -> `lead-architect-reviewer`)
1. Dispatch `principal-architect` to perform two-level requirement segregation in `catalog/domains/<domain_name>.md`:
   - **Level 1**: Reusable library/module, Microservice, or UI screen/reusable component.
   - **Level 2**: Release Phase mapping (Phase 1 MVP vs. Phase 2 expansion).
   - **UI-Specific BRDs**: Separated cleanly with UI NFRs (the *only* place user stories may duplicate across two BRDs).
   - **External API Verification**: Confirm all third-party API URLs return real content (zero Soft-404s).
   - **Strict Invariant**: Zero technical systems design (no DB schemas, DAL code, or OpenAPI contracts) during Stage 1; 100% user story traceability verified.
2. `principal-architect` iterates with `lead-architect-reviewer` (Stage 1 Negative Prompts) until `STATUS: OK`.

### Step 1.4: UI/UX Design, Design Criteria, 4-Tier Hierarchy & 2-Screen User Gate (`product-designer` -> `lead-design-reviewer`)
1. Dispatch `product-designer` (using configured UI adapter, e.g., `skills/tool-stitch-mcp`) to:
   - **UI Reference Check -> Sample Generation Gate**: Check whether the PRD includes reference images/UI links. If missing, ask the user (multiple-choice + custom input) for references; if none are supplied, generate **UI style samples** first and get explicit user confirmation before designing remaining screens.
   - **Mandatory App Icon Image (Mobile Apps)**: Always create a custom app icon image (master high-res PNG + adaptive foreground/background) matching `DESIGN.md`.
   - Load project `design_criteria` from `state/project-config.json` and author foundational Tier 4 Shared Atomic Components and design tokens first (`catalog/frontend/DESIGN.md`, `catalog/frontend/<frontend_repo>-REUSABLE_COMPONENTS.md`).
   - Author 4-Tier Frontend route/component specs (`Route -> Page -> Feature Component -> Shared Atomic Component`) in `catalog/frontend/<frontend_repo>-PAGES_AND_ROUTING.md` and wireframes in `catalog/frontend/wireframes/<feature>-wireframes.md`.
   - **Information Density & Progressive Disclosure**: Break overwhelming screens into separate screens/tabs/steps OR use expandable show/hide sections.
   - **Post-Stitch Field Fidelity Audit**: Double-check every Stitch-generated screen 1:1 against the BRD/FRS field catalog so Stitch never renames, drops, or hallucinates field details.
   - **Enforce Non-Negotiable Enterprise UI Invariants**: Zero Pre-Auth Leakage, Enterprise Federated SSO & Zero Vendor Shouting, Zero Feature Hallucination, Cross-Device Visual Parity.
   - Submit each screen sequentially to `lead-design-reviewer` (executing all **7** adversarial negative probes).
   - **Mandatory User Checkpoint**: Pause after completing the **first 2 main screens** to obtain explicit user approval before designing remaining screens.

### Step 1.5: Architect Stage 2 — Technical Architecture, 9-Pattern Matrix, Contracts & Corporate SAD (`principal-architect` -> `lead-architect-reviewer`)
1. Recall `principal-architect` with the approved UI design link (`catalog/frontend/`).
2. Architect validates UI component fulfillment (or emits a Gap Report), evaluates system topology against the **9 Architecture Patterns Matrix**, verifies all external API URLs (zero Soft-404s), authors `PROPOSED` OpenAPI 3.0/3.1 contracts (`catalog/openapi/<service_repo>.openapi.json`), normalized SQL schemas (`catalog/database/schemas/<service_repo>.sql`), service blueprints (`catalog/services/<repo_name>.md`), and synthesizes the Corporate SAD (`catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` + resumable 4-question interview in `state/sad-questionnaire.json`).
3. `principal-architect` iterates with `lead-architect-reviewer` (Stage 2 Negative Prompts) until `STATUS: OK`.

---

## 5. Automated Verification Gate (`validate_aidlc_gate.py`: `PROPOSED -> APPROVED`)
// turbo
1. `sdlc-coordinator` runs the deterministic lineage gate script:
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/validate_aidlc_gate.py --kb-root . --promote
   ```
2. Verify `state/aidlc-gate-status.json` reports `"gate_status": "PASS"`. All validated `PROPOSED` artifacts across `catalog/` (inception, domains, frontend, openapi, database, services, change-requests) are automatically promoted to `APPROVED`.
3. If `"gate_status": "BLOCKED"`, halt transition to Phase 2 and route missing `upstream_refs` or frontmatter errors back to the responsible Phase 1 persona.

---

## 6. Phase 2: Construction & Verification (`APPROVED` Specs -> Production Code)

### Step 2.1: Agile Backlog Decomposition & Tracker Sync (`agile-planner` -> `lead-agile-reviewer`)
1. Dispatch `agile-planner` to decompose `APPROVED` specs into decoupled BE, FE, Dev Lead, and QA work packages in `state/agile-backlog.json` and sync with the active tracker adapter (`jira-automation` OR `tool-repo-task-tracker` `state/TASKS.md`), respecting `scrum` vs. `kanban` in `state/project-config.json`.
2. Require `STATUS: OK` from `lead-agile-reviewer`.

### Step 2.2: Parallel Ticket-Driven TDD Implementation & Infrastructure
Every developer starts by pulling their assigned ticket via the active tracker adapter (`In Progress`), creates `<Type>/<PROJECT_KEY>-<ID>/<Short-Description>`, executes TDD, and updates ticket status on `STATUS: OK`:
1. **Backend (`backend-developer` -> `lead-backend-reviewer`)**: Implement microservices, Hexagonal DAL repositories, and DB migrations strictly matching `APPROVED` contracts in `catalog/openapi/` and `catalog/database/` using strict TDD.
2. **Frontend Web (`frontend-developer` -> `lead-frontend-reviewer`)**: Implement 4-Tier Flutter Web/Angular screens, shared atomic components, and Riverpod/NgRx 2-hop API bindings matching `catalog/frontend/` and design tokens.
3. **Android / Mobile (`android-developer` -> `lead-android-reviewer`)**: Implement Native Kotlin/Compose and Flutter-Android apps, local-first Isar/Room schemas, Kotlin `MethodChannel`s, Release-signed APK/AAB packaging (`aapt2`/`apksigner` + SemVer), and the 6-step post-change verification loop (`tool-android-qa-release`).
4. **Infrastructure (`devops-engineer` -> `lead-devops-reviewer`)**: Build hardened multi-stage Dockerfiles, Terraform modules, CI/CD pipelines, and `catalog/infrastructure/` specs.

### Step 2.3: Automated E2E + Interactive Visual/Screenshot QA (`qa-sdet` -> `lead-qa-reviewer`)
1. Dispatch `qa-sdet` to:
   - Execute automated Playwright E2E and Flutter/Android widget & integration suites verifying 100% of Gherkin acceptance scenarios in `catalog/inception/brd/` (or CR `02-BRD.md`/`02-FRS.md`).
   - Maintain and execute the project-level **Manual & Visual QA Playbook** (`<kb_root>/catalog/qa/QA-001-<project>-test-scenarios.md`, `type: qa`, linked from `README.md` Part 1) by navigating real screens in the **Android Simulator/Emulator** (`tool-android-qa-release`) and/or **Live Browser**, capturing and visually inspecting **screenshots** across viewports and languages to catch visual/UX bugs missed by headless tests.
   - Run mandatory disposable-account teardown (**Suite Z / Delete Account**) if new accounts were created, clean temporary build caches, and write execution results to `state/qa-report.json`.
2. Require `STATUS: OK` from `lead-qa-reviewer`.

---

## 7. Phase 3: Continuous Drift Reconciliation (`APPROVED -> IMPLEMENTED | DRIFTED`)
// turbo
1. Dispatch `kb-drift-auditor` (paired with `lead-kb-drift-reviewer`) to execute:
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/scan_workspace.py --workspace-root .
   python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .
   ```
2. `kb-drift-auditor` reconciles source code against `APPROVED` contracts non-destructively:
   - Promotes 100% implemented specs from `APPROVED` to `IMPLEMENTED`.
   - Marks diverging specs as `DRIFTED` and writes unified diffs to `state/diffs/<repo_name>.patch`.
   - Updates `graph/system-graph.json`, `graph/viewer-bundle.js`, `viewer.html`, and `llms.txt`.
3. Require `STATUS: OK` from `lead-kb-drift-reviewer`.

---

## 8. Bug Resolution & Regression Test Capture Protocol
Whenever a user, tracker ticket, or QA run reports a bug:
1. **Ticket First**: Pull or create the Bug ticket via `jira-automation` or `tool-repo-task-tracker` and move it to `In Progress`.
2. **Reproduction First**: Dispatch `qa-sdet` (or the responsible developer) to write a **failing automated test** that reproduces the exact bug scenario.
3. **Minimal Fix**: Dispatch `backend-developer` or `frontend-developer` to fix the root cause until the reproduction test and full test suite pass.
4. **Adversarial Review**: Both the regression test and the code fix must receive explicit `STATUS: OK` from `lead-qa-reviewer` and `lead-backend-reviewer` / `lead-frontend-reviewer`.
5. **Tracker & KB Sync**: Transition the ticket to `In Review` / `Done` and run Phase 3 Drift Reconciliation if any API, schema, or route behavior was affected.
