---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: documentation-standards
degrees_of_freedom: high
description: Universal Knowledge Base markdown standards (YAML frontmatter, mandatory Table of Contents, BRD/FRS & ADR conventions) plus Flutter/Dart UI component documentation standards.
globs: ["catalog/**/*.md", "lib/**/*.dart", "lib/**/*.documentation.md"]
alwaysApply: false
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: High Degree of Freedom (Goal-Oriented / Heuristic)
- **Guidance**: Apply Section 0 (Universal KB & Catalog Markdown Standards) to ALL `catalog/` and `state/` markdown files across every tech stack. Apply Sections 1-2 (`@carddoc`, DartDoc) strictly when documenting Flutter/Dart repositories.

# Documentation Standards

## 0. Universal Knowledge Base & Catalog Markdown Standards
- **Mandatory YAML Frontmatter**: Every Markdown file in `catalog/` and `state/` MUST start with `id`, `type` (`prd | brd | frs | sdd | hle | wbs | deck | proposal | qa | guide | runbook | playbook | domain | service | frontend | database | openapi | workflow | infra`), `status` (`PROPOSED | APPROVED | IMPLEMENTED | DRIFTED | DEPRECATED`), `owner_agent`, `upstream_refs`, `downstream_services`, and `last_verified` (`YYYY-MM-DD`).
- **Universal `> 50 Lines` Table of Contents Rule**: Every Markdown file longer than **50 lines** — including `.agents/agents/*.md`, `.agents/skills/*/SKILL.md`, `.agents/workflows/*.md`, `.agents/rules/*.md`, `catalog/**/*.md`, and `state/**/*.md` — MUST include an explicit `## Table of Contents` (or `## Contents & Quick Index`) immediately after the top `# Title` so humans and AI agents can navigate O(1).
- **Project-Level Manual & Visual QA Playbook (`catalog/qa/`) & Additional KB (`catalog/guides/`, `catalog/runbooks/`)**: Store reusable manual/visual QA scenarios (Android Simulator/Emulator & Live Browser screenshot checklists, shared QA accounts, Suite Z teardown) under `catalog/qa/QA-001-<project>-test-scenarios.md` (`type: qa`) linked from `README.md` Part 1. Store any additional project-specific KB docs under `catalog/guides/`, `catalog/runbooks/`, or custom `catalog/<topic>/` with standard YAML frontmatter so `build_master_graph.py` indexes them into `llms.txt` and `viewer.html`.
- **BRD / FRS Equivalence**: BRD and FRS represent equivalent functional specifications; emit `FRS` formatting whenever external client sign-off/delivery is required.
- **Two-Part `README.md` Standard (All Repositories)**:
  - **Part 1 (Developer, QA & Operations Guide — ALWAYS FIRST)**: Project overview, prerequisites, local environment setup, running the app/scripts, executing unit/widget/E2E tests and verification checks, and build/deployment instructions.
  - **Part 2 (Knowledge Base & Autonomous Development Workflow — SECOND)**: Links to `catalog/`, `state/TASKS.md`, `docs/framework/`, `/project-setup`, `/sdlc-orchestration`, `/cr-orchestration`, and `viewer.html`.
  - In `single_repo` application projects, NEVER overwrite an existing `README.md` or `.gitignore`—preserve Part 1 and append Part 2 cleanly.
- **Role-Neutral Vocabulary**: Do not hardcode project-specific RBAC role names or ticket prefixes in reusable templates; derive roles and `<PROJECT_KEY>` from `state/project-config.json` and the feature PRD/BRD.


## Contents & Quick Index

