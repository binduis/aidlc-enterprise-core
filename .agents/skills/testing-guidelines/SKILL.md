---
target_models: [claude-3-7-sonnet, claude-3-5-sonnet, claude-3-5-haiku, gemini-3.8-flash, gemini-3.5-flash]
name: testing-guidelines
degrees_of_freedom: low
description: Testing reference for Microservices and Frontend
globs: ["**/*_test.go", "test/**/*_test.dart"]
alwaysApply: false
---
### Execution Autonomy & Degrees of Freedom
- **Autonomy Level**: Low Degree of Freedom (Strict / Deterministic)
- **Guidance**: Execute exact commands and deterministic checks. Do not improvise destructive operations, unparameterized migrations, or unverified deployments.

# Testing Guidelines

This document outlines the standard testing practices, frameworks, and structural expectations for backend microservices (Go) and web/mobile applications (Flutter).

---


## Contents & Quick Index

- [Part 1: Backend Microservices (Go)](#part-1-backend-microservices-go)
- [Part 2: Web & Mobile Applications (Flutter)](#part-2-web-mobile-applications-flutter)
- [Shared Best Practices (Both Stacks)](#shared-best-practices-both-stacks)
- [Self-Verification & Quality Checklist](#self-verification-quality-checklist)

---


## Part 1: Backend Microservices (Go)

### Test Framework & Tools

* **Core Framework:** Standard library `testing` package.
* **Assertions & Mocking:** `github.com/stretchr/testify` (specifically `assert`, `require`, and `mock`).
* **Coverage:** Built-in Go toolchain (`go test -cover`).
* **Run tests:** `go test -v ./...`

### File Naming & Location

* Every Go file containing logic MUST have a corresponding test file.
* Place test files next to the source file in the same package (unless testing exported API exclusively, then use `packagename_test`):
```text
user_service.go
user_service_test.go

```



### Test Structure: Table-Driven Tests

Always use table-driven tests for testing multiple scenarios (Arrange-Act-Assert built into a loop) to maintain clean, readable, and exhaustive test coverage.

```go
func TestCalculateTotal(t *testing.T) {
    // Arrange: Define test cases
    tests := []struct {
        name       string
        categories []Category
        expected   int
    }{
        {
            name: "calculate correct total for multiple categories",
            categories: []Category{
                {Name: "Cloud", Limit: 5000},
                {Name: "SaaS", Limit: 3000},
            },
            expected: 8000,
        },
        {
            name:       "return 0 for empty categories",
            categories: []Category{},
            expected:   0,
        },
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            // Act
            result := CalculateTotal(tt.categories)

            // Assert
            assert.Equal(t, tt.expected, result)
        })
    }
}

```

### HTTP Handler Testing

Use the `net/http/httptest` package to test API handlers without spinning up a real server.

```go
func TestGetUserHandler(t *testing.T) {
    // Arrange
    req, err := http.NewRequest("GET", "/users/1", nil)
    require.NoError(t, err)

    rr := httptest.NewRecorder()
    handler := http.HandlerFunc(GetUserHandler)

    // Act
    handler.ServeHTTP(rr, req)

    // Assert
    assert.Equal(t, http.StatusOK, rr.Code)
    
    var response User
    err = json.Unmarshal(rr.Body.Bytes(), &response)
    require.NoError(t, err)
    assert.Equal(t, "1", response.ID)
}

```

### Mocking Interfaces

Use `testify/mock` to generate or manually write mocks for dependencies (like databases or external APIs).

```go
type MockStorage struct {
    mock.Mock
}

func (m *MockStorage) Save(user User) error {
    args := m.Called(user)
    return args.Error(0)
}

func TestUserService_Create(t *testing.T) {
    mockDB := new(MockStorage)
    service := NewUserService(mockDB)

    user := User{Name: "Test"}
    mockDB.On("Save", user).Return(nil)

    err := service.Create(user)

    assert.NoError(t, err)
    mockDB.AssertExpectations(t)
}

```

---

## Part 2: Web & Mobile Applications (Flutter)

### Test Framework & Tools

* **Unit & Widget tests:** `flutter_test` (built-in).
* **Mocking:** `mocktail` or `mockito` (prefer `mocktail` to avoid build_runner overhead where possible).
* **Run tests:** `flutter test`
* **Run tests with coverage:** `flutter test --coverage` (Outputs to `coverage/lcov.info`)

### File Naming & Location

* Test files MUST live in the `test/` directory at the root of the project, mirroring the `lib/` folder structure.
* Append `_test.dart` to the file name:
```text
lib/features/budget/budget_screen.dart
test/features/budget/budget_screen_test.dart

```



### Unit Test Structure

Use standard `setUp` and Arrange-Act-Assert flows.

```dart
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Budget Calculator', () {
    test('should calculate the total budget', () {
      // Arrange
      final categories = [
        BudgetCategory(name: 'Cloud', limit: 5000),
        BudgetCategory(name: 'SaaS', limit: 3000),
      ];
      final calculator = BudgetCalculator();

      // Act
      final total = calculator.calculateTotal(categories);

      // Assert
      expect(total, 8000);
    });
  });
}

```

### Widget Tests (UI & Interactions)

Widget tests ensure the UI renders correctly and responds to user inputs. Use `WidgetTester`.

```dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('Should display categories and react to tap', (WidgetTester tester) async {
    // Arrange: Build our app and trigger a frame.
    await tester.pumpWidget(
      const MaterialApp(
        home: BudgetScreen(),
      ),
    );

    // Assert: Verify initial state
    expect(find.text('Total Budget'), findsOneWidget);
    expect(find.byType(CircularProgressIndicator), findsNothing);

    // Act: Simulate a user tap on a specific button
    await tester.tap(find.byKey(const Key('save_button')));
    await tester.pump(); // Rebuild widget tree after state change

    // Assert: Verify UI updated
    expect(find.text('Saved Successfully'), findsOneWidget);
  });
}

```

### Service / API Testing with Mocks

```dart
import 'package:flutter_test/flutter_test.dart';
import 'package:mocktail/mocktail.dart';

class MockHttpClient extends Mock implements HttpClient {}

void main() {
  late MockHttpClient mockHttpClient;
  late ApiService apiService;

  setUp(() {
    mockHttpClient = MockHttpClient();
    apiService = ApiService(client: mockHttpClient);
  });

  test('should return data when HTTP call is successful', () async {
    // Arrange
    when(() => mockHttpClient.get(any())).thenAnswer(
      (_) async => HttpResponse(data: '{"id": 1, "name": "Test"}', statusCode: 200),
    );

    // Act
    final result = await apiService.fetchData();

    // Assert
    expect(result.id, 1);
    verify(() => mockHttpClient.get(any())).called(1);
  });

  test('should throw exception on HTTP error', () async {
    // Arrange
    when(() => mockHttpClient.get(any())).thenAnswer(
      (_) async => HttpResponse(data: 'Server Error', statusCode: 500),
    );

    // Act & Assert
    expect(() => apiService.fetchData(), throwsA(isA<ServerException>()));
  });
}

```

---

## Shared Best Practices (Both Stacks)

* **Test Data Factories:** Centralize mock data creation. Avoid redefining the same mock object in every test file. Create a `factories` or `testdata` package/directory.
* **Dependency Injection:** Ensure services, API clients, and repositories are injected so they can be easily swapped with mocks during tests.
* **Isolation:** Tests must be deterministic. Never rely on external databases, live APIs, or the execution order of tests.
* **What NOT to Test:**
* Third-party library internals (e.g., standard HTTP library behavior).
* Trivial getters/setters.
* Private functions directly (test them via the public interfaces that consume them).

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
