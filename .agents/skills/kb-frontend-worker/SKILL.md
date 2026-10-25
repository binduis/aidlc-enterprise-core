---
name: kb-frontend-worker
description: Dedicated 4-Tier Frontend & Design Token Worker for Angular & Flutter. Extracts the strict 4-Tier Frontend Hierarchy (Route -> Page/Screen -> Feature/Domain Component -> Shared/Atomic Design System Component), performs 2-Hop State-to-HTTP API resolution, and extracts Design Tokens.
degrees_of_freedom: medium
target_models:
  - claude-3-7-sonnet
  - claude-3-5-sonnet
  - claude-3-5-haiku
  - gemini-3.8-flash
  - gemini-3.5-flash
---

# Dedicated 4-Tier Frontend & Design Token Worker (`kb-frontend-worker`)

## Contents & Quick Index
1. [Purpose & 4-Tier Frontend Hierarchy](#1-purpose--4-tier-frontend-hierarchy)
2. [Degrees of Freedom & Non-Destructive Guardrails](#2-degrees-of-freedom--non-destructive-guardrails)
3. [2-Hop State-to-HTTP API Resolution Rules](#3-2-hop-state-to-http-api-resolution-rules)
4. [Design Token & Wireframe Extraction](#4-design-token--wireframe-extraction)
5. [Required Output Artifacts & Graph Fragment Schema](#5-required-output-artifacts--graph-fragment-schema)
6. [Self-Verification & Quality Checklist](#6-self-verification--quality-checklist)

---

## 1. Purpose & 4-Tier Frontend Hierarchy
The `kb-frontend-worker` skill prevents flat "component soup" by enforcing a strict **4-Tier Frontend Hierarchy** across **Angular** (`angular.json` / `nx.json`) and **Flutter** (`pubspec.yaml`) applications:

1. **Tier 1 — Route / Navigation Path (`UI_ROUTE`)**:
   - *Angular*: `RouterModule.forRoot/forChild`, `Routes` arrays in `*.routes.ts`, route guards (`canActivate`), lazy-loaded `loadComponent` / `loadChildren`.
   - *Flutter*: `GoRouter` (`GoRoute`), `AutoRoute` (`@RoutePage`), `MaterialApp.routes`, `onGenerateRoute`.
2. **Tier 2 — Page / Screen Container (`UI_PAGE`)**:
   - Top-level routable screen component or `Scaffold` widget bound directly to a Tier 1 route.
3. **Tier 3 — Feature / Domain Component (`UI_FEATURE_COMPONENT`)**:
   - Smart or domain-specific child components rendered inside a Page/Screen (e.g., `CheckoutSummaryComponent`, `OrderTimelineWidget`).
4. **Tier 4 — Shared / Atomic Design System Component (`UI_SHARED_COMPONENT`)**:
   - Reusable presentational widgets/components from shared UI libraries (e.g., `AppPrimaryButton`, `CustomDataTable`).

---

## 2. Degrees of Freedom & Non-Destructive Guardrails
- **Degree of Freedom**: **MEDIUM**
- **Non-Destructive Contract Protection**:
  - Never overwrite `PROPOSED` or `APPROVED` wireframes (`catalog/frontend/wireframes/<feature>-wireframes.md`), design token specs (`catalog/frontend/design-tokens/<app>-tokens.md`), or route maps (`catalog/frontend/<app>.md`) when UI screens are not yet built in code.
  - When a screen matches its `APPROVED` specification and Stitch design links, promote its status to `IMPLEMENTED`. If routes or API bindings diverge, mark `DRIFTED` and write a patch to `state/diffs/<app_name>.patch`.

---

## 3. 2-Hop State-to-HTTP API Resolution Rules
Modern Angular and Flutter apps rarely call `HttpClient` or `Dio` directly inside UI templates. You MUST trace **2 hops** from the UI component to resolve outbound API calls (`triggers_api_calls`):
- **Angular 2-Hop Trace**:
  - `Hop 1`: Component (`*.component.ts`) injects a Facade, NgRx Store (`store.dispatch(...)`), SignalStore, or `*Service`.
  - `Hop 2`: Follow the NgRx `@Effect`, SignalStore method, or `*Service` method to the underlying `this.http.get/post/put/delete('<url>')` call and normalize the path (e.g., `/api/v1/orders/{param}`).
- **Flutter 2-Hop Trace**:
  - `Hop 1`: Screen/Widget invokes a `Bloc.add(Event)`, `Cubit` method, `Riverpod` `Notifier`/`AsyncNotifier`, or `ChangeNotifier` provider.
  - `Hop 2`: Follow the Bloc handler or Repository/DataSource class to the underlying `dio.get/post(...)` or `http.Client` call and normalize the path.

---

## 4. Design Token & Wireframe Extraction
Extract and reconcile design tokens into `catalog/frontend/design-tokens/<app_name>-tokens.md`:
- **Color Palette**: Primary, secondary, semantic status (`success`, `warning`, `error`), surface, and dark/light mode tokens (from `styles.scss`, CSS variables `--color-*`, Tailwind config, or Flutter `ThemeData` / `ColorScheme`).
- **Typography Scale**: Font families, weights, line heights, and heading/body scales (`TextTheme` in Flutter, typography mixins in SCSS).
- **Spacing, Elevation & Border Radius**: Grid spacing units (`4px`/`8px` scale), breakpoints, and elevation shadows.
- **Google Stitch & Wireframe Linkage**: Preserve all Google Stitch MCP screen links and ASCII/Mermaid screen flow diagrams in `catalog/frontend/wireframes/<feature>-wireframes.md`.

---

## 5. Required Output Artifacts & Graph Fragment Schema
1. `catalog/frontend/<app_name>.md` (with YAML frontmatter, `## Table of Contents`, 4-Tier Route-to-Component hierarchy table, and Mermaid navigation flow).
2. `catalog/frontend/design-tokens/<app_name>-tokens.md` (Design system tokens and atomic component catalog).
3. `graph/fragments/<app_name>-frontend.json` containing:
   - Nodes of type `UI_ROUTE`, `UI_PAGE`, `UI_FEATURE_COMPONENT`, `UI_SHARED_COMPONENT` (with `triggers_api_calls: [{"method": "POST", "path": "/api/v1/orders/{param}"}]`).
   - Edges of type `maps_to_ui_route` (`BRD-* -> UI_ROUTE`), `renders_component` (`UI_ROUTE -> UI_PAGE -> UI_FEATURE_COMPONENT -> UI_SHARED_COMPONENT`), and `calls_endpoint`.

---

## 6. Self-Verification & Quality Checklist
```markdown
- [ ] All 4 Frontend Tiers (`Route -> Page/Screen -> Feature Component -> Shared Atomic Component`) extracted.
- [ ] 2-Hop State-to-HTTP API resolution performed (`Component -> Store/Bloc/Service -> HttpClient/Dio`).
- [ ] `triggers_api_calls` populated with normalized `{param}` paths for `build_master_graph.py` stitching.
- [ ] `catalog/frontend/<app_name>.md` and `catalog/frontend/design-tokens/<app_name>-tokens.md` contain valid YAML frontmatter and `## Table of Contents`.
- [ ] Protected `PROPOSED`/`APPROVED` wireframes and Stitch links preserved without destructive overwrites.
```
