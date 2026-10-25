---
target_models: [claude-3-7-sonnet, claude-3-5-sonnet, claude-3-5-haiku, gemini-3.8-flash, gemini-3.5-flash]
name: go-microservice-coding-standards
degrees_of_freedom: medium
description: Go coding standards for cloud-native microservices
globs: json?chameleon, **/*.go, **/proto/**/*.proto, **/migrations/*.sql
alwaysApply: false
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Medium Degree of Freedom (Pattern-Guided)
- **Guidance**: Adhere to architectural patterns, interfaces, and conventions while adapting implementation logic to domain needs.

# Go Microservice Coding Standards


## Contents & Quick Index

- [Project Architecture & Directory Layout](#project-architecture-directory-layout)
- [Data Access Layer (DAL) Segregation](#data-access-layer-dal-segregation)
- [Service-to-Service Communication (gRPC)](#service-to-service-communication-grpc)
- [Database Migrations & DDL Management](#database-migrations-ddl-management)
- [Logging Standards](#logging-standards)
- [Go Language & Concurrency Best Practices](#go-language-concurrency-best-practices)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## Project Architecture & Directory Layout

Follow the standard Go Project Layout (`golang-standards/project-layout`) to separate api definitions, core business logic, and infrastructure components.

```text
├── cmd/
│   └── server/            # Application entry point (main.go)
├── internal/
│   ├── config/            # Configuration loading and parsing
│   ├── domain/            # Business entities and repository interfaces (Pure Go)
│   ├── service/           # Business logic implementation (Use Cases)
│   ├── repository/        # Data Access Layer implementations (SQL, NoSQL, Cloud-specific)
│   └── transport/
│       ├── grpc/          # gRPC handlers and server setup
│       └── http/          # Health checks and metrics endpoints
├── migrations/            # SQL database migration files (DDL)
├── proto/                 # Protocol Buffer definitions
└── pkg/                   # Shared utilities eligible for external import

```

---

## Data Access Layer (DAL) Segregation

To ensure portability across different Database Engines or Cloud Service Providers (CSPs), the business logic must remain decoupled from specific infrastructure implementations.

### 1. Interface-Driven Core

Define data boundaries inside the `internal/domain/` layer using explicit, narrow interfaces. The business service interacts solely with these interfaces.

```go
package domain

import "context"

type Item struct {
	ID        string
	Name      string
	TenantID  string
}

// ItemRepository defines the boundary. It knows nothing about SQL, Mongo, or AWS DynamoDB.
type ItemRepository interface {
	GetByID(ctx context.Context, tenantID, id string) (*Item, error)
	Store(ctx context.Context, item *Item) error
}

```

### 2. Infrastructure Isolation

Implement the interface within the `internal/repository/` directory. If the underlying data store or CSP changes, write a new implementation matching the interface without modifying business logic.

* **Database Queries:** Use **sqlc** or **Ent** to generate type-safe database operations. Avoid raw un-vetted strings or bloated ORMs that abstract away performance tuning.
* **Factory Injection:** Inject the concrete repository into the service constructor using dependency injection.

```go
package repository

import (
	"context"
	"database/sql"
	"domain-path/internal/domain"
)

type sqlItemRepository struct {
	db *sql.DB
}

func NewSQLItemRepository(db *sql.DB) domain.ItemRepository {
	return &sqlItemRepository{db: db}
}

func (r *sqlItemRepository) GetByID(ctx context.Context, tenantID, id string) (*domain.Item, error) {
	// Implementation specifics (e.g., Postgres, MySQL, Spanner) go here
	return nil, nil
}

```

---

## Service-to-Service Communication (gRPC)

Use gRPC as the primary transport layer for synchronous internal service-to-service communication to enforce strict type contracts and leverage HTTP/2 performance benefits.

### 1. Protobuf Management

* Keep proto definitions versioned and compiled using **Buf** (`buf.build`).
* Follow backward-compatibility guidelines: never modify field tags, and avoid changing existing field types.
* Generate code explicitly into dedicated transport directories.

### 2. Connection Lifecycle & Resilience

* **Connection Pooling:** Maintain long-lived gRPC connections via a managed client pool. Do not open and close connections per request.
* **Interceptors:** Mandate the use of unary and streaming interceptors for:
* **Context Propagation:** Extracting and forwarding correlation IDs, tracing headers (OpenTelemetry), and tenant context.
* **Deadlines:** Always set explicit client timeouts using `context.WithTimeout`.
* **Retries & Backoff:** Use exponential backoff configurations for transient network failures.



```go
conn, err := grpc.DialContext(ctx, target,
	grpc.WithTransportCredentials(insecure.NewCredentials()),
	grpc.WithUnaryInterceptor(grpc_retry.UnaryClientInterceptor(
		grpc_retry.WithMax(3),
		grpc_retry.WithBackoff(grpc_retry.BackoffExponential(100*time.Millisecond)),
	)),
)

```

---

## Database Migrations & DDL Management

Every service must remain the single source of truth for its own database schema. The database DDL must be checked into source control and executed automatically during service lifecycle events.

### 1. Migration File Standards

* Store migrations as raw, forward (`up.sql`) and backward (`down.sql`) plain SQL files in the `/migrations` folder.
* Use sequential timestamp prefixes for filenames to prevent merge conflicts: `YYYYMMDDHHMMSS_changeset_name.up.sql`.

### 2. Execution Strategy

* Integrate a migration utility (such as **golang-migrate** or **Pressly Goose**) directly inside the application startup process.
* Run schema migrations **before** initializing network listeners (HTTP/gRPC servers).
* Fail the application startup immediately if a migration step encounters an error.

```go
package main

import (
	"embed"
	"github.com/pressly/goose/v3"
)

//go:embed migrations/*.sql
var embedMigrations embed.FS

func runMigrations(db *sql.DB) error {
	goose.SetBaseFS(embedMigrations)
	if err := goose.SetDialect("postgres"); err != nil {
		return err
	}
	return goose.Up(db, "migrations")
}

```

---

## Logging Standards

Logs must be treated as structured event streams optimized for modern observability platforms (e.g., OpenSearch, OpenTelemetry).

### 1. Structured Logging Engine

* Use **`uber-go/zap`** or the native **`slog`** package introduced in Go 1.21.
* **Format:** Output raw JSON strings to standard output (`os.Stdout`). Avoid text formatting or writing logs directly to local filesystem files.

### 2. Context & Tracing Key Insertion

Never emit unstructured, disconnected strings. Every log entry must propagate core contextual dimensions retrieved from the active request context:

| Field Name | Type | Description |
| --- | --- | --- |
| `level` | String | Log level: `DEBUG`, `INFO`, `WARN`, `ERROR`, `FATAL` |
| `ts` | Float/String | ISO 8601 or Epoch timestamp |
| `trace_id` | String | OpenTelemetry Trace ID for cross-service tracking |
| `tenant_id` | String | Distinct identifier for multi-tenant isolation validation |
| `component` | String | Package or layer identifier (e.g., `repository`, `transport`) |

### 3. Log Level Application Guidelines

* **INFO:** High-level operational events (e.g., service boot, state transitions). Avoid putting this inside high-throughput loops or data paths.
* **WARN:** Non-breaking anomalies that do not stop execution flows but warrant inspection (e.g., cache misses, database retries).
* **ERROR:** Actionable runtime faults impacting request execution. **Rule:** Log the error at the boundary where it is definitively handled. Do not log an error and return it simultaneously up the stack.

```go
// Correct pattern: Handle and log at the outer boundary, or add context and bubble up.
if err != nil {
    logger.Error("failed to process transaction",
        slog.String("trace_id", traceID),
        slog.String("tenant_id", tenantID),
        slog.Any("error", err),
    )
    return fmt.Errorf("transaction processing failed: %w", err) 
}

```

---

## Go Language & Concurrency Best Practices

### 1. Concurrency Control & Go Routines

* **Goroutine Lifecycle:** Never spawn a goroutine via the `go` keyword without explicitly knowing how and when it terminates. Avoid leaking goroutines.
* **Context Passing:** Always pass `context.Context` as the first argument to functions containing blocking I/O network operations. Honor `ctx.Done()` signals to abort long-running computational steps or network loops.
* **Channels vs Mutexes:** Use channels for data orchestration and workflow routing; use `sync.RWMutex` to guard shared inside-memory data states.

### 2. Explicit Error Management

* Avoid using generic or opaque errors. Build structured sentinel error types or error structs.
* Wrap errors sequentially using `%w` when bubbles move up execution layers to retain underlying call contexts.
* Inspect wrapped errors cleanly using `errors.Is` and `errors.As`.

```go
if errors.Is(err, sql.ErrNoRows) {
    return fmt.Errorf("%w: %w", domain.ErrNotFound, err)
}

```

### 3. Memory Performance & Allocation Padding

* Pre-allocate slices and maps whenever the final item capacity is calculable at runtime initialization to bypass allocation loops (`make([]T, 0, capacity)`).
* Avoid using pointers inside short-lived loop assignments to reduce Go runtime garbage collection scan cycles. Pass values directly when objects are small (under 64 bytes).

## Self-Verification & Quality Checklist

Copy and tick this checklist during execution:

- [ ] **Specification Conformance**: Implementation strictly fulfills the API contract, schemas, and acceptance criteria.
- [ ] **TDD / Test Coverage**: Table-driven unit tests written and passing; error and edge cases validated.
- [ ] **Idiomatic Standards**: Clean error handling (no ignored errors), context propagation, memory safety, and structured logging.
- [ ] **Self-Feedback Review Loop**:
  1. *Draft*: Implement failing unit tests and domain logic.
  2. *Audit*: Execute tests (go test ./...), inspect memory/concurrency safety, and run linters.
  3. *Refine*: Fix regressions, eliminate unnecessary allocations, and format code.
  4. *Finalize*: Verify green test execution and conventional commit formatting.

### Environment Pre-flight & Dependency Check
Verify Go toolchain before executing build checks:
``bash
go version
go mod verify
``
