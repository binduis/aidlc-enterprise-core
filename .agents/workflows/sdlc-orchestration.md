---
description: Execute the V10 Autonomous AI-Driven Development Lifecycle (AIDLC) & Dual-Process Knowledge Base orchestration across specialized personas, paired Lead Reviewers, and automated lineage verification gates.
---

# V10 Autonomous SDLC & Dual-Process Knowledge Base Workflow (`/sdlc-orchestration`)

## Contents & Quick Index
1. [Core Orchestration Rules & Invariants](#1-core-orchestration-rules--invariants)
2. [Dynamic Lifecycle Scoping & Feature Evaluation](#2-dynamic-lifecycle-scoping--feature-evaluation)
3. [Phase 1: Inception (`PROPOSED` Specifications & Two-Stage Architecture)](#3-phase-1-inception-proposed-specifications--two-stage-architecture)
4. [Automated Verification Gate (`validate_aidlc_gate.py`: `PROPOSED -> APPROVED`)](#4-automated-verification-gate-validate_aidlc_gatepy-proposed---approved)
5. [Phase 2: Construction & Verification (`APPROVED` Specs -> Production Code)](#5-phase-2-construction--verification-approved-specs---production-code)
6. [Phase 3: Continuous Drift Reconciliation (`APPROVED -> IMPLEMENTED | DRIFTED`)](#6-phase-3-continuous-drift-reconciliation-approved---implemented--drifted)
7. [Bug Resolution & Regression Test Capture Protocol](#7-bug-resolution--regression-test-capture-protocol)

---

## 1. Core Orchestration Rules & Invariants
1. **Strict Delegation Policy**: `sdlc-coordinator` MUST NEVER write domain code, tests, UI components, or specifications directly, nor perform domain code reviews. Its only permitted direct terminal executions are the deterministic Knowledge Base gate/orchestration scripts in `skills/kb-orchestrator/scripts/` (`scan_workspace.py`, `validate_aidlc_gate.py`, `build_master_graph.py`).
2. **Paired Lead Reviewer Gate (`STATUS: OK`)**: Every builder subagent is paired with a read-only Lead Reviewer (`view_file`, `grep_search`) operating with an **adversarial negative prompt**. Builders must iterate with their Lead Reviewer until receiving explicit `STATUS: OK` before returning to `sdlc-coordinator`.
3. **Step-by-Step Execution & User Checkpoints**: Execute **one step at a time**. Whenever a subagent requires stakeholder clarification, 2-screen UI approval, or resumable 4-question Corporate SAD answers, pause and obtain user input before advancing.
4. **Non-Destructive Contract Protection**: Code scanners and worker skills MUST NEVER overwrite or delete `PROPOSED` or `APPROVED` contracts in `catalog/` when code is not yet implemented.

---

## 2. Dynamic Lifecycle Scoping & Feature Evaluation
Before dispatching subagents, `sdlc-coordinator` evaluates the scope of the request:
- **Greenfield Project / New Feature**: Execute the complete 3-Phase Closed-Loop AIDLC (`Phase 1 Inception -> Automated Gate -> Phase 2 Construction -> Phase 3 Drift Reconciliation`).
- **Incremental Enhancement**: Update affected `catalog/inception/prd/`, `catalog/inception/brd/`, `catalog/frontend/`, `catalog/openapi/`, and `catalog/database/` specifications first, run `validate_aidlc_gate.py`, and then dispatch Construction and Drift Reconciliation.
- **Bug Report / Defect**: Route directly through the [Bug Resolution & Regression Test Capture Protocol](#7-bug-resolution--regression-test-capture-protocol) followed by Phase 3 Drift Reconciliation.
- **Task Handover Mode**:
  - **Jira Ticket Handover**: Use for multi-component features, sprint backlogs, or cross-service dependencies (`state/agile-backlog.json` + Jira MCP).
  - **Direct Subagent Handover**: Use for isolated hotfixes, single-widget updates, or rapid documentation tasks.

---

## 3. Phase 1: Inception (`PROPOSED` Specifications & Two-Stage Architecture)

### Step 1.1: Product Discovery (`product-manager` ➔ `lead-product-reviewer`)
1. Dispatch `product-manager` to author `PROPOSED` PRDs in `catalog/inception/prd/<feature>-prd.md` (and `/docs/prd/`) with V10 YAML frontmatter (`id`, `type: PRD`, `status: PROPOSED`, `owner_role`, `downstream_services`), `## Table of Contents`, industry best practices, regional compliance, and RICE scoring.
2. `product-manager` iterates with `lead-product-reviewer` (probing via 5 adversarial negative prompts) until `STATUS: OK`.

### Step 1.2: Business Analysis, Gherkin & NFRs (`business-analyst` ➔ `lead-ba-reviewer`)
1. Dispatch `business-analyst` to author `PROPOSED` BRDs in `catalog/inception/brd/<feature>-brd.md` (`upstream_refs: [PRD-*]`) and telemetry plans in `catalog/inception/analytics/<feature>-analytics.md` (`upstream_refs: [BRD-*]`), complete with Gherkin scenarios and quantified NFRs (p95/p99 latency, RPS, SLA, RTO/RPO, RBAC/privacy).
2. `business-analyst` iterates with `lead-ba-reviewer` until `STATUS: OK`.

### Step 1.3: Architect Stage 1 — Unit Segregation (`architect` / `principal-architect` ➔ `lead-architect-reviewer`)
1. Dispatch `architect` (`principal-architect`) to perform two-level requirement segregation in `catalog/architecture/units/` (and `/docs/architecture/units/`):
   - **Level 1**: Reusable library/module, Microservice, or UI screen/reusable component.
   - **Level 2**: Release Phase mapping (Phase 1 MVP vs. Phase 2 expansion).
   - **UI-Specific BRDs**: Separated cleanly with UI NFRs (the *only* place user stories may duplicate across two BRDs).
   - **Strict Invariant**: Zero technical systems design (no DB schemas, DAL code, or OpenAPI contracts) during Stage 1; 100% user story traceability verified.
2. `architect` iterates with `lead-architect-reviewer` (Stage 1 Negative Prompts) until `STATUS: OK`.

### Step 1.4: UI/UX Design, 4-Tier Hierarchy & 2-Screen User Gate (`product-designer` ➔ `lead-design-reviewer`)
1. Dispatch `product-designer` to:
   - Author foundational reusable components (Tier 4 Shared Atomic Components) and design tokens first (`catalog/frontend/design-tokens/<app>-tokens.md`, `/docs/design/DESIGN.md`).
   - Author 4-Tier Frontend route/component specs (`Route -> Page -> Feature Component -> Shared Atomic Component`) in `catalog/frontend/<app>.md` and wireframes in `catalog/frontend/wireframes/<feature>-wireframes.md`.
   - **Enforce Non-Negotiable Enterprise UI Invariants**:
     - *Zero Pre-Auth Information Leakage*: Unauthenticated screens must NEVER expose staff names, avatars, shift rosters, tenant company names, or workstation hardware/latency telemetry.
     - *Enterprise Auth Standards & Zero Vendor Shouting*: Use modern federated SSO (Google, Microsoft, Okta) and corporate email; NEVER place consumer PIN pads on enterprise auth; NEVER disclose backend vendor names ("Firebase", "Cognito") on user-facing copy; always provide an active sign-up or invite path.
     - *Zero Feature Hallucination*: Every UI element, launcher, and tool must trace to an upstream PRD/BRD user story; never invent unbacked diagnostic tools or emergency modes.
     - *Cross-Device Visual Parity*: Tablet and mobile layouts must maintain the same visual depth, high contrast, brand assets, and aesthetic appeal as desktop layouts rather than being reduced to dull, washed-out wireframes.
   - Submit each screen sequentially to `lead-design-reviewer` (which executes all 7 adversarial negative probes).
   - **Mandatory User Checkpoint**: Pause after completing the **first 2 main screens** (1 per phase if multi-phase) to obtain explicit user approval before designing remaining screens.
   - Export Google Stitch MCP design links and bundle all `STATUS: OK` proofs.

### Step 1.5: Architect Stage 2 — Technical Architecture, 9-Pattern Matrix, Contracts & Corporate SAD (`architect` / `principal-architect` ➔ `lead-architect-reviewer`)
1. Recall `architect` (`principal-architect`) with the Google Stitch UI design link.
2. Architect validates UI component fulfillment (or emits a Gap Report), evaluates system topology against the **9 Architecture Patterns Matrix** in `catalog/architecture/adr/`, authors `PROPOSED` OpenAPI 3.0/3.1 contracts (`catalog/openapi/<service>.openapi.json` + `/api/`), normalized SQL schemas (`catalog/database/<service>.sql` + `/db/`), and synthesizes the 15-section Corporate SAD (`catalog/architecture/SAD.md` + resumable 4-question interview in `state/sad-questionnaire.json`).
3. `architect` iterates with `lead-architect-reviewer` (Stage 2 Negative Prompts) until `STATUS: OK`.

---

## 4. Automated Verification Gate (`validate_aidlc_gate.py`: `PROPOSED -> APPROVED`)
// turbo
1. `sdlc-coordinator` runs the deterministic lineage gate script:
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/validate_aidlc_gate.py --kb-root . --promote
   ```
2. Verify `state/aidlc-gate-status.json` reports `"gate_status": "PASS"`. All validated `PROPOSED` artifacts in `catalog/` are automatically promoted to `APPROVED`.
3. If `"gate_status": "BLOCKED"`, halt transition to Phase 2 and route missing `upstream_refs` or frontmatter errors back to the responsible Phase 1 persona.

---

## 5. Phase 2: Construction & Verification (`APPROVED` Specs -> Production Code)

### Step 2.1: Agile Backlog Decomposition (`agile-planner` ➔ `lead-agile-reviewer`)
1. Dispatch `agile-planner` to decompose `APPROVED` specs into decoupled backend and frontend work packages in `state/agile-backlog.json` and Jira MCP.
2. Require `STATUS: OK` from `lead-agile-reviewer`.

### Step 2.2: Parallel TDD Implementation & Infrastructure
1. **Backend (`backend-developer` ➔ `lead-backend-reviewer`)**: Implement microservices, Hexagonal DAL repositories, and DB migrations strictly matching `APPROVED` contracts in `catalog/openapi/` and `catalog/database/` using strict TDD (`go test ./...`).
2. **Frontend (`frontend-developer` ➔ `lead-frontend-reviewer`)**: Implement 4-Tier Flutter/Angular screens, shared atomic components, and Riverpod/NgRx 2-hop API bindings matching `catalog/frontend/` and Stitch tokens (`flutter test`, `flutter analyze`).
3. **Infrastructure (`devops` / `devops-engineer` ➔ `lead-devops-reviewer`)**: Build hardened multi-stage Dockerfiles, Terraform modules, CI/CD pipelines, and `catalog/infrastructure/` specs.

### Step 2.3: E2E & Contract Verification (`qa-sdet` ➔ `lead-qa-reviewer`)
1. Dispatch `qa-sdet` to execute Playwright E2E and Flutter widget/integration suites verifying 100% of Gherkin acceptance scenarios in `catalog/inception/brd/`, writing results to `state/qa-report.json`.
2. Require `STATUS: OK` from `lead-qa-reviewer`.

---

## 6. Phase 3: Continuous Drift Reconciliation (`APPROVED -> IMPLEMENTED | DRIFTED`)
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

## 7. Bug Resolution & Regression Test Capture Protocol
Whenever a user or QA run reports a bug:
1. **Reproduction First**: Dispatch `qa-sdet` (or the responsible developer) to write a **failing automated test** (Playwright E2E, Flutter widget test, or Go table-driven test) that reproduces the exact bug scenario.
2. **Minimal Fix**: Dispatch `backend-developer` or `frontend-developer` to fix the root cause until the reproduction test and full test suite pass.
3. **Adversarial Review**: Both the regression test and the code fix must receive explicit `STATUS: OK` from `lead-qa-reviewer` and `lead-backend-reviewer` / `lead-frontend-reviewer`.
4. **KB Sync**: Run Phase 3 Drift Reconciliation if any API, schema, or route behavior was affected.
