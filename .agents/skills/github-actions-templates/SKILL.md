---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: github-actions-templates
degrees_of_freedom: low
description: "Production-ready GitHub Actions workflow patterns for testing, building, and deploying applications."
risk: critical
source: community
date_added: "2026-02-27"
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Low Degree of Freedom (Strict / Deterministic)
- **Guidance**: Execute exact commands and deterministic checks. Do not improvise destructive operations, unparameterized migrations, or unverified deployments.

# GitHub Actions Workflow Patterns

## Table of Contents
  - [Execution Autonomy & Degrees of Freedom](#execution-autonomy-degrees-of-freedom)
- [When to Use](#when-to-use)
- [Inputs](#inputs)
- [Test Workflow](#test-workflow)
- [Matrix Builds](#matrix-builds)
- [Build and Publication](#build-and-publication)
- [Deployment](#deployment)
- [Verification](#verification)
- [Example](#example)
- [Limitations](#limitations)
- [Sources](#sources)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

## When to Use

Implement testing, matrix builds, artifact preparation or an explicitly authorized deployment workflow for an existing repository.

## Inputs

Inspect the repository's actual scripts, lockfile, supported runtimes, required check names and release policy. Read `resources/implementation-playbook.md` and `references/common-workflows.md` before choosing job boundaries.

## Test Workflow

This Node example assumes the target repository declares `npm test` and supports Node 22. Adapt the runtime and command to the actual project. The pinned action revisions are explicit review inputs; verify them before adopting or updating the template.

```yaml
name: Test
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@93cb6efe18208431cddfb8368fd83d5badbf9bfd
        with:
          persist-credentials: false
      - uses: actions/setup-node@a0853c24544627f65ddf259abe73b1d18a591444
        with:
          node-version: '22'
          cache: npm
      - run: npm ci
      - run: npm test
```

## Matrix Builds

Add a matrix only for versions and operating systems the project supports. Keep dependencies reproducible, identify failing combinations, and avoid hiding failures with blanket continue-on-error. Test required-check behavior when jobs are conditionally skipped.

## Build and Publication

Build an artifact from the tested commit and record its identity. Publication needs a separate trusted job with the minimum registry permission. Do not publish artifacts produced by arbitrary untrusted code in a privileged context; bind accepted artifacts to their exact source and producing workflow.

## Deployment

Use the project's protected release path. Identify the immutable artifact, destination, workload identity, rollout and rollback checks before adding deployment commands. A named GitHub environment does not configure reviewers automatically. Verify its actual protections. Do not label a placeholder echo command as a successful deployment.

## Verification

Exercise one passing change and one deliberate test failure on a topic branch. Confirm the failing check prevents downstream publication. Inspect tokens, runner isolation, caches and artifact boundaries. Keep production credentials absent from untrusted validation jobs.

## Example

A project needs Linux and Windows tests. Select its supported runtime, add the two runner combinations and confirm that either failure blocks the required result. Prepare publication separately; do not add registry credentials to the matrix.

## Limitations

This skill supplies patterns, not an installed deployment program. Repository policy, runner trust and environment settings must be inspected. Review every third-party action at its full commit SHA and treat logs and uploaded artifacts as possible data-exposure paths.

## Sources

- [GitHub secure workflow guidance](https://docs.github.com/en/actions/reference/security/secure-use)

## Self-Verification & Quality Checklist

Copy and tick this checklist during execution:

- [ ] **Idempotence & Safety**: Deployment scripts, Terraform modules, and container steps are idempotent and non-destructive.
- [ ] **Security Hardening**: No hardcoded credentials; multi-stage Dockerfiles use non-root users; least-privilege IAM enforced.
- [ ] **Pipeline Resilience**: CI/CD workflows handle failure scenarios, timeouts, and artifact caching efficiently.
- [ ] **Self-Feedback Review Loop**:
  1. *Draft*: Compose configuration, container definition, or CI/CD workflow.
  2. *Audit*: Lint configurations, validate Terraform syntax, and scan container images.
  3. *Refine*: Optimize build times, layer sizes, and add robust health-check probes.
  4. *Finalize*: Confirm end-to-end pipeline execution and deployment health.
