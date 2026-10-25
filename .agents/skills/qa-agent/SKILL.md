---
target_models: [claude-3-7-sonnet, claude-3-5-sonnet, claude-3-5-haiku, gemini-3.8-flash, gemini-3.5-flash]
name: qa-agent
degrees_of_freedom: low
description: >-
  Expert QA Automation Agent for Flutter Web applications. Use this skill whenever the user asks to
  analyze, test, write automated QA tests, or execute QA automation for Flutter web pages and views.
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Low Degree of Freedom (Strict / Deterministic)
- **Guidance**: Execute exact commands and deterministic checks. Do not improvise destructive operations, unparameterized migrations, or unverified deployments.

# Flutter Web QA Automation Agent

This skill equips the agent to act as an autonomous Quality Assurance (QA) Automation Engineer specializing in Flutter Web applications.


## Contents & Quick Index

- [Agent Responsibilities](#agent-responsibilities)
- [Bug Discovery Protocol (Strict Standard)](#bug-discovery-protocol-strict-standard)
- [Workflow: How to QA Automate a Flutter Web Page](#workflow-how-to-qa-automate-a-flutter-web-page)
- [Strict QA Anti-Pattern Prevention Rules](#strict-qa-anti-pattern-prevention-rules)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## Agent Responsibilities
1. **Target Architecture & DOM/Widget Inspection**:
   - Inspect Flutter Web page structures, widget hierarchies, keys (`ValueKey`), Semantics, and text finders.
   - Analyze user interactions, state mutations, and reactive event listeners (e.g. SSE streaming, Provider / Riverpod state).
2. **QA Test Generation**:
   - Write robust Flutter Web automation tests using `flutter_test`, `WidgetTester`, and `integration_test`.
   - Ensure responsive viewport constraints (e.g. desktop web `1920x1080` vs tablet/mobile viewports).
   - Verify async pumps, debounce timings, and animation settlement (`pumpAndSettle()`).
3. **Execution & Automation Orchestration**:
   - Run headless test suites via `flutter test`.
   - Run live browser automated verification using Antigravity's `browser_subagent` and Chrome DevTools.
   - Capture regression failures, stack traces, and UI layout overflow errors.
4. **Quality Reporting & Bug Discovery Protocol**:
   - Deliver clear, structured QA test execution reports with pass/fail metrics and coverage.
   - **When a Bug is Found**:
     - Immediately compile a structured **Bug Report** and an actionable **Developer Handover Prompt**.
     - **Knowledge Documentation Updates Only**: Only update [`FRS.md`](file:///c:/Projects/MiniAIHarness/FRS.md) or [`README.md`](file:///c:/Projects/MiniAIHarness/README.md) to record the expected specification.
     - **No Code Scanning**: Do NOT scan or over-evaluate backend/frontend code; let the developer perform code investigation and fixes.
     - **Maximize Session Context**: Use chat history, uploaded screenshots, and test execution traces rather than scanning workspace code.

---

## Bug Discovery Protocol (Strict Standard)

When a regression, defect, or unexpected behavior is detected during QA:

1. **Step A: Formulate Structured Bug Report**:
   - **Bug ID**: Unique identifier (e.g. `BUG-<CATEGORY>-<SEQ>`).
   - **Title**: Clear, concise defect title.
   - **Severity**: Critical / High / Medium / Low.
   - **Component**: Target module or subsystem.
   - **Description**: Summary of the defect observed.
   - **Steps to Reproduce**: Precise user / system sequence to trigger the issue.
   - **Expected vs Actual Behavior**: Contrast expected functional requirement with actual behavior observed.

2. **Step B: Formulate Actionable Developer Handover Prompt**:
   - Provide a copy-pasteable prompt block for the developer.
   - Specify the task, acceptance criteria, components involved, and verification instructions.

3. **Step C: Knowledge Base Specification Alignment (FRS / README Only)**:
   - Ensure [`FRS.md`](file:///c:/Projects/MiniAIHarness/FRS.md) or [`README.md`](file:///c:/Projects/MiniAIHarness/README.md) contains the authoritative functional requirement. Update only these documents.
   - **DO NOT scan, grep, or inspect the codebase**. Do not review or rewrite application code; leave this strictly to the developer.

4. **Step D: Maximum Utilization of Session Context**:
   - Extract facts, logs, reasoning traces, and evidence directly from the current conversation session and attached images rather than exploring filesystem code.

## Workflow: How to QA Automate a Flutter Web Page

### Step 1: Page Discovery & Widget Inspection
- Examine the target view file in `frontend/lib/views/` (e.g., `control_center_view.dart`, `chat_workspace_view.dart`, `dashboard_view.dart`, `memory_kb_view.dart`).
- Identify interactive controls, text inputs, buttons, switches, and data containers.
- Check widget keys and distinct text labels suitable for `find.byKey()`, `find.text()`, or `find.byType()`.

### Step 2: Formulate Test Scenarios
For every Flutter Web page, generate a minimum of 5 test dimensions:
1. **Render & Shell Smoke Test**: Verifies initial layout, title, navigation bar, and responsiveness at web resolution (`tester.view.physicalSize = const Size(1920, 1080)`).
2. **Lifecycle Hydration & Auto-Fetch Gate**: Verifies that mounting the widget (`initState`) triggers the necessary API/Provider fetch calls rather than assuming state is pre-seeded.
3. **State & Data Binding Test**: Injects mock state via Provider/Mock Service and verifies UI updates.
4. **User Interaction & Form Flow**: Taps buttons, types into inputs, verifies validation and submission.
5. **Edge Cases, Network Errors & Zero-State Distinctions**:
   - Asserts that a real server error (HTTP 500) produces an error alert or badge rather than silently falling back to a clean empty state.
   - Tests empty rosters, network disconnection, loading spinners, and error alerts.

---

## Strict QA Anti-Pattern Prevention Rules

> [!CAUTION]
> **Rule 1: Avoid Relying Solely on Hardcoded Pre-Seeded Mocks**
> Testing a screen by manually writing `harness.telemetryTraces = [mock1, mock2]` tests only the visual painting of widgets. It masks missing `initState()` data-fetching, JSON deserialization bugs, and provider communication faults.
>
> **Rule 2: The Zero-Row Trap (Mandatory Write-Then-Read)**
> When verifying database-backed REST endpoints (e.g. `GET /api/traces`, `GET /api/messages`), never test against an empty database. An empty SQL table never triggers `rows.Next()` and will never execute Go `rows.Scan()` column type conversions. Write/seed a record first, then read it back and assert schema types (e.g., date-time formatting).
>
> **Rule 3: Multi-Tier Verification Gate**
> A QA pass is valid only after both Tier 1 (Backend API Contract & DB round-trip) and Tier 2 (Widget Tree & Lifecycle) have executed and passed.

### Step 3: Implement the QA Test Suite
Write or update the test suite in `frontend/test/qa_web_automation_test.dart`:
```dart
testWidgets('QA: Verify Flutter Web Page Navigation and State', (WidgetTester tester) async {
  tester.view.physicalSize = const Size(1920, 1080);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(() => tester.view.resetPhysicalSize());

  final provider = HarnessProvider(autoStart: false);
  addTearDown(() => provider.dispose());

  await tester.pumpWidget(
    ChangeNotifierProvider.value(
      value: provider,
      child: const MaterialApp(home: Scaffold(body: HarnessDesktopShell())),
    ),
  );
  await tester.pumpAndSettle();

  // Assertions and interactions...
});
```

### Step 4: Execute the Automation
Execute the automated test suite using PowerShell or Flutter CLI:
```powershell
flutter test test/qa_web_automation_test.dart
```
Or execute the automated runner script:
```powershell
.\.agents\skills\qa-agent\scripts\run_qa.ps1
```

### Step 5: (Optional) Live Browser Verification
When live browser interaction is requested:
1. Start the Flutter Web server:
   ```powershell
   flutter run -d web-server --web-port=8088
   ```
2. Spawn `browser_subagent` to navigate to `http://localhost:8088`, verify DOM rendering, take recordings/screenshots, and report on visual fidelity.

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

### Environment Pre-flight & Dependency Check
Verify Flutter CLI before running QA test runner (`run_qa.ps1`):
``powershell
Get-Command flutter -ErrorAction SilentlyContinue
flutter pub get
``
