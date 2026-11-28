# Workspace Rule: Universal Semantic Versioning (`MAJOR.MINOR.PATCH`)

## Table of Contents
- [Purpose](#purpose)
- [Core SemVer Rules (All Development Stacks)](#core-semver-rules-all-development-stacks)
- [Where Versions Live Per Stack](#where-versions-live-per-stack)
- [Verification & Reviewer Gate](#verification--reviewer-gate)

---

## Purpose
Ensure every build, service release, frontend package, mobile APK/AAB, OpenAPI contract, and container/Helm release accurately reflects the scope of changes using strict **Semantic Versioning (`MAJOR.MINOR.PATCH`)** across Backend, Frontend, Android/Mobile, and DevOps agents.

## Core SemVer Rules (All Development Stacks)
1. **Bug Fixes (`PATCH`)**:
   - Whenever releasing or building a change containing one or more bug fixes (without new features), increment the **PATCH** version (`MAJOR.MINOR.(PATCH + 1)`).
   - For mobile/APK builds (`pubspec.yaml` / `build.gradle.kts`), also increment the monotonic build number (`+BUILD` / `versionCode`).
2. **New Features / Change Requests (`MINOR`)**:
   - Whenever releasing or building a new backward-compatible feature or Change Request (with or without accompanying bug fixes), increment the **MINOR** version and reset patch to `0` (`MAJOR.(MINOR + 1).0`), plus increment `+BUILD` / `versionCode` for mobile.
3. **Breaking / Major Changes (`MAJOR`)**:
   - Whenever a change breaks backward compatibility (API schema break, DB contract break, major architecture/UX overhaul) and warrants incrementing **`MAJOR`** (`(MAJOR + 1).0.0`), **explicitly ask for the user's confirmation** before bumping `MAJOR` and building/tagging.
4. **Never Reuse Build Numbers or Release Tags**:
   - Never overwrite an existing release tag or ship a mobile build with an unchanged/lower `versionCode` (which causes `INSTALL_FAILED_VERSION_DOWNGRADE` on Android).

## Where Versions Live Per Stack
| Stack / Agent | Version Artifacts to Update |
| :--- | :--- |
| **Android / Flutter (`android-developer`)** | `pubspec.yaml` (`version: X.Y.Z+N`) or `android/app/build.gradle.kts` (`versionName` + `versionCode`), plus versioned release APK/AAB filenames if configured |
| **Frontend Web (`frontend-developer`)** | `package.json` (`"version": "X.Y.Z"`) or `pubspec.yaml`, plus `catalog/frontend/` release notes |
| **Backend Microservices (`backend-developer`)** | OpenAPI `info.version` (`catalog/openapi/<service>.openapi.json`), service version constant/manifest (`pyproject.toml`, `package.json`, `pom.xml`, `build.gradle*`, or Go release tag `vX.Y.Z`) |
| **DevOps / Releases (`devops-engineer`)** | Immutable container image tags (`vX.Y.Z`), Helm `Chart.yaml` (`version` & `appVersion`), and Git release tags (`vX.Y.Z`) |

## Verification & Reviewer Gate
Every paired Lead Reviewer (`lead-android-reviewer`, `lead-frontend-reviewer`, `lead-backend-reviewer`, `lead-devops-reviewer`) MUST verify that:
- The version bump matches the change scope (`PATCH` fix / `MINOR` feature / user-confirmed `MAJOR`).
- Build/version numbers incremented cleanly and release artifacts/tags match.
