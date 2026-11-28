---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: e2e-testing-patterns
degrees_of_freedom: low
description: "Build reliable, fast, and maintainable end-to-end test suites that provide confidence to ship code quickly and catch regressions before users do."
risk: safe
source: community
date_added: "2026-02-27"
---
# E2E Testing Patterns

## Table of Contents
- [Use this skill when](#use-this-skill-when)
- [Do not use this skill when](#do-not-use-this-skill-when)
- [Instructions](#instructions)
  - [Execution Autonomy & Degrees of Freedom](#execution-autonomy-degrees-of-freedom)
- [Safety](#safety)
- [Resources](#resources)
- [Worked example](#worked-example)
- [Inputs and prerequisites](#inputs-and-prerequisites)
- [Limitations](#limitations)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

Build reliable, fast, and maintainable end-to-end test suites that provide confidence to ship code quickly and catch regressions before users do.

## Use this skill when

- Implementing end-to-end test automation
- Debugging flaky or unreliable tests
- Testing critical user workflows
- Setting up CI/CD test pipelines
- Testing across multiple browsers
- Validating accessibility requirements
- Testing responsive designs
- Establishing E2E testing standards

## Do not use this skill when

- You only need unit or integration tests
- The environment cannot support stable UI automation
- You cannot provision safe test accounts or data

## Instructions

### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Low Degree of Freedom (Strict / Deterministic)
- **Guidance**: Execute exact commands and deterministic checks. Do not improvise destructive operations, unparameterized migrations, or unverified deployments.


1. Identify critical user journeys and success criteria.
2. Build stable selectors and test data strategies.
3. Implement isolated tests with observable assertions and tracing; diagnose retries rather than counting a retry as an ordinary pass.
4. Run in CI with parallelization and artifact capture.

## Safety

- Avoid running destructive tests against production.
- Use dedicated test data and scrub sensitive output.

## Resources

- `resources/implementation-playbook.md` for detailed E2E patterns and templates.

## Worked example

Input: invalid login sometimes appears successful because the test reads the error before rendering finishes. Use a dedicated fixture account and assert `await expect(page.getByRole('alert')).toContainText('Invalid credentials')`. Run the test without retries and confirm the dashboard remains inaccessible. Expected: the failure state is observed reliably; a delayed error cannot silently pass.

## Inputs and prerequisites

An authorized test URL, isolated accounts/data, the installed browser runner and known success/failure states. The playbook uses project-specific routes and adapters; install only the dependencies your existing suite needs.

## Limitations

- A mocked backend or payment provider proves only the mocked boundary; retain separate real integration checks.
- Automated accessibility scans miss interaction and assistive-technology problems.
- Retries, larger timeouts and updated snapshots can hide regressions; preserve first-failure evidence.
- Browser tooling cannot validate a locked or unavailable interactive environment. Report that gap and continue independent tests.

## Self-Verification & Quality Checklist

Copy and tick this checklist during execution:

- [ ] **Test Determinism**: Explicit viewport constraints, provider isolation, and clean tear-down fixtures established.
- [ ] **Coverage & Assertions**: Verified happy path, edge cases, negative flows, and UI accessibility selectors.
- [ ] **Bug Discovery Protocol**: In the event of failure, generated structured Bug Report + Dev Handover Prompt without modifying app code.
- [ ] **Self-Feedback Review Loop**:
  1. *Draft*: Author automated test suite against acceptance criteria.
  2. *Audit*: Execute test suite in headless mode; verify absence of flaky timeouts or race conditions.
  3. *Refine*: Harden assertions, tune settlement delays, and verify clean tear-downs.
  4. *Finalize*: Compile pass/fail verification report.
