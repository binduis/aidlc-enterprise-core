---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: git-branching-strategy
degrees_of_freedom: low
description: Comprehensive Git branching, environment promotion, and multi-tenant customization strategy tied to JIRA tickets.
globs: ["*"]
alwaysApply: true
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Low Degree of Freedom (Strict / Deterministic)
- **Guidance**: Execute exact commands and deterministic checks. Do not improvise destructive operations, unparameterized migrations, or unverified deployments.

# Git Branching & Multi-Tenant Development Strategy


This document outlines the standard operating procedures for version control, environment promotion, and handling core product versus customer-specific customizations.



## Contents & Quick Index

- [1. Environment & Promotion Strategy](#1-environment-promotion-strategy)
- [2. Multi-Tenant Customization Strategy](#2-multi-tenant-customization-strategy)
- [3. Branch Naming Conventions](#3-branch-naming-conventions)
- [4. Development Workflows](#4-development-workflows)
- [5. Merge Request Template](#5-merge-request-template)
- [<PROJECT_KEY>-<ticket>: <Title>](#project_key-ticket-title)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## 1. Environment & Promotion Strategy


To maintain a single source of truth and ensure deployment reliability, branch environments are strictly mapped, and production deployments rely on immutable images.


| Branch | Target Environments | Ownership | Deployment Trigger & Artifact Flow |
| :--- | :--- | :--- | :--- |
| `develop` | **Dev** & **QA** | Internal Team | Continuous integration. Commits trigger builds deployed to Dev, then promoted to internal QA. |
| `master` | **SIT** & **Prod** | Customers | **Immutable Release.** Commits trigger a single image build deployed to SIT. Upon sign-off, that *exact same image* is promoted to Prod. |


## 2. Multi-Tenant Customization Strategy


To ensure a single image can be promoted from SIT to Production across different customers, long-lived customer-specific branches are prohibited.


- **Single Codebase:** All customer customizations are merged into `develop` and eventually `master`.
- **Feature Flagging:** Customer-specific features must be toggled via environment variables or a remote configuration service injected at runtime (e.g., `TENANT_ID=customerA`).
- **Directory Isolation:** Maintain clean architectural boundaries between core logic and customer overrides:
  ```text
  src/
  ├── core/                # Base product capabilities (shared across all tenants)
  └── customizations/      
      ├── customer-a/      # Tenant-specific implementations and themes
      └── customer-b/      
  ```


## 3. Branch Naming Conventions


**Format:** `<Type>/<Ticket-ID>/<Short-Description>`


**Example:** `Feature/<PROJECT_KEY>-32/Import-Sync-Data`


### Branch Types


| Prefix | When to use |
| :--- | :--- |
| **Feature** | New product features or tenant customizations |
| **Bugfix** | Standard bug fixes |
| **Hotfix** | Urgent SIT or Production fixes bypassing the sprint |
| **Refactor** | Code restructuring without feature/fix changes |
| **Test** | Adding or improving tests |
| **Docs** | Documentation updates |
| **Chore** | Build, tooling, or dependency changes |


### Rules


- Always include the full Ticket ID from `state/project-config.json` `tracker.project_key` (e.g., `PROJ-32` or `TASK-32`).
- Use PascalCase or hyphen-separated words for the description.
- Keep the description concise (3-6 words).
- Type prefix uses PascalCase (first letter uppercase).
- Create individual branches per ticket; do not combine multiple tickets into one branch.


### Examples


**Good:**
- `Feature/PROJ-237/Executive-Analytics-Dashboard`
- `Bugfix/PROJ-1234/Auth-Token-Refresh`
- `Hotfix/PROJ-9999/Login-Redirect-Fix`


**Bad:**
- `Feature/New-Dashboard` (missing ticket ID)
- `PROJ-2374` (missing type prefix and description)
- `feature/PROJ-2374-dashboard` (lowercase type, wrong separator)


## 4. Development Workflows


### Standard Sprint Workflow (Features & Bugfixes)


1. **Branch creation:**
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b <Type>/<Ticket-ID>/<Description>
   ```


2. **Implementation:** Develop and test locally.
3. **Push:** `git push -u origin <Type>/<Ticket-ID>/<Description>`
4. **Merge Request:** Create an MR targeting `develop`.
5. **Cleanup:** Delete the branch after the MR is merged.
6. **Release:** Once QA signs off on `develop`, an MR is created to merge `develop` into `master` for SIT deployment.


### Hotfix Workflow (Production/SIT Emergencies)


1. **Branch creation:** Branch directly from the baseline product code.
   ```bash
   git checkout master
   git pull origin master
   git checkout -b Hotfix/<Ticket-ID>/<Description>
   ```


2. **Validation:** Open MR against `master`. Once merged, the pipeline deploys to SIT.
3. **Promotion:** Upon SIT approval, promote the exact image to Prod.
4. **Backporting:** Immediately open a secondary MR to merge `master` back into `develop` to prevent regressions in future sprints.


## 5. Merge Request Template


Use the following Markdown template for all MRs:


```markdown
## <PROJECT_KEY>-<ticket>: <Title>


### Summary
[1-3 sentences describing what this MR does, identifying if it is core product or a tenant-specific customization]


### Changes
- [List of key changes made]
- [Specify any new feature flags or tenant configs added]


### Testing
- [ ] Manual testing completed
- [ ] Cross-tenant regression verified (customization does not break base product)
- [ ] Edge cases verified


### Checklist
- [ ] Code follows organizational standards
- [ ] No `console.log` or `any` types added
- [ ] Documentation updated (.documentation.md, JSDoc)
- [ ] Self-review completed
- [ ] Linter and unit tests pass
- [ ] JIRA ticket updated with implementation summary


### Screenshots (if UI changes)
[Attach before/after screenshots for visual changes]


### Related
- JIRA: [link to <PROJECT_KEY>-<ticket>]
- Related MRs: [if any]
```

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
