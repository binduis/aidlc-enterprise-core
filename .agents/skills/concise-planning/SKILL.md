---
target_models: [gemini-4-hydrogen, gemini-3.8-flash, gemini-4-argon]
name: concise-planning
degrees_of_freedom: high
description: "Use when a user asks for a plan for a coding task, to generate a clear, actionable, and atomic checklist."
risk: safe
source: community
date_added: "2026-02-27"
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: High Degree of Freedom (Goal-Oriented / Heuristic)
- **Guidance**: Focus on qualitative outcomes, user objectives, and design principles. Adapt structure dynamically without rigid constraints.

# Concise Planning

## Table of Contents
  - [Execution Autonomy & Degrees of Freedom](#execution-autonomy-degrees-of-freedom)
- [Goal](#goal)
- [Workflow](#workflow)
  - [1. Scan Context](#1-scan-context)
  - [2. Minimal Interaction](#2-minimal-interaction)
  - [3. Generate Plan](#3-generate-plan)
- [Plan Template](#plan-template)
- [Checklist Guidelines](#checklist-guidelines)
- [When to Use](#when-to-use)
- [Limitations](#limitations)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

## Goal

Turn a user request into a **single, actionable plan** with atomic steps.

## Workflow

### 1. Scan Context

- Read `README.md`, docs, and relevant code files.
- Identify constraints (language, frameworks, tests).

### 2. Minimal Interaction

- Ask **at most 1–2 questions** and only if truly blocking.
- Make reasonable assumptions for non-blocking unknowns.

### 3. Generate Plan

Use the following structure:

- **Approach**: 1-3 sentences on what and why.
- **Scope**: Bullet points for "In" and "Out".
- **Action Items**: A list of 6-10 atomic, ordered tasks (Verb-first).
- **Validation**: At least one item for testing.

## Plan Template

```markdown
# Plan

<High-level approach>

## Scope

- In:
- Out:

## Action Items

[ ] <Step 1: Discovery>
[ ] <Step 2: Implementation>
[ ] <Step 3: Implementation>
[ ] <Step 4: Validation/Testing>
[ ] <Step 5: Rollout/Commit>

## Open Questions

- <Question 1 (max 3)>
```

## Checklist Guidelines

- **Atomic**: Each step should be a single logical unit of work.
- **Verb-first**: "Add...", "Refactor...", "Verify...".
- **Concrete**: Name specific files or modules when possible.

## When to Use
This skill is applicable to execute the workflow or actions described in the overview.

## Limitations
- Use this skill only when the task clearly matches the scope described above.
- Do not treat the output as a substitute for environment-specific validation, testing, or expert review.
- Stop and ask for clarification if required inputs, permissions, safety boundaries, or success criteria are missing.

## Self-Verification & Quality Checklist

Copy and tick this checklist during execution:

- [ ] **Clarity & Completeness**: Deliverables are unambiguous, testable, and structured with standardized terminology.
- [ ] **Traceability**: Explicit linkages maintained between business requirements, acceptance criteria, and technical tasks.
- [ ] **Documentation Quality**: Clean markdown formatting, diagrams, and actionable summaries adhering to project standards.
- [ ] **Self-Feedback Review Loop**:
  1. *Draft*: Produce initial deliverable draft (PRD, BRD, backlog, or review).
  2. *Audit*: Review against stakeholder requirements, feasibility constraints, and style guides.
  3. *Refine*: Clarify vague descriptions, resolve edge cases, and eliminate unnecessary complexity.
  4. *Finalize*: Deliver validated artifact ready for handoff.
