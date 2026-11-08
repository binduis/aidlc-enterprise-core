# Workspace Rule: Autonomous V10 AIDLC & Dual-Process Knowledge Base Governance

## Purpose
Govern multi-agent autonomous development workflows and Dual-Process Knowledge Base synchronization across any software engineering project, enforcing persona isolation, paired Lead Reviewer gates, non-destructive contract protection, and deterministic verification standards.

## Rules & Guidelines

1. **Persona & Scope Discipline**:
   - Each agent operates strictly within its designated persona boundaries and `permissions.allowed_paths` (`catalog/**`, `state/**`, `graph/**`, `docs/**`, `api/**`, `db/**`, `services/**`, `apps/**`, `tests/**`, `deploy/**`).
   - The primary coordinator (`sdlc-coordinator`) orchestrates and runs deterministic KB gate scripts (`validate_aidlc_gate.py`, `scan_workspace.py`, `build_master_graph.py`); domain code, specifications, tests, and code reviews are strictly delegated to specialized subagents and their paired Lead Reviewers.

2. **Paired Lead Reviewer Gate (`STATUS: OK` Invariant)**:
   - Every builder agent has a paired read-only Lead Reviewer (`lead-*-reviewer`) equipped with only `view_file` and `grep_search` and operating under an **adversarial negative prompt**.
   - No builder subagent may report a task as complete to `sdlc-coordinator` without first iterating with its paired Lead Reviewer and obtaining an explicit `STATUS: OK` verdict.

3. **Document Lifecycle State Machine & Non-Destructive Contract Protection**:
   - All specifications in `catalog/` are governed by five lifecycle states: `PROPOSED -> APPROVED -> IMPLEMENTED -> DRIFTED -> DEPRECATED`.
   - **Non-Destructive Protection Rule**: Reverse-engineering scanners (`scan_workspace.py`, `kb-drift-auditor`, `kb-*-worker`) MUST NEVER overwrite or delete `PROPOSED` or `APPROVED` contracts in `catalog/` when source code has not yet implemented the feature.
   - Contracts transition from `PROPOSED` to `APPROVED` only via `validate_aidlc_gate.py --promote` after 100% lineage (`PRD -> BRD -> UI Route/Design -> DB Schema -> OpenAPI Contract`) and Lead Reviewer `STATUS: OK` verification.
   - Contracts transition from `APPROVED` to `IMPLEMENTED` only when 100% verified in source code, or to `DRIFTED` (with a unified diff in `state/diffs/<repo_name>.patch`) if code diverges from the contract.

4. **Mandatory YAML Frontmatter & Agent-First Table of Contents**:
   - Every Markdown file in `catalog/` MUST begin with YAML frontmatter (`id`, `type`, `status`, `owner_role`, `upstream_refs`, `downstream_services`, `last_verified`) followed immediately by an explicit `## Table of Contents` (or `## Contents & Quick Index` in `SKILL.md` reference files >100 lines) to enable O(1) token-efficient reading.

5. **Two-Stage Architecture, 4-Tier Frontend & 2-Screen UI Checkpoint**:
   - **Architect Stage 1**: Segregate requirements into cohesive units and release phases with 100% user story traceability and zero premature technical design.
   - **Product Designer**: Author reusable Tier 4 atomic components and design tokens first, map the 4-Tier Frontend Hierarchy (`Route -> Page -> Feature Component -> Shared Atomic Component`), enforce screen-by-screen review by `lead-design-reviewer`, and pause for **explicit user approval after the first 2 main screens**.
   - **Enterprise UI & Pre-Auth Security Invariants**:
     - *Zero Pre-Auth Information Leakage*: Unauthenticated screens must NEVER expose staff names/avatars/shifts, tenant company names, or workstation/hardware telemetry.
     - *Enterprise Auth Standards*: Use modern federated SSO (Google, Microsoft, Okta) and corporate email; NEVER place consumer PIN pads on enterprise auth; NEVER disclose backend vendor names ("Firebase", "Cognito") on user-facing copy; always provide an active sign-up or invite path.
     - *Zero Feature Hallucination*: Every UI element, launcher, and tool must trace to an upstream PRD/BRD user story; never invent unbacked diagnostic tools or emergency modes.
     - *Cross-Device Visual Parity*: Tablet and mobile layouts must maintain the same visual depth, high contrast, brand assets, and aesthetic appeal as desktop layouts rather than being reduced to dull, washed-out wireframes.
   - **Architect Stage 2**: Validate UI component fulfillment, evaluate topology against the 9-Pattern Matrix, author OpenAPI 3.x and SQL contracts, and synthesize the 15-section Corporate SAD (`catalog/architecture/SAD.md` + resumable 4-question interview in `state/sad-questionnaire.json`).

6. **Deterministic TDD, Bug Regression Capture & Git Hygiene**:
   - Backend and frontend implementation must follow strict TDD.
   - Every reported bug requires an automated failing reproduction test authored BEFORE applying the fix.
   - Follow the branch promotion strategy (`git-branching-strategy`) and conventional commit formatting (`commit-message-conventions`).
