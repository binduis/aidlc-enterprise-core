---
target_models: [claude-3-7-sonnet, claude-3-5-sonnet, claude-3-5-haiku, gemini-3.8-flash, gemini-3.5-flash]
name: flutter-coding-standards
degrees_of_freedom: medium
description: Flutter & Dart coding standards for Web and Mobile
globs: lib/**/*.dart, test/**/*.dart
alwaysApply: false
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Medium Degree of Freedom (Pattern-Guided)
- **Guidance**: Adhere to architectural patterns, interfaces, and conventions while adapting implementation logic to domain needs.

# Flutter Coding Standards


## Contents & Quick Index

- [App Architecture & Navigation](#app-architecture-navigation)
- [Widget Structure & Naming](#widget-structure-naming)
- [Widget Decomposition](#widget-decomposition)
- [Services & Dependency Injection](#services-dependency-injection)
- [Asynchronous Programming (Futures & Streams)](#asynchronous-programming-futures-streams)
- [HTTP Client Strategy](#http-client-strategy)
- [Error Handling](#error-handling)
- [Theming & Styling](#theming-styling)
- [State Management](#state-management)
- [Form Strategy](#form-strategy)
- [Caching & Offline Support](#caching-offline-support)
- [Dart & TypeScript Equivalents](#dart-typescript-equivalents)
- [Imports & Organization](#imports-organization)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## App Architecture & Navigation

* Use a **Feature-First (Domain-Driven)** folder structure rather than organizing by type. Every feature area gets its own directory under `lib/features/`.
* Use a robust routing package like `go_router` for declarative, URL-based navigation (crucial for Flutter Web).
* Protect routes with redirect logic (e.g., AuthGuard, RoleGuard) inside the router configuration:
```dart
GoRoute(
  path: '/dashboard',
  builder: (context, state) => const DashboardScreen(),
  redirect: (context, state) {
    final isAuthenticated = ref.read(authProvider).isAuthenticated;
    if (!isAuthenticated) return '/login';
    return null;
  },
)

```


* **Flutter Web Specific:** Utilize deferred components (`import '...' deferred as ...`) for lazy loading heavy libraries or distinct feature modules to reduce the initial JavaScript bundle size.

## Widget Structure & Naming

* One main widget per file.
* Use `snake_case.dart` for file names and `PascalCase` for class names.
* Widget classes should not have prefixes, but clear, descriptive names (e.g., `UserProfileCard`, not `AppUserProfile`).
* Keep UI strictly separated from business logic. Flutter does not use HTML/SCSS; everything is Dart. Use `Theme.of(context)` for styling rather than hardcoding values.

## Widget Decomposition

Widgets MUST stay under ~300 lines of Dart code. When a widget grows beyond this:

1. **Extract into smaller Widgets:** Do NOT use helper methods that return `Widget` (e.g., `Widget _buildHeader()`). Always extract them into separate `StatelessWidget` classes. This ensures Flutter's rendering pipeline can cache and rebuild them efficiently.
2. **Use the `const` keyword:** Always use `const` constructors for widgets that don't change. This is the single most impactful performance optimization in Flutter.
3. **Follow container/presentational split**:
* **Smart Widgets (Screens/Containers)**: Connected to state management, read repositories, handle navigation, and pass data down.
* **Dumb Widgets (Presentational)**: Receive data via `final` properties, emit actions via callbacks (`VoidCallback`, `ValueChanged<T>`), and contain zero external state logic.


4. **Responsive Layouts:** Use `LayoutBuilder` or `MediaQuery` to adapt UI for web vs. mobile. Extract shared responsive structures into a `BaseResponsiveScaffold` or similar pattern.

## Services & Dependency Injection

* Place shared services/repositories in `lib/core/services/` or within their respective `lib/features/<feature_name>/repositories/`.
* Never instantiate services directly inside widgets. Use a Dependency Injection (DI) tool or State Management solution (like **Riverpod**, **get_it**, or **Provider**).
* When using Riverpod, expose services via providers:
```dart
final myServiceProvider = Provider<MyService>((ref) {
  return MyService(apiClient: ref.watch(apiClientProvider));
});

```



## Asynchronous Programming (Futures & Streams)

* Prefer `async`/`await` over manual `.then()` chains for readability.
* When working with Streams, always cancel subscriptions in the `dispose()` method of a `StatefulWidget`, or rely on state management (like Riverpod's `ref.onDispose` or BLoC) to handle cleanup automatically.
* Avoid nesting `FutureBuilder` or `StreamBuilder`. Flatten the data fetch in your state management layer and pass the resolved state to the widget.
* Use `Future.wait()` to run independent API calls concurrently.

## HTTP Client Strategy

This project uses **Dio** as its primary HTTP client due to its robust interceptor support, matching the flexibility of Axios.

* All API calls MUST use Dio via repository/service classes.
* Auth tokens and common headers must be attached via a centralized `DioInterceptor`.
* Handle Base URLs dynamically based on the environment (e.g., using `flutter_dotenv` or Dart defines).
* Never make HTTP calls directly in UI code.

Service HTTP pattern:

```dart
import 'package:dio/dio.dart';

class FeatureRepository {
  final Dio _dio;

  FeatureRepository(this._dio);

  Future<List<ItemResponse>> getItems() async {
    try {
      final response = await _dio.get('/feature/items');
      return (response.data as List)
          .map((json) => ItemResponse.fromJson(json))
          .toList();
    } on DioException catch (e) {
      throw CustomApiException.fromDioError(e);
    }
  }
}

```

## Error Handling

* Catch errors in the repository layer and map them to domain-specific exceptions. Do not let raw `DioException` objects leak into the UI.
* Consider using functional error handling packages like `fpdart` or `dartz` to return an `Either<Failure, Success>` type from repositories.
* The UI layer should listen for error states (via state management) and trigger user-facing alerts (e.g., `ScaffoldMessenger.of(context).showSnackBar()`).

## Theming & Styling

* Never use inline hardcoded colors or text sizes (e.g., `color: Colors.red`, `fontSize: 14`).
* Define all styles in a centralized `ThemeData` configuration (`lib/core/theme/`).
* Access styles contextually:
```dart
Text(
  'Welcome',
  style: Theme.of(context).textTheme.headlineMedium?.copyWith(
    color: Theme.of(context).colorScheme.primary,
  ),
);

```


* Use `ThemeExtension` to define custom semantic colors or specific spacing constants that don't fit into the default Material `ThemeData`.

## State Management

Standardize on a robust state management solution (e.g., **Riverpod** or **BLoC**).

* **Global/Shared State:** Manage auth state, theme settings, or tenant configurations globally.
* **Feature State:** Keep data fetching and business logic inside `Notifier` / `StateNotifier` (Riverpod) or `Cubit` / `Bloc`.
* **UI State:** Ephemeral state (like a password visibility toggle or current tab index) can remain in a standard `StatefulWidget` using `setState`. Do not over-engineer local UI state.
* Never read `SharedPreferences` directly in a widget; abstract it behind a `SecureStorageService`.

```dart
// Riverpod example for feature state
@riverpod
class FeatureState extends _$FeatureState {
  @override
  FutureOr<List<Item>> build() async {
    return ref.watch(featureRepositoryProvider).getItems();
  }
}

```

## Form Strategy

* For complex forms, use the standard `Form` widget paired with `TextEditingController`s and a `GlobalKey<FormState>`.
* For highly dynamic or multi-step forms, consider using the `flutter_form_builder` package to reduce boilerplate.
* Validate inputs using the `validator` property on `TextFormField`. Extract validation logic into a shared `Validators` utility class.
* Always `dispose()` of `TextEditingController` and `FocusNode` instances in a `StatefulWidget` to prevent memory leaks.

## Caching & Offline Support

* Implement caching at the HTTP layer using `dio_cache_interceptor` for API responses that change infrequently.
* For structured offline data persistence, use `Hive`, `Isar`, or `sqflite`.
* When fetching data, rely on state management caching behaviors (e.g., Riverpod's `keepAlive` or BLoC's hydrated state) to prevent redundant network requests when switching tabs or navigating back.

## Dart & TypeScript Equivalents

* **Sound Null Safety:** Always type variables strictly. Handle nulls explicitly using `?`, `??`, and `?.`. Never use the `!` (bang) operator unless absolutely certain the value cannot be null; prefer early returns.
* **Data Models:** Use the **Freezed** and **JsonSerializable** packages to generate immutable data classes, union types, and JSON serialization boilerplate.
* Never use `dynamic` or `Map<String, dynamic>` as a return type for API responses. Map everything to strongly typed Freezed classes.


* Use `final` for variables that are assigned once. Use `const` for compile-time constants. Avoid `var` unless the type is overly complex and completely obvious from the right-hand side.
* Use `enum` (enhanced enums in Dart 2.17+) for fixed sets of values, which can now hold methods and properties.

## Imports & Organization

* Order imports: `dart:` core libraries -> `package:` external libraries -> `package:your_app/` absolute imports -> relative imports.
* Most IDEs (VS Code/Android Studio) can auto-sort this on save using the `organize_directives` lint rule.
* Prefer absolute package imports (`import 'package:my_app/features/...'`) over deeply nested relative imports (`import '../../../features/...'`).

## Self-Verification & Quality Checklist

Copy and tick this checklist during execution:

- [ ] **Design Token Fidelity**: Layout, typography, spacing, and color schemes match DESIGN.md tokens.
- [ ] **Architecture & State**: Clean separation between UI presentation and Riverpod state controllers; widgets stay under 300 lines.
- [ ] **Responsiveness & Accessibility**: Tested on target viewports; dynamic font scaling and touch targets validated.
- [ ] **Self-Feedback Review Loop**:
  1. *Draft*: Implement UI widgets and bind state controllers.
  2. *Audit*: Run lutter analyze and lutter test with explicit physical viewport constraints.
  3. *Refine*: Resolve overflow warnings, pump settlement issues, and lint errors.
  4. *Finalize*: Confirm pixel-perfect rendering and clean resource disposal.

### Environment Pre-flight & Dependency Check
Verify Flutter CLI before running test suites or analysis:
``bash
flutter --version
flutter pub get
``
