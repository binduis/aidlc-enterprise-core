---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: tool-android-qa-release
category: tool-adapter
adapter_type: mobile-qa-tool
degrees_of_freedom: low
description: Pluggable Android Live Emulator QA & 6-Step Post-Change Verification Adapter. Orchestrates code+doc co-updates, conditional codegen, static lint, full tests (incl. multi-language 360px & privacy gates), APK aapt2/apksigner inspection, live emulator QA against project QA docs & predefined accounts, Suite Z disposable-account teardown, and host cache cleanup.
---

# Tool Adapter: Android Live QA & Post-Change Release Loop (`tool-android-qa-release`)

## Contents & Quick Index
1. [Adapter Contract & Config Hydration (`qa_and_release`)](#1-adapter-contract--config-hydration-qa_and_release)
2. [The Mandatory 6-Step Post-Change Verification Loop](#2-the-mandatory-6-step-post-change-verification-loop)
3. [Live Emulator Operations, ADB & Troubleshooting Playbook](#3-live-emulator-operations-adb--troubleshooting-playbook)
4. [Shared QA Accounts vs. Mandatory Disposable Account Teardown (Suite Z)](#4-shared-qa-accounts-vs-mandatory-disposable-account-teardown-suite-z)
5. [Multi-Language Live UI Verification Protocol](#5-multi-language-live-ui-verification-protocol)
6. [Disk & Cache Cleanup Rules](#6-disk--cache-cleanup-rules)
7. [Self-Verification & Quality Checklist](#7-self-verification--quality-checklist)

---

## 1. Adapter Contract & Config Hydration (`qa_and_release`)
This pluggable tool adapter isolates Android SDK / `adb` / `emulator` / `aapt2` / `apksigner` / Device Hub QA workflows from core domain personas.

Before executing, read `<kb_root>/state/project-config.json` -> **`qa_and_release`**:
- `codegen_triggers`: Map of file patterns to codegen commands (e.g., Isar/Freezed -> `dart run build_runner build --delete-conflicting-outputs`; `.arb` -> `flutter gen-l10n`).
- `static_analysis_cmd`: e.g., `flutter analyze` or `./gradlew lint` (strict **0 errors / 0 warnings**).
- `test_suite_cmd`: e.g., `flutter test` (use `-j 1` / `--concurrency=1` on memory-constrained hosts).
- `required_test_categories`: e.g., `["unit", "widget", "multi_language_layout", "privacy_gates"]`.
- `mobile_release`: `application_id`, `build_debug_cmd`, `build_release_cmd`, `distribution_dir` (optional), `inspect_tools: ["aapt2", "apksigner"]`, `semver_policy`.
- `live_qa`: `emulator_avd` (e.g., `Pixel_9_Pro`), `qa_plan_doc` (e.g., `docs/catalog/qa/QA-001-*.md`), `predefined_qa_accounts_section`, `disposable_account_teardown` (e.g., `Suite Z (Delete Account)`), `cleanup_temp_caches: true`.

---

## 2. The Mandatory 6-Step Post-Change Verification Loop
Execute these 6 steps sequentially after **every feature, Change Request, or post-QA bug fix**:

1. **Step 1 — Apply Code & Docs Together**:
   - Update Dart/Kotlin code together with affected BRD, FRS, QA scenario docs (`qa_plan_doc`), and `catalog/` specs.
2. **Step 2 — Regenerate Generated Code (When Needed)**:
   - If any Isar/Freezed/Riverpod/JSON model changed -> `dart run build_runner build --delete-conflicting-outputs`.
   - If any `.arb` localization string changed -> `flutter gen-l10n`.
3. **Step 3 — Static Code & Lint Check**:
   - Run `flutter analyze` (and/or `./gradlew lint`) and confirm **0 errors / 0 warnings**.
4. **Step 4 — Automated Test Suite**:
   - Run `flutter test` covering unit logic, widget/UI behavior, **multi-language narrow-screen layout checks**, and **privacy/anti-backup gates** -> confirm **100% pass**.
5. **Step 5 — Build & Inspect APK**:
   - Compile the target APK (`flutter build apk ...`; bump Semantic Version + `versionCode` for release builds).
   - When distributing, verify `package`, `versionCode`, `launchable-activity`, `debuggable`, `allowBackup`, and signatures via `aapt2` and `apksigner` (`skills/android-build-release-packaging`).
6. **Step 6 — Live Emulator QA & Cleanup**:
   - Install the built APK (use the **exact release APK** when verifying a distribution build!) on the configured emulator AVD (e.g., `Pixel_9_Pro`).
   - Verify the fix + affected scenarios from the project-level QA document (`qa_plan_doc`), using predefined shared QA accounts where appropriate.
   - **Fix Loop**: If ANY defect, UI overlap, or `logcat` exception is found, fix it and **repeat Steps 1–5** before re-verifying live.
   - **Mandatory Teardown**: If any new disposable QA accounts were created during testing, run **Suite Z (Delete Account)** and verify `0` disposable accounts remain in Firebase Auth / backend DB.
   - **Host Cleanup**: Stop background emulator cleanly and remove temporary build caches (`build/app/intermediates`, AVD `snapshots/` — never AVD system images) to keep host disk space healthy.

---

## 3. Live Emulator Operations, ADB & Troubleshooting Playbook
- **Verify Launcher Intent Resolution (Catches Missing App-Drawer Icon Bugs)**:
  ```powershell
  adb shell cmd package resolve-activity -c android.intent.category.LAUNCHER <application_id>
  adb shell monkey -p <application_id> -c android.intent.category.LAUNCHER 1
  ```
- **Verify Clean Startup Logs (Catches R8 / `ClassNotFoundException` Crashes)**:
  ```powershell
  adb logcat -d -s AndroidRuntime:E flutter:E | Select-Object -Last 60
  ```
- **Deterministic UI Automation**:
  - Disable emulator animation scales before dumping UI trees (`settings put global window_animation_scale 0`, `transition_animation_scale 0`, `animator_duration_scale 0`).
  - Dismiss transient cold-boot `"System UI isn't responding"` dialogs before asserting failure.
- **Emulator `/data` Out-of-Space (`INSTALL_FAILED_INSUFFICIENT_STORAGE`)**:
  - Uninstall legacy/old package IDs (`adb uninstall <old_pkg>`), run `adb shell pm trim-caches 512M`, and re-install.
- **Visible vs. Background Emulator Sessions**:
  - Agent terminal runs execute in an isolated background desktop session; when the user asks to interact visually on Windows, stop any headless agent-launched emulator so the AVD lock is released and provide exact PowerShell launch commands (or suggest the **Android Device Hub** pane).

---

## 4. Shared QA Accounts vs. Mandatory Disposable Account Teardown (Suite Z)
- **Predefined Shared QA Accounts**: Use permanent shared persona accounts documented in the project's `qa_plan_doc` (with `kDebugMode`-only auto-seeded data) to test rich multi-month dashboards, charts, and role/goal variations without polluting Auth.
- **Disposable QA Accounts**: Whenever testing Sign-Up, Onboarding, Consent, or Account Deletion flows with a newly created account:
  - Always end the QA run with **Suite Z (Delete Account)** (offline abort guard + online re-authentication permanent deletion).
  - Verify via Auth/backend lookup that **0 disposable test accounts** (and 0 orphaned consent/profile documents) remain.

---

## 5. Multi-Language Live UI Verification Protocol
When localization strings or layout-sensitive screens change:
1. Switch through every supported language in-app (e.g., via Settings or Onboarding language selector) on the emulator.
2. Capture screenshots + UI hierarchy dumps on key screens (Sign Up, Home, Log, Reports/Insights, Settings, Profile).
3. Inspect visually for:
   - Text clipping, overlapping buttons/labels, or RenderFlex overflow stripes
   - Hardcoded untranslated English labels leaking into non-English locales
   - Semantic accuracy and Unicode rendering (including exported PDFs/reports).

---

## 6. Disk & Cache Cleanup Rules
- Always pass `-Recurse` when cleaning nested scratch directories in PowerShell (`Remove-Item -Recurse -Force`) to avoid hanging on interactive confirmation prompts.
- Safe to delete after copying verified APK: `build/app/intermediates`, stale debug APKs, and `<AVD>.avd/snapshots/`.
- **NEVER delete**: AVD system images (`.img`, `.qcow2`), `android/key.properties`, `*.jks`, or verified distribution APKs.

---

## 7. Self-Verification & Quality Checklist
```markdown
- [ ] All 6 Post-Change Verification steps completed (and repeated Steps 1-5 after every QA bug fix).
- [ ] Launcher resolution (`resolve-activity`) and clean `adb logcat` verified on the exact built APK.
- [ ] Affected scenarios from project `qa_plan_doc` verified live (including multi-language screenshots where applicable).
- [ ] Disposable QA accounts deleted via Suite Z (0 leftover accounts verified in Auth/backend).
- [ ] Background emulator stopped and temporary build intermediates / AVD snapshots cleaned safely.
```
