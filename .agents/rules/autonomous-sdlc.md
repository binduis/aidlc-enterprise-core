# Workspace Rule: Autonomous V10.4.2 AIDLC, Change Request & Dual-Process Knowledge Base Governance

## Table of Contents
- [Purpose](#purpose)
- [Rules & Guidelines](#rules--guidelines)
  - [1. Project Setup, KB Root & Design Criteria](#1-project-setup-kb-root--design-criteria)
  - [2. Persona & Scope Discipline](#2-persona--scope-discipline)
  - [3. Paired Lead Reviewer Gate (`STATUS: OK`)](#3-paired-lead-reviewer-gate-status-ok)
  - [4. Document Lifecycle & Non-Destructive Protection](#4-document-lifecycle--non-destructive-protection)
  - [5. YAML Frontmatter & `> 50 Lines` TOC Rule](#5-yaml-frontmatter--50-lines-toc-rule)
  - [6. Two-Stage Architecture, 4-Tier Frontend & Stitch Guardrails](#6-two-stage-architecture-4-tier-frontend--stitch-guardrails)
  - [7. External API & Soft-404 Verification](#7-external-api--soft-404-verification)
  - [8. CR Governance & Two-Track Architect Triage Gate](#8-cr-governance--two-track-architect-triage-gate)
  - [9. Pluggable Task Tracker Sync](#9-pluggable-task-tracker-sync)
  - [10. TDD, SemVer, Visual QA Playbook & Git Hygiene](#10-tdd-semver-visual-qa-playbook--git-hygiene)
  - [11. User Questioning (MCQ) & Mobile Kickoff Rules](#11-user-questioning-mcq--mobile-kickoff-rules)

## Purpose
Govern multi-agent autonomous development workflows, Change Request (CR) delivery, and Dual-Process Knowledge Base synchronization across any software engineering project, enforcing persona isolation, paired Lead Reviewer gates, pluggable tool adapters, non-destructive contract protection, universal Semantic Versioning, and deterministic verification standards.

## Rules & Guidelines

### 1. Project Setup, KB Root & Design Criteria
- **Dynamic `<kb_root>` Resolution**: All Knowledge Base paths (`catalog/`, `state/`, `graph/`, `llms.txt`, `viewer.html`) are rooted at `<kb_root>`:
  - **Embedded Single-Repo / Monorepo (`single_repo`)**: `<kb_root>` defaults to **`docs/`** (`docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`, `docs/viewer.html`) so the application root only contains `.agents/` and `docs/`.
  - **Dedicated Multi-Repo KB (`multi_repo`)**: `<kb_root>` defaults to **`.`** (`catalog/`, `state/`, `graph/`, `viewer.html`).
- Read `<kb_root>/state/project-config.json` (initialized via `/project-setup`) to determine `operating_mode` (default: `solo_full_project`), `user_persona`, `team_composition`, `documentation.requirements_format` (`BRD` | `FRS` | `BOTH`), `design_criteria`, `workspace` (`repo_topology`, `kb_root`, shared FE/BE library repos, legacy constraints, baseline TPS floor), and active tool adapters.
- Prioritize workflows and agent entry points to match the configured `user_persona` (defaulting to a single user running the full project end-to-end when unconfigured).

### 2. Persona & Scope Discipline
- Each agent operates strictly within its designated persona boundaries and `permissions.allowed_paths` (`catalog/**`, `state/**`, `graph/**`, `services/**`, `apps/**`, `tests/**`, `deploy/**`).
- The primary coordinator (`sdlc-coordinator`) orchestrates and runs deterministic KB gate scripts (`validate_aidlc_gate.py`, `scan_workspace.py`, `build_master_graph.py`); domain code, specifications, tests, and code reviews are strictly delegated to specialized subagents and their paired Lead Reviewers.

### 3. Paired Lead Reviewer Gate (`STATUS: OK`)
- Every builder agent has a paired read-only Lead Reviewer (`lead-*-reviewer`) equipped with only read/search tools and operating under an **adversarial negative prompt**.
- No builder subagent may report a task as complete to `sdlc-coordinator` without first iterating with its paired Lead Reviewer and obtaining an explicit `STATUS: OK` verdict.

### 4. Document Lifecycle & Non-Destructive Protection
- All specifications in `catalog/` (including `catalog/change-requests/`) are governed by five lifecycle states: `PROPOSED -> APPROVED -> IMPLEMENTED -> DRIFTED -> DEPRECATED`.
- **Non-Destructive Protection Rule**: Reverse-engineering scanners (`scan_workspace.py`, `kb-drift-auditor`, `kb-*-worker`) MUST NEVER overwrite or delete `PROPOSED` or `APPROVED` contracts in `catalog/` when source code has not yet implemented the feature.
- Contracts transition from `PROPOSED` to `APPROVED` via `validate_aidlc_gate.py --promote` after unbroken lineage (`PRD -> BRD/FRS -> UI/SDD -> DB Schema -> OpenAPI Contract`) and Lead Reviewer `STATUS: OK` verification.
- Contracts transition from `APPROVED` to `IMPLEMENTED` only when 100% verified in source code, or to `DRIFTED` (with a unified diff in `state/diffs/<repo_name>.patch`) if code diverges from the contract.

### 5. YAML Frontmatter & `> 50 Lines` TOC Rule
- Every Markdown file in `catalog/` and `state/` MUST begin with YAML frontmatter (`id`, `type`, `status`, `owner_agent`, `upstream_refs`, `downstream_services`, `last_verified`).
- **Universal `> 50 Lines` TOC Rule**: EVERY Markdown file longer than **50 lines** across the entire framework and Knowledge Base — including `.agents/agents/*.md`, `.agents/skills/*/SKILL.md`, `.agents/workflows/*.md`, `.agents/rules/*.md`, `catalog/**/*.md`, and `state/**/*.md` — MUST include an explicit `## Table of Contents` (or `## Contents & Quick Index`) immediately after the top `# Title` for O(1) human and agent navigation.

### 6. Two-Stage Architecture, 4-Tier Frontend & Stitch Guardrails
- **Architect Stage 1**: Segregate requirements into cohesive units (`catalog/domains/`) and release phases with 100% user story traceability and zero premature technical design.
- **Product Designer & Pluggable Design Adapter (`tool-stitch-mcp`)**:
  - Load stored project `design_criteria` from `state/project-config.json` and author Tier 4 atomic components + `catalog/frontend/DESIGN.md` first.
  - **Information Overload & Progressive Disclosure**: When a screen has overwhelming information, either decompose it into separate screens/tabs/steps OR group secondary data into expandable show/hide sections/drawers.
  - **Post-Stitch Field Fidelity Audit (Anti-Hallucination)**: After generating or editing any screen in Stitch, verify 1:1 against the upstream BRD/FRS field list that Stitch did NOT rename, drop, or hallucinate any field labels, table columns, or enum values. Fix in Stitch immediately; never propagate renames into specs.
  - Enforce screen-by-screen review by `lead-design-reviewer` (all **7** adversarial negative probes) and pause for **explicit user approval after the first 2 main screens**.
- **Enterprise UI & Pre-Auth Security Invariants**:
  - *Zero Pre-Auth Information Leakage*: Unauthenticated screens must NEVER expose staff names/avatars/shifts, tenant company names, or workstation/hardware telemetry.
  - *Enterprise Auth Standards*: Use modern federated SSO (Google, Microsoft, Okta) and corporate email; NEVER place consumer PIN pads on enterprise auth; NEVER disclose backend vendor names ("Firebase", "Cognito") in user-facing copy; always provide an active sign-up or invite path.
  - *Zero Feature Hallucination*: Every UI element, launcher, and tool must trace to an upstream PRD/BRD/FRS user story.
  - *Cross-Device Visual Parity*: Tablet and mobile layouts must maintain the same visual depth, contrast, and brand assets as desktop.
- **Architect Stage 2**: Validate UI component fulfillment, evaluate topology against the 9-Pattern Matrix, author OpenAPI 3.x and SQL contracts, and synthesize the Corporate SAD (`catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` + `state/sad-questionnaire.json`).

### 7. External API & Soft-404 Verification
- Whenever referencing or integrating an external API, **never trust an HTTP `200 OK` status code alone**.
- Always inspect the returned page content to confirm it is NOT a Soft-404 (`"404"`, `"Page not found"`, empty SPA shell, login redirect, or generic docs landing page) and that the exact endpoint path, HTTP method, auth scheme, API version, and request/response schema exist on the page.
- Record the verified URL, API version, and verification date in `03-SDD.md` / `catalog/openapi/`. If the URL is broken or returns a Soft-404, STOP and ask the user rather than guessing.

### 8. CR Governance & Two-Track Architect Triage Gate
- **Mandatory Pre-Implementation Architect Gate (ALL CRs & Feature Tickets)**: Before ANY application code is written for a CR or tracked feature ticket (even in a single-session run where separate subagents are not spawned):
  1. **`principal-architect` KB Evaluation**: Consult the Knowledge Base (`<kb_root>/catalog/`: SAD, `FULL_PLATFORM_ARCHITECTURE.md`, `DESIGN.md`, `PAGES_AND_ROUTING.md`, `REUSABLE_COMPONENTS.md`, `database/schemas/`, `openapi/`, `BRD`/`FRS`) and classify architectural impact:
     - **Track A (`ARCH_CHANGE = YES`)**: New service/module, DB schema/migration change, new/breaking API contract, auth/security/privacy change, external API integration, TPS risk, or legacy constraint conflict -> execute full `/cr-orchestration` (`01-PRD.md`, `02-BRD.md`/`02-FRS.md`, `03-SDD.md`, `04-HLE.md`, `05-WBS.md`, `06-Executive-Solution-Deck.md`, `07-Solution-Proposal.md`).
     - **Track B (`ARCH_CHANGE = NO` — Fast-Track CR)**: Fits cleanly inside existing architecture, schemas, and contracts -> author a concise **Architecture Clearance & Detailed Development Instructions Brief** (`<kb_root>/catalog/change-requests/<TICKET-ID>-<slug>/03-CR-Dev-Brief.md`, `type: cr_brief`) citing the exact KB docs reviewed, confirming zero architectural/schema/privacy/TPS impact, and giving concrete file-level, component-reuse, state, edge-case, localization, test, and doc co-update instructions.
  2. **Mandatory `lead-architect-reviewer` Gate (`STATUS: OK`)**: BOTH Track A (`03-SDD.md`) AND Track B (`03-CR-Dev-Brief.md`) MUST be audited read-only by `lead-architect-reviewer` against the KB. **NO developer may start coding until `lead-architect-reviewer` returns explicit `STATUS: OK`.**
  3. **Single-Session Role-Checkpoint Rule**: When operating in a single primary session without separate subagents, the agent MUST still execute and explicitly output these separated checkpoints in order (`Architect KB Evaluation -> Adversarial Lead Architect Audit [STATUS: OK] -> Detailed Dev Instructions -> Branch & Code + 6-Step QA -> Phase 3 KB Sync`) — NEVER jumping straight from ticket intake to coding.
- Store all Change Request documents co-located under `<kb_root>/catalog/change-requests/<CR-ID>-<slug>/`.
- **BRD = FRS Equivalence**: BRD and FRS are equivalent specifications in this framework; generate `FRS` whenever formal delivery/sign-off for an external client is required.
- **Baseline TPS Non-Degradation**: No CR or feature may degrade the system's baseline TPS; respect legacy constraints while explicitly flagging when a major architectural change is genuinely necessary.

### 9. Pluggable Task Tracker Sync
- Every planned unit of work MUST be synced to the active task tracker adapter (`jira-automation` for Jira Scrum/Kanban OR `tool-repo-task-tracker` using `state/agile-backlog.json` & `state/TASKS.md`), and every development task MUST start by pulling its tracked ticket (`In Progress -> Branch -> TDD -> Reviewer STATUS: OK -> In Review / Done`).
- Single users and repo-native teams use `tool-repo-task-tracker` directly (which also acts as an automatic offline fallback when Jira MCP is unavailable).

### 10. TDD, SemVer, Visual QA Playbook & Git Hygiene
- **Strict TDD & Bug Reproducers**: Backend, frontend, and Android implementation must follow strict TDD; every reported bug requires an automated failing reproduction test authored BEFORE applying the fix.
- **Universal Semantic Versioning (`.agents/rules/semantic-versioning.md`)**: All development and DevOps agents (`backend-developer`, `frontend-developer`, `android-developer`, `devops-engineer`) MUST bump **PATCH** on bug fixes, **MINOR** on new features, and **MAJOR** ONLY with explicit user confirmation (plus incrementing `+BUILD`/`versionCode` on mobile builds).
- **Project-Level Manual & Visual QA Playbook (`<kb_root>/catalog/qa/`)**: Maintain a reusable project QA playbook (e.g., `QA-001-<project>-test-scenarios.md`, `type: qa`) for interactive **Android Simulator/Emulator and Browser** manual/visual QA — navigating real screens, capturing and visually inspecting **screenshots** across viewports/languages to catch real layout, overlap, contrast, and UX issues that headless tests miss, using shared predefined QA accounts, running mandatory **Suite Z / Delete Account** teardown for any newly created disposable accounts, and cleaning temporary build caches. Link it from `README.md` Part 1.
- **Additional Project-Specific KB Docs (`<kb_root>/catalog/guides/`, `<kb_root>/catalog/runbooks/`, or custom `catalog/<topic>/`)**: Projects may store additional domain knowledge, runbooks, onboarding guides, or compliance docs inside `catalog/` with standard YAML frontmatter (`type: qa | runbook | guide | playbook`) + TOC so scanners preserve them non-destructively and `build_master_graph.py` indexes them into `llms.txt` and `viewer.html`.
- **Mandatory Post-Change Verification Loop (Android / Mobile & CR Delivery)**: Code+Docs co-update -> Conditional codegen (`build_runner`/`gen-l10n`) -> Static lint (0/0) -> Full tests (100% incl. multi-language `360px` layout & privacy gates) -> Release APK/artifact `aapt2` & `apksigner` checks -> Live Simulator/Browser visual screenshot QA against `catalog/qa/` -> Disposable account teardown & temp cache cleanup.
- Follow `git-branching-strategy` (`<Type>/<PROJECT_KEY>-<ID>/<Short-Description>`) and `commit-message-conventions`. Never commit signing secrets (`android/key.properties`, `*.jks`).

### 11. User Questioning (MCQ) & Mobile Kickoff Rules
- **Multiple-Choice + Custom Input (ALL User Questions)**: Whenever ANY agent asks the user a question (PRD/BRD discovery, `/project-setup`, SAD/Infra interviews, App ID choice, UI references, or design approvals), ALWAYS present **clear multiple-choice options** (putting the recommended option first) **plus an explicit custom/other input option** — never dump bare open-ended questions when choices can be offered.
- **Mobile App ID Discovery (Layman's Terms + Domain Check)**: In any mobile/Android project where the PRD does **NOT** specify the Android `applicationId` (package name), STOP before generating `android/` config or Firebase wiring and ask the developer using **multiple-choice + custom input**:
  1. Explain what an App ID is in plain **layman's terms** (e.g., *"It is your app's permanent unique ID on phones and the Google Play Store — like a fingerprint or digital street address. Once published, you cannot easily change it."*).
  2. Ask if they **already own a website domain** (e.g., `example.com`) so you can combine the reversed domain and app name (e.g., `com.example.myapp`), offering options such as: *(Recommended) Combine my domain + app name*, *Use a personal/placeholder reverse-domain for local dev*, *I'll type my exact App ID*, etc.
  3. Record the confirmed `applicationId` in `state/project-config.json` (`qa_and_release.mobile_release.application_id`) and the PRD.
- **Mandatory App Icon Image (All Mobile Apps)**: **ALWAYS create a real app icon image** (master high-res PNG, e.g., `1024x1024` / `512x512`, plus Android adaptive launcher foreground/background/mipmap assets replacing the default framework template icon) matching the app's brand palette and theme. Never ship a mobile build with the default Flutter/Android launcher icon.
- **UI Reference Check -> Sample Generation Gate**: Before designing full screens, check whether the PRD includes reference images, screenshots, Figma/Stitch links, or visual inspiration.
  - If **NO UI reference exists**, ask the user (multiple-choice + custom input) whether they want to share reference images/links OR have the agent generate visual **UI style samples** for them.
  - When no reference is provided, **generate visual UI samples** (via `tool-stitch-mcp` or image/mockup generation) and obtain **explicit user confirmation** (multiple-choice + custom feedback) **BEFORE** proceeding to full screen design or UI coding.
