---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: android-development-standards
category: mobile
degrees_of_freedom: medium
description: Production Android engineering standards for both Native Android (Kotlin, Jetpack Compose, Material 3, Coroutines/Flow, Room, Hilt) and Flutter-Android (Dart, Riverpod, Isar, Kotlin MethodChannels, Gradle KTS), incorporating real-world privacy, OEM, localization, notification, and UX hardening patterns.
---

# Android Development Standards (`android-development-standards`)

## Contents & Quick Index
1. [Architecture & Unidirectional Data Flow](#1-architecture--unidirectional-data-flow)
2. [Manifest, Permissions & Scoped Storage (`MediaStore`)](#2-manifest-permissions--scoped-storage-mediastore)
3. [Privacy, Anti-Backup & Local-First Data Isolation](#3-privacy-anti-backup--local-first-data-isolation)
4. [Auth, Atomic QA Seeding & Notification Hygiene](#4-auth-atomic-qa-seeding--notification-hygiene)
5. [UI Ergonomics, Forms & Multi-Language Overflow Hardening](#5-ui-ergonomics-forms--multi-language-overflow-hardening)
6. [Codegen, Static Analysis & Automated Test Matrix](#6-codegen-static-analysis--automated-test-matrix)
7. [Self-Verification & Quality Checklist](#7-self-verification--quality-checklist)

---

## 1. Architecture & Unidirectional Data Flow
- **Clean Architecture Layers**: Keep `data/` (Isar/Room DAOs, repositories, remote adapters), `domain/` (pure business rules, services, use cases), and `presentation/` (screens, widgets/composables, state controllers) strictly decoupled.
- **Native Android (Kotlin / Jetpack Compose)**:
  - Use **MVVM/MVI** with immutable `StateFlow<UiState>` in `ViewModel`, structured concurrency (`viewModelScope`, `Dispatchers.IO` for disk/network, never blocking `Dispatchers.Main` to prevent ANRs), Hilt/Koin DI, and Room with explicit versioned `Migration`s.
  - Follow Material 3 edge-to-edge (`enableEdgeToEdge()`), window insets (`safeDrawingPadding`), `@Preview` annotations, and `semantics` content descriptions for TalkBack.
- **Flutter-Android (Dart + Kotlin Platform Bridge)**:
  - Keep widgets under ~300 lines; use `const` constructors; manage state deterministically via Riverpod/BLoC; dispose all controllers/streams.
  - Keep native Android platform bridges (`MainActivity.kt` `MethodChannel`) strictly aligned with the app's `applicationId` package namespace (e.g., `net.company.app/pdf_saver`), returning structured error codes rather than swallowing exceptions.

---

## 2. Manifest, Permissions & Scoped Storage (`MediaStore`)
- **Mandatory Launcher Intent Filter**:
  Always verify the main activity declares `<category android:name="android.intent.category.LAUNCHER"/>` (NEVER `android.intent.action.LAUNCHER`). A typo here installs the app silently with **zero app-drawer icon** and a non-functional installer **Open** button!
- **Explicit `android:exported`**: Set `android:exported="true"` ONLY on the launcher/deep-link entry activities; set `android:exported="false"` on all internal `<receiver>` and `<service>` declarations (required on Android 12+ / API 31+).
- **Android 13+ (API 33+) Runtime Notifications**: Declare `POST_NOTIFICATIONS` in `AndroidManifest.xml` **and** explicitly request runtime permission at an appropriate user moment (e.g., onboarding completion or settings opt-in), handling denial gracefully without crashing.
- **Scoped Storage for File Downloads**: Save user-exported files (PDFs, CSVs, reports) to Android `Downloads/` using `MediaStore.Downloads` (`ContentResolver.insert`) on API 29+ via Kotlin `MethodChannel` — do NOT request broad `WRITE_EXTERNAL_STORAGE` / `MANAGE_EXTERNAL_STORAGE` permissions.

---

## 3. Privacy, Anti-Backup & Local-First Data Isolation
- **Anti-Backup Hardening (Sensitive Local DBs)**:
  For health, finance, or private offline-first apps, enforce in `<application>`:
  ```xml
  android:allowBackup="false"
  android:fullBackupContent="false"
  android:dataExtractionRules="@xml/data_extraction_rules"
  ```
  so local Isar/Room/SQLite databases are never silently uploaded to Google Drive backup or device-to-device transfer.
- **Multi-Account UID Partitioning**: Partition every local database collection/table by authenticated `uid` (e.g., `firebaseUid`) so switching accounts on the same device never leaks another user's records; wipe only the deleted user's partition on `Delete Account`.
- **Resilient DB Startup & Versioned Migrations**: Track explicit schema versions (`_kIsarSchemaVersion` / Room `@Database(version = N)`), log non-PII diagnostic timings, and provide a safe recovery UI (Retry / Reset Local Storage) if local storage fails to open.
- **Zero Silent Network Telemetry**: When a project enforces offline privacy gates (`TRK-001` / zero-telemetry), prohibit Firebase Analytics/Crashlytics SDKs, disable runtime `GoogleFonts` HTTP fetches (`GoogleFonts.config.allowRuntimeFetching = false` with bundled/system fonts), and never log raw PII/health values.

---

## 4. Auth, Atomic QA Seeding & Notification Hygiene
- **Abstract Auth Contract**: Decouple UI from Firebase Auth / OAuth SDKs behind an `AuthService` interface so unit/widget tests run offline with deterministic fakes while live builds wire `DefaultFirebaseOptions.currentPlatform` + `google-services.json`.
- **Atomic Debug-Only QA Seeding (`kDebugMode` / `BuildConfig.DEBUG`)**:
  - Guard all QA data seeders strictly with `kDebugMode` (completely inert in `--release` builds).
  - Execute seeding **atomically inside the auth/login controller BEFORE updating active user state / navigating to Home** — never in a post-navigation `initState` hook that races with initial UI queries.
- **Notification Inbox vs. Alarm Scheduling**:
  - Do **NOT** insert future un-fired alarms into the in-app `Recent` inbox during `rescheduleAll()` — doing so resurrects notifications after the user taps `Clear All`.
  - Only write alerts to the inbox when actually due/fired (`fireAt <= now`), deduplicated by `(uid, type, createdAtUtc)`, and persist a per-UID `lastClearedAt` watermark in `SharedPreferences` / `DataStore` so cleared or swiped-away notifications never reappear.

---

## 5. UI Ergonomics, Forms & Multi-Language Overflow Hardening
- **DatePicker Focus-Jump Prevention**: Always unfocus active `TextField`s (`FocusManager.instance.primaryFocus?.unfocus()`) before opening `showDatePicker` and suppress automatic focus restoration afterward so the soft keyboard does not pop up and inject stray keystrokes into adjacent email/password fields.
- **Live Validation Feedback**: Pair inline requirements indicators (e.g., live green checkmarks for password rules and confirm-password match) with `AutovalidateMode.onUserInteraction` so stale red error borders clear immediately once valid input is typed.
- **Multi-Language & Narrow-Screen (`360px`) Safety**:
  - Externalize 100% of user-facing strings to `.arb` (`flutter gen-l10n`) or `res/values-*/strings.xml`; zero hardcoded English labels.
  - Wrap button labels, stat rows, and chip bars with `Flexible`/`Expanded`, `overflow: TextOverflow.ellipsis`, or `Wrap` so verbose languages (French, Tamil, Sinhala, Hindi, Amharic, German) never overflow at `360px` width or `1.3x` system font scale.
  - Use Unicode-capable bundled fonts for offline PDF/report exports so non-Latin scripts render without tofu boxes (`□□□`).
- **Mutation Safety**: Never call `.sort()` or `.add()` directly on potentially `const []` lists returned by repositories or providers — copy first (`List.of(items)..sort(...)`).

---

## 6. Codegen, Static Analysis & Automated Test Matrix
- **Conditional Codegen**:
  - Run `dart run build_runner build --delete-conflicting-outputs` after any `@collection` / Isar / Freezed / Riverpod generator change.
  - Run `flutter gen-l10n` after any `.arb` change.
- **Clean Analyzer Config**: Exclude `**/*.g.dart` in `analysis_options.yaml` ONLY for generated-file experimental warnings — enforce **0 errors / 0 warnings** across all authored code (`flutter analyze` / `./gradlew lint`).
- **Required Automated Test Categories**:
  1. Pure domain/business-logic unit tests
  2. Widget / Compose UI behavior & form validation tests (with deterministic viewport constraints & `pumpAndSettle()`)
  3. **Multi-language `360px` layout overflow tests** iterating across every supported locale
  4. **Privacy / anti-backup / `kDebugMode`-seeder gate tests**
  5. **Regression reproducer tests** written BEFORE fixing any reported bug

---

## 7. Self-Verification & Quality Checklist
```markdown
- [ ] Code + affected BRD/FRS/QA docs updated together.
- [ ] `build_runner` / `flutter gen-l10n` re-run if models or `.arb` files changed.
- [ ] `AndroidManifest.xml` has `android.intent.category.LAUNCHER`, explicit `exported`, and anti-backup flags.
- [ ] Zero DatePicker focus-jump bugs, zero `const []` mutations, zero un-fired notification resurrections.
- [ ] `flutter analyze` / lint = 0 errors, 0 warnings; `flutter test` = 100% pass (including multi-language 360px & privacy gates).
```
