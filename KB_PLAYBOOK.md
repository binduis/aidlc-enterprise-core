---
id: doc:kb-dual-process-playbook
type: domain
status: IMPLEMENTED
owner_agent: kb-drift-auditor
upstream_refs: []
downstream_services: []
last_verified: 2026-11-08
---

# Universal Antigravity Prompt Playbook: Dual-Process Knowledge Base (Forward Specs + Reverse-Engineered Architecture, OpenAPI, Database Contracts & 4-Tier Frontend Catalog)

## Table of Contents
- [1. Overview & Expected Workspace Structure](#1-overview--expected-workspace-structure) — Dual-Process ("As-Planned" vs. "As-Built") architecture and multi-repo parent folder layout
  - [Expected Workspace Layouts (Both Topologies Supported)](#expected-workspace-layouts-both-topologies-supported)
- [2. Step 1: Workspace Discovery, Dual-Process Bootstrap & Tech-Stack Profiling](#2-step-1-workspace-discovery-dual-process-bootstrap--tech-stack-profiling) — Initializes directories, `README.md`, `plan.md`, `feature-lifecycle-ledger.json`, `stack-profiles.json`, and `workspace-inventory.md`
  - [Prompt 1: Workspace Discovery & Dual-Process Bootstrap](#prompt-1-workspace-discovery--dual-process-bootstrap)
- [3. Step 2: Lifecycle-Aware Incremental Scanner & Master Graph Scripts](#3-step-2-lifecycle-aware-incremental-scanner--master-graph-scripts) — Creates `scan_workspace.py` and `build_master_graph.py` with non-destructive contract protection and 2-hop API linking
  - [Prompt 2: Incremental Scanner & Master Graph Scripts](#prompt-2-incremental-scanner--master-graph-scripts)
- [4. Step 3: Modular Agent & Sub-Agent Skill Definitions](#4-step-3-modular-agent--sub-agent-skill-definitions) — Configures all 6 Knowledge Base skills (`kb-service-worker`, `kb-frontend-worker`, `kb-openapi-worker`, `kb-infra-worker`, `kb-sad-generator`, `kb-orchestrator`)
  - [Prompt 3: Configure Modular Knowledge Base Skills](#prompt-3-configure-modular-knowledge-base-skills)
- [5. Step 4: Execute Baseline Scan, Non-Destructive Contract Audit & Catalog Generation](#5-step-4-execute-baseline-scan-non-destructive-contract-audit--catalog-generation) — Runs batch repository scans while protecting `PROPOSED`/`APPROVED` specs
  - [Prompt 4: Batch Repository Scan & Catalog Generation](#prompt-4-batch-repository-scan--catalog-generation)
- [6. Step 5 (Optional): Multi-Environment Cloud Discovery, Infrastructure Repo Generation & Configuration Management / Deployment Site Survey](#6-step-5-optional-multi-environment-cloud-discovery-infrastructure-repo-generation--configuration-management--deployment-site-survey) — Scans existing infra repos OR live multi-environment cloud accounts (via read-only credentials) to bootstrap an infra repository and generate corporate Configuration Management Plan (CMP) & Deployment Site Survey documentation
  - [Prompt 5A: Scan Existing Infrastructure Repository & Generate CMP / Site Survey Docs](#prompt-5a-scan-existing-infrastructure-repository--generate-cmp--site-survey-docs)
  - [Prompt 5B: Live Multi-Environment Cloud Discovery (Read-Only Credentials -> Bootstrap Infra Repo & Site Survey Docs)](#prompt-5b-live-multi-environment-cloud-discovery-read-only-credentials---bootstrap-infra-repo--site-survey-docs)
  - [Prompt 5C: Resume or Continue Answering Missing Infrastructure / Site Survey Sections](#prompt-5c-resume-or-continue-answering-missing-infrastructure--site-survey-sections)
- [7. Step 6: Synthesize Master Architecture, ER Diagrams & OpenAPI Portal](#7-step-6-synthesize-master-architecture-er-diagrams--openapi-portal) — Generates 6 master Mermaid diagrams, `ER_DIAGRAMS.md`, and `OPENAPI_SPECIFICATION_GUIDE.md`
  - [Prompt 6: Synthesize Master Architecture, ER Diagrams & OpenAPI Guide](#prompt-6-synthesize-master-architecture-er-diagrams--openapi-guide)
- [8. Step 7: Corporate Software Architecture Document (SAD) & Resumable Interview](#8-step-7-corporate-software-architecture-document-sad--resumable-interview) — Populates the full corporate SAD template (with ordered 32 cross-cutting subsections) and runs a stateful 4-question-at-a-time Q&A loop
  - [Prompt 7A: Generate Initial Corporate SAD Draft & Start 4-Question Interview](#prompt-7a-generate-initial-corporate-sad-draft--start-4-question-interview)
  - [Prompt 7B: Resume or Continue Answering Missing SAD Sections Anytime](#prompt-7b-resume-or-continue-answering-missing-sad-sections-anytime)
- [9. Step 8: Routine Incremental Delta Scan & Contract Drift Audit](#9-step-8-routine-incremental-delta-scan--contract-drift-audit) — Fast delta-only updates for new Git commits and newly authored forward specifications
  - [Prompt 8: Routine Incremental Delta Scan & Drift Audit](#prompt-8-routine-incremental-delta-scan--drift-audit)
- [10. Step 9: Interactive 5-Tab Architecture, Reader, OpenAPI, 4-Tier UI & Drift Viewer](#10-step-9-interactive-5-tab-architecture-reader-openapi-4-tier-ui--drift-viewer) — Generates `bundle_viewer_data.py` and the offline `viewer.html` portal
  - [Prompt 9: Generate Offline Viewer Data Bundler & 5-Tab Portal](#prompt-9-generate-offline-viewer-data-bundler--5-tab-portal)

---

## 1. Overview & Expected Workspace Structure

This standardized playbook works across **both single-repository applications/monorepos (`single_repo`) and multi-repository platforms (`multi_repo`)** (Flutter, Native Android, Angular, Go, Java, Python, PHP, AWS Step Functions, and optional IaC/live cloud environments) using **100% native AI IDE sessions** (zero external LLM API keys).

It operates a **Dual-Process Single Source of Truth (SSOT) Architecture**:
1. **Forward Specifications ("As-Planned")**: Product managers, architects, and designers author upstream PRDs, BRDs/FRS, Change Requests (`catalog/change-requests/`), analytics specs (`catalog/inception/`), UI design tokens (`catalog/frontend/DESIGN.md`), and target API/DB schemas (`catalog/openapi/`, `catalog/database/`) *before* code is written.
2. **System Introspection & Drift Auditing ("As-Built")**: Automated workers scan either the embedded application repo (`--mode single-repo`) or sibling repos in `../` (`--mode multi-repo`) to build 4-Tier Frontend catalogs, service module maps, OpenAPI/DB specs, and CMP/Site Survey docs—**without overwriting `PROPOSED` or `APPROVED` contracts**, logging drift to `state/diffs/<repo_name>.patch`.

### Expected Workspace Layouts (Both Topologies Supported)

**Topology A — Single-Repo / Monorepo (`workspace.repo_topology: "single_repo"`, `kb_root: "docs"`):**
```text
my-app-repo/                        <-- App code + Embedded KB live together (never scans ../)
├── lib/ | android/ | src/ | test/  <-- Existing application source code & tests (100% untouched)
├── README.md                       <-- Part 1: Developer/QA Setup & Tests | Part 2: KB & Workflow
├── .agents/                        <-- Installed via install_into_repo.py --mode single-repo
└── docs/                           <-- Unified KB root (auto-detected by all kb-orchestrator scripts)
    ├── catalog/                    <-- Forward specs, CRs & reverse-engineered architecture docs
    ├── state/                      <-- project-config.json, agile-backlog.json, TASKS.md, scan ledgers
    ├── graph/                      <-- system-graph.json & viewer-bundle.js
    ├── framework/                  <-- AIDLC_BLUEPRINT.md & KB_PLAYBOOK.md
    ├── llms.txt                    <-- AI context index
    └── viewer.html                 <-- Offline 5-tab interactive portal
```

**Topology B — Multi-Repo Platform (`workspace.repo_topology: "multi_repo"`):**
```text
workspace-root/
├── platform-knowledge-base/       <-- Dedicated Git repo for Dual-Process specs, OpenAPI/DB contracts & docs
├── shared-ui-kit/                 <-- Optional Frontend shared library repo
├── shared-backend-sdk/            <-- Optional Backend shared library repo
├── customer-portal-ui/            <-- Frontend repo (e.g., Angular / Flutter)
├── mobile-app-flutter/            <-- (Optional) Flutter / Native Android mobile repo
├── user-service/                  <-- Backend microservice repo (e.g., Python / Java / Go / PHP)
├── billing-service/               <-- Backend microservice repo
├── data-extraction-stepfuncs/     <-- AWS Step Functions, Lambdas & Scheduled Tasks
└── <INFRA_REPO_NAME>/             <-- Infrastructure / Terraform / K8s / Helm repo
```

---

## 2. Step 1: Workspace Discovery, Dual-Process Bootstrap & Tech-Stack Profiling

This first step bootstraps the complete **Dual-Process directory structure**, generates `plan.md` and the root `README.md`, initializes lifecycle ledgers (`state/feature-lifecycle-ledger.json` and `graph/fragments/requirements-trace.json`), scans your workspace root, and writes `state/stack-profiles.json`.

### Prompt 1: Workspace Discovery & Dual-Process Bootstrap
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Act as a Principal Platform Architect and Knowledge Base Orchestrator. My workspace root (`../`) contains multiple repositories as sibling folders alongside `platform-knowledge-base/`.
Perform a **Phase 0 Dual-Process Directory Bootstrap & Tech-Stack Discovery** inside `platform-knowledge-base/` without modifying any sibling repositories:

1. **Create or Verify the Complete Dual-Process Directory Tree inside `platform-knowledge-base/`:**
   - `.agents/skills/kb-orchestrator/scripts/`
   - `.agents/skills/kb-service-worker/`
   - `.agents/skills/kb-frontend-worker/` (specialized for the **4-Tier Frontend Hierarchy** across Angular & Flutter + `DESIGN.md` token verification)
   - `.agents/skills/kb-openapi-worker/`
   - `.agents/skills/kb-infra-worker/`
   - `.agents/skills/kb-sad-generator/`
   - `state/diffs/`
   - `catalog/inception/prd/` (for `<feature_id>.prd.md`)
   - `catalog/inception/brd/` (for `<feature_id>.brd.md`)
   - `catalog/inception/analytics/` (for `<feature_id>.tracking.md`)
   - `catalog/database/schemas/` (for `<service_repo>.sql`)
   - `catalog/services/`
   - `catalog/frontend/` (for `DESIGN.md`, `<frontend_repo>-PAGES_AND_ROUTING.md`, and `<frontend_repo>-REUSABLE_COMPONENTS.md`)
   - `catalog/workflows/` (for AWS Step Functions, DAGs, and scheduled batch tasks)
   - `catalog/domains/`
   - `catalog/openapi/` (for `OPENAPI_SPECIFICATION_GUIDE.md` and `<service_repo>.openapi.json`)
   - `catalog/infrastructure/` (for `CONFIGURATION_MANAGEMENT_PLAN.md`, `DEPLOYMENT_SITE_SURVEY.md`, and cloud topology specs)
   - `catalog/qa/` (for the project-level **Manual & Visual QA Playbook** `QA-001-<project>-test-scenarios.md`, Android simulator & live browser screenshot checklists, shared QA accounts, and Suite Z teardown)
   - `catalog/guides/` & `catalog/runbooks/` (for **additional project-specific KB documents** — onboarding guides, operational runbooks, domain glossaries, compliance references; add YAML frontmatter `type: qa | guide | runbook | playbook` + `## Table of Contents` so scanners preserve them non-destructively and `build_master_graph.py` indexes them into `llms.txt` and `viewer.html`)
   - `graph/fragments/`

2. **Initialize Starter Templates, `plan.md`, `README.md` & Lifecycle State Files (if they do not exist):**
   - Create or update `platform-knowledge-base/plan.md` with the Dual-Process checklist (Directory Expansion, Non-Destructive Lifecycle Enforcement, and README/Playbook alignment).
   - Create or update the root `platform-knowledge-base/README.md` with standardized YAML frontmatter (`id: doc:platform-knowledge-base-readme`, `type: domain`, `status: IMPLEMENTED`) and a `## Table of Contents`, documenting:
     1. **Repository Purpose:** Dual-Process Single Source of Truth ("As-Planned" Forward Specs vs. "As-Built" Introspection & Drift Auditing).
     2. **Full Annotated Directory Hierarchy** (`platform-knowledge-base/`).
     3. **Document Lifecycle & YAML Frontmatter Standard:** The `PROPOSED -> APPROVED -> IMPLEMENTED -> DRIFTED` state machine and non-destructive scanning rules using `state/diffs/<repo_name>.patch`.
     4. **Core Scripts & Operations Guide:** How `scan_workspace.py`, `build_master_graph.py`, and `bundle_viewer_data.py` operate.
   - Create `platform-knowledge-base/catalog/database/ER_DIAGRAMS.md` (if it does not exist) with standardized YAML frontmatter (`id: doc:database-er-diagrams`, `type: database`, `status: IMPLEMENTED`, `upstream_refs: []`, `downstream_services: []`, `last_verified: <YYYY-MM-DD>`) and a `## Table of Contents`.
   - Create `platform-knowledge-base/catalog/frontend/DESIGN.md` (if it does not exist) with standardized YAML frontmatter (`id: doc:frontend-design-tokens`, `type: frontend`, `status: PROPOSED`, `upstream_refs: []`, `downstream_services: []`, `last_verified: <YYYY-MM-DD>`), a `## Table of Contents`, and starter sections for Color Tokens, Typography, Spacing/Layout Grid, and Component Surface Tokens.
   - Create `platform-knowledge-base/state/scan-ledger.json` as `{}` if it does not exist.
   - Create `platform-knowledge-base/state/feature-lifecycle-ledger.json` as `{"documents": {}, "contracts": {}}` if it does not exist (tracks `PROPOSED`, `APPROVED`, `IMPLEMENTED`, or `DRIFTED` status per catalog artifact).
   - Create `platform-knowledge-base/graph/fragments/requirements-trace.json` as `{"nodes": [], "edges": []}` if it does not exist.

3. **Create the Extensible Tech-Stack Registry (`state/stack-profiles.json`):**
   - Define detection markers, high-signal architectural file globs, and low-signal ignore globs (unit tests, mocks, lockfiles, build outputs) for:
     - **python:** `pyproject.toml`, `requirements*.txt`, `Pipfile`, `*router*.py`, `*views*.py`, `*api*.py`, `*main*.py`, `*app*.py`, `*schemas*.py`, `*models*.py`, `*tasks*.py`, `*consumer*.py`, `*client*.py`, `alembic/**`, `migrations/**`, `*.sql`
     - **step-functions-monorepo:** `*.asl.json`, `*statemachine*.json`, `*stepfunction*.yml`, `serverless.yml`, `template.yaml` (SAM), `cdk.json`, `*stack*.py`, `*stack*.ts`, `handlers/**`, `functions/**`, `lambdas/**`, `*schedule*.yml`, `*cron*.py`
     - **angular (4-Tier Hierarchy Discovery: 1. Route -> 2. Page/Smart -> 3. Feature/Presentational -> 4. Shared/Atomic):** `angular.json`, `package.json`, `tsconfig*.json`, `*routing.module.ts`, `*.routes.ts`, `**/pages/**/*.component.ts`, `**/pages/**/*.component.html`, `**/views/**/*.component.ts`, `**/views/**/*.component.html`, `**/features/**/*.component.ts`, `**/features/**/*.component.html`, `**/components/**/*.component.ts`, `**/components/**/*.component.html`, `**/shared/**/*.component.ts`, `**/shared/**/*.component.html`, `**/ui/**/*.component.ts`, `**/ui/**/*.component.html`, `**/design-system/**/*.ts`, `*service.ts`, `*store*.ts`, `*state*.ts`, `*facade*.ts`, `*interceptor.ts`, `*guard.ts`, `*resolver.ts`, `*.directive.ts`, `*.pipe.ts`, `styles.scss`, `theme*.scss`, `tokens*.json`
     - **flutter (4-Tier Hierarchy Discovery: 1. Route/Path -> 2. Screen/Page Widget -> 3. Feature/Domain Widget -> 4. Shared/Design System Widget):** `pubspec.yaml`, `lib/**/router*.dart`, `lib/**/routes*.dart`, `lib/**/app_router*.dart`, `lib/**/screens/**/*.dart`, `lib/**/pages/**/*.dart`, `lib/**/views/**/*.dart`, `lib/**/features/**/presentation/**/*.dart`, `lib/**/features/**/widgets/**/*.dart`, `lib/**/widgets/**/*.dart`, `lib/**/shared/**/*.dart`, `lib/**/core/widgets/**/*.dart`, `lib/**/design_system/**/*.dart`, `lib/**/theme/**/*.dart`, `lib/**/*bloc*.dart`, `lib/**/*cubit*.dart`, `lib/**/*provider*.dart`, `lib/**/*notifier*.dart`, `lib/**/*controller*.dart`, `lib/**/*repository*.dart`, `lib/**/*service*.dart`, `lib/**/*client*.dart`
     - **java:** `pom.xml`, `build.gradle*`, `**/application*.yml`, `*Controller.java`, `*Resource.java`, `*Client.java`, `*Feign*.java`, `*Listener.java`, `*Entity.java`, `*.proto`, `db/migration/**`, `*.sql`
     - **golang:** `go.mod`, `*.proto`, `*handler*.go`, `*router*.go`, `*client*.go`, `*consumer*.go`, `*model*.go`, `migrations/**`, `*.sql`, `cmd/**`
     - **php (Future-ready):** `composer.json`, `routes/*.php`, `*Controller.php`, `*Service.php`, `*Repository.php`, `*Model.php`, `*Entity.php`, `database/migrations/*.php`, `config/*.php`, `openapi*.yaml`
     - **infra (Optional):** `*.tf`, `*.tfvars`, `Chart.yaml`, `values*.yaml`, `kustomization.yaml`, `*.ksql`, `serverless.yml`, `template.yaml`, `prometheus*.yml`, `splunk*`, K8s manifests (`Deployment`, `Ingress`, `Service`, `ConfigMap`, `CronJob`)

4. **Inspect Sibling Repositories & Generate `state/workspace-inventory.md`:**
   - Scan the top-level files of every sibling folder in `../` (excluding `platform-knowledge-base`).
   - Classify each repository by its **Archetype** (`microservice`, `frontend`, `step-functions-monorepo`, `infra`, or `shared-library`) and **Tech Stack**.
   - Output `platform-knowledge-base/state/workspace-inventory.md` starting with standardized YAML frontmatter (`id: doc:workspace-inventory`, `type: domain`, `status: IMPLEMENTED`, `upstream_refs: []`, `downstream_services: []`, `last_verified: <YYYY-MM-DD>`) and a `## Table of Contents`.
````

---

## 3. Step 2: Lifecycle-Aware Incremental Scanner & Master Graph Scripts

Once Step 1 confirms your workspace inventory, run Prompt 2. It creates `scan_workspace.py` and `build_master_graph.py` with **non-destructive protection for `PROPOSED` and `APPROVED` specifications**, YAML frontmatter parsing across `catalog/inception/` through `catalog/services/`, and deterministic **Frontend Page -> API Endpoint -> Backend Controller Module -> Database Schema** linking.

### Prompt 2: Incremental Scanner & Master Graph Scripts
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Inside `platform-knowledge-base/.agents/skills/kb-orchestrator/scripts/`, create or verify two production-ready Python 3 scripts (standard library only, zero external pip dependencies):

### 1. `scan_workspace.py` (3-Tier Incremental Git-Diff & Lifecycle-Aware Scanner)
- Reads `state/stack-profiles.json`, `state/scan-ledger.json`, and `state/feature-lifecycle-ledger.json`.
- **Pre-Scan Contract & Lifecycle Discovery:**
  - Scans all Markdown files in `catalog/inception/**`, `catalog/domains/**`, `catalog/database/**`, `catalog/frontend/**`, `catalog/services/**`, `catalog/workflows/**`, `catalog/infrastructure/**`, plus `catalog/openapi/*.openapi.json` and `catalog/database/schemas/*.sql`.
  - Extracts YAML frontmatter (`id`, `type`, `status`, `upstream_refs`, `downstream_services`, `last_verified`) from `.md` files, `info.x-lifecycle-status` from `.openapi.json` files, and `-- @status: PROPOSED | APPROVED | IMPLEMENTED | DRIFTED` header annotations from `.sql` files.
  - Synchronizes `state/feature-lifecycle-ledger.json` and builds a map of **Protected Contracts** (`status` in `["PROPOSED", "APPROVED"]`) per target repository (`protected_contracts`: e.g., `catalog/openapi/billing-service.openapi.json`, `catalog/database/schemas/billing-service.sql`, `catalog/services/billing-service.md`, `catalog/frontend/DESIGN.md`).
- Scans all sibling directories in `../` containing a `.git` folder (excluding `platform-knowledge-base`).
- Evaluates each sibling repository across 4 scan statuses by comparing `git rev-parse HEAD` against `last_commit` in `scan-ledger.json`:
  1. **SKIPPED:** `HEAD == last_commit` AND the repository has no unverified `PROPOSED`/`APPROVED` contracts queued against it.
  2. **FULL_SCAN:** Repo not in `scan-ledger.json`. Collects all high-signal architectural files, 4-tier UI files, database migrations/schemas, and OpenAPI files. Includes `"protected_contracts": [...]` in `state/work-queue.json` so workers know which `PROPOSED`/`APPROVED` catalog files must **never** be overwritten.
  3. **DELTA_SCAN (or TRIVIAL_BUMP):**
     - If `HEAD != last_commit`, runs `git diff --name-status <last_commit>..HEAD`.
     - If 100% of changed files match `ignore_globs` (unit tests, comments, formatting), marks `TRIVIAL_BUMP` and updates `scan-ledger.json` without waking an LLM sub-agent.
     - If architectural files changed, marks `DELTA_SCAN`, writes the git patch of architectural changes to `state/diffs/<repo_name>.patch`, and attaches `"protected_contracts": [...]` in `state/work-queue.json`.
  4. **CONTRACT_AUDIT_ONLY:** Even if `HEAD == last_commit`, if a human recently added or modified a `PROPOSED` or `APPROVED` contract in `catalog/inception/`, `catalog/openapi/`, `catalog/database/`, or `catalog/frontend/DESIGN.md` targeting this repository, queues a lightweight verification pass (`"mode": "NON_DESTRUCTIVE_VERIFY"`).
- Writes `platform-knowledge-base/state/work-queue.json` and prints a summary table showing repository scan status AND protected `PROPOSED`/`APPROVED` contract counts.

### 2. `build_master_graph.py` (Master Graph, Requirements-to-Code Linker, Auto-TOC Validator & OpenAPI/DB Stitcher)
- **Frontmatter & Requirements-Trace Generator:**
  - Parses YAML frontmatter (`id`, `type`, `status`, `upstream_refs`, `downstream_services`, `last_verified`) across all Markdown files in `catalog/**`.
  - Generates `platform-knowledge-base/graph/fragments/requirements-trace.json` containing nodes and edges (`DERIVES_FROM`, `SPECIFIES_CONTRACT`, `IMPLEMENTED_BY_SERVICE`, `IMPLEMENTED_BY_FRONTEND`, `GOVERNED_BY_DESIGN_TOKENS`) linking `catalog/inception/` documents to `catalog/openapi/`, `catalog/database/schemas/`, `catalog/services/`, and `catalog/frontend/`.
- **Unified Fragment Schema Merger:**
  - Reads all JSON fragments inside `platform-knowledge-base/graph/fragments/*.json` (`<repo_name>.json`, `requirements-trace.json`, and optional `infra-topology.json`).
  - Supports the unified fragment schema:
    ```json
    {
      "service_name": "repo-name",
      "archetype": "microservice | frontend | step-functions-monorepo | shared-library",
      "domain": "domain-name",
      "tech_stack": { "language": "...", "framework": "...", "db": "..." },
      "lifecycle_status": "PROPOSED | APPROVED | IMPLEMENTED | DRIFTED",
      "contract_discrepancies": [
        { "contract_file": "catalog/openapi/repo-name.openapi.json", "status": "PROPOSED", "missing_in_code": ["POST /api/v1/invoices/reconcile"] }
      ],
      "backend_modules": [
        { "module_id": "InvoiceRouter", "type": "CONTROLLER | ROUTER | SERVICE | HANDLER | REPOSITORY", "file_path": "app/routers/invoices.py", "description": "Handles invoice CRUD", "calls_modules": ["InvoiceService"], "queries_entities": ["invoices"] }
      ],
      "exposes_apis": [
        { "method": "GET", "path": "/api/v1/invoices/{id}", "normalized_path": "/api/v1/invoices/{param}", "handled_by_module": "InvoiceRouter", "handler_function": "get_invoice", "lifecycle_status": "IMPLEMENTED", "openapi_ref": "catalog/openapi/repo-name.openapi.json" }
      ],
      "consumes_apis": [],
      "publishes_events": [],
      "subscribes_events": [],
      "step_functions": [],
      "scheduled_jobs": [],
      "databases": [
        { "type": "postgresql", "schema_file": "catalog/database/schemas/repo-name.sql", "entities": ["invoices", "invoice_items"], "lifecycle_status": "IMPLEMENTED" }
      ],
      "frontend_hierarchy": {
        "framework": "angular | flutter",
        "design_tokens_ref": "catalog/frontend/DESIGN.md",
        "tier1_routes": [
          { "route_id": "route:invoices-detail", "path": "/invoices/:id", "normalized_route": "/invoices/{param}", "target_page_or_screen": "InvoiceDetailPageComponent", "guards_or_middleware": ["AuthGuard"], "lazy_loaded": true }
        ],
        "tier2_pages_or_screens": [
          {
            "name": "InvoiceDetailPageComponent",
            "tier": "TIER_2_PAGE_OR_SCREEN",
            "route_path": "/invoices/:id",
            "file_path": "src/app/features/invoices/pages/invoice-detail-page.component.ts",
            "state_bindings": ["InvoiceFacade", "InvoiceStore"],
            "layout_shell": ["MainLayoutComponent"],
            "renders_tier3_features": ["InvoiceSummaryCardComponent", "InvoiceLineItemListComponent"],
            "renders_tier4_shared": ["AppButtonComponent", "StatusChipComponent"],
            "triggers_api_calls": [
              { "via_service_or_bloc": "InvoiceApiService.getInvoiceById", "method": "GET", "raw_path": "/api/v1/invoices/${id}", "normalized_path": "/api/v1/invoices/{param}" }
            ]
          }
        ],
        "tier3_feature_components": [
          { "name": "InvoiceSummaryCardComponent", "tier": "TIER_3_FEATURE_COMPONENT", "domain": "invoices", "file_path": "...", "inputs_or_props": ["invoice: Invoice"], "outputs_or_callbacks": ["approveClicked: EventEmitter<string>"], "renders_tier4_shared": ["AppCardComponent", "StatusChipComponent"], "used_in_tier2_pages": ["InvoiceDetailPageComponent"], "is_pure_presentational": true }
        ],
        "tier4_shared_components": [
          { "name": "AppCardComponent", "selector_or_widget": "app-card | AppCard", "tier": "TIER_4_SHARED_ATOMIC", "category": "UI_PRIMITIVE | FORM_CONTROL | DATA_DISPLAY | LAYOUT | MODAL_OVERLAY | THEME_TOKEN", "file_path": "...", "inputs_or_props": ["elevation: number"], "outputs_or_callbacks": [], "used_in_tier2_pages": ["InvoiceDetailPageComponent"], "used_in_tier3_features": ["InvoiceSummaryCardComponent"] }
        ]
      }
    }
    ```
- **Deterministic API Path Normalizer & Multi-Layer Cross-Linker:**
  - Strips gateway prefixes (`/api`, `/v1` when matching suffixes) and normalizes `:id`, `{id}`, `<int:id>`, `${id}`, `$id` into `{param}`.
  - Creates explicit cross-layer edges in `graph/system-graph.json`:
    1. `REQUIREMENT_TARGETS_CONTRACT`: Inception PRD/BRD Node -> OpenAPI / SQL Schema / Service / Frontend Node
    2. `ROUTE_MOUNTS_PAGE`: Tier 1 Route Node -> Tier 2 Page/Screen Node
    3. `PAGE_RENDERS_FEATURE` & `FEATURE_RENDERS_SHARED`: Tier 2 -> Tier 3 -> Tier 4
    4. `PAGE_CALLS_API`: Tier 2 Page/Screen Node -> API Endpoint Node
    5. `API_HANDLED_BY_MODULE`: API Endpoint Node -> Backend Controller/Router Module Node
    6. `MODULE_BELONGS_TO_SERVICE`: Backend Controller/Router Module Node -> Backend Microservice Node
    7. `SERVICE_OWNED_SCHEMA`: Backend Microservice Node -> Database Schema Node (`catalog/database/schemas/<repo>.sql`)
- **Mandatory Agent-First Auto-TOC & YAML Frontmatter Validator:**
  - Scans every `.md` file in `catalog/` and `state/`. Ensures valid YAML frontmatter (`id`, `type`, `status`, `upstream_refs`, `downstream_services`, `last_verified`) and auto-generates or updates the `## Table of Contents` immediately below the H1 title.
- **Auto-Generates Master Indexes:**
  1. `platform-knowledge-base/graph/system-graph.json`
  2. `platform-knowledge-base/state/feature-lifecycle-ledger.json`
  3. `platform-knowledge-base/llms.txt` (indexing both Forward Specs and As-Built catalogs with `[PROPOSED]`, `[APPROVED]`, `[IMPLEMENTED]`, `[DRIFTED]` badges)
  4. `platform-knowledge-base/catalog/SYSTEM_MAP.md`
  5. `platform-knowledge-base/catalog/database/ER_DIAGRAMS.md`
  6. `platform-knowledge-base/catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`
  7. Invokes `bundle_viewer_data.py` if present.

Verify both scripts and run `scan_workspace.py` once to confirm `state/work-queue.json` and `state/feature-lifecycle-ledger.json` are populated.
````

---

## 4. Step 3: Modular Agent & Sub-Agent Skill Definitions

Now configure or verify the six reusable skills inside `.agents/skills/`. Every skill enforces **Standardized YAML Frontmatter**, the **Mandatory Agent-First Table of Contents**, the **4-Tier Frontend Hierarchy**, and **Non-Destructive Contract Protection** (`PROPOSED` / `APPROVED` specs are never overwritten by code scans).

### Prompt 3: Configure Modular Knowledge Base Skills
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Create or verify the six standardized Antigravity Skill definitions inside `platform-knowledge-base/.agents/skills/`:

### Global Rules Enforced Across ALL 6 Skills
1. **Standardized YAML Frontmatter:** Every `.md` file created or updated in `catalog/` or `state/` MUST start with:
   ```yaml
   ---
   id: <DOC-ID>
   type: prd | brd | tracking | domain | service | frontend | database | openapi | workflow | infra
   status: PROPOSED | APPROVED | IMPLEMENTED | DRIFTED
   upstream_refs: []
   downstream_services: []
   last_verified: YYYY-MM-DD
   ---
   ```
2. **Mandatory Agent-First Table of Contents (`## Table of Contents`):** Immediately below the YAML frontmatter and `# H1 Title`, every `.md` file MUST include a `## Table of Contents` with Markdown anchor links and 1-line summaries so AI agents can understand the entire file within the first 40 lines.
3. **Non-Destructive Protection for `PROPOSED` and `APPROVED` Contracts (CRITICAL):**
   - Before writing to `catalog/openapi/<repo>.openapi.json`, `catalog/database/schemas/<repo>.sql`, `catalog/services/<repo>.md`, `catalog/frontend/DESIGN.md`, `catalog/frontend/<repo>-*.md`, or `catalog/infrastructure/*.md`, check the file's current `status` in its frontmatter or `state/feature-lifecycle-ledger.json`.
   - **If `status` is `PROPOSED` or `APPROVED`:** Do **NOT** overwrite the planned contract or remove planned endpoints, database tables/columns, or UI components/tokens that are not yet implemented in the external code repository. Instead:
     1. Compare the external repository's actual "As-Built" code against the planned specification.
     2. Log all unimplemented endpoints, missing database columns/tables, or mismatched UI tokens/components into `state/diffs/<repo_name>.patch` under a `### [CONTRACT GAP AUDIT: <timestamp>]` header (and in the fragment's `contract_discrepancies[]`).
     3. Only transition `status` from `APPROVED` (or `PROPOSED`) to `IMPLEMENTED` when the external repository's code 100% satisfies the specification.
     4. If a file was previously `IMPLEMENTED` and a new code commit diverges from its documented contract without a matching planned spec update, mark `status: DRIFTED`, append a `> 🚨 **[CONTRACT DRIFT DETECTED]**` alert callout to the Markdown file, and log the diff in `state/diffs/<repo_name>.patch`.

### Skill 1: Backend, Database & Workflow Worker (`.agents/skills/kb-service-worker/SKILL.md`)
Analyzes a single backend microservice or step-functions-monorepo repository (`repo_name`) from `state/work-queue.json`:
- **Backend Module / Controller Extraction (`backend_modules` & `exposes_apis`):**
  - Extract every Controller, Router, gRPC Service, Event Consumer, and Domain Service class/module into `backend_modules[]` (`module_id`, `type`, `file_path`, `description`, `calls_modules`, `queries_entities`).
  - For every item in `exposes_apis[]`, record `method`, `path`, `normalized_path`, `handled_by_module`, and `handler_function`.
- **Database Schema Contract Extraction & Verification (`catalog/database/schemas/<repo_name>.sql`):**
  - Extract SQLAlchemy/Django/JPA/GORM/Eloquent models and Alembic/Flyway/Liquibase/SQL migrations.
  - If `catalog/database/schemas/<repo_name>.sql` does not exist, synthesize the canonical SQL DDL schema (`CREATE TABLE ...` with primary keys, foreign keys, and indexes) starting with `-- @id: db:<repo_name>` and `-- @status: IMPLEMENTED`.
  - If `catalog/database/schemas/<repo_name>.sql` already exists with `-- @status: PROPOSED` or `APPROVED`, **do not overwrite it**; compare the code's ORM/migrations against the `.sql` contract, write schema discrepancies to `state/diffs/<repo_name>.patch`, and transition to `-- @status: IMPLEMENTED` only when all tables/columns match.
- **For AWS Step Functions & Scheduled Tasks Repo (`step-functions-monorepo`):**
  - Extract every state machine definition (`.asl.json`, serverless/SAM/CDK state machines), EventBridge cron rule, and Lambda handler.
  - Generate `catalog/services/<repo_name>.md` as the master index AND generate one dedicated `catalog/workflows/<workflow_name>.md` file per Step Function DAG (with YAML frontmatter, `## Table of Contents`, `stateDiagram-v2` Mermaid diagram, retry/catch policies, and downstream DB/API targets).
- **Outputs:** `graph/fragments/<repo_name>.json`, `catalog/services/<repo_name>.md`, `catalog/database/schemas/<repo_name>.sql`, `catalog/workflows/<workflow_name>.md` (if applicable), and `state/diffs/<repo_name>.patch` (if contract gaps/drift exist).

### Skill 2: Dedicated 4-Tier Frontend & Design Token Worker (`.agents/skills/kb-frontend-worker/SKILL.md`)
Executed for every frontend or UI shared-library repository (supports **Angular** and **Flutter**):
- **Enforces the Strict 4-Tier Frontend Hierarchy:**
  - **For Angular:**
    `1. Route / URL Segment (*routing.module.ts, *.routes.ts) -> 2. Page / Smart Component -> 3. Feature / Presentational Component -> 4. Shared / Atomic Component`
  - **For Flutter:**
    `1. Route / Path (GoRouter, AutoRoute, MaterialApp) -> 2. Screen / Page Widget (binds Bloc/Cubit/Riverpod) -> 3. Feature / Domain Widget -> 4. Shared / Design System Widget`
- **2-Hop State-to-HTTP API Resolution (`triggers_api_calls`):**
  - Scan all Angular `*Service / *Facade / *Store` or Flutter `*Repository / *Service / *Client / *Bloc / *Cubit / *Provider` files to map `MethodName -> { HTTP_Method, Raw_Endpoint_Path, Normalized_Path }`.
  - Trace calls from each **Tier 2 Page / Screen** into those services/BLoCs/providers so `triggers_api_calls` records `{ "via_service_or_bloc": "...", "method": "GET", "raw_path": "...", "normalized_path": "/api/v1/..." }`.
- **Design Token Alignment (`catalog/frontend/DESIGN.md`):**
  - Inspects Angular `styles.scss`/`theme*.scss`/`tokens*.json` or Flutter `ThemeData`/`ThemeExtension`/`app_colors.dart`.
  - Never overwrite `PROPOSED` or `APPROVED` tokens in `catalog/frontend/DESIGN.md`; log token drift to `state/diffs/<repo_name>.patch`.
- **Outputs:**
  1. `graph/fragments/<repo_name>.json`
  2. `catalog/services/<repo_name>.md`
  3. `catalog/frontend/<repo_name>-PAGES_AND_ROUTING.md`
  4. `catalog/frontend/<repo_name>-REUSABLE_COMPONENTS.md`
  5. Updates/verifies `catalog/frontend/DESIGN.md`.

### Skill 3: OpenAPI 3.0.3 Verification & Contract Audit Worker (`.agents/skills/kb-openapi-worker/SKILL.md`)
Executed for every backend microservice repository (skip frontend/infra/pure shared-lib repos):
- **Live Source Code Is the Only Truth**: Never trust in-repo `swagger.json`/`openapi.yaml` or stale prose docs; keep source repos strictly read-only (`git status --porcelain` empty).
- Checks if `catalog/openapi/<repo_name>.openapi.json` already exists with `"x-lifecycle-status": "PROPOSED"` or `"APPROVED"`.
- **If `PROPOSED` or `APPROVED`:** Do **NOT** overwrite `catalog/openapi/<repo_name>.openapi.json`. Compare live routes, DTOs, auth middleware, and status codes against the planned OpenAPI 3.0.3 spec, log discrepancies to `state/diffs/<repo_name>.patch`, and promote to `"IMPLEMENTED"` only when 100% matched.
- **If no planned spec exists:** Synthesize a strict OpenAPI 3.0.3 JSON file at `catalog/openapi/<repo_name>.openapi.json` with `info.x-lifecycle-status: "IMPLEMENTED"`, full 40-char `info.x-commit-sha`, `x-owning-service`, `x-service-name`, `x-domain`, `x-last-verified`, `x-unregistered-controllers`, and operation extensions `x-backend-module` and `x-handler-function`. Validate via `scripts/validate_openapi.py` (bidirectional missing/phantom path params, zero `${...}`, zero `allOf` conflicts, valid `$ref`s, unique `operationId`s).
- **Async Contract Boundary**: Preserve `publishes`, `subscribes`, `kafka_last_commit`, and `## Asynchronous Events` inside `catalog/services/<repo_name>.md`.

### Skill 3B: AsyncAPI 3.0.0 & Event-Mesh Verification Worker (`.agents/skills/kb-asyncapi-worker/SKILL.md`)
Executed for messaging/event-driven services, shared messaging libraries, and infra/ConfigMap repos:
- Verifies publishers, subscribers, consumer group IDs, and Draft `2020-12` payload schemas strictly from executable call sites and resolved config/ConfigMaps (excluding numeric tuning keys and unused constants; marking runtime-only dynamic topics unresolved).
- Maintains full 40-char commit SHA parity across `state/asyncapi-ledger.json`, `catalog/services/<repo_name>.md` (`kafka_last_commit`), `catalog/asyncapi/*.asyncapi.json` (`info.x-service-commits`), and `catalog/asyncapi/schemas/*.schema.json` (`x-source-commit`) via `scripts/scan_asyncapi_changes.py` and `scripts/validate_asyncapi.py`.
- Re-verifies dependent services whenever tracked shared libraries or infra/ConfigMap repos advance `HEAD`.
- Preserves non-async HTTP/OpenAPI/DB sections in `catalog/services/<repo_name>.md`.

> **Canonical Audit & Ledger Hygiene**: Advance `state/scan-ledger.json` only after verification passes (`scan_workspace.py --commit-ledger`). For a strict source-code backend audit with `file:line` evidence and summary integrity report, run `/kb-backend-audit`.

### Skill 4: Infrastructure, Multi-Environment Cloud Discovery & Site Survey Worker (`.agents/skills/kb-infra-worker/SKILL.md`)
Executed for existing infrastructure repositories OR live multi-environment cloud accounts (via read-only credentials):
- Supports **Mode A (Existing Infra Repo Scan)** and **Mode B (Live Multi-Environment Cloud Discovery via Read-Only CLI/Credentials)** to bootstrap a new `../<infra-repo-name>/` repository with environment-segregated IaC/manifests (`environments/dev/`, `environments/staging/`, `environments/prod/`).
- Generates `graph/fragments/infra-topology.json`, the 4 topology catalogs (`COMPUTE_AND_NETWORKING.md`, `WORKFLOWS_EVENTS_AND_STREAMING.md`, `DATA_STORAGE_AND_BACKUPS.md`, `OBSERVABILITY_STACK.md`), AND two formal corporate governance documents in `catalog/infrastructure/`:
  1. `catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md` (Environment Promotion Matrix, Secret & Parameter Store Governance, IaC State & Drift Control, Image Tagging & Rollback Baselines).
  2. `catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md` (Multi-Environment Cloud Account/VPC/Subnet/CIDR Topology, Kubernetes/ECS/Serverless Compute Sizing per Environment, Database/Cache/Queue Provisioning & Multi-AZ/Region DR Matrix, Ingress/DNS/WAF/TLS Certificates, and IAM/KMS Security Boundaries), backed by a resumable interview state file `state/infra-survey-questionnaire.json`.

### Skill 5: Corporate Software Architecture Document (SAD) & Resumable Interview Skill (`.agents/skills/kb-sad-generator/SKILL.md`)
Generates and maintains `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` (with standardized YAML frontmatter + `## Table of Contents`) and `state/sad-questionnaire.json`.
- Never guesses non-code governance/SLA facts; inserts `> ⚠️ **[PENDING USER INPUT - ID: <Q-ID>]**` placeholders, logs them to `state/sad-questionnaire.json`, and interviews the user in batches of **at most 4 questions at a time**.

### Skill 6: Master Orchestrator Skill (`.agents/skills/kb-orchestrator/SKILL.md`)
Coordinates `scan_workspace.py`, runs worker skills in batches of 5–8 repos while enforcing non-destructive `PROPOSED`/`APPROVED` contract protection, and runs `build_master_graph.py` + `bundle_viewer_data.py`.
````

---

## 5. Step 4: Execute Baseline Scan, Non-Destructive Contract Audit & Catalog Generation

Run this prompt to process your repositories in clean batches of up to 8 repositories while respecting any `PROPOSED` or `APPROVED` specs already placed in `catalog/`.

### Prompt 4: Batch Repository Scan & Catalog Generation
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Follow the `kb-orchestrator` skill in `platform-knowledge-base/.agents/skills/kb-orchestrator/SKILL.md`:

1. Run `scan_workspace.py` to inspect `state/work-queue.json` and `state/feature-lifecycle-ledger.json`.
2. Process the first batch of up to 8 repositories:
   - **Enforce Non-Destructive Contract Protection:** For every repository, check if `catalog/openapi/<repo>.openapi.json`, `catalog/database/schemas/<repo>.sql`, `catalog/services/<repo>.md`, or `catalog/frontend/*` has `status: PROPOSED` or `APPROVED`. Never overwrite planned contracts—compare them against the code, log implementation gaps to `state/diffs/<repo>.patch`, and transition to `IMPLEMENTED` only if the code matches the spec.
   - For frontend repositories (Angular or Flutter), run `kb-frontend-worker` to generate/verify `graph/fragments/<repo>.json` (with the 4-Tier Hierarchy and 2-hop resolved API calls), `catalog/services/<repo>.md`, `catalog/frontend/<repo>-PAGES_AND_ROUTING.md`, `catalog/frontend/<repo>-REUSABLE_COMPONENTS.md`, and audit tokens against `catalog/frontend/DESIGN.md`.
   - For backend microservice and step-functions-monorepo repositories, run `kb-service-worker` and `kb-openapi-worker` to generate/verify `graph/fragments/<repo>.json` (with `backend_modules[]` and `handled_by_module`), `catalog/services/<repo>.md`, `catalog/database/schemas/<repo>.sql`, `catalog/workflows/<workflow>.md`, and `catalog/openapi/<repo>.openapi.json`.
   - Ensure **every `.md` file** starts with standardized YAML frontmatter (`id`, `type`, `status`, `upstream_refs`, `downstream_services`, `last_verified`) and a `## Table of Contents`.
3. Update `state/scan-ledger.json` for the processed batch and run `build_master_graph.py` to link `catalog/inception/` requirements -> contracts -> Tier 2 Frontend Pages -> Backend Controller Modules -> Database Schemas, updating `graph/system-graph.json`, `catalog/SYSTEM_MAP.md`, `catalog/database/ER_DIAGRAMS.md`, `catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`, and `llms.txt`.
4. Report batch progress (including any `PROPOSED`/`APPROVED` contract discrepancies logged to `state/diffs/`) and wait for my **"continue"**.
````

*(Type **"Continue with the next batch"** until all repositories in `work-queue.json` are processed.)*

---

## 6. Step 5 (Optional): Multi-Environment Cloud Discovery, Infrastructure Repo Generation & Configuration Management / Deployment Site Survey

Step 5 supports **two infrastructure discovery modes** and generates maintained, reviewable corporate cloud governance documents (`catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md` and `catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md`) alongside the 4 technical topology catalogs:
- **Use Prompt 5A** if you **already have** an infrastructure repository (`../<INFRA_REPO_NAME>`) in your parent workspace folder.
- **Use Prompt 5B** if you **do NOT have** an infrastructure repository yet (or your IaC is incomplete) and want to provide **read-only cloud access keys / CLI profiles across multiple environments** (`dev`, `qa`, `staging`, `prod` on AWS, GCP, Azure, or Kubernetes) so Antigravity can introspect your live cloud environments, **create/populate a structured `../<INFRA_REPO_NAME>/` Git repository**, and generate the complete **Configuration Management Plan (CMP)** and **Cloud Deployment Site Survey** documentation.
- **Use Prompt 5C** anytime to answer missing operational/governance questions for the Configuration Management Plan & Deployment Site Survey (4 questions at a time via `state/infra-survey-questionnaire.json`) and have `lead-devops-reviewer` audit the updates.

### Prompt 5A: Scan Existing Infrastructure Repository & Generate CMP / Site Survey Docs
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Execute the infrastructure analysis and corporate cloud documentation synthesis for `../<INFRA_REPO_NAME>` using `.agents/skills/kb-infra-worker/SKILL.md`:

1. **Detect & Parse Infrastructure Repository (`../<INFRA_REPO_NAME>`):**
   - Run `scan_workspace.py` to detect `../<INFRA_REPO_NAME>` and inspect all Terraform (`*.tf`, `*.tfvars`), Helm (`Chart.yaml`, `values-*.yaml`), Kubernetes/EKS/GKE (`k8s/**`, `kustomization.yaml`), Serverless/SAM/CDK, EventBridge/StepFunction bindings, KSQLDB scripts, DB backup CronJobs, CI/CD deployment workflows, and Splunk/Prometheus/Grafana observability configs across all environments (`dev`, `qa`, `staging`, `prod`).
   - **Strict Security Rule:** Never write raw secrets, private keys, or credentials into any file.

2. **Generate Technical Topology Catalogs (`catalog/infrastructure/` & `graph/fragments/infra-topology.json`):**
   - Generate `platform-knowledge-base/graph/fragments/infra-topology.json` and the 4 technical infrastructure catalog files in `catalog/infrastructure/` (each starting with standardized YAML frontmatter and `## Table of Contents`):
     1. `catalog/infrastructure/COMPUTE_AND_NETWORKING.md` (VPCs, Subnets, Ingress/ALB/API Gateway routing, EKS/ECS/Cloud Run sizing, Autoscaling/HPA).
     2. `catalog/infrastructure/WORKFLOWS_EVENTS_AND_STREAMING.md` (Kafka/MSK/KSQLDB topics, SQS/SNS/PubSub queues, EventBridge rules, Step Function orchestrations).
     3. `catalog/infrastructure/DATA_STORAGE_AND_BACKUPS.md` (RDS/Aurora/Cloud SQL/DynamoDB/Redis instances, storage encryption, snapshot/backup schedules, retention policies).
     4. `catalog/infrastructure/OBSERVABILITY_STACK.md` (Prometheus/Grafana/Splunk/CloudWatch/OpenTelemetry collectors, log retention, alert routing).

3. **Generate Maintained Corporate Cloud Governance Docs (`CONFIGURATION_MANAGEMENT_PLAN.md` & `DEPLOYMENT_SITE_SURVEY.md`):**
   - Create or update `platform-knowledge-base/catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md` with standardized YAML frontmatter (`id: doc:configuration-management-plan`, `type: infra`, `status: IMPLEMENTED`) and `## Table of Contents`, covering:
     - **Document Control, Revisions & Approval Table** (DevOps Lead, Principal Architect, Security/Compliance Reviewer)
     - **1. Purpose, Scope & Configuration Baseline Governance**
     - **2. Multi-Environment Promotion & Branching Strategy** (`dev -> qa -> staging -> prod` promotion gates, GitOps/Terraform workspaces, approval gates)
     - **3. Configuration Item (CI) Inventory & Parameter Matrix** (Per-service ConfigMaps, environment variables, feature flags, and parameter store paths across environments)
     - **4. Secret Management, Encryption & Key Rotation Policy** (AWS Secrets Manager / KMS / GCP Secret Manager / Vault bindings — key names & rotation schedules only, zero plaintext values)
     - **5. Container Artifact Registry, Immutable Tagging & Rollback Procedures**
     - **6. Infrastructure Drift Detection, Audit Logging & Change Control Board (CCB) Workflow**
   - Create or update `platform-knowledge-base/catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md` with standardized YAML frontmatter (`id: doc:deployment-site-survey`, `type: infra`, `status: IMPLEMENTED`) and `## Table of Contents`, covering:
     - **Document Control & Site Survey Sign-Off Table**
     - **1. Executive Site Overview & Cloud Provider Accounts / Subscriptions / Projects Matrix** (Account IDs, Regions, Availability Zones per environment: `dev`, `staging`, `prod`)
     - **2. Network Topology, VPC/VNet Architecture & IP/CIDR Allocation Table** (Mermaid network diagram, VPCs, Public/Private/Data Subnets, NAT Gateways, Transit Gateways, VPC Peering, VPN/DirectConnect)
     - **3. Ingress, DNS, CDN, WAF & TLS Certificate Inventory** (Route53/Cloud DNS zones, CloudFront/CDN, ALB/NLB/API Gateway endpoints, WAF rulesets, ACM/TLS renewal strategy)
     - **4. Compute & Container Cluster Sizing Matrix per Environment** (EKS/GKE/ECS/Lambda node groups, instance types, vCPU/RAM requests & limits, min/max scaling bounds across `dev`, `staging`, `prod`)
     - **5. Stateful Data Stores, Caching & Messaging Provisioning Matrix** (Engine versions, instance classes, storage IOPS, Multi-AZ standby, Read Replicas, RPO/RTO backup verification)
     - **6. Identity, IAM Roles, Security Groups & Firewall Rule Matrix** (Least-privilege service roles, OIDC workload identity, security group ingress/egress port matrix)
     - **7. External Third-Party Connectivity, Egress Allowlists & Site Readiness Checklist**

4. **Reconcile Missing Services, Initialize Resumable Survey Questionnaire & Run Peer Review:**
   - Run `build_master_graph.py` to link infrastructure bindings across all microservices and generate `platform-knowledge-base/catalog/MISSING_SERVICES_AUDIT.md` (comparing services deployed in infra against local workspace folders).
   - Where physical site, compliance, or non-code operational facts are missing, insert `> ⚠️ **[PENDING USER INPUT - ID: <INFRA-Q-ID>]**` placeholders into `CONFIGURATION_MANAGEMENT_PLAN.md` and `DEPLOYMENT_SITE_SURVEY.md`, record them in `state/infra-survey-questionnaire.json`, and have `lead-devops-reviewer` audit the generated documents.
   - Present **at most 4 unanswered infrastructure survey questions** in the chat.
````

---

### Prompt 5B: Live Multi-Environment Cloud Discovery (Read-Only Credentials -> Bootstrap Infra Repo & Site Survey Docs)
*(Use this prompt when you want to paste or configure **read-only cloud credentials / CLI profiles** for one or more environments so Antigravity scans your live cloud accounts, builds a structured `../<INFRA_REPO_NAME>/` repository, and generates the Configuration Management Plan & Deployment Site Survey)*

````markdown
Act as a Principal Cloud Infrastructure Architect and DevOps Auditor following `.agents/skills/kb-infra-worker/SKILL.md`.
I am providing **read-only cloud access credentials / CLI profiles** below for our environments so you can discover our live cloud topology, create/update a structured Infrastructure Repository at `../<INFRA_REPO_NAME>/`, and populate our Platform Knowledge Base infrastructure documentation:

### Environment Read-Only Access Configuration (Fill in the environments you want scanned):
- **Target Infra Repository Folder to Create/Update:** `../platform-infra`
- **Cloud Provider(s):** `[AWS | GCP | Azure | Kubernetes]`
- **Environments to Scan (Read-Only):**
  - `dev`: `[Paste Read-Only AWS Profile / Temporary STS ReadOnly Keys / GCP Service Account Reader / Kubeconfig context]` (Region(s): `<e.g., us-east-1>`)
  - `staging`: `[Paste Read-Only Profile / Keys / Context]` (Region(s): `<e.g., us-east-1>`)
  - `prod`: `[Paste Read-Only Profile / Keys / Context]` (Region(s): `<e.g., us-east-1, us-west-2>`)

### Execution Instructions:
1. **Strict Read-Only & Zero-Secret Persistence Guardrail (CRITICAL):**
   - Execute ** strictly read-only** discovery commands (`aws ... describe-* / list-* / get-*`, `gcloud ... list / describe`, `az ... list / show`, `kubectl get / describe`, `helm list / get values`). Never run any mutating command.
   - **NEVER** write any access key, secret key, session token, or sensitive credential value to disk, Git history, logs, or Markdown files. Hold credentials strictly in ephemeral shell memory for the duration of the discovery commands.

2. **Bootstrap & Populate the Multi-Environment Infrastructure Repository (`../<INFRA_REPO_NAME>/`):**
   - Create or update `../<INFRA_REPO_NAME>/` (and `git init` if new) with a clean, environment-segregated structure:
     ```text
     ../<INFRA_REPO_NAME>/
     ├── README.md
     ├── environments/
     │   ├── dev/            # Discovered networking, compute, DB, ingress & config manifests/vars for dev
     │   ├── staging/        # Discovered networking, compute, DB, ingress & config manifests/vars for staging
     │   └── prod/           # Discovered networking, compute, DB, ingress & config manifests/vars for prod
     ├── modules/            # Reusable Terraform / Helm / K8s base templates synthesized from live state
     └── inventories/        # Sanitized JSON/YAML resource inventories per environment (zero secrets)
     ```
   - Export sanitized resource configurations (VPCs, Subnets, Security Groups, EKS/ECS/GKE/Cloud Run services, Lambda/Step Functions, RDS/DynamoDB/Cloud SQL schemas & parameter groups, S3/GCS buckets, SQS/SNS/Kafka topics, Route53/Ingress/ALB rules, CloudWatch/Prometheus alarms) into `../<INFRA_REPO_NAME>/environments/<env>/` and `inventories/`.

3. **Generate Full Knowledge Base Infrastructure Catalog, Configuration Management Plan & Deployment Site Survey:**
   - Using the newly created `../<INFRA_REPO_NAME>/` repository, generate inside `platform-knowledge-base/`:
     1. `graph/fragments/infra-topology.json`
     2. `catalog/infrastructure/COMPUTE_AND_NETWORKING.md`
     3. `catalog/infrastructure/WORKFLOWS_EVENTS_AND_STREAMING.md`
     4. `catalog/infrastructure/DATA_STORAGE_AND_BACKUPS.md`
     5. `catalog/infrastructure/OBSERVABILITY_STACK.md`
     6. `catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md` (including cross-environment configuration drift table comparing `dev` vs. `staging` vs. `prod` parameters, versions, and scaling policies).
     7. `catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md` (complete cloud site survey across all scanned environments: Account/VPC/Subnet/CIDR tables, Compute & Container sizing per environment, Database/Storage HA & Backup matrix, Ingress/DNS/WAF/TLS inventory, and IAM/Security Group boundaries).
     8. `catalog/MISSING_SERVICES_AUDIT.md` (reconciling live running cloud services in `dev`/`staging`/`prod` against local source code repositories in `../`).
   - Ensure every Markdown file starts with standardized YAML frontmatter and a `## Table of Contents`.

4. **Run Master Graph Builder, Peer Review & 4-Question Survey Loop:**
   - Run `scan_workspace.py` and `build_master_graph.py` so `../<INFRA_REPO_NAME>` is indexed in `state/workspace-inventory.md` and `graph/system-graph.json`.
   - Submit the generated infrastructure documentation to `lead-devops-reviewer` for adversarial review until `STATUS: OK`.
   - Log any missing non-cloud human governance facts into `state/infra-survey-questionnaire.json` and present **at most 4 questions** in the chat.
````

---

### Prompt 5C: Resume or Continue Answering Missing Infrastructure / Site Survey Sections
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Follow `.agents/skills/kb-infra-worker/SKILL.md` to resume the Configuration Management Plan (`catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md`) and Cloud Deployment Site Survey (`catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md`) interview:

1. If I provided answers or `"skip"` instructions in this message, update `catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md` and `catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md` (replacing the matching `PENDING USER INPUT` placeholders and refreshing the TOC) and update `state/infra-survey-questionnaire.json` (`ANSWERED` or `SKIPPED_FOR_LATER`).
2. Have `lead-devops-reviewer` verify the updated sections for completeness and security hygiene.
3. Show my current Infrastructure & Site Survey completion score (`X Answered, Y Pending, Z Skipped`).
4. Present the **next batch of up to 4 unanswered questions** from `state/infra-survey-questionnaire.json` and wait for my response.
````

---

## 7. Step 6: Synthesize Master Architecture, ER Diagrams & OpenAPI Portal

Run Prompt 6 to synthesize the platform-wide architecture diagrams, physical/logical ER diagrams (`catalog/database/ER_DIAGRAMS.md`), and the unified OpenAPI Specification Guide.

### Prompt 6: Synthesize Master Architecture, ER Diagrams & OpenAPI Guide
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Synthesize the master platform documentation inside `platform-knowledge-base/catalog/` (ensuring every Markdown file starts with standardized YAML frontmatter and an agent-optimized `## Table of Contents`):

1. **Create `platform-knowledge-base/catalog/FULL_PLATFORM_ARCHITECTURE.md` with 6 Mermaid.js Architecture Diagrams:**
   - **Diagram 1: Dual-Process Lifecycle & Requirements-to-Code Traceability** (`catalog/inception/{brd,prd,analytics}` -> `catalog/openapi/` & `catalog/database/` & `catalog/frontend/DESIGN.md` -> Frontend & Backend Repos).
   - **Diagram 2: Full System Context & Compute Topology** (Ingress/CDN -> Angular/Flutter Frontends -> API Gateway/ALB -> Microservices -> Step Functions -> Databases).
   - **Diagram 3: End-to-End 4-Tier Frontend to Backend Controller Module Lineage** (`Tier 1 Route -> Tier 2 Page/Screen -> Tier 3 Feature -> Tier 4 Shared` AND `Tier 2 Page/Screen -> HTTP Endpoint -> Backend Controller/Router Module -> Microservice -> Database Table`).
   - **Diagram 4: Inter-Microservice Synchronous API Dependency Graph** (REST/gRPC call graph grouped by domain).
   - **Diagram 5: AWS Step Functions, Scheduled Data Extraction & Asynchronous Event Pipeline** (EventBridge schedules, Step Function states, Lambda tasks, queues, and KSQLDB streams).
   - **Diagram 6: Data Ownership & Cross-Service Entity Lineage Map**.

2. **Enrich `platform-knowledge-base/catalog/database/ER_DIAGRAMS.md`:**
   - Consolidate all SQL schemas in `catalog/database/schemas/*.sql` and microservice entity models into domain-grouped **Mermaid `erDiagram` blocks**, showing table columns, primary/foreign keys, lifecycle status (`PROPOSED`, `APPROVED`, `IMPLEMENTED`, `DRIFTED`), and owning microservices.

3. **Enrich `platform-knowledge-base/catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`:**
   - Include an authentication & error standard overview, plus a master cross-reference table of every endpoint across all microservices showing its lifecycle status (`PROPOSED`, `APPROVED`, `IMPLEMENTED`, `DRIFTED`), handling **Backend Controller/Router Module**, calling **Tier 2 Frontend Pages/Screens**, upstream **PRD/BRD references**, and links to `catalog/openapi/<service>.openapi.json`.
````

---

## 8. Step 7: Corporate Software Architecture Document (SAD) & Resumable Interview

Uses `.agents/skills/kb-sad-generator/SKILL.md` to generate `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` following your corporate template (with properly ordered sections 1 through 5 and all 32 cross-cutting subsections `3.5.1`–`3.5.32`), pulling from both forward specifications (`catalog/inception/`, `catalog/frontend/DESIGN.md`, `catalog/database/`) and reverse-engineered catalogs.

### Prompt 7A: Generate Initial Corporate SAD Draft & Start 4-Question Interview
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Using `.agents/skills/kb-sad-generator/SKILL.md`, generate `platform-knowledge-base/catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` and initialize `platform-knowledge-base/state/sad-questionnaire.json`.

1. **Start `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` with Standardized YAML Frontmatter + `## Table of Contents`**, and include every section and table in the exact ordered corporate SAD hierarchy below:
   - **0. Document Control, Revisions & Approval Tables**
     - **0.1 Document Revisions Table** (Version, Date, Author, Description of Changes)
     - **0.2 `<COMPANY SHORT NAME>` Document Approval Table** (Principal Architect, Lead Architect Reviewer, Customer Architecture Review Board)
   - **1. Introduction**
     - **1.1 Purpose**
     - **1.2 Scope**
     - **1.3 Definitions, Acronyms and Abbreviations**
     - **1.4 References Table** (FRS Version, PRDs/BRDs in `catalog/inception/`, OpenAPI & Infrastructure Guides)
     - **1.5 Overview**
   - **2. Architectural Goals and Constraints**
     - **2.1 Security Goals & Constraints**
     - **2.2 Availability & Resilience Targets (SLA / RTO / RPO)**
     - **2.3 Performance & Latency Budgets**
     - **2.4 Internationalization (i18n) & Localization (l10n)**
     - **2.5 Other Business, Regulatory & Operational Constraints**
   - **3. Architectural Representation**
     - **3.1 Logical View** (Layered Mermaid diagram + component responsibilities table)
       - **3.1.1 Integration Points**
       - **3.1.2 Interface Definitions** (linked to `catalog/openapi/*.openapi.json`)
     - **3.2 Deployment View** (Mermaid deployment topology diagram linked to `catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md`)
     - **3.3 Infrastructure Bill of Materials (BoM)** (Compute, Databases, Step Functions, Queues, Storage capacities across environments)
     - **3.4 Data View** (Mermaid Entity/Data model diagram linked to `catalog/database/ER_DIAGRAMS.md`)
     - **3.5 Cross-Cutting Concerns (All 32 Ordered Subsections: 3.5.1 – 3.5.32):**
       - **3.5.1 Error and Exception Handling**
       - **3.5.2 Logging**
       - **3.5.3 Auditability and Control**
       - **3.5.4 Availability**
       - **3.5.5 Backup**
       - **3.5.6 Accessibility**
       - **3.5.7 Capacity (Current and Forecast)**
       - **3.5.8 Compliance**
       - **3.5.9 Configuration Management** (linked to `catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md`)
       - **3.5.10 Data Integrity**
       - **3.5.11 Data Retention**
       - **3.5.12 Data Privacy** (*a. Data-Oriented Design Requirements*, *b. Process-Oriented Design Requirements*)
       - **3.5.13 Deployment**
       - **3.5.14 Disaster Recovery**
       - **3.5.15 Fault Tolerance (Monitoring, Measuring, Management)**
       - **3.5.16 Internationalization and Localization**
       - **3.5.17 Interoperability**
       - **3.5.18 Modifiability**
       - **3.5.19 Performance / Response Time**
       - **3.5.20 Platform Compatibility**
       - **3.5.21 Portability**
       - **3.5.22 Reliability (MTBF/MTTF & Auto-Recovery)**
       - **3.5.23 Reusability** (Table: `Artifact/Component Name and Version | Type (Internal/Company Repo) | Purpose | IP Rights (<COMPANY SHORT NAME>/Client) | Potential for Contribution (Yes/No)` — pre-populated with Tier 4 Shared/Atomic Frontend Components from `catalog/frontend/*-REUSABLE_COMPONENTS.md` and shared backend libraries)
       - **3.5.24 Robustness**
       - **3.5.25 Scalability (Horizontal and Vertical)**
       - **3.5.26 Security (Cyber and Physical)**
       - **3.5.27 Testability**
       - **3.5.28 Throughput**
       - **3.5.29 Usability (Human Factors)**
       - **3.5.30 Volume**
       - **3.5.31 Version Control**
       - **3.5.32 System Upgrades & Migrations**
     - **3.6 Implementation & Low-Level Design Contracts** *(Developer handoff contracts; mark any non-applicable subsection explicitly as `N/A`)*:
       - **3.6.1 Core Sequence Flows & Entity State Machines** (Mermaid `sequenceDiagram` with happy path + failure/rollback paths, and `stateDiagram-v2` for stateful entities)
       - **3.6.2 Async Events, Queues & Scheduled Jobs** (Table: `Event/Topic | Producer | Consumer | Payload Schema Ref | Partition/Idempotency Key | Retry & DLQ Policy`)
       - **3.6.3 Canonical Error Code & Retryability Catalog** (Table: `Error Code | HTTP/Domain Status | Retryable (Y/N) | Client/UI Handling`)
       - **3.6.4 Authorization (RBAC) & Data-Isolation Matrix** (Table: `Endpoint / Screen / Action | Allowed Roles | Ownership / Tenant / UID Partition Rule`)
       - **3.6.5 Concurrency, Idempotency, Caching & Migration Strategy** (Idempotency keys, locking/race-condition guards, cache key/TTL/invalidation table, and zero-downtime DB migration + rollback plan)
       - **3.6.6 Runtime Config, Feature Flags, Secrets & External API Resilience** (Env vars, feature-flag keys, secret names [never values], and verified external API timeouts, retries & circuit breakers)
   - **4. Technology Selection and Technical Stack**
     - **4.1 Protocol Selection & Specification**
     - **4.2 Third-Party Tools & Licenses Table** (`Name of Third-Party Software Component and Version | Purpose | Link/URL | Software License Type | Licensing Agreement Link/URL` — extracted from `pyproject.toml`, `requirements.txt`, `package.json`, `pubspec.yaml`, `pom.xml`, `go.mod`, `composer.json`)
   - **5. Architectural Key Decisions, 9-Pattern Matrix Evaluation & Tradeoffs**

2. **Populate vs. Question Rule:**
   - Auto-populate everything verifiable from `catalog/` and `graph/system-graph.json`.
   - Where business, SLA, compliance, or governance facts are missing from the codebase, insert `> ⚠️ **[PENDING USER INPUT - ID: <Q-ID>]** _<Question summary>_` and record the item in `state/sad-questionnaire.json`.

3. **Present ONLY the first batch of 4 questions** in the chat, letting me know I can answer them, type `"skip <Q-ID>"` to defer any question, or `"stop for now"`.
````

---

### Prompt 7B: Resume or Continue Answering Missing SAD Sections Anytime
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Follow `.agents/skills/kb-sad-generator/SKILL.md` to resume the Software Architecture Document interview:

1. If I provided answers or `"skip"` instructions in this message, update `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` (replacing the matching `PENDING USER INPUT` placeholders and refreshing the TOC) and update `state/sad-questionnaire.json` (`ANSWERED` or `SKIPPED_FOR_LATER`).
2. Show my current SAD completion score (`X Answered, Y Pending, Z Skipped`).
3. Present the **next batch of up to 4 unanswered questions** (or previously skipped questions if I asked to revisit them) and wait for my response.
````

---

## 9. Step 8: Routine Incremental Delta Scan & Contract Drift Audit

Run this single prompt whenever code changes in any external repo OR whenever new `PROPOSED`/`APPROVED` specs are added to `catalog/inception/`, `catalog/openapi/`, `catalog/database/`, or `catalog/frontend/DESIGN.md`.

### Prompt 8: Routine Incremental Delta Scan & Drift Audit
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Run an incremental dual-process update of `platform-knowledge-base` following `kb-orchestrator`:

1. Execute `scan_workspace.py` to detect new commits in sibling repos (`DELTA_SCAN`, `FULL_SCAN`) AND any new/updated `PROPOSED` or `APPROVED` specs (`CONTRACT_AUDIT_ONLY`) in `catalog/inception/`, `catalog/openapi/`, `catalog/database/`, or `catalog/frontend/DESIGN.md`.
2. For any repository queued in `state/work-queue.json`:
   - **Respect `PROPOSED` and `APPROVED` status:** Never overwrite planned contracts with unimplemented code. Log discrepancies between planned contracts and actual code in `state/diffs/<repo>.patch`. Transition a contract's status to `IMPLEMENTED` only when verified in code, or to `DRIFTED` if an `IMPLEMENTED` contract was broken by a code commit.
   - Surgically update `graph/fragments/<repo>.json`, `catalog/services/<repo>.md`, `catalog/database/schemas/<repo>.sql`, `catalog/frontend/<repo>-*.md`, `catalog/workflows/*.md`, `catalog/infrastructure/*.md`, and `catalog/openapi/<repo>.openapi.json`.
3. Run `build_master_graph.py` (which also triggers `bundle_viewer_data.py`) to rebuild `graph/fragments/requirements-trace.json`, `graph/system-graph.json`, `state/feature-lifecycle-ledger.json`, `catalog/SYSTEM_MAP.md`, `catalog/database/ER_DIAGRAMS.md`, `catalog/FULL_PLATFORM_ARCHITECTURE.md`, `catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`, `llms.txt`, and `graph/viewer-bundle.js`.
4. Summarize which repositories changed, which `PROPOSED`/`APPROVED` contracts transitioned to `IMPLEMENTED`, and any `DRIFTED` contracts or gaps logged in `state/diffs/`.
````

---

## 10. Step 9: Interactive 5-Tab Architecture, Reader, OpenAPI, 4-Tier UI & Drift Viewer

Creates `bundle_viewer_data.py` and (when requested for visual exploration) `viewer.html` so you can visually explore both **As-Planned (`PROPOSED`/`APPROVED`)** and **As-Built (`IMPLEMENTED`/`DRIFTED`)** artifacts offline via `file://`.

### Prompt 9: Generate Offline Viewer Data Bundler & 5-Tab Portal
*(Click the copy button on the code block below and paste directly into Antigravity)*

````markdown
Verify `platform-knowledge-base/.agents/skills/kb-orchestrator/scripts/bundle_viewer_data.py` (invoked automatically at the end of `build_master_graph.py`) so that it bundles all generated artifacts into `platform-knowledge-base/graph/viewer-bundle.js` assigning `window.__KB_DATA__ = { ... }`:

- `systemGraph`: Full contents of `graph/system-graph.json` (including `requirements_trace`, `frontend_to_backend_lineage`, `frontend_4tier_catalog`, `openapi_catalog`, and `feature_lifecycle_ledger`).
- `markdownDocs`: Every `.md` file in `platform-knowledge-base/catalog/**`, `platform-knowledge-base/state/**`, `plan.md`, and `README.md` (including `catalog/inception/{prd,brd,analytics}/*.md`, `catalog/database/ER_DIAGRAMS.md`, `catalog/frontend/DESIGN.md`, `catalog/frontend/*.md`, `catalog/services/*.md`, `catalog/workflows/*.md`, `catalog/infrastructure/*.md`, `catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md`, and `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`), with parsed YAML frontmatter (`id`, `type`, `status`, `upstream_refs`, `downstream_services`, `last_verified`), TOC items, and raw Markdown body.
- `openapiSpecs`: Every OpenAPI 3.0 JSON specification in `catalog/openapi/*.openapi.json`.
- `sqlSchemas`: Every SQL schema file in `catalog/database/schemas/*.sql`.
- `diffPatches`: Every contract discrepancy & git diff file in `state/diffs/*.patch`.
- `sadQuestionnaire`: Full contents of `state/sad-questionnaire.json`.

Next, generate `platform-knowledge-base/viewer.html` (using Tailwind CSS or zero-dependency responsive CSS, Cytoscape.js, Mermaid.js, Marked.js, and Highlight.js) featuring 5 integrated pages:
1. **🕸️ Tab 1: Node-Driven Interactive System Graph Page (Main Page — Strictly Derived from `system-graph.json`):**
   - **Zero Hardcoded Archetypes or Placeholders:** Build the entire graph UI, taxonomy, filters, legends, presets, and inspector **directly from the project's actual `system-graph.json` `nodes[]` and `edges[]`** at runtime (never hardcode a fixed generic chain, fixed archetype dropdowns, or static placeholder inspector cards).
   - **Dynamic Schema Categorization (`node.type` & `node.layer`):**
     - Introspect `systemGraph.nodes` on load to discover every distinct `node.layer`, `node.type`, and `node.status` (plus distinct `edge.type` values from `systemGraph.edges`).
     - Generate **node type filter toggles** grouped under their discovered `node.layer` buckets, each displaying **live counts** (`visible / total`) that recalculate immediately as filters, presets, or search queries change.
     - Assign **Cytoscape.js colors and shapes dynamically** from the project's actual `node.type` and `node.layer` schema (deterministic palette & shape assignment per discovered type/layer so project-specific types like mobile repositories, Isar/Room collections, Step Functions, QA playbooks, or custom domain nodes render with distinct colors/shapes alongside standard layers, with lifecycle status border/badge accents for `PROPOSED`, `APPROVED`, `IMPLEMENTED`, `DRIFTED`, `DEPRECATED`, or custom statuses).
     - Generate **group presets dynamically** from the discovered `node.layer` schema (e.g., `All Nodes`, one preset button per actual `node.layer`, plus `Connected Subgraph` / multi-layer lineage presets derived from real edges) instead of fixed generic archetype presets.
   - **Real-Property Search & Multi-Hop Lineage Edge Highlighting:**
     - Drive search across **every real property and schema field** on each node (`id`, `label`, `type`, `layer`, `status`, `path`, `domain`, `owner_role`, `http_path`, `method`, and any project-specific custom fields on the node object), supporting live result counts and click-to-focus zoom.
     - Clicking any node traverses the actual `systemGraph.edges` to highlight its real **upstream predecessors**, **downstream impact path**, and **connecting edges** (with `edge.type` labels and toggleable `1-Hop Neighbours` vs. `Full Lineage` depth) while dimming unrelated elements.
   - **Schema-Driven Node Inspector & Connected Neighbours:**
     - Populate the Node Inspector dynamically from the selected node's **actual own properties and schema fields** (omitting absent fields rather than showing hardcoded `N/A` placeholders, rendering arrays/objects cleanly, and providing one-click jump links to the matching doc/OpenAPI/SQL tab when `path` or `id` resolves inside `window.__KB_DATA__`).
     - Display **Connected Neighbours** split into **Incoming (Upstream)** and **Outgoing (Downstream)** grouped by real `edge.type`, where clicking any neighbour selects and centers that node on the Cytoscape canvas.
2. **📖 Tab 2: Markdown Knowledge Reader Page:**
   - Categorized left sidebar covering *Root Docs (`README.md`, `plan.md`)*, *Inception Specs (PRDs, BRDs, Analytics)*, *Platform Architecture & SAD*, *Database ER Diagrams*, *Frontend 4-Tier & `DESIGN.md`*, *Microservices Catalog*, *Step Function Workflows*, *OpenAPI Guide*, and *Infrastructure (including `CONFIGURATION_MANAGEMENT_PLAN.md` & `DEPLOYMENT_SITE_SURVEY.md`)*.
   - Renders frontmatter lifecycle status pills (`PROPOSED`, `APPROVED`, `IMPLEMENTED`, `DRIFTED`), clickable `upstream_refs` / `downstream_services` chips, live Mermaid diagrams, syntax-highlighted code blocks, and a sticky right-hand **Table of Contents** scroll-spy.
3. **🔌 Tab 3: OpenAPI Specification Viewer Page:**
   - Interactive Swagger/OpenAPI studio with a microservice selector, endpoint search, lifecycle status badge per spec/operation, links to the handling **Backend Controller Module** and calling **Tier 2 Frontend Pages/Screens**, request/response JSON schema viewers, and inline contract drift warnings.
4. **🧩 Tab 4: 4-Tier Frontend & Design System (`DESIGN.md`) Explorer Page:**
   - **Sub-Tab A (4-Tier Traceability Tree):** Interactive drill-down (`Tier 1 Route -> Tier 2 Page/Screen -> Tier 3 Feature Component -> Tier 4 Shared Component`) + resolved backend API & controller module badges.
   - **Sub-Tab B (Tier 4 Atomic Design System & `DESIGN.md` Tokens):** Searchable gallery of Tier 4 reusable components/widgets (`@Input()`/`@Output()` or Flutter props) alongside the rendered `catalog/frontend/DESIGN.md` token specification.
5. **⚡ Tab 5: Step Functions, Database Schemas & Contract Drift Audit Page:**
   - **Sub-Tab A:** AWS Step Functions DAG visualizers & cron schedules (`catalog/workflows/*.md`).
   - **Sub-Tab B:** Canonical SQL DDL schema explorer (`catalog/database/schemas/*.sql`) & ER diagrams.
   - **Sub-Tab C:** Active `PROPOSED`/`APPROVED` vs. As-Built contract discrepancy & drift audit reports from `state/diffs/*.patch`.
````
