---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: tool-repo-task-tracker
category: tool-adapter
adapter_type: task-tracker
degrees_of_freedom: low
description: Pluggable repo-native Task Tracker Adapter using state/agile-backlog.json and state/TASKS.md. Serves both as a primary task tracker for single users or teams managing tasks in Git and as the automatic fallback when external Jira MCP is unavailable.
---

# Tool Adapter: Repo-Native Task Tracker (`tool-repo-task-tracker`)

## Contents & Quick Index
1. [Purpose & Pluggable Tracker Interface](#1-purpose--pluggable-tracker-interface)
2. [Canonical Storage Files](#2-canonical-storage-files)
3. [Scrum & Kanban Modes](#3-scrum--kanban-modes)
4. [Standard Adapter Operations (Outbound & Inbound)](#4-standard-adapter-operations-outbound--inbound)
5. [Jira Sync & Upgrade Path](#5-jira-sync--upgrade-path)
6. [Self-Verification & Quality Checklist](#6-self-verification--quality-checklist)

---

## 1. Purpose & Pluggable Tracker Interface
Every feature, Change Request (CR), and bug fix in this framework must be tracked as an explicit ticket/task—never untraceable ad-hoc edits.

This adapter implements the **Universal Task Tracker Adapter Interface** entirely inside the Knowledge Base repository, serving two first-class use cases:
1. **Primary Tracker**: Single users (solo full-project mode) or teams who prefer keeping their backlog, sprint/Kanban board, and WBS tasks version-controlled inside the repository.
2. **Automatic Fallback**: Teams configured for Jira (`jira-automation`) when Jira MCP is offline, unauthenticated, or during local dry-runs — producing a Jira-import-ready backlog without blocking delivery.

### Shared Task Tracker Adapter Interface
All task tracker adapters (`jira-automation`, `tool-repo-task-tracker`, or future `tool-linear` / `tool-github-issues`) expose the same logical workflow contract:
- `sync_outbound_tasks(source_spec_or_wbs)` — Create/update Epics, Stories, and Dev/Lead/QA Tasks with contract links.
- `get_task(ticket_id)` — Fetch full ticket details, acceptance criteria, linked PRD/BRD/SDD/OpenAPI/UI specs, and microservice context.
- `list_ready_tasks(assignee_role, methodology)` — List prioritized tasks ready for pickup (Kanban `READY` column or active Scrum sprint).
- `transition_task(ticket_id, new_status, comment)` — Move a task across lifecycle states (`BACKLOG -> READY -> IN_PROGRESS -> IN_REVIEW -> DONE`) and append Reviewer `STATUS: OK` audit notes.

---

## 2. Canonical Storage Files
1. **`state/agile-backlog.json`** *(Machine-Readable Source of Truth)*:
   ```json
   {
     "version": "10.2.0",
     "tracker_adapter": "tool-repo-task-tracker",
     "project_key": "PROJ",
     "methodology": "kanban",
     "next_sequence": 1,
     "epics": [],
     "tasks": [
       {
         "id": "PROJ-1",
         "external_key": null,
         "type": "Task",
         "epic_id": "CR-2026-001",
         "title": "Implement billing webhook endpoint in billing-service",
         "role": "BE Developer",
         "target_repo": "billing-service",
         "status": "READY",
         "sprint": null,
         "estimate_hours": 6,
         "branch": "Feature/PROJ-1/Billing-Webhook-Endpoint",
         "upstream_refs": [
           "catalog/change-requests/CR-2026-001-billing/01-PRD.md",
           "catalog/change-requests/CR-2026-001-billing/03-SDD.md",
           "catalog/openapi/billing-service.openapi.json"
         ],
         "acceptance_criteria": [],
         "ai_context_pack": {
           "repo_path": "../billing-service",
           "shared_libraries": [],
           "contracts": ["catalog/openapi/billing-service.openapi.json"]
         },
         "reviewer_signoff": null,
         "history": []
       }
     ]
   }
   ```
2. **`state/TASKS.md`** *(Human-Readable Board & PM View)*:
   - Auto-maintained Markdown board with YAML frontmatter + `## Table of Contents`, grouped by Kanban columns (`Ready`, `In Progress`, `In Review`, `Done`, `Backlog`) or Scrum Sprint tables, linking directly to CR `05-WBS.md` and catalog specs.

---

## 3. Scrum & Kanban Modes
Read `state/project-config.json` -> `tracker.methodology`:
- **Kanban Mode (`"kanban"`, default for solo users)**:
  - No sprint fields required. Order tasks by priority inside `READY`.
  - Enforce explicit WIP awareness (flag if a role has >2 tasks simultaneously `IN_PROGRESS`).
- **Scrum Mode (`"scrum"`)**:
  - Assign every task to a `sprint` (e.g., `Sprint 1`) with `story_points` and/or `estimate_hours`.
  - Ensure all configured roles (`BE`, `FE`, `Dev Lead`, `QA`) have parallel Day-1 tasks in the active sprint.

---

## 4. Standard Adapter Operations (Outbound & Inbound)
1. **Outbound (Generate Tasks from Approved Specs or CR `05-WBS.md`)**:
   - Read `state/project-config.json` (`tracker.project_key`, `tracker.methodology`, `team_composition`).
   - Assign sequential IDs (`<project_key>-<n>`) without duplicating existing tasks (idempotent matching by `epic_id + title`).
   - Persist to `state/agile-backlog.json`, regenerate `state/TASKS.md`, and write the assigned ticket IDs back into `05-WBS.md`.
2. **Inbound (Take Task from Repo Task List)**:
   - When the user says *"Work on PROJ-1"* or *"Pick the next Ready BE task"*:
     - Read the task record from `state/agile-backlog.json` (and its linked PRD/BRD/SDD/OpenAPI files).
     - Transition `status` to `"IN_PROGRESS"` and record a timestamped entry in `history`.
     - Create the Git branch matching `task.branch` (`<Type>/<Ticket-ID>/<Short-Description>`).
     - Upon obtaining paired Lead Reviewer `STATUS: OK`, attach `reviewer_signoff` and transition `status` to `"IN_REVIEW"` or `"DONE"`.

---

## 5. Jira Sync & Upgrade Path
If the user later connects Jira MCP and switches `tracker.provider` to `"jira"`:
- Every task in `state/agile-backlog.json` with `"external_key": null` can be batch-pushed via `jira-automation`, storing the returned Jira key in `external_key` so zero history or traceability is lost.

---

## 6. Self-Verification & Quality Checklist
```markdown
- [ ] `state/agile-backlog.json` is valid JSON with unique sequential IDs using `project_key`.
- [ ] `state/TASKS.md` is synchronized with `state/agile-backlog.json` and includes `## Table of Contents`.
- [ ] Every task maps to upstream PRD/BRD/SDD/OpenAPI specs and a valid Git branch name.
- [ ] Scrum vs. Kanban fields match `state/project-config.json`.
```
