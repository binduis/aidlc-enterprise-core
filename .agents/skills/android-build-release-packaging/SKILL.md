---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: android-build-release-packaging
category: mobile
degrees_of_freedom: low
description: Deterministic Android Gradle build hygiene, Release APK/AAB signing, Semantic Versioning, Firebase Android wiring, OEM (HyperOS/Android 15-16) compatibility, and mandatory aapt2 + apksigner artifact verification before distribution.
---

# Android Build, Release Packaging & Signing (`android-build-release-packaging`)

## Contents & Quick Index
1. [Semantic Versioning Policy (Mandatory on Every Build)](#1-semantic-versioning-policy-mandatory-on-every-build)
2. [Application ID, Signing Keystore & Secret Hygiene](#2-application-id-signing-keystore--secret-hygiene)
3. [OEM & Android 15–16 Compatibility Rules](#3-oem--android-1516-compatibility-rules)
4. [Mandatory APK / AAB Inspection Gate (`aapt2` & `apksigner`)](#4-mandatory-apk--aab-inspection-gate-aapt2--apksigner)
5. [Firebase Android Wiring Checklist](#5-firebase-android-wiring-checklist)
6. [Gradle Memory, JDK & Host Disk-Space Hygiene](#6-gradle-memory-jdk--host-disk-space-hygiene)
7. [Self-Verification & Quality Checklist](#7-self-verification--quality-checklist)

---

## 1. Semantic Versioning Policy (Mandatory on Every Build)
Maintain `MAJOR.MINOR.PATCH+versionCode` (e.g., in `pubspec.yaml` `version:` or `android/app/build.gradle.kts` `versionName` / `versionCode`):
- **Bug Fix Build -> Bump `PATCH`** (`1.0.0+1` -> `1.0.1+2`).
- **New Feature / CR Build -> Bump `MINOR` & reset `PATCH`** (`1.0.1+2` -> `1.1.0+3`).
- **Breaking / Major Change -> Bump `MAJOR`** (`1.1.0+3` -> `2.0.0+4`) **ONLY after obtaining explicit user confirmation**.
- **Always increment `versionCode` (`+n`)** on every distributed build so Android cleanly upgrades over an already-installed APK without `INSTALL_FAILED_VERSION_DOWNGRADE`.

---

## 2. Application ID, Signing Keystore & Secret Hygiene
- **Reverse-Domain `applicationId` & `namespace`**: Use an owned reverse-domain ID (e.g., `com.company.myapp`) consistently across:
  1. `android/app/build.gradle.kts` (`namespace` & `applicationId`)
  2. Kotlin `MainActivity.kt` package & directory path
  3. Native `MethodChannel` identifiers
  4. `android/app/google-services.json` & Firebase Android app registration
- **Release Signing Configuration**:
  - Load release keystore credentials from `android/key.properties` (referencing `*.jks` / `*.keystore`).
  - Enable `v1SigningEnabled = true`, `v2SigningEnabled = true`, `v3SigningEnabled = true` for broad OEM + Android 15–16 compatibility.
  - **NEVER commit `android/key.properties`, `*.jks`, or `*.keystore`** — verify `.gitignore` excludes them before every commit/push.

---

## 3. OEM & Android 15–16 Compatibility Rules
Lessons learned from real Xiaomi HyperOS 3 / Android 16 physical-device installs:
1. **NEVER Distribute `--debug` APKs to Physical Phones**:
   - OEM security scanners (HyperOS, MIUI, Play Protect) silently block or roll back external installs of `android:debuggable=true` / debug-keystore APKs.
   - Use `--debug --target-platform android-x64` **only** for fast local emulator iteration; always build a **Release-signed universal APK (`flutter build apk --release`)** or **AAB (`flutter build appbundle --release`)** for physical devices or QA distribution.
2. **4 KB vs. 16 KB ELF Alignment (`libisar.so` / Legacy Native Libs)**:
   - On `targetSdk >= 35/36`, Android defaults to `extractNativeLibs=false` and rejects unaligned 4 KB `.so` segments unless either (a) all native libs are 16 KB aligned, OR (b) `packaging { jniLibs { useLegacyPackaging = true } }` is set in `android/app/build.gradle.kts`.
3. **ABI Symmetry Check**:
   - Avoid partial `--target-platform android-arm64` flags when third-party plugins bundle native `.so` libraries for `armeabi-v7a` / `x86_64` without matching `libflutter.so` — either ship a universal release APK (`flutter build apk --release`) or properly split (`--split-per-abi`) and verify matching ABIs inside `lib/`.
4. **R8 / ProGuard Startup Verification**:
   - Always test launching the **exact Release APK** on an emulator/device and inspect `adb logcat` for `ClassNotFoundException` (`CoreComponentFactory`, `FirebaseInitProvider`, reflection DTOs) — never assume a passing debug build means release R8 packaging works!

---

## 4. Mandatory APK / AAB Inspection Gate (`aapt2` & `apksigner`)
Before copying or distributing ANY release APK (e.g., to Google Drive, Firebase App Distribution, or Play Console), run both checks:

```powershell
# 1. Inspect manifest badging: package, versionCode, versionName, launchable-activity, ABIs
aapt2 dump badging build/app/outputs/flutter-apk/app-release.apk | Select-String "package:|launchable-activity:|native-code:|sdkVersion|targetSdkVersion"

# 2. Verify XML manifest security flags (debuggable must be absent/false; allowBackup=false if required)
aapt2 dump xmltree build/app/outputs/flutter-apk/app-release.apk --file AndroidManifest.xml | Select-String "debuggable|allowBackup|LAUNCHER|exported"

# 3. Verify APK cryptographic signatures (v1/v2/v3)
apksigner verify --verbose --print-certs build/app/outputs/flutter-apk/app-release.apk
```

**Hard Fail Conditions (STOP & FIX if any fail):**
- `launchable-activity:` is missing or empty!
- `package: name='...'` does not match the project's canonical `applicationId`!
- `android:debuggable=true` appears in a distributed release APK!
- `apksigner verify` fails or uses the machine `Android Debug` cert on a release build!

---

## 5. Firebase Android Wiring Checklist
When a project uses Firebase (Auth / Firestore / Messaging):
1. Register the exact Android `applicationId` **and release keystore SHA-1 / SHA-256 fingerprints** in Firebase Console.
2. Download `android/app/google-services.json`, generate/verify `lib/firebase_options.dart`, and pass `options: DefaultFirebaseOptions.currentPlatform` in `Firebase.initializeApp(...)`.
3. Apply `com.google.gms.google-services` in `android/settings.gradle.kts` & `android/app/build.gradle.kts` and verify `:app:processReleaseGoogleServices` succeeds.
4. Only include required Firebase SDKs (e.g., omit Analytics/Crashlytics when privacy requirements prohibit telemetry).

---

## 6. Gradle Memory, JDK & Host Disk-Space Hygiene
- **Heap Limits**: Configure balanced JVM memory in `android/gradle.properties` (e.g., `org.gradle.jvmargs=-Xmx2560m -XX:MaxMetaspaceSize=768m`) — avoid `-Xmx8G` when running alongside an Android Emulator on standard dev machines to prevent pagefile thrashing and stalled builds.
- **JDK Alignment**: Align Flutter/Gradle JDK to Android Studio's bundled JBR (`flutter config --jdk-dir "<Android Studio JBR>"`).
- **Windows File-Lock Recovery**:
  - If Gradle fails on locked outputs or `ReadOnly` Flutter Gradle plugin caches: run `./gradlew --stop` (in `android/`), clear read-only flags if needed, and retry.
- **Disk Space Protection**:
  - Check free disk space before multi-ABI builds (`Get-PSDrive C`).
  - After copying the verified APK, reclaim disk space safely by removing `build/app/intermediates` and AVD `snapshots/` (NEVER delete AVD system images `.img` / `.qcow2`).

---

## 7. Self-Verification & Quality Checklist
```markdown
- [ ] Semantic version bumped correctly (`PATCH` fix / `MINOR` feature / confirmed `MAJOR`) and `versionCode` incremented.
- [ ] `android/key.properties` and `*.jks`/`*.keystore` are untracked/gitignored.
- [ ] `aapt2 dump badging` confirms exact `package`, `versionCode`, `launchable-activity`, and ABI symmetry.
- [ ] `apksigner verify --verbose` passes with release certificate (v2/v3 verified).
- [ ] Exact Release APK tested on emulator with clean `adb logcat` (zero `ClassNotFoundException`).
- [ ] Temporary build intermediates cleaned to keep host disk healthy.
```
