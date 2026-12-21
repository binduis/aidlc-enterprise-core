---
name: kb-asyncapi-worker
description: Verifies and documents asynchronous messaging (Kafka, pub/sub, RabbitMQ, SQS/SNS, NATS), consumer group IDs, payload schemas, and AsyncAPI 3.0.0 contracts directly from live source code and deployment ConfigMaps — with full 40-character commit-hash tracking for incremental messaging-only diff scans.
degrees_of_freedom: low
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
---

# AsyncAPI 3.0.0 & Event-Mesh Verification Worker (`kb-asyncapi-worker`)

## Table of Contents
1. [Purpose, Role & Scope](#1-purpose-role--scope)
2. [Core Principles (Non-Negotiable)](#2-core-principles-non-negotiable)
3. [Script Suite](#3-script-suite)
4. [Execution Workflow](#4-execution-workflow)
5. [Polyglot Messaging & ConfigMap Conventions](#5-polyglot-messaging--configmap-conventions)
   - [Go Messaging Libraries & Shared Modules](#go-messaging-libraries--shared-modules)
   - [Java (Spring Kafka & Spring Cloud Stream)](#java-spring-kafka--spring-cloud-stream)
   - [Node.js / Python / .NET Messaging](#nodejs--python--net-messaging)
   - [Kubernetes ConfigMaps & Broker Parity](#kubernetes-configmaps--broker-parity)
6. [Cross-Service Contract Drift Checklist](#6-cross-service-contract-drift-checklist)
7. [Commit-Hash Tracking & Shared-Library Invalidation](#7-commit-hash-tracking--shared-library-invalidation)
8. [Self-Verification & Validation Checklist](#8-self-verification--validation-checklist)

---

## 1. Purpose, Role & Scope
This skill owns **asynchronous event-mesh documentation** (companion to [`kb-openapi-worker`](../kb-openapi-worker/SKILL.md), which owns synchronous REST/OpenAPI 3.0.3):
- `catalog/services/<repo>.md` (`publishes`, `subscribes`, `kafka_last_commit`, `## Asynchronous Events`)
- `graph/fragments/<repo>.json` (`publishes_events`, `subscribes_events`, `commit_sha`, `databases[].type` / `databases[].entities`)
- `catalog/asyncapi/<platform>-event-mesh.asyncapi.json` (AsyncAPI `3.0.0` spec + `info.x-service-commits`)
- `catalog/asyncapi/schemas/*.schema.json` (Draft `2020-12` JSON Schemas + `x-source-commit`)
- `catalog/asyncapi/README.md` (contract drift register & commit baseline)
- `state/asyncapi-ledger.json` (40-character commit SHA baseline for incremental messaging-only diffs, including optional `shared_libraries` and `infra_repos`)

---

## 2. Core Principles (Non-Negotiable)
1. **Read-Only on Original Repositories**: Never modify any application, microservice, shared-library, or infrastructure repository. Verify cleanliness with `git status --porcelain`.
2. **Source Code & Resolved Config Are the Only Truth**: Never trust stale documentation, comments, or unused topic constants as active publishers/consumers. Verify actual executable call sites (producer send calls, listener/subscriber registrations) and resolved config/ConfigMap keys.
   - **Exclude tuning/numeric keys** (e.g., `concurrency`, `max-attempts`, `retries`, `timeout`, `batch-size`) from topic lists.
   - **Mark runtime-only dynamic topics as unresolved** instead of guessing or fabricating literal names.
3. **Full 40-Character Commit & Branch Tracking**: Always record live `git rev-parse HEAD` AND live branch (`git rev-parse --abbrev-ref HEAD`, `"DETACHED"` if detached) in:
   - `state/asyncapi-ledger.json` (`last_commit`, `branch`)
   - `catalog/services/<repo>.md` (`kafka_last_commit`, `source_branch`)
   - `catalog/asyncapi/*.asyncapi.json` (`info.x-service-commits`, `info.x-service-branches`)
   - `catalog/asyncapi/schemas/*.schema.json` (`x-source-commit`)
   - Scanners refuse to overwrite the ledger baseline on `BRANCH_MISMATCH` unless `--allow-branch-switch` is explicitly passed.
4. **Never Guess Placeholders or Missing Constants**: If a `${...}` property or external library constant is absent from the service repo and tracked infrastructure/shared-library repos, document it explicitly as unresolved/external instead of fabricating a literal topic name.
5. **Preserve Non-Async Sections**: When updating `catalog/services/<repo>.md`, **NEVER** overwrite HTTP contracts, DB tables, or OpenAPI links managed by `kb-openapi-worker` / `kb-service-worker`.
6. **Non-Destructive Contract Protection**: Do not delete `PROPOSED` or `APPROVED` AsyncAPI channels/schemas when code has not yet implemented them; log gaps to `state/diffs/<repo>.patch`.

---

## 3. Script Suite
All scripts in `scripts/` use **100% Python 3 standard library** (zero external dependencies):

| Script | Responsibility |
| :--- | :--- |
| `scripts/scan_asyncapi_changes.py` | Compares live 40-char `git rev-parse HEAD` across all tracked repositories (services + optional `shared_libraries` / `infra_repos` configured in `state/asyncapi-ledger.json` or `state/project-config.json`). For changed repos, runs `git diff --name-only <last_commit>..HEAD` and filters strictly to messaging/config files (`.go`, `.java`, `.ts`, `.js`, `.py`, `.cs`, `application*.yml/yaml/properties`, `config.properties`, `*configmap*.yaml`, `go.mod`, `pom.xml`, `build.gradle*`, `package.json`, `pyproject.toml`, `kube-config/**/*.yaml`, `helm/**/*.yaml`, `k8s/**/*.yaml`). Supports `--init-ledger`, `--repo <name>`, and `--show-diff`. |
| `scripts/validate_asyncapi.py` | Validates `catalog/asyncapi/*.asyncapi.json` (`asyncapi: "3.0.0"`), all Draft `2020-12` JSON Schemas in `catalog/asyncapi/schemas/*.schema.json`, internal/external `$ref` resolution, `kafka_last_commit` frontmatter presence across service docs, and 40-character SHA parity against `state/asyncapi-ledger.json`. |

---

## 4. Execution Workflow
```powershell
# 1. Incremental messaging-only change scan (compares live HEAD vs state/asyncapi-ledger.json)
python .agents/skills/kb-asyncapi-worker/scripts/scan_asyncapi_changes.py --kb-root .

# 2. Show filtered messaging-relevant git diffs for one changed service
python .agents/skills/kb-asyncapi-worker/scripts/scan_asyncapi_changes.py --kb-root . --repo <service_name> --show-diff

# 3. Validate AsyncAPI 3.0.0 spec(s), JSON Schemas, $refs, and 40-char commit sync
python .agents/skills/kb-asyncapi-worker/scripts/validate_asyncapi.py --kb-root .

# 4. After updating & verifying docs/schemas/fragments, refresh ledger & rebuild master graph
python .agents/skills/kb-asyncapi-worker/scripts/scan_asyncapi_changes.py --kb-root . --init-ledger
python .agents/skills/kb-orchestrator/scripts/build_master_graph.py --kb-root .
```

---

## 5. Polyglot Messaging & ConfigMap Conventions

### Go Messaging Libraries & Shared Modules
- Check whether the messaging wrapper passes raw topic strings directly to the broker or prepends a prefix (`prefix + "_"`) from config; document exact **effective** topic names and tier suffixes (`_2`, `_3`, retry/DLQ suffixes).
- Record the **exact computed consumer `group.id`** (e.g., `topic + "::" + service` or `subject + "::" + queue`), not just the service name.
- Verify where broker credentials/config are read from (config file vs. OS env vars vs. ConfigMap mount).
- Inspect transitive shared-library imports for hidden topics (failover, audit, or singleton cache-invalidation subscriptions), and flag `go.mod` version drift vs. any local shared-library checkout.

### Java (Spring Kafka & Spring Cloud Stream)
- Resolve `${...}` placeholders and SpEL expressions (e.g., `#{__listener.topicName}`) against `application*.{yml,yaml,properties}`, in-repo manifests, and tracked infrastructure ConfigMaps.
- Record exact consumer `groupId`, partition key, and whether custom `KafkaConfig` beans hardcode `ProducerFactory` settings (`acks`, `enable.idempotence`, `retries`, `compression.type`) overriding properties files.
- Check manual acknowledgment (`ack.acknowledge()`) placement relative to `@Async` or in-memory executors/schedulers.

### Node.js / Python / .NET Messaging
- Verify active producers/consumers (KafkaJS, BullMQ, RabbitMQ/amqplib, Celery, aiokafka, confluent-kafka, MassTransit, EventBridge/SQS SDKs), dead-letter queues, retry/backoff configs, and graceful shutdown hooks.

### Kubernetes ConfigMaps & Broker Parity
- Compare checked-in infrastructure repo ConfigMaps, in-repo staging/dev manifests, and production broker specs (flagging protocol drift such as `PLAINTEXT` vs. `SASL_SSL`, mismatched broker clusters/regions, or missing required messaging keys).

---

## 6. Cross-Service Contract Drift Checklist
For every changed or audited topic, compare **producer serialization** vs. **consumer deserialization**:
1. Required fields checked by the consumer that may be omitted by one or more producers.
2. Missing serialization tags (e.g., Go structs missing `json` tags producing PascalCase wire keys instead of camelCase/snake_case).
3. Mismatched or swapped field annotations (e.g., Java `@JsonProperty`, Python Pydantic aliases, TS DTO keys).
4. Swallowed handler errors (returning `nil`/no-op so retry/DLQ policies never trigger) and unclosed `SIGTERM` consumers.
5. Canonical `databases[]` keys in `graph/fragments/<repo>.json`: use **`"type"`** and **`"entities"`** (never invent conflicting ad-hoc keys).

---

## 7. Commit-Hash Tracking & Shared-Library Invalidation
- `state/asyncapi-ledger.json` is the single baseline of 40-character live commit SHAs across all tracked services, `shared_libraries`, and `infra_repos`.
- **Ripple Invalidation Rule**: If any tracked shared messaging library or infrastructure/ConfigMap repo moves its `HEAD`, re-verify affected messaging conventions or ConfigMap overrides across dependent services — **even if an individual service's own `HEAD` did not move**.

---

## 8. Self-Verification & Validation Checklist
```markdown
- [ ] Source, shared-library, and infra repositories remained strictly read-only (`git status --porcelain` empty).
- [ ] Every documented topic is proven from active call sites + resolved configs (zero unused constants, zero numeric tuning keys, dynamic topics marked unresolved).
- [ ] `validate_asyncapi.py` passed with 0 errors (`asyncapi: "3.0.0"`, valid Draft 2020-12 schemas, valid `$ref`s, 40-char SHA parity).
- [ ] `kafka_last_commit`, `source_branch` in `catalog/services/<repo>.md`, `info.x-service-commits` / `info.x-service-branches`, `x-source-commit`, and `state/asyncapi-ledger.json` all match live 40-char `HEAD` SHAs and tracked branch.
- [ ] Non-async HTTP/OpenAPI/DB sections in `catalog/services/<repo>.md` were preserved intact.
- [ ] `graph/fragments/<repo>.json` updated with `publishes_events`, `subscribes_events`, `commit_sha`, and canonical `databases[].type` / `databases[].entities`.
```
