---
target_models: [claude-3-7-sonnet, claude-3-5-sonnet, claude-3-5-haiku, gemini-3.8-flash, gemini-3.5-flash]
name: development-workflow
degrees_of_freedom: medium
description: End-to-end JIRA-integrated development workflow for agent developers.
globs: ["*"]
alwaysApply: true
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Medium Degree of Freedom (Pattern-Guided)
- **Guidance**: Adhere to architectural patterns, interfaces, and conventions while adapting implementation logic to domain needs.

# Development Workflow



## Contents & Quick Index

- [Principle: Ticket-First Development](#principle-ticket-first-development)
- [The 9-Step Process](#the-9-step-process)
- [JIRA Summary](#jira-summary)
- [Approach](#approach)
- [Files to Create](#files-to-create)
- [Files to Modify](#files-to-modify)
- [Architectural Decisions](#architectural-decisions)
- [Risks & Open Questions](#risks-open-questions)
- [Task Breakdown](#task-breakdown)
- [JIRA MCP Quick Reference](#jira-mcp-quick-reference)
- [Pre-Push Checklist](#pre-push-checklist)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## Principle: Ticket-First Development


Every code change starts with a JIRA ticket. No code is written without understanding the requirements, acceptance criteria, and scope first. This ensures traceability from ticket to branch to commit to merge request.


## The 9-Step Process


### Step 1: Read the Ticket


Before writing any code, read the JIRA ticket via the Atlassian MCP server and understand:
- What the ticket asks for (summary, description)
- Acceptance criteria (definition of done)
- Linked tickets or dependencies
- Priority and sprint placement


After reading and understanding the ticket, **transition the ticket to "In Progress"** to signal that work has begun.


Example prompt:
> "Read JIRA ticket CAERCI-2374 and summarize the requirements, acceptance criteria, subtasks, and any linked tickets. Then move it to In Progress."


### Step 2: Create the Branch


Create a branch from `develop` following `git-branching-strategy` conventions. The rest of the steps should be continued from the new branch.




### Step 3: Plan the Implementation (Plan Mode Recommended)

**Switch to Plan mode** before this step. Do not write any code yet.


In Plan mode, research the codebase and produce a detailed implementation plan covering:
- Which module does this belong to? (new feature module or existing?)
- What new files need to be created? (list full paths)
- What existing files need to be modified?
- What services need to be created or modified?
- What models/interfaces are needed for the API contract?
- What shared components from `ComponentsModule` can be reused? The common components are in src\app\components. Use the components to reduce the code redundancy as much as possible. If you think that it is good to create a new component suggest it to the user and get the user consent before creating the new component. If any update need in an existing component, ask it from the user. Try to use the existing components as much as possible.
- Does this require new routes? With which guards and `allowedRoles`?
- What state management is needed? (local component state vs. shared BehaviorSubject)
- Are there any risks, dependencies, or open questions?


Write the plan as a markdown file under the `planning_docs/` folder at the project root.


**Naming convention:** Use the ticket ID and description from the branch name.
- Branch: `Feature/CAERCI-2374/Group-CXO-Dashboard` --> File: `planning_docs/CAERCI-2374-Group-CXO-Dashboard.md`
- Branch: `Bugfix/CAERCI-1234/Auth-Token-Refresh` --> File: `planning_docs/CAERCI-1234-Auth-Token-Refresh.md`


**Plan document structure:**


```markdown
# CAERCI-<ticket>: <Title>


## JIRA Summary
[Ticket summary and acceptance criteria from Step 1]


## Approach
[1-3 sentences describing the overall approach]


## Files to Create
| File Path | Purpose |
|-----------|---------|
| ... | ... |


## Files to Modify
| File Path | Changes |
|-----------|---------|
| ... | ... |


## Architectural Decisions
[Key decisions and rationale -- modules, routes, guards, state management, reusable components]


## Risks & Open Questions
[Any uncertainties, dependencies, or questions for the team]


## Task Breakdown
- [ ] Task 1
- [ ] Task 2
- [ ] ...
```


**WAIT for user approval before proceeding.** Do not write any code until the user reviews the plan document and confirms. If the user requests changes, update the plan document and re-present it.


After the final approval of the implementation plan, ask the user with the following options.
    a. Implement each tasks one by one and ask for my review
    b. Implement all the tasks at once and ask for my review


As implementation progresses, **keep the plan document updated** -- check off completed tasks and note any deviations from the original plan.


Example prompt to trigger this step:
> "Plan the implementation for CAERCI-2374. Use plan mode -- show me the approach before writing any code."


### Step 4: Implement (SWITCH BACK TO AGENT MODE)


Write code following these rules (referenced from other skills in this workspace):
- `flutter-coding-standards` or `go-microservice-coding-standards` for coding patterns
- `dal-architect` or `observability-architect` for system-level decisions
- Keep components under 300 lines; decompose when needed
- Create typed interfaces for API request/response shapes
- Use Axios for HTTP calls, never HttpClient
- Apply proper error handling at all 3 tiers (interceptor, service, component)
- **Watch SonarLint** -- as you code, SonarLint (connected to `etsonar.axiatadigitallabs.com`) highlights vulnerabilities, bugs, and code smells in real time. Fix all SonarLint issues before moving on.


These are the two implementation options. Act according to the user input.
    a. Implement each tasks one by one and ask for my review
    b. Implement all the tasks at once and ask for my review


After the final review and confirmation of the code, you can proceed to the next step.




### Step 5: Self-Review & Quality Gates


After implementation is complete and reviewed, run through these quality gates before documenting or committing:


**Automated checks:**
- Run ESLint only on changed files (not the whole codebase). Use git to get the list of changed files and pass them to ESLint:
```bash
npx eslint $(git diff --name-only --diff-filter=ACMR develop -- '*.ts' '*.html')
```
- If on PowerShell:
```powershell
npx eslint @(git diff --name-only --diff-filter=ACMR develop -- '*.ts' '*.html')
```
- **Error** issues must be resolved; **Warning** issues are best-effort


**SonarLint (real-time in editor):**
- SonarLint is connected to the SonarQube server (`etsonar.axiatadigitallabs.com`, project `ADL-ET-InsightToolFrontEnd-ADL_RD_24131`)
- It scans files automatically as you edit -- check the Problems panel for any SonarLint findings
- All issues MUST be resolved before proceeding
- If the sonarqube is not properly connected, inform the user to connect it.
- **Major** issues should be resolved; **Minor** and **Info** are best-effort




If any issues are found, fix them before moving to the next step.


### Step 6: User Review (against `code-review-guidelines`)


**STOP and walk the user through the review one category at a time.** For each category below, present the findings and **WAIT for user confirmation** before moving to the next category. If the user requests changes at any point, make the fixes and re-present that category.


**6a. JIRA Alignment**
- Check: does the implementation match ALL acceptance criteria from the ticket?
- Present the findings to the user. **WAIT for confirmation.**


**6b. Security**
- Check: guards applied to routes, no hardcoded secrets, no console.log, no sensitive data exposure
- Present the findings to the user. **WAIT for confirmation.**


**6c. Architecture**
- Check: components under 300 lines, proper service/component separation, typed API contracts, Axios used (not HttpClient), no direct localStorage access
- Present the findings to the user. **WAIT for confirmation.**


**6d. Performance**
- Check: trackBy on ngFor, observables properly unsubscribed, lazy loading for new modules, no HTTP calls in loops
- Present the findings to the user. **WAIT for confirmation.**


**6e. Error Handling**
- Check: catchError in services, user-facing error messages via CommonService toasts, loading/empty states handled
- Present the findings to the user. **WAIT for confirmation.**


**6f. Files Summary**
- Present the complete list of all files created or modified.
- **WAIT for final confirmation** before proceeding to the next step.


### Step 7: Document


Following `documentation-standards`:
- Create `.documentation.md` for new pages/widgets using the `@carddoc` format for new widgets
- Update the existing documentations if the existing widgets are updated
- Add JSDoc/DartDoc to all public service methods with `@endpoint`, `@param`, `@returns`, `@throws`
- Document inputs and outputs on components
- If this is an architectural decision, create an ADR in `docs/adr/`


### Step 8: Commit


Following `commit-message-conventions`:
- One logical change per commit (atomic commits)
- Format: `feat(CAERCI-2374): add group-level CXO dashboard`
- Squash any WIP commits before creating the MR
- Body explains WHY, not WHAT


### Step 9: Update JIRA


After pushing, update the JIRA ticket:
- Add a comment summarizing what was implemented, the branch name
- **Transition the ticket to "Done"** to mark the work as complete


Example prompt:
> "Update JIRA ticket CAERCI-2374: add a comment with the implementation summary and branch name, then move it to Done."


## JIRA MCP Quick Reference


The Atlassian JIRA MCP server provides these capabilities from within Cursor:


| Action | How |
|--------|-----|
| Read a ticket | Ask to read CAERCI-XXXX details |
| List sprint tickets | Ask for open tickets in current sprint |
| Search with JQL | Ask to search with a JQL query |
| Transition status | Ask to move a ticket to a specific status |
| Add comment | Ask to add a comment to a ticket |
| View linked tickets | Ask for linked/related tickets |


## Pre-Push Checklist


Use this as a final check before every push:


- [ ] Branch name follows convention: `<Type>/<Ticket-ID>/<Description>`
- [ ] All commits follow conventional format with JIRA ticket ID
- [ ] No WIP commits remain (squashed)
- [ ] Linter passes
- [ ] SonarLint shows zero Blocker/Critical issues on changed files
- [ ] No `console.log`, `any`, or hardcoded secrets in new code
- [ ] `.documentation.md` created for new pages and updated existing ones if required.
- [ ] Doc comments on all new public service methods
- [ ] Self-review completed against `code-review-guidelines`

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
