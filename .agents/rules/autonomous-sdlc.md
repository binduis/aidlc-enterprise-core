# Workspace Rule: Autonomous V10.2 AIDLC, Change Request & Dual-Process Knowledge Base Governance

## Purpose
Govern multi-agent autonomous development workflows, Change Request (CR) delivery, and Dual-Process Knowledge Base synchronization across any software engineering project, enforcing persona isolation, paired Lead Reviewer gates, pluggable tool adapters, non-destructive contract protection, and deterministic verification standards.

## Rules & Guidelines

1. **Project Setup, KB Root Resolution, Persona Alignment & Stored Design Criteria (`<kb_root>/state/project-config.json`)**:
   - **Dynamic `<kb_root>` Resolution**: All Knowledge Base paths (`catalog/`, `state/`, `graph/`, `llms.txt`, `viewer.html`) are rooted at `<kb_root>`:
     - **Embedded Single-Repo / Monorepo (`single_repo`)**: `<kb_root>` defaults to **`docs/`** (`docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`, `docs/viewer.html`) so the application root only contains `.agents/` and `docs/`.
     - **Dedicated Multi-Repo KB (`multi_repo`)**: `<kb_root>` defaults to **`.`** (`catalog/`, `state/`, `graph/`, `viewer.html`).
   - Read `<kb_root>/state/project-config.json` (initialized via `/project-setup`) to determine `operating_mode` (default: `solo_full_project`), `user_persona`, `team_composition`, `documentation.requirements_format` (`BRD` | `FRS` | `BOTH`), `design_criteria`, `workspace` (`repo_topology`, `kb_root`, shared FE/BE library repos, legacy constraints, baseline TPS floor), and active tool adapters.
   - Prioritize workflows and agent entry points to match the configured `user_persona` (defaulting to a single user running the full project end-to-end when unconfigured).

2. **Persona & Scope Discipline**:
   - Each agent operates strictly within its designated persona boundaries and `permissions.allowed_paths` (`catalog/**`, `state/**`, `graph/**`, `services/**`, `apps/**`, `tests/**`, `deploy/**`).
   - The primary coordinator (`sdlc-coordinator`) orchestrates and runs deterministic KB gate scripts (`validate_aidlc_gate.py`, `scan_workspace.py`, `build_master_graph.py`); domain code, specifications, tests, and code reviews are strictly delegated to specialized subagents and their paired Lead Reviewers.

3. **Paired Lead Reviewer Gate (`STATUS: OK` Invariant)**:
   - Every builder agent has a paired read-only Lead Reviewer (`lead-*-reviewer`) equipped with only read/search tools and operating under an **adversarial negative prompt**.
   - No builder subagent may report a task as complete to `sdlc-coordinator` without first iterating with its paired Lead Reviewer and obtaining an explicit `STATUS: OK` verdict.

4. **Document Lifecycle State Machine & Non-Destructive Contract Protection**:
   - All specifications in `catalog/` (including `catalog/change-requests/`) are governed by five lifecycle states: `PROPOSED -> APPROVED -> IMPLEMENTED -> DRIFTED -> DEPRECATED`.
   - **Non-Destructive Protection Rule**: Reverse-engineering scanners (`scan_workspace.py`, `kb-drift-auditor`, `kb-*-worker`) MUST NEVER overwrite or delete `PROPOSED` or `APPROVED` contracts in `catalog/` when source code has not yet implemented the feature.
   - Contracts transition from `PROPOSED` to `APPROVED` via `validate_aidlc_gate.py --promote` after unbroken lineage (`PRD -> BRD/FRS -> UI/SDD -> DB Schema -> OpenAPI Contract`) and Lead Reviewer `STATUS: OK` verification.
   - Contracts transition from `APPROVED` to `IMPLEMENTED` only when 100% verified in source code, or to `DRIFTED` (with a unified diff in `state/diffs/<repo_name>.patch`) if code diverges from the contract.

5. **Mandatory YAML Frontmatter, `owner_agent` & Agent-First Table of Contents**:
   - Every Markdown file in `catalog/` and `state/` MUST begin with YAML frontmatter (`id`, `type`, `status`, `owner_agent`, `upstream_refs`, `downstream_services`, `last_verified`) followed immediately by an explicit `## Table of Contents` (or `## Contents & Quick Index` in `SKILL.md` files >100 lines).

6. **Two-Stage Architecture, 4-Tier Frontend, Design Criteria & Stitch Guardrails**:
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

7. **External API Documentation & Soft-404 Verification Invariant**:
   - Whenever referencing or integrating an external API, **never trust an HTTP `200 OK` status code alone**.
   - Always inspect the returned page content to confirm it is NOT a Soft-404 (`"404"`, `"Page not found"`, empty SPA shell, login redirect, or generic docs landing page) and that the exact endpoint path, HTTP method, auth scheme, API version, and request/response schema exist on the page.
   - Record the verified URL, API version, and verification date in `03-SDD.md` / `catalog/openapi/`. If the URL is broken or returns a Soft-404, STOP and ask the user rather than guessing.

8. **Change Request (CR) Governance & BRD/FRS Equivalence**:
   - Store all Change Request documents co-located under `catalog/change-requests/<CR-ID>-<slug>/`:
     - `01-PRD.md` *(mandatory)*, `02-BRD.md` *(or `02-FRS.md` when external client-facing)*, `03-SDD.md` *(Solution Design Document)*, `04-HLE.md` *(High-Level Effort Estimate — 1:1 aligned to BRD/FRS, zero code jargon)*, `05-WBS.md` *(Work Breakdown Structure — microservice BE, UI FE, Dev Lead, AI Context Packs)*, `06-Executive-Solution-Deck.md`, and `07-Solution-Proposal.md`.
   - **BRD = FRS Equivalence**: BRD and FRS are equivalent specifications in this framework; generate `FRS` whenever formal delivery/sign-off for an external client is required.
   - **Baseline TPS Non-Degradation**: No CR or feature may degrade the system's baseline TPS; respect legacy constraints while explicitly flagging when a major architectural change is genuinely necessary.

9. **Pluggable Bidirectional Task Tracker Sync (Jira or Repo Task List)**:
   - Every planned unit of work MUST be synced to the active task tracker adapter (`jira-automation` for Jira Scrum/Kanban OR `tool-repo-task-tracker` using `state/agile-backlog.json` & `state/TASKS.md`), and every development task MUST start by pulling its tracked ticket (`In Progress -> Branch -> TDD -> Reviewer STATUS: OK -> In Review / Done`).
   - Single users and repo-native teams use `tool-repo-task-tracker` directly (which also acts as an automatic offline fallback when Jira MCP is unavailable).

10. **Deterministic TDD, Bug Regression Capture & Git Hygiene**:
    - Backend and frontend implementation must follow strict TDD.
    - Every reported bug requires an automated failing reproduction test authored BEFORE applying the fix.
    - Follow `git-branching-strategy` (`<Type>/<PROJECT_KEY>-<ID>/<Short-Description>`) and `commit-message-conventions`.
