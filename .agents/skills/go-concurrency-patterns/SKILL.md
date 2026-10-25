---
target_models: [claude-3-7-sonnet, claude-3-5-sonnet, claude-3-5-haiku, gemini-3.8-flash, gemini-3.5-flash]
name: go-concurrency-patterns
degrees_of_freedom: medium
description: "Master Go concurrency with goroutines, channels, sync primitives, and context. Use when building concurrent Go applications, implementing worker pools, or debugging race conditions."
risk: safe
source: community
date_added: "2026-02-27"
---
# Go Concurrency Patterns

Production patterns for Go concurrency including goroutines, channels, synchronization primitives, and context management.

## Use this skill when

- Building concurrent Go applications
- Implementing worker pools and pipelines
- Managing goroutine lifecycles
- Using channels for communication
- Debugging race conditions
- Implementing graceful shutdown

## Do not use this skill when

- The task is unrelated to go concurrency patterns
- You need a different domain or tool outside this scope

## Instructions

### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Medium Degree of Freedom (Pattern-Guided)
- **Guidance**: Adhere to architectural patterns, interfaces, and conventions while adapting implementation logic to domain needs.


- Clarify goals, constraints, and required inputs.
- Apply relevant best practices and validate outcomes.
- Provide actionable steps and verification.
- If detailed examples are required, open `resources/implementation-playbook.md`.

## Resources

- `resources/implementation-playbook.md` for detailed patterns and examples.

## Limitations
- Use this skill only when the task clearly matches the scope described above.
- Do not treat the output as a substitute for environment-specific validation, testing, or expert review.
- Stop and ask for clarification if required inputs, permissions, safety boundaries, or success criteria are missing.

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
