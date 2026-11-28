---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: github-repo-manager
degrees_of_freedom: low
description: A skill for the AI assistant to manage GitHub repositories, handle code commits, govern branching strategies for Code Reviews (CRs), and enforce user consent protocols.
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Low Degree of Freedom (Strict / Deterministic)
- **Guidance**: Execute exact commands and deterministic checks. Do not improvise destructive operations, unparameterized migrations, or unverified deployments.

# GitHub Repository Manager

## Table of Contents
  - [Execution Autonomy & Degrees of Freedom](#execution-autonomy-degrees-of-freedom)
- [1. User Consent Protocol](#1-user-consent-protocol)
- [2. Command Line Usage](#2-command-line-usage)
  - [Standard Commands](#standard-commands)
- [3. Branching Strategy for Code Reviews (CRs)](#3-branching-strategy-for-code-reviews-crs)
- [4. Commit Message Guidelines](#4-commit-message-guidelines)
- [5. File Management & Clean Commits](#5-file-management-clean-commits)
- [6. Typical Workflow Summary](#6-typical-workflow-summary)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

This skill defines the standard operating procedures for managing version control using Git and GitHub. When executing tasks related to repository creation, branching, or committing, you MUST adhere to these guidelines.

## 1. User Consent Protocol
Before executing any commands that modify state (local or remote), you must seek user confirmation.

*   **Repository Creation:** Always ask for confirmation before running `gh repo create` or creating a remote repository through the browser. All repositories created must be marked as private by default unless the user explicitly requests a public repository. Example: "I am ready to create a private repository named `<repo-name>`. Should I proceed?"
*   **Committing & Pushing:** After staging files, ask the user to review the commit message and confirm the push. Ensure the user is aware of exactly which files are staged to prevent accidentally committing keys or unwanted generated files. Example: "I have staged the following files and prepared the commit message: '<message>'. Shall I commit and push to branch `<branch>`?"
*   **PR Generation:** Ask the user before opening a Pull Request.

## 2. Command Line Usage
Prefer using the command prompt (terminal) with native `git` and `gh` (GitHub CLI) commands for all operations. If the user's environment lacks these tools, use IDE Git integrations or browser subagents as fallbacks, but explicitly inform the user.

### Standard Commands
*   **Init:** `git init`
*   **Add:** `git add <files>` or `git add .`
*   **Commit:** `git commit -m "<message>"`
*   **Push:** `git push -u origin <branch-name>`
*   **Create Repo (CLI):** `gh repo create <repo-name> --private --source=. --remote=origin --push`

## 3. Branching Strategy for Code Reviews (CRs)
Use a feature-branch workflow to structure changes and facilitate code reviews.

1.  **Main Branch:** The `main` (or `master`) branch is protected and reflects production-ready code.
2.  **Feature Branches:** Create a new branch for every feature, bugfix, or task.
    *   **Naming Convention:** `<type>/<short-description>`
    *   **Types:** `feature`, `bugfix`, `hotfix`, `documentation`, `chore`, `refactor`
    *   **Example:** `feature/add-login-module`, `bugfix/fix-header-alignment`
3.  **Command:** `git checkout -b <branch-name>`
4.  **Pull Requests:** Once work is pushed to the feature branch, open a Pull Request against the `main` branch to initiate the Code Review process.

## 4. Commit Message Guidelines
Follow the Conventional Commits specification to maintain a readable and semantic history.

**Format:**
```
<type>(<optional scope>): <description>

[optional body]
```

**Types:**
*   `feat`: A new feature (corresponds to a MINOR version bump).
*   `fix`: A bug fix (corresponds to a PATCH version bump).
*   `docs`: Documentation only changes.
*   `style`: Changes that do not affect the meaning of the code (white-space, formatting, etc).
*   `refactor`: A code change that neither fixes a bug nor adds a feature.
*   `perf`: A code change that improves performance.
*   `test`: Adding missing tests or correcting existing tests.
*   `chore`: Changes to the build process or auxiliary tools and libraries.

**Examples:**
*   `feat(auth): implement JWT authentication`
*   `fix(ui): resolve button overlapping issue on mobile`
*   `docs(readme): add setup instructions for database`

## 5. File Management & Clean Commits
To maintain repository hygiene and security, strictly enforce the following rules:

1.  **Never Commit Unwanted Files:** Never commit temporary files, auto-generated build artifacts, logs, or sensitive information such as API keys, secrets, or passwords.
2.  **Generate .gitignore:** Before committing any changes in a new repository (or if one doesn't exist), you MUST generate a `.gitignore` file appropriate for the project's language and framework.
3.  **No Temp Files During Commit:** During the commit process itself, do not create any temporary files or scripts to execute the commit. Use standard git parameters instead.

## 6. Typical Workflow Summary
1.  Discuss changes with the user, and ask if the user needs to maintain a new branch.
2.  Generate or update `.gitignore` as needed.
3.  Create and switch to a feature branch depending on user input: `git checkout -b feature/xyz`
4.  Make code changes.
5.  Stage files: `git add .`
5.  Propose the commit message and get **user consent** to commit and push.
6.  Commit: `git commit -m "feat(xyz): <message>"`
7.  Push: `git push -u origin feature/xyz`
8.  Get **user consent** to open a PR.
9.  Open PR: `gh pr create --title "..." --body "..."`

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
