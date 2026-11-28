# Workspace Rule: QA Automation & Quality Assurance Standards

## Purpose
Enforce rigorous, deterministic QA test automation for Flutter Web, **Android / Mobile apps (native Kotlin & Flutter-Android)**, and API/backend integrations.

## Rules & Guidelines
1. **Viewport & Multi-Language Determinism**:
   - Always specify explicit viewport constraints in Flutter widget/web tests (e.g., `Size(1920, 1080)` for desktop web, `Size(360, 800)` for narrow mobile overflow checks, and `1.3x` text scale across all supported locales).
   - Clean up with `addTearDown(() => tester.view.resetPhysicalSize())`.
2. **Provider Isolation**:
   - Instantiate independent state providers / mock dependencies in tests to prevent background polling or uncontrolled network connections during test execution.
   - Always dispose with `addTearDown(() => provider.dispose())`.
3. **Async Settlement**:
   - Use `await tester.pumpAndSettle()` after tapping interactive buttons, navigating tabs, or mutating provider state.
4. **Interactive Visual & Screenshot QA (`<kb_root>/catalog/qa/`)**:
   - Automated unit/widget tests do NOT replace looking at real rendered screens. Maintain a project-level **Manual & Visual QA Playbook** (`<kb_root>/catalog/qa/QA-001-<project>-test-scenarios.md`, `type: qa`) covering interactive **Android Simulator/Emulator** and **Live Browser** navigation.
   - Capture and visually inspect **screenshots** across key screens, navigation paths, viewports, and supported languages to catch real-world overlaps, clipping, contrast issues, broken flows, or untranslated text.
   - For Android apps, run `aapt2`/`apksigner` checks on distributed release APKs, verify clean `adb logcat`, use predefined QA accounts where defined, end with disposable account teardown (e.g., **Suite Z / Delete Account**) so zero disposable test accounts remain, and clean temporary build caches.
5. **Execution Command**:
   - Tests must run cleanly via `flutter test` and targeted test runner scripts.
6. **Bug Discovery Protocol (Bug Report + Dev Prompt)**:
   - When a bug, failure, or regression is identified:
     - Formulate a clear, structured **Bug Report** (ID, Title, Severity, Steps to Reproduce, Expected vs Actual).
     - Formulate an actionable, self-contained **Developer Handover Prompt**.
     - **Knowledge Documentation Updates Only**: Only update specification documents (`FRS.md`, `README.md`, or `docs/brd/`) to enshrine requirements.
     - **Do NOT Scan or Tamper Code**: Strictly refrain from scanning, debugging, or modifying the application code; let the developer handle the implementation.
     - **Maximize Session Context**: Base the analysis primarily on conversation history, user screenshots, and runtime execution observations.
