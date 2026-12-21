---
target_models: [gemini-4-argon, claude-sonnet-5-5, gemini-4-neon, gpt-oss-120b]
name: tool-stitch-mcp
category: tool-adapter
adapter_type: ui-design-tool
degrees_of_freedom: medium
description: Pluggable UI design tool adapter for Google Stitch MCP. Encapsulates Stitch screen generation, design systems, information-overload decomposition/progressive disclosure, and mandatory Post-Stitch Field Fidelity verification to prevent field-name hallucination.
---

# Tool Adapter: Google Stitch MCP (`tool-stitch-mcp`)

## Contents & Quick Index
1. [Adapter Contract & Portability](#1-adapter-contract--portability)
2. [Information Density & Progressive Disclosure Guardrail](#2-information-density--progressive-disclosure-guardrail)
3. [Mandatory Post-Stitch Field Fidelity Audit (Anti-Hallucination)](#3-mandatory-post-stitch-field-fidelity-audit-anti-hallucination)
4. [Stitch MCP Execution Sequence](#4-stitch-mcp-execution-sequence)
5. [Swapping or Disabling This Adapter](#5-swapping-or-disabling-this-adapter)
6. [Self-Verification & Quality Checklist](#6-self-verification--quality-checklist)

---

## 1. Adapter Contract & Portability
This skill isolates all **Google Stitch MCP** mechanics from the core `product-designer` domain persona.
- **Adapter Type**: `ui-design-tool`
- **Active When**: `state/project-config.json` sets `"tools.ui_design_adapter": "tool-stitch-mcp"` (default) and Stitch MCP is connected.
- **Portability**: Teams using Figma, Pencil, Excalidraw, or Markdown wireframes can swap in another `ui-design-tool` adapter (e.g., `tool-figma-mcp`) without altering core UI/UX design rules or 4-Tier Frontend catalog contracts.

---

## 2. Information Density & Progressive Disclosure Guardrail
Before calling `generate_screen_from_text` or `edit_screens` on any data-heavy or multi-section UI requirement:
1. **Audit Information Load**: Count the required input fields, table columns, status cards, and secondary metadata from the upstream BRD/UI-BRD and project design criteria (`state/project-config.json` -> `design_criteria`).
2. **Prevent Overwhelming Screens**: Whenever a single viewport would require dense scrolling walls, crowded tables, or excessive simultaneous inputs, you MUST apply one of two structural remedies **before** prompting Stitch:
   - **Option A — Screen Decomposition**: Split the workflow into focused sub-screens, tabs, or a stepped wizard (e.g., *Basic Info -> Configuration -> Review & Submit*).
   - **Option B — Progressive Disclosure**: Group secondary/advanced fields into **expandable/collapsible accordions**, **"Show More / Advanced Options" toggles**, or **slide-over detail drawers** so the default view stays calm while keeping 100% of required fields accessible.
3. **Document the Choice**: Explicitly note which fields are visible by default vs. inside expandable sections or secondary screens in `catalog/frontend/wireframes/<feature>-wireframes.md`.

---

## 3. Mandatory Post-Stitch Field Fidelity Audit (Anti-Hallucination)
AI UI generators (including Stitch) frequently rename field labels, drop required fields, merge inputs, alter enum labels, or fabricate placeholder columns. **Never accept a generated Stitch screen at face value.**

After EVERY `generate_screen_from_text`, `edit_screens`, or `generate_variants` call, perform a mandatory **1:1 Field Fidelity Diff** against the upstream BRD / UI-BRD field table:
1. **Label Exactness**: Verify every form label, table column header, metric title, status badge/enum value, and primary CTA matches the exact domain terminology defined in the BRD/FRS (e.g., do not allow Stitch to silently rename `Customer Reference No` to `Order ID` or `Settlement Date` to `Due Date`).
2. **Zero Silent Drops**: Confirm no mandatory BRD field was omitted to "make the card look cleaner" (if space is tight, move it into an expandable section or sub-screen — never delete it).
3. **Zero Fabricated Fields**: Confirm Stitch did not hallucinate unrequested fields, metrics, fake diagnostic panels, or dummy controls not backed by a BRD/PRD user story.
4. **Immediate Remediation**: If ANY field was renamed, dropped, or fabricated:
   - Invoke `edit_screens` with explicit field-by-field correction instructions referencing the exact BRD labels, OR regenerate the screen.
   - **NEVER** update `catalog/frontend/` or downstream API specs to match a hallucinated Stitch rename.
   - Record the verified field-mapping checklist in your review submission to `lead-design-reviewer`.

---

## 4. Stitch MCP Execution Sequence
1. **Load Project Design Criteria & Check PRD UI References**:
   - Read `state/project-config.json` (`design_criteria`) and `catalog/frontend/DESIGN.md` first.
   - Check the PRD for reference images/UI links. If absent, ask the user via **multiple-choice options + custom input** to share references or request generated samples; if no references are supplied, generate **UI style samples** first and get explicit user confirmation before proceeding.
   - For mobile apps, **always generate/design a custom app icon image** aligned with `DESIGN.md`.
2. **Project & Design System Setup**:
   - Create or fetch the Stitch project (`create_project` / `get_project`).
   - Synchronize design tokens (`create_design_system_from_design_md` / `upload_design_md` / `apply_design_system`).
3. **2-Screen Initial Checkpoint**:
   - Generate the first **2 primary main screens** (`generate_screen_from_text`) using explicit field tables and progressive-disclosure instructions.
   - Run the **Post-Stitch Field Fidelity Audit** on both screens.
   - Submit screen-by-screen to `lead-design-reviewer` (`STATUS: OK`), then pause for explicit human user approval before generating remaining screens.
4. **Record Traceability Links**:
   - Save the Stitch project URL, screen IDs, and verified field-mapping audit in `catalog/frontend/wireframes/<feature>-wireframes.md` and `catalog/frontend/DESIGN.md`.

---

## 5. Swapping or Disabling This Adapter
If Stitch MCP is unavailable or the team prefers another tool:
- Record `"tools.ui_design_adapter": "markdown-wireframes"` (or `"tool-figma-mcp"`) in `state/project-config.json`.
- Produce ASCII/Mermaid wireframes, component inventories, and exact BRD field-mapping tables in `catalog/frontend/wireframes/` while still enforcing the Information Density, Field Fidelity, 2-Screen Checkpoint, and Enterprise UI Security Invariants.

---

## 6. Self-Verification & Quality Checklist
```markdown
- [ ] Loaded project `design_criteria` from `state/project-config.json` and tokens from `catalog/frontend/DESIGN.md`.
- [ ] High-density views decomposed into sub-screens/tabs OR structured with expandable show/hide sections.
- [ ] Post-Stitch Field Fidelity Audit completed: 0 renamed fields, 0 dropped BRD fields, 0 hallucinated fields.
- [ ] Stitch project URL and screen IDs documented alongside `STATUS: OK` proofs and 2-screen human approval.
```