- [Widget/Screen Documentation Files](#widgetscreen-documentation-files)
- [Service & Repository Documentation](#service-repository-documentation)
- [Component Documentation](#component-documentation)
- [API Endpoint Documentation](#api-endpoint-documentation)
- [Architecture Decision Records (ADRs)](#architecture-decision-records-adrs)
- [Status](#status)
- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)
- [Alternatives Considered](#alternatives-considered)
- [Changelog / Release Notes](#changelog-release-notes)
- [[4.9.0] - 2026-06-01](#490-2026-06-01)
- [When to Update Documentation](#when-to-update-documentation)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## Widget/Screen Documentation Files

Every new screen or complex widget MUST have a companion `.documentation.md` file. These files are parsed separately to generate end-user facing documentation.

### File Naming

Follow standard Dart snake_case naming conventions:

```text
<feature_name>.documentation.md

```

Place it alongside the UI component files in your presentation layer:

```text
lib/presentation/features/feature_name/
├── feature_name_screen.dart
├── feature_name_controller.dart
└── feature_name.documentation.md

```

### Documentation Format

Use the `@carddoc` annotation format established in the project within the markdown file. Maintain the block comment syntax if your external parser requires it:

```markdown
/**
 * @carddoc [Section Name] - [Widget/Screen Name]
 * Widget Overview: [Brief description of what the widget/screen does]
 * Key Information Displayed: [Comma-separated list of main data points shown]
 * Filtering Options: [Available filters and search capabilities, or "None"]
 * Importance: [Why this widget is important for users]
 * Data: [Data sources and storage location]
 * Roles: [User roles that can access this widget]
 * Actions: [Available user actions/operations]
 */

```

### Field Guidelines

* **Widget Overview**: 1-2 sentences describing the core purpose.
* **Key Information Displayed**: List all visible data columns/fields.
* **Filtering Options**: List every filter, search bar, or data refinement option. Write "None" if no filtering exists.
* **Importance**: Explain the business value; start with "Allow [role] users to..."
* **Data**: Describe where data comes from and where it is stored.
* **Roles**: List specific roles from: Management, Admin, Department, Project, Finance, FinanceRO.
* **Actions**: List all interactive operations the user can perform.

### Multiple Widgets Per Screen

If a single screen contains multiple distinct, complex widgets or tabs, create a separate `@carddoc` block for each one within the same `.documentation.md` file.

## Service & Repository Documentation

### DartDoc on Public Methods

Every public method in a service, repository, or controller must use standard DartDoc (`///`) comments:

```dart
/// Retrieves budget categories for the specified fiscal year.
///
/// [year] - The fiscal year to query.
/// [departmentId] - Optional department filter.
/// Returns a [Future] containing a list of [BudgetCategory].
/// Throws a [DioException] when the API returns a 4xx/5xx status code.
Future<List<BudgetCategory>> getBudgetCategories({
  required int year, 
  String? departmentId,
}) async {
  // ...
}

```

### Required DartDoc Elements

* Define parameters using bracket notation `[paramName]` with a brief description.
* Explicitly state what the method `Returns`.
* Explicitly state what exceptions the method `Throws` for known error conditions.
* The opening line must describe what the method does, not how it does it.

## Component Documentation

### Widget Parameters (Constructors)

Document all final properties passed into a `StatelessWidget` or `StatefulWidget` to clarify the expected inputs and callbacks:

```dart
/// The unique account ID to display billing details for.
final String accountId;

/// Callback emitted when the user successfully saves changes to the configuration.
final ValueChanged<ConfigData> onConfigSaved;

const AccountConfigWidget({
  super.key,
  required this.accountId,
  required this.onConfigSaved,
});

```

### Complex Widgets

For widgets with significant state management or layout logic, add a class-level DartDoc comment above the widget definition:

```dart
/// Manages cloud account integration with support for AWS, Azure, GCP, and Huawei.
/// Handles account creation, validation, cost retrieval retry, and deactivation workflows.
///
/// See `account_integration.documentation.md` for user-facing documentation.
class AccountIntegrationScreen extends ConsumerWidget {
  // ...
}

```

## API Endpoint Documentation

For every service method that acts as a client for a backend API, include the endpoint details directly in the DartDoc:

```dart
/// Retrieves all cloud accounts integrated with the tenant.
///
/// @endpoint GET /admin/account_integration
/// [jwt] - The authentication token.
/// Returns a [Future] of [AccountIntegrationResponse] list.
/// Throws 401 when the token is expired or invalid.
/// Throws 403 when the user lacks the Admin role.
Future<List<AccountIntegrationResponse>> getAccountIntegrations(String jwt) async {
  // ...
}

```

*Note: Include HTTP method, relative path, auth requirements, and expected error codes.*

## Architecture Decision Records (ADRs)

When making a significant architectural choice (new state management approach, routing package, migration, or breaking change), create an ADR file:

**Location:** `docs/adr/` (create the directory if it does not exist)
**Naming:** `NNNN-short-title.md` (e.g., `0001-use-riverpod-over-provider.md`)

**Template:**

```markdown
# ADR-NNNN: [Title]

## Status
[Proposed | Accepted | Deprecated | Superseded by ADR-XXXX]

## Context
[What is the problem or decision we are facing?]

## Decision
[What did we decide to do?]

## Consequences
[What are the positive and negative results of this decision?]

## Alternatives Considered
[What other options were evaluated and why were they rejected?]

```

**When to write an ADR:**

* Introducing a new core package (e.g., switching HTTP clients, changing local storage).
* Changing a project-wide pattern.
* Making a decision that would be hard to reverse.
* Choosing between two valid technical approaches with meaningful trade-offs.

## Changelog / Release Notes

When preparing a release, document changes in `CHANGELOG.md` at the project root. Follow the version established in your `pubspec.yaml`.

Format:

```markdown
## [4.9.0] - 2026-06-01

### Added
- feat(PROJ-2374): Group-level CXO dashboard with department cost aggregation

### Fixed
- fix(PROJ-1234): Auth token refresh no longer causes forced logout on slow network conditions

### Changed
- refactor(PROJ-5678): Billing repository consolidated into a single provider module

```

Group entries strictly by: Added, Fixed, Changed, Deprecated, Removed, Security.

## When to Update Documentation

* **Creating a new screen/widget:** Create `<feature>.documentation.md`.
* **Modifying user-visible behavior:** Update the relevant `@carddoc` block.
* **Adding/changing API methods:** Update DartDoc with the `@endpoint` tag.
* **Adding new Widget parameters:** Add DartDoc comments to class properties.
* **Making architectural decisions:** Create an ADR.
* **Preparing a release:** Update `CHANGELOG.md`.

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
