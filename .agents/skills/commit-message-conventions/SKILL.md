---
target_models: [gemini-4-hydrogen, gemini-3.8-flash, gemini-4-argon]
name: commit-message-conventions
degrees_of_freedom: low
description: Conventional commit message format (JIRA tickets optional)
globs:
alwaysApply: true
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Low Degree of Freedom (Strict / Deterministic)
- **Guidance**: Execute exact commands and deterministic checks. Do not improvise destructive operations, unparameterized migrations, or unverified deployments.

# Commit Message Conventions (JIRA Tickets Optional)



## Contents & Quick Index

- [Format](#format)
- [Type Prefixes](#type-prefixes)
- [JIRA Ticket Reference](#jira-ticket-reference)
- [Subject Line Rules](#subject-line-rules)
- [Body (optional but recommended)](#body-optional-but-recommended)
- [Footer (optional)](#footer-optional)
- [Examples](#examples)
- [Atomic Commits](#atomic-commits)
- [Planning Docs -- Separate Commits](#planning-docs-separate-commits)
- [Work in Progress](#work-in-progress)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## Format


Every commit message MUST follow this structure:


```
<type>(<JIRA-ticket>): <subject>
or
<type>: <subject>


<body>


<footer>
```


## Type Prefixes


| Type       | When to use                                      |
|------------|--------------------------------------------------|
| `feat`     | A new feature or capability                      |
| `fix`      | A bug fix                                        |
| `docs`     | Documentation-only changes                       |
| `style`    | Formatting, missing semicolons (no logic change) |
| `refactor` | Code restructuring without feature/fix           |
| `test`     | Adding or updating tests                         |
| `chore`    | Build process, dependencies, tooling changes     |
| `perf`     | Performance improvements                         |


## JIRA Ticket Reference


- Include the JIRA ticket ID in the scope if the commit is related to a ticket: `feat(PROJ-1234): ...`
- If the commit is NOT related to a JIRA ticket, omit the ticket ID and parentheses: `feat: ...`
- Read the project key (`<PROJECT_KEY>`, e.g., `PROJ`) from `state/project-config.json` (`tracker.project_key`)
- If a commit spans multiple tickets, use the primary ticket


## Subject Line Rules


- Maximum 72 characters
- Use imperative mood: "add" not "added" or "adds"
- No period at the end
- Lowercase first letter after the colon
- Be specific: "add budget threshold alerts" not "update code"


## Body (optional but recommended)


- Separate from subject with a blank line
- Explain WHY the change was made, not WHAT changed
- Wrap at 80 characters
- Reference acceptance criteria from the JIRA ticket when relevant


## Footer (optional)


- Reference related tickets: `Related: PROJ-5678`
- Note breaking changes: `BREAKING CHANGE: description`


## Examples


Good:
```
feat(PROJ-2374): add group-level CXO dashboard


Implements department-level cost aggregation view for CXO users
with drill-down capability into project costs.


Related: PROJ-2370
```


```
fix(PROJ-1234): resolve auth token refresh causing logout


The refresh token was being cleared before the new token arrived,
causing an unauthorized redirect loop on slow connections.
```


```
test(PROJ-456): add unit tests for tenant status guard
```


Bad:
```
updated stuff          (no type, vague)
fix: bug fix           (vague subject)
PROJ-123 changes     (no type prefix, vague)
```


## Atomic Commits


Each commit should represent **one logical change**. This makes code review easier and enables clean reverts.


- One feature/fix per commit -- do not bundle unrelated changes
- If a feature requires multiple steps (model, service, component, tests), those can be one commit if they form a single coherent change
- Separate refactoring commits from feature commits -- never mix cleanup with new behavior
- If you realize mid-work that something unrelated needs fixing, stash your current changes, fix it in a separate commit, then continue


## Planning Docs -- Separate Commits


Files inside `planning_docs/` MUST be committed separately from implementation code. This allows excluding plan documents when merging to `develop`.


- **Always commit `planning_docs/` changes in their own commit**, never mixed with source code changes
- Use the prefix `planning_docs:` followed by the standard format:
  ```
  planning_docs: feat(PROJ-2374): add implementation plan for group-cxo-dashboard
  planning_docs: docs(PROJ-2374): update plan with revised task breakdown
  ```
- When creating the Merge Request, the `planning_docs:` commits can be excluded or reverted before merging to `develop`
- Commit order: commit `planning_docs/` first (the plan), then commit source code changes separately


Example workflow:
```bash
# Commit the plan separately
git add planning_docs/
git commit -m "planning_docs: feat(PROJ-2374): add implementation plan for group-cxo-dashboard"


# Commit the implementation separately
git add src/
git commit -m "feat(PROJ-2374): add group-level CXO dashboard"
```


## Work in Progress


When you need to save incomplete work:


- Use the `wip:` prefix: `wip: PROJ-2374 dashboard layout skeleton`
- WIP commits MUST be squashed before creating a Merge Request
- Squash command: `git rebase -i develop` and mark WIP commits as `squash` or `fixup`
- The final squashed commit must follow the standard format
- Never push WIP commits to `develop`, `pre-prod`, or `master`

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
