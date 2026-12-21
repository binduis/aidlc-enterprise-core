---
target_models: [gemini-4-neon, claude-opus-5-5, claude-sonnet-5-5]
name: cr-solution-delivery
category: architecture
degrees_of_freedom: medium
description: End-to-end Change Request (CR) documentation, adversarial solution review, HLE effort estimation, WBS engineering task breakdown, Executive Solution Deck, and Solution-Proposal synthesis under catalog/change-requests/<CR-ID>-<slug>/.
---

# Change Request (CR) Solution & Delivery Suite (`cr-solution-delivery`)

## Contents & Quick Index
- [1. CR Folder Convention & Two-Track Document Suite](#1-cr-folder-convention--two-track-document-suite)
- [2. Workspace & Config Context Hydration](#2-workspace--config-context-hydration)
- [3. Document 1 & 2: PRD (Mandatory) and BRD / FRS Equivalence](#3-document-1--2-prd-mandatory-and-brd--frs-equivalence)
- [4. Document 3: Solution Design Document (`03-SDD.md`)](#4-document-3-solution-design-document-03-sddmd)
- [5. Adversarial Solution Review Protocol (Chat-Only Principal Critique)](#5-adversarial-solution-review-protocol-chat-only-principal-critique)
- [6. Document 4: High-Level Effort Estimate (`04-HLE.md`)](#6-document-4-high-level-effort-estimate-04-hlemd)
- [7. Document 5: Work Breakdown Structure (`05-WBS.md`)](#7-document-5-work-breakdown-structure-05-wbsmd)
- [8. Document 6: Executive Solution Deck (`06-Executive-Solution-Deck.md`)](#8-document-6-executive-solution-deck-06-executive-solution-deckmd)
- [9. Document 7: Solution-Proposal (`07-Solution-Proposal.md`)](#9-document-7-solution-proposal-07-solution-proposalmd)
- [10. Self-Verification & Quality Checklist](#10-self-verification--quality-checklist)

---

## 1. CR Folder Convention & Two-Track Document Suite
All artifacts for a Change Request live together in one self-contained folder under `<kb_root>/catalog/change-requests/<CR-ID>-<slug>/`:

### Track A — Architecture-Impacting CR (`ARCH_CHANGE = YES`, Full 7-Document Suite)
```text
catalog/change-requests/<CR-ID>-<slug>/
├── 01-PRD.md                       # MANDATORY: Product Requirements Document (or verified reference)
├── 02-BRD.md                       # Business Requirements Document (or 02-FRS.md for external clients)
├── 03-SDD.md                       # Solution Design Document (Overall + Section 7 Contracts + Microservice Updates)
├── 04-HLE.md                       # High-Level Effort Estimate (Non-technical, 1:1 mapped to BRD/FRS)
├── 05-WBS.md                       # Work Breakdown Structure (Microservice/UI/DevLead tasks + AI Context)
├── 06-Executive-Solution-Deck.md   # Executive Solution Deck (Slide-ready business briefing)
└── 07-Solution-Proposal.md         # Technical & Commercial Solution-Proposal (Client sign-off doc)
```

### Track B — No Architecture-Level Change (`ARCH_CHANGE = NO`, Fast-Track Cleared CR)
When `principal-architect` evaluates the Knowledge Base (`<kb_root>/catalog/`) and confirms **zero architectural, schema, contract, security/privacy, or baseline TPS impact**, and `lead-architect-reviewer` grants explicit **`STATUS: OK`**, the CR may fast-track straight to downstream development using a single co-located brief:
```text
catalog/change-requests/<TICKET-ID>-<slug>/
└── 03-CR-Dev-Brief.md              # Architecture Clearance & Detailed Development Instructions (type: cr_brief)
```
**Required Sections of `03-CR-Dev-Brief.md`** (with YAML frontmatter `type: cr_brief`, `status: PROPOSED -> APPROVED`, `owner_agent: principal-architect`, `tracker_ref` + `## Table of Contents`):
1. **Ticket / CR Summary & Acceptance Criteria**
2. **Knowledge Base Documents Reviewed** (explicit list of `<kb_root>/catalog/` files read: SAD, `DESIGN.md`, `PAGES_AND_ROUTING.md`, `REUSABLE_COMPONENTS.md`, DB schemas, OpenAPI, BRD/FRS)
3. **Architecture Impact Clearance (`ARCH_CHANGE: NO`)** — explicit checklist confirming zero new services, zero DB schema migrations, zero breaking API changes, zero privacy/security regressions, and zero baseline TPS degradation
4. **Detailed Development Instructions (For Downstream Engineers)** — exact impacted files/modules, existing Tier-4/shared components & services to reuse, exact state/provider/data flow, edge cases & error handling, localization/accessibility expectations, required unit/widget/visual QA scenarios, and exact KB/BRD/FRS/QA docs to co-update
5. **Lead Architect Review Sign-Off** — `lead-architect-reviewer` verdict (`STATUS: OK`) recorded before coding begins.

Every Markdown document MUST begin with V10.3 YAML frontmatter (`id`, `type`, `status`, `owner_agent`, `upstream_refs`, `downstream_services`, `last_verified`) followed immediately by `## Table of Contents`.

---

## 2. Workspace & Config Context Hydration
Before drafting or reviewing any CR document, read `state/project-config.json` (if present) to automatically resolve:
- **Knowledge Base Repo**: `workspace.kb_repo` (this repository)
- **Sibling Service/App Repos**: `workspace.parent_workspace_path` (`../`)
- **Frontend Shared Library Repos**: `workspace.frontend_library_repos`
- **Backend Shared Library Repos**: `workspace.backend_library_repos`
- **Legacy Architecture Constraints**: `workspace.legacy_constraints`
- **Baseline TPS / SLA Non-Degradation Floor**: `workspace.baseline_tps_sla`
- **Team Composition**: `team_composition` (Dev Lead, BE Devs, FE Devs, QA, PM/BA, `ai_assisted_dev`)
- **Requirements Style**: `documentation.requirements_format` (`BRD` | `FRS` | `BOTH`)
- **Design Criteria**: `design_criteria` (brand/layout/disclosure/accessibility rules)
- **Active Task Tracker Adapter**: `tracker.provider` (`jira` | `repo-task-list`) + `tracker.project_key` + `tracker.methodology` (`scrum` | `kanban`)

If `state/project-config.json` is missing any required field (e.g., library repo names or team mix), **ask the user before proceeding** and offer to save the answers into `state/project-config.json`.

---

## 3. Document 1 & 2: PRD (Mandatory) and BRD / FRS Equivalence
- **`01-PRD.md` (Mandatory — Always Required)**:
  - Every CR MUST have a `01-PRD.md` (type: `prd`) defining business problem, objectives, KPIs, user personas, in-scope / out-of-scope boundaries, and domain/regional constraints. (If an existing PRD in `catalog/inception/prd/` already covers it, summarize the CR delta in `01-PRD.md` and link it in `upstream_refs`.)
- **`02-BRD.md` / `02-FRS.md` (BRD = FRS Equivalence Rule)**:
  - In this framework, **BRD (Business Requirements Document) and FRS (Functional Requirements Specification) serve the equivalent specification role**.
  - Default internal filename: `02-BRD.md` (type: `brd`).
  - Whenever the CR requires formal delivery/sign-off for an **external client** (or `documentation.external_client_frs: true` in `state/project-config.json`), generate **`02-FRS.md`** (type: `frs`, or both `02-BRD.md` + client-facing `02-FRS.md`) with numbered functional sections/subsections (`FR-1.1`, `FR-1.2`, ...), exact UI field catalogs, Gherkin acceptance criteria, and explicit NFRs including baseline TPS preservation.

---

## 4. Document 3: Solution Design Document (`03-SDD.md`)
**Owner**: `principal-architect` | **Reviewer**: `lead-architect-reviewer` | **Save Location**: Same CR folder (`03-SDD.md`).

### Authoring Protocol
1. Evaluate `01-PRD.md`, `02-BRD.md`/`02-FRS.md`, the Knowledge Base (`catalog/`, `graph/`), sibling microservice/frontend repositories in `../`, and the configured **Frontend & Backend Library Repositories**.
2. **Ask clarifying questions first** if any requirement, legacy constraint, or external dependency is ambiguous.
3. Verify ALL external API documentation URLs using the **Soft-404 / HTTP 200 Content Verification Rule** (confirm the actual response body is NOT a 404/login/redirect page and contains the exact endpoint, version, auth, and payload schema).
4. **Verify UI Coverage**: Explicitly cross-check whether every UI screen to be added or updated (including shared FE library updates and Stitch/wireframe references) is captured.

### Required Structure of `03-SDD.md`
- YAML Frontmatter (`type: sdd`, `status: PROPOSED`, `upstream_refs: [01-PRD.md, 02-BRD.md]`)
- `## Table of Contents`
- **1. Executive Summary & Overall Solution Architecture**: End-to-end flow (Mermaid sequence/architecture diagram), key design decisions, and how the solution fits within legacy architecture constraints.
- **2. Impacted Microservices, UIs & Shared Libraries Matrix**: Explicit table listing every impacted backend microservice, frontend app, backend library repo, frontend library repo, and change type (`New | Modified | Config | Contract`).
- **3. UI Additions & Updates Checklist**: Every new or updated screen/component, linked to BRD/FRS sections and `catalog/frontend/` design/wireframe artifacts.
- **4. External API References (Verified)**: Table of external APIs with verified URL, API version, verification date, auth model, and Soft-404 check confirmation.
- **5. Internal OpenAPI & Schema Contract Updates**: List of every `catalog/openapi/*.openapi.json` and `catalog/database/schemas/*.sql` contract being added or modified (with backward-compatibility notes).
- **6. Performance, Legacy Constraints & Baseline TPS Preservation**: Explicit analysis proving baseline TPS will not degrade (query indexes, caching, async/backpressure, connection pools, payload budgets).
- **7. Implementation & Low-Level Design Contracts (Delta Tables; mark `N/A` if unused)**:
  - **7.1 Sequence Flows & Entity State Transitions** (Mermaid `sequenceDiagram` with failure/rollback + `stateDiagram-v2`)
  - **7.2 Async Events, Queues & Scheduled Jobs** (Topic/Queue, Producer, Consumer, Schema, Partition/Idempotency Key, Retry & DLQ)
  - **7.3 Canonical Error Codes & Retryability** (Error Code, Status, Retryable Y/N, Client/UI Handling)
  - **7.4 RBAC & Tenant/UID Data Isolation** (Endpoint/Screen -> Roles -> Ownership/Partition Rule)
  - **7.5 Concurrency, Idempotency, Caching & Zero-Downtime DB Migration/Rollback**
  - **7.6 Runtime Config, Feature Flags, Secret Names & External API Timeouts/Circuit Breakers**
- **8. Microservice-Level & Frontend-Level Solution Updates** *(Dedicated subsection per impacted microservice / frontend repo / shared library)*:
  - Detailed API/controller changes, domain logic, DB migrations, queues/events, shared library updates, error handling, observability, feature flags, and rollback plan.

---

## 5. Adversarial Solution Review Protocol (Chat-Only Principal Critique)
**Executor**: `lead-architect-reviewer` (acting as Principal Architect Reviewer).

When reviewing `03-SDD.md` (either in the CR gate or via explicit Solution Review prompt):
1. **READ-ONLY / CHAT-ONLY**: Do **NOT** modify `03-SDD.md` or any repository files; output the complete evaluation directly in chat.
2. **Mandatory Audit Checks**:
   - **Structure & Readability**: Confirm `03-SDD.md` is human-readable, has a valid `## Table of Contents`, presents the overall solution first, and follows with microservice-level solution updates.
   - **UI Completeness**: Verify ALL required UI additions and updates from PRD/BRD/FRS (and shared FE libraries) are captured.
   - **Legacy Architecture Constraints**: Respect existing legacy constraints—do not demand gratuitous rewrites. **However**, if a major architectural change is genuinely the only safe/viable way, call it out clearly with trade-offs and justification.
   - **Baseline TPS Non-Degradation**: Stress-test every synchronous call, DB query, lock, loop, and payload increase to confirm baseline system TPS **cannot degrade**.
   - **External & Internal API Verification**: Challenge any unverified external URL (Soft-404 risk) or missing internal OpenAPI update.
   - **Shared Library & Cross-Repo Blindspots**: Check both Backend and Frontend library repos and sibling microservices in `../`.
3. **Mandatory Output Ordering (Critical First, Good Points LAST)**:
   - **Section 1: Critical Flaws & Blockers (What's Bad)**
   - **Section 2: Missing UI / API / Microservice Coverage**
   - **Section 3: Performance (Baseline TPS) & Legacy Constraint Assessment** *(explicitly state if a major architectural change is needed)*
   - **Section 4: Concrete Improvements & Recommendations**
   - **Section 5: Good Points** *(ALWAYS listed LAST)*
   - **Final Verdict**: `STATUS: REVISE` or `STATUS: OK`

---

## 6. Document 4: High-Level Effort Estimate (`04-HLE.md`)
**Owner**: `principal-architect` + `business-analyst` | **Reviewer**: `lead-architect-reviewer` | **Save Location**: Same CR folder (`04-HLE.md`).

### Strict Rules (Non-Technical Audience)
1. **1:1 BRD/FRS Alignment**: Every ask, section, and subsection in `02-BRD.md` / `02-FRS.md` MUST map to a dedicated line item (or multiple lines with clear sub-items). Double-check that section numbers and titles align 100% with the BRD/FRS.
2. **Zero Code-Level Vocabulary (Strict Ban)**: Do **NOT** include any code-level or internal technical words—**NO** microservice names, queue/topic names, database table/column names, endpoint paths, class names, repository names, or infrastructure jargon.
3. **Appropriate Abstraction Level**: Keep descriptions simplified and business-readable so internal and customer **non-technical teams** can perform high-level resource and effort evaluation without over-exposing internal implementation details.
4. **Effort Columns**: Provide clean effort numbers (e.g., Person-Days split by high-level discipline: *Backend / Integration, Frontend / UI, QA / Testing, Solution & Delivery Management, Total*) plus explicit Assumptions & Exclusions.

---

## 7. Document 5: Work Breakdown Structure (`05-WBS.md`)
**Owner**: `agile-planner` + `principal-architect` | **Reviewer**: `lead-agile-reviewer` | **Save Location**: Same CR folder (`05-WBS.md`).

### Required Structure & Rules
1. **Inputs**: `01-PRD.md` (PRD Reference), `02-BRD.md`/`02-FRS.md`, `03-SDD.md` (Solution Reference), and `<kb_root>/state/project-config.json` (`operating_mode`, `team_composition`, `workspace.repo_topology`, `tracker`).
2. **Human-Readable (Project Manager Ready)**: Must include YAML frontmatter (`type: wbs`), `## Table of Contents`, Executive Summary & Total Effort Rollup, and a **QA-Ready Wave Plan & Allocation Summary**.
3. **Smart WBS Sizing, Topology, Solo/Team, Token-Saving & Affinity Rules**:
   - **Testable QA-Ready Increments (Vertical Waves)**: Group work into numbered **QA-Ready Waves** (*Wave 1 -> QA Checkpoint 1*, *Wave 2 -> QA Checkpoint 2*, etc.) so completing any single wave delivers a runnable, end-to-end testable increment with explicit QA exit criteria (never forcing QA to wait until 100% of the CR is done).
   - **Topology-Aware Structure (`workspace.repo_topology`)**:
     - **`multi_repo`**: Organize by **Microservice Repo (BE)** + **Frontend/Mobile Repo (FE/Android)** + **Shared Library Repos** + cross-repo contract/PR sequencing.
     - **`single_repo` (mono-repo / single app)**: Organize by **Feature / Module / Layer inside the single repo** (data/model -> domain -> UI -> tests/docs) with zero artificial cross-repo overhead.
   - **Solo vs. Team Operating Mode (`operating_mode` & `team_composition`)**:
     - **Solo (`solo_full_project` / `team_size == 1`)**: Produce a lean, sequential list of **end-to-end QA-ready feature batches** (skipping separate Dev Lead / multi-role parallel tracks).
     - **Team (`team_size > 1`)**: Assign **Day-1 parallel tracks** across configured BE, FE/Android, QA, and **Dev Lead** roles (explicitly budgeting Dev Lead tasks: architecture/contract sign-off, PR/code reviews, release coordination, cross-repo integration checks, feature-flag/rollout verification, and KB/doc updates).
   - **AI Token-Saving Batching Rule**: Avoid over-fragmenting one feature into dozens of micro-tickets. Bundle tightly-related dev sub-tasks that touch the **same files/module** and together form **one QA-ready testable deliverable** into a single execution ticket/batch (listing atomic sub-items as a checklist inside that ticket), so AI coding tools load KB + codebase context **once**, execute the build/test loop **once**, and hand over a **QA-ready** package.
   - **Team Mode — Similar-Work / Engineer Affinity Rule**: When splitting work across multiple engineers (`team_size > 1`), cluster **similar or adjacent tasks** (same microservice, same domain/feature folder, same UI screen family, or repeated technical patterns) onto the **same engineer** to prevent Git merge conflicts, reduce context switching, and maximize AI session context reuse.
4. **Two-Level Structure**:
   - **Overall Solution, QA-Ready Waves & Sequencing Summary** (dependency graph, critical path, wave QA exit criteria, solo sequence OR Day-1 parallel team tracks).
   - **Execution Breakdown**: Microservice-Level (BE) & UI/Screen-Level (FE/Android) + Dev Lead/QA/DevOps tracks (`multi_repo`), OR Feature/Module-Level QA-Ready Batches (`single_repo`).
5. **Per-Task Metadata & AI-Tool Context Pack**:
   Every task/batch MUST include:
   - Task ID (synced with Jira or `tool-repo-task-tracker`), Title, Wave #, Assigned Role/Engineer Slot, Estimated Time (hours/days), Dependencies, PRD/BRD Requirement Reference, SDD Section Reference, Atomic Sub-Task Checklist, and **QA Readiness Criteria**.
   - **AI-Assisted Development Context Pack** *(especially detailed for Backend Microservice and multi-module tasks)*: Target repository/module path, exact impacted files, shared FE/BE library repos to reference, OpenAPI/DB contract file paths, legacy constraints, and baseline TPS guardrails—so a developer working inside a single repo/module with an AI coding tool has complete, self-contained context.
6. **Mandatory Tracker Sync**: Push generated tasks/batches to the active Task Tracker Adapter (`jira-automation` or `tool-repo-task-tracker`) and record the resulting Ticket IDs back into `05-WBS.md`.

---

## 8. Document 6: Executive Solution Deck (`06-Executive-Solution-Deck.md`)
**Owner**: `product-manager` / `business-analyst` | **Reviewer**: `lead-product-reviewer` | **Save Location**: Same CR folder (`06-Executive-Solution-Deck.md`).

Slide-by-slide Markdown outline (compatible with Marp / Slidev / PowerPoint / Google Slides export) containing:
1. Title & Executive Summary (CR ID, Business Sponsor, Date)
2. Business Problem & Strategic Objectives (from `01-PRD.md`)
3. Scope Summary (In-Scope vs. Out-of-Scope)
4. Proposed Solution Overview (1 high-level conceptual diagram; zero code jargon)
5. User Experience & Key UI Highlights (from `03-SDD.md` / Stitch / Wireframes)
6. High-Level Effort & Delivery Timeline (summarized from `04-HLE.md`)
7. Key Risks, Dependencies, Assumptions & Performance Assurance (TPS/SLA)
8. Decisions Required & Next Steps / Sign-Off

---

## 9. Document 7: Solution-Proposal (`07-Solution-Proposal.md`)
**Owner**: `product-manager` + `principal-architect` | **Reviewer**: `lead-product-reviewer` | **Save Location**: Same CR folder (`07-Solution-Proposal.md`).

Client- or leadership-ready formal proposal containing:
- YAML Frontmatter (`type: proposal`) & `## Table of Contents`
- **1. Executive Summary**
- **2. Understanding of Business Requirements** (traceable to `01-PRD.md` & `02-BRD.md`/`02-FRS.md`)
- **3. Proposed Solution & Architectural Options Evaluated** (recommended option, alternatives considered, rationale)
- **4. Scope of Deliverables & Acceptance Criteria**
- **5. High-Level Effort Summary & Indicative Delivery Milestones** (aligned with `04-HLE.md` — no internal code jargon)
- **6. Governance, Quality Assurance & Non-Functional Guarantees** (SLA, Security, Baseline TPS preservation)
- **7. Assumptions, Dependencies & Exclusions**
- **8. Commercial / Approval Sign-Off Table**

---

## 10. Self-Verification & Quality Checklist
```markdown
- [ ] All CR documents co-located in `catalog/change-requests/<CR-ID>-<slug>/` with YAML frontmatter and `## Table of Contents`.
- [ ] `01-PRD.md` exists (mandatory) and `02-FRS.md` generated if external client-facing.
- [ ] `03-SDD.md` lists impacted microservices, shared FE/BE libraries, UI updates, verified (non-Soft-404) external API URLs, internal OpenAPI updates, TPS non-degradation, and microservice-level updates.
- [ ] Adversarial Solution Review executed read-only in chat with critical flaws first and good points LAST.
- [ ] `04-HLE.md` maps 1:1 to BRD/FRS sections and contains ZERO code-level words (no microservice/queue/table names).
- [ ] `05-WBS.md` covers BE (microservice-level with AI context packs), FE/Android (UI-level), Dev Lead, and QA with Day-1 parallel tasks and synced tracker ticket IDs.
- [ ] `06-Executive-Solution-Deck.md` and `07-Solution-Proposal.md` align with `01-PRD.md` and `04-HLE.md` with zero technical jargon leaks.
- [ ] Step 7 Post-Change Verification completed after every code fix: Code+Docs co-update -> Conditional codegen (`build_runner`/`gen-l10n`) -> Static lint (0/0) -> Full tests (100% incl. multi-language layout & privacy gates) -> APK/Artifact `aapt2` & `apksigner` inspection (if mobile/distributing) -> Live Emulator/Browser QA against project QA doc -> Disposable account teardown (Suite Z / Delete Account) & temp cache cleanup.
```
