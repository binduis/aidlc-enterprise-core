---
target_models: [claude-3-7-sonnet, claude-3-5-sonnet, claude-3-5-haiku, gemini-3.8-flash, gemini-3.5-flash]
name: code-review-guidelines
degrees_of_freedom: high
description: AI-assisted code review checklist for Go, Python, and Flutter
globs: ["*.go", "*.py", "*.dart"]
alwaysApply: true
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: High Degree of Freedom (Goal-Oriented / Heuristic)
- **Guidance**: Focus on qualitative outcomes, user objectives, and design principles. Adapt structure dynamically without rigid constraints.

# Code Review Guidelines

When asked to review code or before finalizing any implementation, run through this checklist systematically. **IMPORTANT:** This review applies *only* to the newly generated or updated code (the diff), not the surrounding untouched legacy code.


## Contents & Quick Index

- [1. JIRA / Requirement Alignment](#1-jira-requirement-alignment)
- [2. SonarQube / SonarLint (If Available)](#2-sonarqube-sonarlint-if-available)
- [3. Logging & Troubleshooting (Industry Standards)](#3-logging-troubleshooting-industry-standards)
- [4. Security](#4-security)
- [5. Performance](#5-performance)
- [6. Error Handling](#6-error-handling)
- [7. Code Quality](#7-code-quality)
- [8. Architecture & State Management](#8-architecture-state-management)
- [9. Language-Specific Patterns](#9-language-specific-patterns)
- [10. Accessibility (Flutter Web/Mobile)](#10-accessibility-flutter-webmobile)
- [11. Documentation](#11-documentation)
- [12. Change Impact & Technical Debt](#12-change-impact-technical-debt)
- [Review Output Format](#review-output-format)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## 1. JIRA / Requirement Alignment
- [ ] Implementation matches the ticket's acceptance criteria.
- [ ] All requirements from the JIRA ticket are addressed in the updated code.
- [ ] No scope creep beyond what the ticket specifies.
- [ ] Edge cases mentioned in the ticket are handled.

## 2. SonarQube / SonarLint (If Available)
*Note: If SonarQube or SonarLint is not configured or available in the current environment, skip this section entirely.*
- [ ] Zero **Blocker** or **Critical** SonarLint issues on the newly changed files.
- [ ] All **Major** issues in the diff are resolved (or justified with a comment if intentionally suppressed).
- [ ] No new security hotspots introduced in this PR/commit.
- [ ] Check the local IDE problems panel for real-time SonarLint findings.

## 3. Logging & Troubleshooting (Industry Standards)
- [ ] **Proper Log Modules:** No raw stdout/stderr prints (`print()`, `fmt.Println()`, standard `log` without levels) are used for operational logs. Dedicated logging utilities/packages are used instead.
  - **Go:** Utilizes structured logging via `slog` or an equivalent production-grade structured logger.
  - **Python:** Utilizes the standard `logging` module or a robust structured logging package.
  - **Flutter:** Uses the `logger` package or `developer.log()` to prevent pollution of release binaries.
- [ ] **Correct Log Levels Applied:**
  - **DEBUG:** Fine-grained, high-volume operational details used strictly for local debugging and troubleshooting environments.
  - **INFO:** High-level milestones or operational state changes (e.g., service starts, successful external calls, transaction completions).
  - **WARN:** Unexpected runtime events or degradation that do not halt execution but require attention (e.g., retrying an API call, fallback mechanism triggered).
  - **ERROR:** System faults, unhandled exceptions, or business logic failures that prevent a transaction/operation from completing.
- [ ] **Context & Correlation:** Logs include relevant context (e.g., Trace IDs, Request IDs, User IDs where secure) to enable seamless multi-service or full-stack troubleshooting.
- [ ] **No Multi-line String Dumps:** Large objects, stack traces, or payloads are formatted properly (e.g., serialized JSON fields) rather than multi-line raw dumps that break log aggregation patterns.

## 4. Security
- [ ] No hardcoded secrets, API keys, tokens, or passwords in the new code.
- [ ] **No Sensitive Data in Logs:** PII, credentials, session tokens, or financial records are never passed to loggers.
- [ ] **Go/Python (Backend):** User input is properly sanitized/validated before processing or database execution (preventing SQLi/XSS).
- [ ] **Go/Python (Backend):** Authentication/Authorization middleware or decorators are correctly applied to new endpoints.
- [ ] **Flutter (Client):** Secure storage is used for sensitive tokens; no direct `SharedPreferences` for secrets.

## 5. Performance
- [ ] **Go:** Goroutines are properly managed (no leaks); channels are closed appropriately; avoid unnecessary memory allocations in hot paths.
- [ ] **Python:** Avoid heavy computations in standard loops if vectorized operations or built-in itertools are more appropriate; manage generators efficiently.
- [ ] **Flutter:** `const` constructors are used wherever possible in the widget tree to prevent unnecessary rebuilds.
- [ ] **Flutter:** Heavy computations are moved off the main UI thread (using `Isolate` or `compute`).
- [ ] **Flutter:** Controllers (Text, Scroll, Animation) and Streams are properly disposed of in `dispose()` to prevent memory leaks.
- [ ] **Flutter:** `ListView.builder` or `gridDelegate` is used for long lists instead of rendering all children at once.

## 6. Error Handling
- [ ] **Go:** Idiomatic error checking (`if err != nil`); errors are meaningfully wrapped (e.g., `fmt.Errorf`) before bubbling up; avoid silently swallowing errors.
- [ ] **Python:** `try/except` blocks target specific exceptions (no bare `except:` clauses); errors are logged with stack traces where appropriate using `logger.exception()`.
- [ ] **Flutter:** Asynchronous errors (Futures/Streams) are caught; user-facing error states are handled gracefully via UI (e.g., Snackbars, error widgets).
- [ ] Loading states are shown during async operations, and empty states (no data) are accounted for.

## 7. Code Quality
- [ ] No commented-out dead code left behind in the diff.
- [ ] Debugging statements or temporary trace prints are entirely removed before commit.
- [ ] **Go:** Follows standard `gofmt` styling; uses empty interfaces (`interface{}`) only when strictly necessary.
- [ ] **Python:** Follows PEP 8 guidelines; utilizes type hints for function signatures.
- [ ] **Flutter/Dart:** Follows Dart analyzer guidelines; avoids `dynamic` types in favor of strong typing.
- [ ] DRY principle: No duplicated logic in the new code that should be extracted to a shared utility.

## 8. Architecture & State Management
- [ ] Separation of concerns: UI/Presentation layers do not contain complex business logic or direct database/network calls.
- [ ] **Go (Microservices):** Adheres to defined architectural patterns (e.g., Handlers -> Services -> Repositories).
- [ ] **Python:** Modular functions and clear entry points; scripts are structured cleanly (e.g., `if __name__ == "__main__":`).
- [ ] **Flutter:** Adheres to the chosen state management solution (e.g., Provider, Riverpod, BLoC); business logic is decoupled from the UI.
- [ ] Network calls and API integrations are centralized in dedicated repository/service classes.

## 9. Language-Specific Patterns
- [ ] **Go:** Proper use of `context.Context` for timeouts/cancellations; `defer` is used for resource cleanup.
- [ ] **Python:** Effective use of context managers (`with` statements) for file/network I/O; list comprehensions used where readable.
- [ ] **Flutter:** Widget tree is reasonably flattened; large widgets are broken down into smaller, composable components.

## 10. Accessibility (Flutter Web/Mobile)
- [ ] Interactive elements (buttons, icons) have appropriate `Semantics` labels for screen readers.
- [ ] Color contrast is sufficient, and color is not the *only* indicator of a critical state.
- [ ] Touch targets on mobile are adequately sized (minimum 48x48 logical pixels).

## 11. Documentation
- [ ] Public methods and complex logic in the diff have clear comments explaining the "why", not just the "what".
- [ ] **Go:** Uses Godoc-style comments for exported functions/types.
- [ ] **Python:** Uses standard docstrings (`"""`) for new modules, classes, and functions.
- [ ] **Flutter:** Uses Dart doc comments (`///`) for public classes and widget properties.

## 12. Change Impact & Technical Debt
- [ ] Changes do not break existing API contracts or downstream consumers.
- [ ] No new `TODO` or `FIXME` comments without a corresponding JIRA ticket reference.
- [ ] Dependency directions remain logical (e.g., Feature module depends on Shared module, not vice versa).

---

## Review Output Format

When performing a review, provide findings in this structure based *only* on the new or modified code:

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
