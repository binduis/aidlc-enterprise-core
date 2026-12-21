---
name: kb-sad-generator
description: Corporate Software Architecture Document (SAD) & Resumable 4-Question Interview Skill. Synthesizes the Corporate SAD in catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md (Sections 0-5 including all 32 ordered Cross-Cutting Concerns 3.5.1-3.5.32) by combining automated Knowledge Base facts (~70%) with a stateful, resumable 4-question human interview (~30%) persisted in state/sad-questionnaire.json.
degrees_of_freedom: medium
target_models: [gemini-4-neon, claude-opus-5-5, claude-sonnet-5-5]
---

# Corporate SAD & Resumable Interview Generator (`kb-sad-generator`)

## Contents & Quick Index
1. [Purpose & Hybrid 70/30 Synthesis Model](#1-purpose--hybrid-7030-synthesis-model)
2. [Degrees of Freedom & Anti-Hallucination Guardrails](#2-degrees-of-freedom--anti-hallucination-guardrails)
3. [Resumable State File (`state/sad-questionnaire.json`)](#3-resumable-state-file-statesad-questionnairejson)
4. [4-Question Max Batch Interview Protocol](#4-4-question-max-batch-interview-protocol)
5. [Ordered Corporate SAD Template (`catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`)](#5-ordered-corporate-sad-template-catalogsoftware_architecture_documentmd)
6. [Self-Verification & Quality Checklist](#6-self-verification--quality-checklist)

---

## 1. Purpose & Hybrid 70/30 Synthesis Model
A production Corporate Software Architecture Document (`catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`) requires two distinct classes of inputs:
- **~70% Automated System Facts**: Extracted directly from `graph/system-graph.json`, `catalog/services/*.md`, `catalog/frontend/*.md`, `catalog/database/schemas/*.sql`, `catalog/openapi/*.json`, and `catalog/infrastructure/*.md`.
- **~30% Human / Business & Operational Context**: Executive goals, compliance regimes (SOC2, HIPAA, PCI-DSS, GDPR), SLA/RTO/RPO targets, IP ownership rights, and FinOps cost constraints that **cannot** be inferred from source code alone.

---

## 2. Degrees of Freedom & Anti-Hallucination Guardrails
- **Degree of Freedom**: **MEDIUM**
- **Strict Anti-Hallucination Rule**: **NEVER** guess or fabricate compliance certifications, SLA percentages, RTO/RPO numbers, IP ownership classifications, budget ceilings, or disaster recovery topologies. If a human context question in `state/sad-questionnaire.json` has `status: "UNANSWERED"`, render an explicit `> ⚠️ **[PENDING USER INPUT - ID: <Q-ID>]** _<Question summary>_` callout in `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`.

---

## 3. Resumable State File (`state/sad-questionnaire.json`)
Initialize or load `state/sad-questionnaire.json` before drafting `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`:

```json
{
  "version": "10.1.0",
  "overall_status": "IN_PROGRESS",
  "last_updated": "2026-11-08T00:00:00Z",
  "questions": [
    {
      "id": "SAD-Q1",
      "section": "2. Architectural Goals and Constraints (2.2 Availability & 3.5.8 Compliance)",
      "question": "What are the target Availability SLA (e.g. 99.95%), p95 latency ceiling, RTO, RPO, and regulatory compliance frameworks (SOC2, GDPR, HIPAA, PCI-DSS)?",
      "status": "UNANSWERED",
      "answer": null
    },
    {
      "id": "SAD-Q2",
      "section": "3.3 Infrastructure Bill of Materials & 3.5.7 Capacity Forecast",
      "question": "What are the expected peak concurrent users, request throughput (RPS), and 12-month data volume growth projections?",
      "status": "UNANSWERED",
      "answer": null
    },
    {
      "id": "SAD-Q3",
      "section": "0.2 Approval Table & 3.5.23 Reusability IP Ownership",
      "question": "What is the <COMPANY SHORT NAME> and IP ownership classification for internal shared components and libraries?",
      "status": "UNANSWERED",
      "answer": null
    },
    {
      "id": "SAD-Q4",
      "section": "5. Architectural Key Decisions & FinOps Constraints",
      "question": "What are the monthly cloud infrastructure budget guardrails and third-party commercial licensing constraints?",
      "status": "UNANSWERED",
      "answer": null
    }
  ]
}
```

---

## 4. 4-Question Max Batch Interview Protocol
1. Read `state/sad-questionnaire.json`. Filter for questions where `status == "UNANSWERED"`.
2. Present **at most 4 unanswered questions per turn** to the user as **multiple-choice options (recommended first) plus an explicit custom input option**, clearly explaining they can pick/type an answer, `"skip <Q-ID>"` to defer, or `"stop for now"`.
3. Persist every user response immediately into `state/sad-questionnaire.json` (`ANSWERED` or `SKIPPED_FOR_LATER`), replace the corresponding placeholder in `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`, and refresh the `## Table of Contents`.

---

## 5. Ordered Corporate SAD Template (`catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`)
Always generate `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` with YAML frontmatter, `## Table of Contents`, and this exact ordered section hierarchy:
- **0. Document Control, Revisions & Approval Tables**
  - **0.1 Document Revisions Table**
  - **0.2 `<COMPANY SHORT NAME>` Document Approval Table**
- **1. Introduction** (`1.1 Purpose`, `1.2 Scope`, `1.3 Definitions, Acronyms and Abbreviations`, `1.4 References Table`, `1.5 Overview`)
- **2. Architectural Goals and Constraints** (`2.1 Security Goals & Constraints`, `2.2 Availability & Resilience Targets`, `2.3 Performance & Latency Budgets`, `2.4 Internationalization (i18n) & Localization (l10n)`, `2.5 Other Business, Regulatory & Operational Constraints`)
- **3. Architectural Representation**
  - **3.1 Logical View** (`3.1.1 Integration Points`, `3.1.2 Interface Definitions` linked to `catalog/openapi/*.openapi.json`)
  - **3.2 Deployment View** (linked to `catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md`)
  - **3.3 Infrastructure Bill of Materials (BoM)**
  - **3.4 Data View** (linked to `catalog/database/ER_DIAGRAMS.md`)
  - **3.5 Cross-Cutting Concerns (All 32 Ordered Subsections: `3.5.1` – `3.5.32`)**:
    `3.5.1 Error and Exception Handling`, `3.5.2 Logging`, `3.5.3 Auditability and Control`, `3.5.4 Availability`, `3.5.5 Backup`, `3.5.6 Accessibility`, `3.5.7 Capacity (Current and Forecast)`, `3.5.8 Compliance`, `3.5.9 Configuration Management` (linked to `catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md`), `3.5.10 Data Integrity`, `3.5.11 Data Retention`, `3.5.12 Data Privacy (a. Data-Oriented, b. Process-Oriented)`, `3.5.13 Deployment`, `3.5.14 Disaster Recovery`, `3.5.15 Fault Tolerance`, `3.5.16 Internationalization and Localization`, `3.5.17 Interoperability`, `3.5.18 Modifiability`, `3.5.19 Performance / Response Time`, `3.5.20 Platform Compatibility`, `3.5.21 Portability`, `3.5.22 Reliability (MTBF/MTTF)`, `3.5.23 Reusability` (with Tier 4 Shared Atomic Frontend Components & shared backend libraries IP table), `3.5.24 Robustness`, `3.5.25 Scalability`, `3.5.26 Security (Cyber and Physical)`, `3.5.27 Testability`, `3.5.28 Throughput`, `3.5.29 Usability (Human Factors)`, `3.5.30 Volume`, `3.5.31 Version Control`, `3.5.32 System Upgrades & Migrations`
- **3.5 Cross-Cutting Concerns** (`3.5.1`–`3.5.32`) above, followed immediately by:
  - **3.6 Implementation & Low-Level Design Contracts** *(Developer handoff contracts; mark any non-applicable subsection explicitly as `N/A`)*:
    - **3.6.1 Core Sequence Flows & Entity State Machines** (Mermaid `sequenceDiagram` covering happy path + failure/rollback/compensation, and `stateDiagram-v2` showing allowed & illegal state transitions)
    - **3.6.2 Async Events, Queues & Scheduled Jobs** (`Event/Topic | Producer | Consumer | Payload Schema Ref | Partition/Idempotency Key | Retry & DLQ Policy`)
    - **3.6.3 Canonical Error Code & Retryability Catalog** (`Error Code | HTTP/Domain Status | Retryable (Y/N) | Client/UI Handling`)
    - **3.6.4 Authorization (RBAC) & Data-Isolation Matrix** (`Endpoint / Screen / Action | Allowed Roles | Ownership / Tenant / UID Partition Rule`)
    - **3.6.5 Concurrency, Idempotency, Caching & Migration Strategy** (Idempotency keys, optimistic/pessimistic locking, cache key/TTL/invalidation triggers, and zero-downtime expand-contract DB migration + rollback steps)
    - **3.6.6 Runtime Config, Feature Flags, Secrets & External API Resilience** (Env vars, tenant feature-flag keys, secret names [never values], and verified external API timeouts, retries & circuit breakers)
- **4. Technology Selection and Technical Stack** (`4.1 Protocol Selection & Specification`, `4.2 Third-Party Tools & Licenses Table`)
- **5. Architectural Key Decisions, 9-Pattern Matrix Evaluation & Tradeoffs**

---

## 6. Self-Verification & Quality Checklist
```markdown
- [ ] `state/sad-questionnaire.json` initialized/updated before writing `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`.
- [ ] At most 4 unanswered questions asked in a single user turn.
- [ ] Zero hallucinated SLA, RTO/RPO, compliance, or budget figures; unanswered items marked `PENDING USER INPUT`.
- [ ] `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md` contains YAML frontmatter, `## Table of Contents`, Sections 0–5, all 32 ordered Cross-Cutting Concerns (`3.5.1`–`3.5.32`), and all 6 Implementation & Low-Level Design Contracts (`3.6.1`–`3.6.6`, with explicit `N/A` where non-applicable).
```
