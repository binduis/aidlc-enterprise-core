---
description: Execute the Change Request (CR) end-to-end delivery workflow (/cr-orchestration) in catalog/change-requests/<CR-ID>-<slug>/ covering mandatory PRD, BRD/FRS, SDD, read-only Adversarial Solution Review, HLE, WBS with AI Context Packs, Executive Solution Deck, Solution-Proposal, and Jira/Repo Task Tracker sync.
---

# Change Request (CR) Orchestration Workflow (`/cr-orchestration`)

## Contents & Quick Index
1. [CR Folder & Two-Track Document Suite](#1-cr-folder--two-track-document-suite)
2. [Step 0: Context Hydration, Ticket Intake & Mandatory Architect Triage Gate](#2-step-0-context-hydration-ticket-intake--mandatory-architect-triage-gate)
3. [Step 1: Mandatory PRD & BRD / FRS Authoring (Track A)](#3-step-1-mandatory-prd--brd--frs-authoring-track-a)
4. [Step 2: Solution Design Document (`03-SDD.md`) & External API Verification (Track A)](#4-step-2-solution-design-document-03-sddmd--external-api-verification-track-a)
5. [Step 3: Adversarial Principal Architect Solution Review (Chat-Only)](#5-step-3-adversarial-principal-architect-solution-review-chat-only)
6. [Step 4: High-Level Effort Estimate (`04-HLE.md` — Non-Technical)](#6-step-4-high-level-effort-estimate-04-hlemd--non-technical)
7. [Step 5: Work Breakdown Structure (`05-WBS.md`) & Tracker Sync](#7-step-5-work-breakdown-structure-05-wbsmd--tracker-sync)
8. [Step 6: Executive Solution Deck & Solution-Proposal](#8-step-6-executive-solution-deck--solution-proposal)
9. [Step 7: Gate Promotion, 6-Step Post-Change Verification & Phase 3 Drift Sync](#9-step-7-gate-promotion-6-step-post-change-verification--phase-3-drift-sync)

---

## 1. CR Folder & Two-Track Document Suite
Create a dedicated folder per Change Request inside **`<kb_root>/catalog/change-requests/<CR-ID>-<slug>/`** (for example, `catalog/change-requests/CR-2026-042-multi-currency-billing/` or `docs/catalog/change-requests/MYF-2-doctor-report/`):

- **Track A (`ARCH_CHANGE = YES` — Full CR Suite)**:
  1. **`01-PRD.md`** *(Mandatory)* — Product Requirements Document
  2. **`02-BRD.md`** *(or **`02-FRS.md`** when external client-facing)* — Business / Functional Requirements
  3. **`03-SDD.md`** — Solution Design Document (Overall + Section 7 Low-Level Contracts + Microservice-Level Updates)
  4. **`04-HLE.md`** — High-Level Effort Estimate (1:1 BRD/FRS aligned, zero code jargon)
  5. **`05-WBS.md`** — Work Breakdown Structure (Microservice BE + UI/Android FE + Dev Lead tasks + AI Context Packs)
  6. **`06-Executive-Solution-Deck.md`** — Executive Solution Deck (Slide-ready business briefing)
  7. **`07-Solution-Proposal.md`** — Solution-Proposal (Client/leadership technical & commercial sign-off document)
- **Track B (`ARCH_CHANGE = NO` — Fast-Track Cleared CR)**:
  - **`03-CR-Dev-Brief.md`** (`type: cr_brief`) — Architecture Clearance & Detailed Development Instructions Brief approved with **`STATUS: OK`** by `lead-architect-reviewer` before passing straight to **Step 7 (Implementation, 6-Step Verification & Phase 3 KB Sync)**.

Detailed templates and authoring rules live in `.agents/skills/cr-solution-delivery/SKILL.md`.

---

## 2. Step 0: Context Hydration, Ticket Intake & Mandatory Architect Triage Gate
1. Read `<kb_root>/state/project-config.json` (if absent, apply defaults or offer `/project-setup`) to load `user_persona`, `team_composition`, `documentation.requirements_format`, `design_criteria`, `workspace` (`kb_root`, `repo_topology`, shared FE/BE libraries, legacy constraints, baseline TPS floor), `tracker`, and `qa_and_release`.
2. **Inbound Ticket Intake**: If the CR originated from an existing Jira ticket or repo task ID (e.g., `MYF-2` or `PROJ-412`), pull its details via the active task tracker adapter first and link it in YAML frontmatter (`tracker_ref: MYF-2`).
3. **Mandatory Pre-Implementation Architect Triage Gate (NEVER SKIP — Even in Single-Session Runs)**:
   - **Step 0A (`principal-architect` KB Evaluation)**: Read `<kb_root>/catalog/` (SAD, `FULL_PLATFORM_ARCHITECTURE.md`, `DESIGN.md`, `PAGES_AND_ROUTING.md`, `REUSABLE_COMPONENTS.md`, `database/schemas/`, `openapi/`, `BRD`/`FRS`) to evaluate architectural impact:
     - If **ANY** architecture-level change exists (new service/module, DB schema/migration, new/breaking API contract, auth/security/privacy change, external API integration, TPS risk, or legacy constraint conflict) -> classify **`ARCH_CHANGE = YES`** and execute **Track A (Steps 1–7)**.
     - If **NO** architecture-level change exists -> classify **`ARCH_CHANGE = NO`** and author **`03-CR-Dev-Brief.md`** (KB docs reviewed, zero-impact proof, exact impacted files, reusable components, state/data flow, edge cases, localization/test requirements, and docs to co-update).
   - **Step 0B (`lead-architect-reviewer` Mandatory Approval)**: Audit `03-CR-Dev-Brief.md` (Track B) or `03-SDD.md` (Track A) read-only against the KB to verify zero hidden architectural, schema, privacy, UI-reuse, or TPS blindspots.
   - **Hard Gate**: Do **NOT** pass work downstream to developers or write any code until `lead-architect-reviewer` issues explicit **`STATUS: OK`**. Once `STATUS: OK` is granted on Track B, hand the approved Detailed Development Instructions directly to **Step 7**.

---

## 3. Step 1: Mandatory PRD & BRD / FRS Authoring (Track A)
1. **`01-PRD.md` (`product-manager` -> `lead-product-reviewer`)**:
   - Mandatory for every CR. Author or delta-link the PRD in `catalog/change-requests/<CR-ID>-<slug>/01-PRD.md` (`type: prd`, `status: PROPOSED`) with `## Table of Contents`.
   - Iterate with `lead-product-reviewer` until `STATUS: OK`.
2. **`02-BRD.md` / `02-FRS.md` (`business-analyst` -> `lead-ba-reviewer`)**:
   - Author `02-BRD.md` (`type: brd`, `upstream_refs: [01-PRD.md]`) with numbered asks/sections, exact UI data fields, Gherkin acceptance criteria, and NFRs (explicitly capturing baseline TPS non-degradation).
   - **External Client FRS Rule**: If this CR requires external client sign-off (or `documentation.external_client_frs == true`), generate `02-FRS.md` (`type: frs`) using the equivalent functional structure.
   - If the CR introduces or modifies UI screens, dispatch `product-designer` (`tool-stitch-mcp` + `design_criteria` + Progressive Disclosure + Post-Stitch Field Fidelity Audit) reviewed by `lead-design-reviewer` (all 7 negative probes).
   - Iterate with `lead-ba-reviewer` until `STATUS: OK`.

---

## 4. Step 2: Solution Design Document (`03-SDD.md`) & External API Verification (Track A)
Dispatch `principal-architect` (using `skills/cr-solution-delivery`):
1. Evaluate `01-PRD.md`, `02-BRD.md`/`02-FRS.md`, the Knowledge Base (`catalog/`, `graph/`), all sibling service/frontend repos in `../`, and the configured **Frontend & Backend Library Repositories**.
2. Ask the user clarifying questions if requirements, legacy boundaries, or external contracts are ambiguous.
3. Verify ALL external API documentation URLs using the **Soft-404 / HTTP 200 Content Verification Rule** (confirm actual response body is NOT a 404/redirect/login page and contains the exact endpoint, version, auth, and schema).
4. Write `03-SDD.md` in the **same CR folder** with YAML frontmatter, `## Table of Contents`, overall solution, impacted microservices/components & shared libraries matrix, complete UI additions/updates check, verified external API refs, internal OpenAPI/DB updates, baseline TPS preservation analysis, and **microservice-level solution updates**.

---

## 5. Step 3: Adversarial Principal Architect Solution Review (Chat-Only)
Dispatch `lead-architect-reviewer` in **read-only chat critique mode**:
1. Do **NOT** modify `03-SDD.md`; output the entire evaluation directly in chat.
2. Evaluate against:
   - What is bad / risky / missing (listed FIRST)
   - Whether ALL UI additions & updates are captured
   - Legacy architecture constraints (and explicitly state if a major architectural change is genuinely the right way)
   - Baseline TPS non-degradation guarantee
   - Human readability, `## Table of Contents`, overall solution followed by microservice-level solution updates
   - Verified external API docs (zero Soft-404s) & internal OpenAPI updates
   - **Good points listed LAST**
3. If `STATUS: REVISE`, return findings to `principal-architect` to refine `03-SDD.md` until `STATUS: OK`.

---

## 6. Step 4: High-Level Effort Estimate (`04-HLE.md` — Non-Technical)
Dispatch `principal-architect` + `business-analyst` (reviewed by `lead-architect-reviewer`):
1. Save `04-HLE.md` in the **same CR folder**.
2. Map **every ask, section, and subsection** of `02-BRD.md` / `02-FRS.md` 1:1 (single line or multi-line with sub-items).
3. **Strict Non-Technical Filter**: Verify ZERO code-level words appear (no microservice names, queue names, table names, repository names, or endpoint URLs). Maintain realistic effort numbers suitable for internal and customer non-technical teams.

---

## 7. Step 5: Work Breakdown Structure (`05-WBS.md`) & Tracker Sync
Dispatch `agile-planner` + `principal-architect` (reviewed by `lead-agile-reviewer`):
1. Save `05-WBS.md` in the **same CR folder** with `## Table of Contents` (human-readable for Project Managers).
2. Apply **Smart WBS Sizing, Topology, Token-Saving & Affinity Rules**:
   - Organize into vertical **QA-Ready Waves** so completing each wave immediately yields a runnable, testable increment.
   - Adapt structure to `workspace.repo_topology` (`single_repo` feature/module batches vs. `multi_repo` microservice BE + UI FE + Dev Lead tracks) and `operating_mode` (`solo` sequential batches vs. `team` Day-1 parallel utilization with Dev Lead tasks).
   - **Token-Saving Batching**: Group tightly-related dev sub-tasks on the same files/module into **one QA-ready execution ticket/batch** (with an atomic sub-task checklist) to avoid redundant AI context reloads and repeated build/QA cycles.
   - **Engineer Affinity (Team Mode)**: Assign similar/adjacent work (same microservice, feature folder, UI screen family, or repeated pattern) to the **same engineer** to prevent merge conflicts and context switching.
   - Include time estimates and rich **AI-Tool Context Packs**.
3. **Mandatory Tracker Sync**: Push all WBS tasks/batches to the active tracker adapter (`jira-automation` for Jira Scrum/Kanban, OR `tool-repo-task-tracker` for `<kb_root>/state/agile-backlog.json` & `TASKS.md`) and write assigned Ticket IDs back into `05-WBS.md`.

---

## 8. Step 6: Executive Solution Deck & Solution-Proposal
*(Generate based on `documentation.cr_artifacts_enabled` or user request)*:
1. **`06-Executive-Solution-Deck.md`** (`product-manager` / `business-analyst` -> `lead-product-reviewer`): High-level slide-ready business briefing summarizing PRD, conceptual solution, UI highlights, HLE effort/timeline, risks, and approval ask.
2. **`07-Solution-Proposal.md`** (`product-manager` + `principal-architect` -> `lead-product-reviewer`): Formal client/leadership Solution-Proposal linking requirements, options evaluated, deliverables, HLE effort/milestones, governance/TPS guarantees, exclusions, and sign-off block.

---

## 9. Step 7: Gate Promotion, 6-Step Post-Change Verification & Phase 3 Drift Sync
// turbo
1. Run the verification gate to validate frontmatter and `upstream_refs` lineage across the CR folder and impacted contracts, promoting `PROPOSED -> APPROVED`:
   ```powershell
   python .agents/skills/kb-orchestrator/scripts/validate_aidlc_gate.py --promote
   ```
2. Developers (`backend-developer`, `frontend-developer`, **`android-developer`**) pull tickets via the active tracker adapter (`jira-automation` or `tool-repo-task-tracker`), transition to `In Progress`, and execute the **Mandatory Post-Change Verification Loop** after every implementation or post-QA fix:
   - **7.1 Code & Docs Together**: Update implementation code (Go/Dart/Kotlin/etc.) **together with** affected BRD, FRS, QA scenario docs (`catalog/qa/`), and `catalog/` specs.
   - **7.2 Conditional Codegen**: Re-run generated code when needed (e.g., `dart run build_runner build --delete-conflicting-outputs` for Isar/Freezed models; `flutter gen-l10n` for `.arb` strings).
   - **7.3 Static Analysis & Lint**: Run `flutter analyze` / `./gradlew lint` / stack linters and confirm **0 errors / 0 warnings**.
   - **7.4 Full Automated Test Suite**: Run `flutter test` / `go test ./...` covering unit logic, widget/UI behavior, **multi-language narrow-screen (`360px`) layout checks**, and **privacy/anti-backup gates** — confirm **100% pass**.
   - **7.5 Build & Binary/APK Inspection (Mobile / Distribution)**: Apply Semantic Versioning (`PATCH` on bug fixes, `MINOR` on features, `MAJOR` only with user confirmation; increment `versionCode`), compile target Release APK/AAB, and verify `package`, `versionCode`, `launchable-activity`, `debuggable`, `allowBackup`, ABI symmetry (`aapt2`), and v1/v2/v3 signatures (`apksigner`).
   - **7.6 Live Simulator / Browser Visual QA (With Screenshots), Teardown & Cache Cleanup**: Install and navigate the exact target build on the configured **Android Simulator/Emulator** (e.g., `Pixel_9_Pro` via `tool-android-qa-release`) and/or **Live Browser** against the project's Manual QA Playbook (`<kb_root>/catalog/qa/QA-001-*.md`, `qa_and_release.live_qa.qa_plan_doc`) and predefined QA accounts. **Capture and visually inspect screenshots** across affected screens, viewports, and supported languages to catch layout overlaps, clipping, contrast, or navigation bugs that automated tests miss. On any defect, fix and **repeat Steps 7.1–7.5**. Always execute disposable account teardown (e.g., **Suite Z: Delete Account**) if new test accounts were created (`0` leftover Auth/DB users) and clean temporary build caches (`build/app/intermediates`, AVD `snapshots/`).
3. Obtain paired Lead Reviewer `STATUS: OK` (`lead-android-reviewer`, `lead-backend-reviewer`, `lead-frontend-reviewer`, `lead-qa-reviewer`) and transition tickets to `In Review` / `Done`.
4. Dispatch `kb-drift-auditor` (`scan_workspace.py` + `build_master_graph.py`) to reconcile production code with `APPROVED` CR contracts (`APPROVED -> IMPLEMENTED | DRIFTED`) and refresh `viewer.html`.
