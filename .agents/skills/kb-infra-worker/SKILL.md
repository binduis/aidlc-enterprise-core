---
name: kb-infra-worker
description: Infrastructure, Multi-Environment Cloud Discovery & Site Survey Worker. Supports scanning existing IaC repositories OR live multi-environment cloud accounts (via read-only credentials) to bootstrap an infra repository and synthesize Configuration Management Plan (CMP) and Cloud Deployment Site Survey documentation in catalog/infrastructure/.
degrees_of_freedom: medium
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
---

# Infrastructure, Multi-Environment Cloud Discovery & Site Survey Worker (`kb-infra-worker`)

## Contents & Quick Index
1. [Purpose & Dual Discovery Modes](#1-purpose--dual-discovery-modes)
2. [Degrees of Freedom & Strict Security Guardrails](#2-degrees-of-freedom--strict-security-guardrails)
3. [Mode A: Existing Infrastructure Repository Scan](#3-mode-a-existing-infrastructure-repository-scan)
4. [Mode B: Live Multi-Environment Cloud Discovery (Read-Only Credentials -> Infra Repo)](#4-mode-b-live-multi-environment-cloud-discovery-read-only-credentials---infra-repo)
5. [Corporate Cloud Governance Docs: Configuration Management Plan & Deployment Site Survey](#5-corporate-cloud-governance-docs-configuration-management-plan--deployment-site-survey)
6. [Resumable Survey Interview Protocol (`state/infra-survey-questionnaire.json`)](#6-resumable-survey-interview-protocol-stateinfra-survey-questionnairejson)
7. [Self-Verification & Quality Checklist](#7-self-verification--quality-checklist)

---

## 1. Purpose & Dual Discovery Modes
The `kb-infra-worker` skill governs all cloud, container, networking, and deployment documentation in `catalog/infrastructure/`. It operates in two modes:
- **Mode A — Existing Infrastructure Repository Scan (`Prompt 5A`)**: Scans an existing `../<INFRA_REPO_NAME>` folder containing Terraform, Helm, Kubernetes/EKS/GKE, Serverless/SAM/CDK, and observability configurations.
- **Mode B — Live Multi-Environment Cloud Discovery (`Prompt 5B`)**: When no infrastructure repository exists (or when live environments have drifted from IaC), accepts **read-only cloud access keys / CLI profiles** across multiple environments (`dev`, `qa`, `staging`, `prod` on AWS, GCP, Azure, or Kubernetes), executes strictly read-only CLI inspection commands, **creates and populates a structured `../<INFRA_REPO_NAME>/` Git repository**, and synthesizes the full Knowledge Base infrastructure catalog.

---

## 2. Degrees of Freedom & Strict Security Guardrails
- **Degree of Freedom**: **MEDIUM**
- **Strict Read-Only Cloud Discovery**: When using user-supplied cloud credentials in Mode B, execute **ONLY read-only `describe-*`, `list-*`, `get-*`, or `show` CLI commands**. Never execute any mutating (`create`, `update`, `delete`, `apply`, `put`) cloud command.
- **Zero Secret Persistence (CRITICAL)**: **NEVER** write access keys, secret keys, session tokens, kubeconfig bearer tokens, or database passwords to `../<INFRA_REPO_NAME>/`, `catalog/infrastructure/`, `state/`, or Git history. Hold credentials strictly in ephemeral shell memory for the duration of the discovery run.
- **Non-Destructive Contract Protection**: Preserve `PROPOSED` or `APPROVED` infrastructure specs in `catalog/infrastructure/`; log environment or IaC drift to `state/diffs/<infra_repo>.patch`.

---

## 3. Mode A: Existing Infrastructure Repository Scan
1. Inspect `*.tf`, `*.tfvars`, `Chart.yaml`, `values*.yaml`, `kustomization.yaml`, `k8s/**`, `Dockerfile`, `docker-compose*`, `*.ksql`, `serverless.yml`, `template.yaml`, `prometheus*.yml`, and CI/CD workflows across environments.
2. Emit `graph/fragments/infra-topology.json` and the 4 technical topology files in `catalog/infrastructure/`:
   - `COMPUTE_AND_NETWORKING.md`
   - `WORKFLOWS_EVENTS_AND_STREAMING.md`
   - `DATA_STORAGE_AND_BACKUPS.md`
   - `OBSERVABILITY_STACK.md`
3. Synthesize and maintain the two corporate governance documents (`CONFIGURATION_MANAGEMENT_PLAN.md` and `DEPLOYMENT_SITE_SURVEY.md`) detailed in Section 5, and generate `catalog/MISSING_SERVICES_AUDIT.md`.

---

## 4. Mode B: Live Multi-Environment Cloud Discovery (Read-Only Credentials -> Infra Repo)
When the user provides read-only cloud credentials/profiles for environments (e.g., `dev`, `staging`, `prod`):
1. **Create/Update `../<INFRA_REPO_NAME>/`**:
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
2. **Query Each Environment Read-Only**:
   - **Networking & Ingress**: VPCs/VNets, Subnets, CIDRs, Route Tables, NAT/Transit Gateways, Peering, Security Groups, Route53/Cloud DNS, CloudFront/CDN, ALB/NLB/API Gateway, WAF, ACM/TLS certificates.
   - **Compute & Containers**: EKS/GKE/AKS clusters, Node Groups, Deployments, Services, HPA/Autoscaling, ECS clusters/tasks, Lambda/Cloud Functions, Step Functions.
   - **Data & Messaging**: RDS/Aurora/Cloud SQL, DynamoDB, ElastiCache/Redis, S3/GCS buckets, MSK/Kafka/SQS/SNS/EventBridge, Backup/Snapshot plans.
   - **Configuration & Observability**: SSM Parameter Store / Secrets Manager *names & metadata only*, ConfigMaps, CloudWatch/Prometheus/Splunk alarms.
3. Populate `../<INFRA_REPO_NAME>/` with sanitized IaC manifests and inventories, then run the full Mode A catalog and governance document generation.

---

## 5. Corporate Cloud Governance Docs: Configuration Management Plan & Deployment Site Survey
Just like `catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md`, the following two corporate infrastructure documents MUST be generated, reviewed by `lead-devops-reviewer`, and maintained continuously in `catalog/infrastructure/`:

### 5.1 `catalog/infrastructure/CONFIGURATION_MANAGEMENT_PLAN.md`
Must begin with standardized YAML frontmatter (`id: doc:configuration-management-plan`, `type: infra`, `status: IMPLEMENTED`) and `## Table of Contents`:
- **0. Document Control, Revisions & Approval Table**
- **1. Purpose, Scope & Configuration Baseline Governance**
- **2. Multi-Environment Promotion & Branching Strategy** (`dev -> qa -> staging -> prod` promotion gates, GitOps/Terraform workspaces)
- **3. Configuration Item (CI) Inventory & Cross-Environment Parameter Matrix** (Comparing `dev`, `staging`, and `prod` ConfigMaps, environment variables, and feature flags)
- **4. Secret Management, Encryption & Key Rotation Policy** (KMS, Secrets Manager/Vault paths & rotation schedules — zero plaintext values)
- **5. Container Artifact Registry, Immutable Tagging & Rollback Procedures**
- **6. Infrastructure Drift Detection, Audit Logging & Change Control Board (CCB) Workflow**

### 5.2 `catalog/infrastructure/DEPLOYMENT_SITE_SURVEY.md`
Must begin with standardized YAML frontmatter (`id: doc:deployment-site-survey`, `type: infra`, `status: IMPLEMENTED`) and `## Table of Contents`:
- **0. Document Control & Site Survey Sign-Off Table**
- **1. Executive Site Overview & Cloud Accounts / Projects Matrix** (Account IDs, Regions, Availability Zones across `dev`, `staging`, `prod`)
- **2. Network Topology, VPC/VNet Architecture & IP/CIDR Allocation Table** (Mermaid network diagram, Subnets, NAT/Transit Gateways, VPN/DirectConnect)
- **3. Ingress, DNS, CDN, WAF & TLS Certificate Inventory**
- **4. Compute & Container Cluster Sizing Matrix per Environment** (Instance types, vCPU/RAM requests & limits, min/max scaling bounds across `dev`, `staging`, `prod`)
- **5. Stateful Data Stores, Caching & Messaging Provisioning Matrix** (Engine versions, instance classes, storage IOPS, Multi-AZ, Read Replicas, RPO/RTO backup verification)
- **6. Identity, IAM Roles, Security Groups & Firewall Rule Matrix** (Least-privilege roles, OIDC workload identity, ingress/egress port tables)
- **7. External Third-Party Connectivity, Egress Allowlists & Site Readiness Checklist**

---

## 6. Resumable Survey Interview Protocol (`state/infra-survey-questionnaire.json`)
- Never guess physical site contacts, change-control board approvers, compliance audit dates, or offline disaster-recovery runbooks.
- Insert `> ⚠️ **[PENDING USER INPUT - ID: <INFRA-Q-ID>]**` placeholders into `CONFIGURATION_MANAGEMENT_PLAN.md` and `DEPLOYMENT_SITE_SURVEY.md`, persist them in `state/infra-survey-questionnaire.json`, and ask **at most 4 questions per turn** using **multiple-choice options (recommended first) plus an explicit custom input option**.

---

## 7. Self-Verification & Quality Checklist
```markdown
- [ ] Zero plaintext secrets, access keys, or tokens written to `../<INFRA_REPO_NAME>/`, `catalog/infrastructure/`, or `state/`.
- [ ] All cloud CLI commands executed in Mode B were strictly read-only (`describe`/`list`/`get`).
- [ ] `COMPUTE_AND_NETWORKING.md`, `WORKFLOWS_EVENTS_AND_STREAMING.md`, `DATA_STORAGE_AND_BACKUPS.md`, `OBSERVABILITY_STACK.md`, `CONFIGURATION_MANAGEMENT_PLAN.md`, and `DEPLOYMENT_SITE_SURVEY.md` generated with YAML frontmatter and `## Table of Contents`.
- [ ] `lead-devops-reviewer` audited the infrastructure documents and issued `STATUS: OK`.
- [ ] `graph/fragments/infra-topology.json` emitted with valid JSON.
```
