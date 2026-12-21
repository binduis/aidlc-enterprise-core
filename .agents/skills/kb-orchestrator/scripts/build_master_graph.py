#!/usr/bin/env python3
"""
build_master_graph.py - Master Graph, Requirements-to-Code Linker, Auto-TOC & OpenAPI/DB Stitcher
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-orchestrator` skill).
Uses 100% Python 3 Standard Library (zero external dependencies).
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

from scan_workspace import load_json, parse_yaml_frontmatter, resolve_kb_root, save_json, scan_catalog_lifecycle


EDGE_TYPES = [
    "REQUIREMENT_TARGETS_CONTRACT",
    "ROUTE_MOUNTS_PAGE",
    "PAGE_RENDERS_FEATURE",
    "FEATURE_RENDERS_SHARED",
    "PAGE_CALLS_API",
    "API_HANDLED_BY_MODULE",
    "MODULE_BELONGS_TO_SERVICE",
    "SERVICE_OWNED_SCHEMA",
    "SERVICE_EXPOSES_API",
    "PUBLISHES_EVENT",
    "SUBSCRIBES_EVENT",
    "DERIVES_FROM",
    "SPECIFIES_CONTRACT",
    "IMPLEMENTED_BY_SERVICE",
    "IMPLEMENTED_BY_FRONTEND",
    "GOVERNED_BY_DESIGN_TOKENS",
]


def normalize_api_path(raw_path: str) -> str:
    """
    Normalizes API paths across frontend & backend conventions so:
    `/api/v1/orders/:id`, `/api/v1/orders/${id}`, `<int:id>`, and `/api/v1/orders/{orderId}`
    all normalize to `/api/v1/orders/{param}` for deterministic matching.
    """
    if not raw_path:
        return "/"
    path = raw_path.strip().split("?")[0]
    if not path.startswith("/"):
        path = "/" + path
    path = re.sub(r"\$\{[^}]+\}", "{param}", path)
    path = re.sub(r"<[^>]+>", "{param}", path)
    path = re.sub(r":([a-zA-Z0-9_]+)", "{param}", path)
    path = re.sub(r"\$([a-zA-Z0-9_]+)", "{param}", path)
    path = re.sub(r"\{[^}]+\}", "{param}", path)
    return path.rstrip("/") or "/"


def github_slug(title: str) -> str:
    """Computes GitHub-compatible heading anchor slugs (preserves `_` and turns ` & ` into `--`)."""
    s = re.sub(r"`([^`]+)`", r"\1", title)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.strip().lower()
    s = re.sub(r"[^\w\s\-]", "", s)
    return s.replace(" ", "-")


def ensure_markdown_toc(md_path: Path, min_lines: int = 51) -> bool:
    """
    Validates that Markdown files (> 50 lines) in catalog/, state/, and root docs have a
    valid `## Table of Contents` covering every H2 with GitHub-compatible anchors.
    - Injects a TOC if missing on files with >= min_lines lines.
    - Leaves valid hand-written TOCs untouched (preserving custom 1-line descriptions).
    - Rebuilds stale/broken TOCs (missing H2s or broken `#anchor` links) safely without
      touching body sections (stops at the next H2, or next H3 when no H2 exists).
    """
    raw = md_path.read_text(encoding="utf-8", errors="ignore")
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.splitlines()
    in_code_block = False
    in_frontmatter = False
    body_start = 0
    toc_start = None
    toc_end = None
    toc_heading = "## Table of Contents"
    headings: List[Tuple[int, str, str]] = []

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if idx == 1 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
                body_start = idx
            continue
        if stripped.startswith("```") or stripped.startswith("````"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        m = re.match(r"^(#{2,3})\s+(.+?)\s*$", line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            if toc_start is not None and toc_end is None:
                if level == 2:
                    toc_end = idx - 1
                elif level == 3:
                    # Only terminate on H3 if no H2 headings appear later in the file
                    has_later_h2 = any(re.match(r"^##\s+", l) for l in lines[idx:])
                    if not has_later_h2:
                        toc_end = idx - 1
            if level == 2 and re.search(r"^(table of contents|contents\s*&?\s*quick index|contents)$", title, re.I):
                toc_start = idx
                toc_heading = stripped
                continue
            headings.append((level, title, github_slug(title)))

    if not headings:
        return False

    h2s = [h for h in headings if h[0] == 2]
    toc_lines = [toc_heading]
    if not h2s:
        for level, title, anchor in headings:
            if level == 3:
                toc_lines.append(f"- [{title}](#{anchor})")
    else:
        for level, title, anchor in headings:
            if level == 2:
                toc_lines.append(f"- [{title}](#{anchor})")
            elif level == 3:
                toc_lines.append(f"  - [{title}](#{anchor})")

    # Case 1: Missing TOC — inject only if file exceeds the 50-line threshold
    if toc_start is None:
        if len(lines) < min_lines:
            return False
        insert_idx = body_start
        while insert_idx < len(lines) and lines[insert_idx].strip() == "":
            insert_idx += 1
        if insert_idx < len(lines) and re.match(r"^#\s+", lines[insert_idx]):
            insert_idx += 1
            while insert_idx < len(lines) and lines[insert_idx].strip() == "":
                insert_idx += 1
        new_lines = lines[:insert_idx] + [""] + toc_lines + [""] + lines[insert_idx:]
        md_path.write_text(nl.join(new_lines) + (nl if raw.endswith(("\n", "\r\n")) else ""), encoding="utf-8")
        return True

    # Case 2: Existing TOC — verify H2 coverage & anchor validity before touching it
    if toc_end is None:
        toc_end = len(lines)
    existing_links = [
        lm.group(1).strip().lower()
        for i in range(toc_start, min(toc_end, len(lines)) + 1)
        for lm in re.finditer(r"\[[^\]]+\]\(#([^)]+)\)", lines[i - 1])
    ]
    valid_slugs = {h[2].lower() for h in headings}
    covered_h2 = all(h[2].lower() in existing_links for h in h2s)
    all_anchors_valid = bool(existing_links) and all(a in valid_slugs for a in existing_links)
    if covered_h2 and all_anchors_valid:
        return False

    trailing_hr = False
    for i in range(toc_end - 1, toc_start - 1, -1):
        if lines[i].strip() == "---":
            trailing_hr = True
            break
        if lines[i].strip() != "":
            break
    if trailing_hr:
        toc_lines.extend(["", "---"])
    toc_lines.append("")

    new_lines = lines[: toc_start - 1] + toc_lines + lines[toc_end:]
    md_path.write_text(nl.join(new_lines) + (nl if raw.endswith(("\n", "\r\n")) else ""), encoding="utf-8")
    return True


def build_requirements_trace_fragment(kb_root: Path, ledger_entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []

    for entry in ledger_entries:
        node_id = entry["id"]
        nodes.append(
            {
                "id": node_id,
                "label": node_id,
                "type": entry["type"],
                "layer": "inception" if entry["type"] in ("PRD", "BRD", "ANALYTICS", "prd", "brd", "tracking") else "specification",
                "status": entry["status"],
                "path": entry["path"],
                "owner_role": entry.get("owner_role", "principal-architect"),
                "downstream_services": entry.get("downstream_services", []),
            }
        )
        for up_ref in entry.get("upstream_refs", []):
            edges.append(
                {
                    "source": node_id,
                    "target": up_ref,
                    "type": "DERIVES_FROM",
                    "status": entry["status"],
                }
            )
            edges.append(
                {
                    "source": up_ref,
                    "target": node_id,
                    "type": "REQUIREMENT_TARGETS_CONTRACT",
                    "status": entry["status"],
                }
            )

    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fragment = {
        "fragment_id": "requirements-trace",
        "generated_at": now_iso,
        "nodes": nodes,
        "edges": edges,
    }
    save_json(kb_root / "graph" / "fragments" / "requirements-trace.json", fragment)
    save_json(kb_root / "graph" / "fragments" / "inception-lineage.json", fragment)
    return fragment


def merge_fragments_and_stitch(kb_root: Path) -> Dict[str, Any]:
    fragments_dir = kb_root / "graph" / "fragments"
    nodes_by_id: Dict[str, Dict[str, Any]] = {}
    edges: List[Dict[str, Any]] = []
    edge_keys: Set[Tuple[str, str, str]] = set()

    def add_node(nid: str, obj: Dict[str, Any]) -> None:
        if nid:
            nodes_by_id[nid] = obj

    def add_edge(src: str, tgt: str, etype: str, meta: Dict[str, Any] = None) -> None:
        key = (src, tgt, etype)
        if key not in edge_keys and src and tgt:
            edge_keys.add(key)
            edge_obj = {"source": src, "target": tgt, "type": etype}
            if meta:
                edge_obj.update(meta)
            edges.append(edge_obj)

    for frag_file in sorted(fragments_dir.glob("*.json")):
        frag = load_json(frag_file, {})
        # Support both generic {nodes, edges} fragments and rich KB.md repo fragments
        for n in frag.get("nodes", []):
            add_node(n.get("id", ""), n)
        for e in frag.get("edges", []):
            add_edge(e.get("source", ""), e.get("target", ""), e.get("type", "RELATED_TO"), e)

        svc_name = frag.get("service_name")
        if svc_name:
            svc_id = f"service:{svc_name}"
            svc_node = {
                "id": svc_id,
                "label": svc_name,
                "type": frag.get("archetype", "microservice"),
                "layer": "service",
                "status": frag.get("lifecycle_status", "IMPLEMENTED"),
                "domain": frag.get("domain", "core"),
            }
            if frag.get("commit_sha"):
                svc_node["commit_sha"] = frag.get("commit_sha")
            branch_val = frag.get("branch") or frag.get("source_branch")
            if branch_val:
                svc_node["branch"] = branch_val
            add_node(svc_id, svc_node)
            for mod in frag.get("backend_modules", []):
                mod_id = f"module:{svc_name}:{mod.get('module_id')}"
                add_node(mod_id, {"id": mod_id, "label": mod.get("module_id"), "type": mod.get("type", "MODULE"), "layer": "backend_module", "status": "IMPLEMENTED"})
                add_edge(mod_id, svc_id, "MODULE_BELONGS_TO_SERVICE")
            for api in frag.get("exposes_apis", []):
                method = api.get("method", "GET").upper()
                norm_p = normalize_api_path(api.get("normalized_path") or api.get("path", ""))
                ep_id = f"api:{svc_name}:{method}:{norm_p}"
                add_node(
                    ep_id,
                    {
                        "id": ep_id,
                        "label": f"{method} {norm_p}",
                        "type": "OPENAPI_ENDPOINT",
                        "layer": "api",
                        "service": svc_name,
                        "method": method,
                        "http_path": norm_p,
                        "status": api.get("lifecycle_status", "IMPLEMENTED"),
                    },
                )
                add_edge(svc_id, ep_id, "SERVICE_EXPOSES_API")
                if api.get("handled_by_module"):
                    add_edge(ep_id, f"module:{svc_name}:{api.get('handled_by_module')}", "API_HANDLED_BY_MODULE")
            for db in frag.get("databases", []):
                db_type = db.get("type") or db.get("engine") or "database"
                entities = db.get("entities") if db.get("entities") is not None else db.get("tables", [])
                schema_label = db.get("schema_file") or f"{svc_name} ({db_type})"
                schema_id = f"db:{svc_name}:{db_type}" if db.get("type") or db.get("engine") else f"db:{svc_name}"
                db_node = {
                    "id": schema_id,
                    "label": schema_label,
                    "type": "DB_SCHEMA",
                    "layer": "database",
                    "db_type": db_type,
                    "entities": entities,
                    "status": db.get("lifecycle_status", "IMPLEMENTED"),
                }
                if db.get("schema_file"):
                    db_node["path"] = db.get("schema_file")
                add_node(schema_id, db_node)
                add_edge(svc_id, schema_id, "SERVICE_OWNED_SCHEMA")

            for ev_field, edge_type in (("publishes_events", "PUBLISHES_EVENT"), ("subscribes_events", "SUBSCRIBES_EVENT")):
                for ev in frag.get(ev_field, []) or []:
                    if isinstance(ev, dict):
                        topic = str(ev.get("topic") or ev.get("channel") or ev.get("name") or "").strip()
                        ev_status = str(ev.get("status") or ev.get("lifecycle_status") or "IMPLEMENTED")
                        ev_meta: Dict[str, Any] = {}
                        for k in ("broker", "group_id", "schema_ref"):
                            if ev.get(k):
                                ev_meta[k] = ev.get(k)
                    else:
                        topic = str(ev).strip()
                        ev_status = "IMPLEMENTED"
                        ev_meta = {}
                    if not topic:
                        continue
                    topic_id = f"event:{topic}"
                    if topic_id not in nodes_by_id:
                        nodes_by_id[topic_id] = {
                            "id": topic_id,
                            "label": topic,
                            "type": "EVENT_TOPIC",
                            "layer": "messaging",
                            "status": ev_status,
                        }
                    if edge_type == "PUBLISHES_EVENT":
                        add_edge(svc_id, topic_id, edge_type, ev_meta or None)
                    else:
                        add_edge(topic_id, svc_id, edge_type, ev_meta or None)

            fh = frag.get("frontend_hierarchy", {})
            if fh:
                for r in fh.get("tier1_routes", []):
                    rid = r.get("route_id") or f"route:{svc_name}:{r.get('path')}"
                    add_node(rid, {"id": rid, "label": r.get("path"), "type": "TIER_1_ROUTE", "layer": "frontend", "status": "IMPLEMENTED"})
                    if r.get("target_page_or_screen"):
                        add_edge(rid, f"page:{svc_name}:{r['target_page_or_screen']}", "ROUTE_MOUNTS_PAGE")
                for p in fh.get("tier2_pages_or_screens", []):
                    pid = f"page:{svc_name}:{p.get('name')}"
                    add_node(pid, {"id": pid, "label": p.get("name"), "type": "TIER_2_PAGE_OR_SCREEN", "layer": "frontend", "status": "IMPLEMENTED", "triggers_api_calls": p.get("triggers_api_calls", [])})
                    for fcomp in p.get("renders_tier3_features", []):
                        add_edge(pid, f"feature:{svc_name}:{fcomp}", "PAGE_RENDERS_FEATURE")
                    for scomp in p.get("renders_tier4_shared", []):
                        add_edge(pid, f"shared:{svc_name}:{scomp}", "FEATURE_RENDERS_SHARED")
                for fc in fh.get("tier3_feature_components", []):
                    fcid = f"feature:{svc_name}:{fc.get('name')}"
                    add_node(fcid, {"id": fcid, "label": fc.get("name"), "type": "TIER_3_FEATURE_COMPONENT", "layer": "frontend", "status": "IMPLEMENTED"})
                    for scomp in fc.get("renders_tier4_shared", []):
                        add_edge(fcid, f"shared:{svc_name}:{scomp}", "FEATURE_RENDERS_SHARED")
                for sc in fh.get("tier4_shared_components", []):
                    scid = f"shared:{svc_name}:{sc.get('name')}"
                    add_node(scid, {"id": scid, "label": sc.get("name"), "type": "TIER_4_SHARED_ATOMIC", "layer": "frontend", "status": "IMPLEMENTED"})

    # Stitch Frontend -> OpenAPI Endpoint via normalized API paths (supports multiple services sharing a path like /health)
    openapi_by_norm_path: Dict[Tuple[str, str], List[str]] = {}
    for nid, node in nodes_by_id.items():
        if node.get("type") in ("OPENAPI_ENDPOINT", "ENDPOINT"):
            method = str(node.get("method", "GET")).upper()
            norm_p = normalize_api_path(str(node.get("http_path", node.get("path", ""))))
            openapi_by_norm_path.setdefault((method, norm_p), []).append(nid)

    for nid, node in nodes_by_id.items():
        for api_call in node.get("triggers_api_calls", []):
            if isinstance(api_call, dict):
                m = str(api_call.get("method", "GET")).upper()
                p = normalize_api_path(str(api_call.get("normalized_path") or api_call.get("raw_path") or api_call.get("path", "")))
            else:
                parts = str(api_call).strip().split(" ", 1)
                m = parts[0].upper() if len(parts) == 2 else "GET"
                p = normalize_api_path(parts[-1])
            for target_ep in openapi_by_norm_path.get((m, p), []):
                add_edge(nid, target_ep, "PAGE_CALLS_API", {"normalized_path": f"{m} {p}"})

    # Compute dynamic graph schema directly from actual nodes and edges (zero hardcoded archetypes)
    node_list = list(nodes_by_id.values())
    node_type_counts: Dict[str, int] = {}
    node_layer_meta: Dict[str, Dict[str, Any]] = {}
    status_counts: Dict[str, int] = {}
    edge_type_counts: Dict[str, int] = {}
    discovered_fields: Set[str] = set()

    for node in node_list:
        ntype = str(node.get("type") or "UNCLASSIFIED")
        nlayer = str(node.get("layer") or "unclassified")
        nstatus = str(node.get("status") or "UNKNOWN")
        node_type_counts[ntype] = node_type_counts.get(ntype, 0) + 1
        status_counts[nstatus] = status_counts.get(nstatus, 0) + 1
        layer_entry = node_layer_meta.setdefault(nlayer, {"count": 0, "types": []})
        layer_entry["count"] += 1
        if ntype not in layer_entry["types"]:
            layer_entry["types"].append(ntype)
        for k in node.keys():
            discovered_fields.add(str(k))

    for layer_entry in node_layer_meta.values():
        layer_entry["types"].sort()

    for edge in edges:
        etype = str(edge.get("type") or "RELATED_TO")
        edge_type_counts[etype] = edge_type_counts.get(etype, 0) + 1

    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    system_graph = {
        "version": "10.3.5",
        "generated_at": now_iso,
        "supported_edge_types": EDGE_TYPES,
        "schema": {
            "node_types": dict(sorted(node_type_counts.items())),
            "node_layers": dict(sorted(node_layer_meta.items())),
            "edge_types": dict(sorted(edge_type_counts.items())),
            "statuses": dict(sorted(status_counts.items())),
            "node_fields": sorted(discovered_fields),
        },
        "summary": {
            "total_nodes": len(node_list),
            "total_edges": len(edges),
            "distinct_node_types": len(node_type_counts),
            "distinct_layers": len(node_layer_meta),
            "distinct_edge_types": len(edge_type_counts),
        },
        "nodes": node_list,
        "edges": edges,
    }
    save_json(kb_root / "graph" / "system-graph.json", system_graph)
    return system_graph


def generate_catalog_rollups(kb_root: Path, system_graph: Dict[str, Any], ledger_entries: List[Dict[str, Any]]) -> None:
    now_date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    # 1. catalog/SYSTEM_MAP.md
    sys_map_path = kb_root / "catalog" / "SYSTEM_MAP.md"
    node_rows = "\n".join(
        f"| `{e['id']}` | `{e['type']}` | **{e['status']}** | `{e['path']}` | {', '.join(e.get('upstream_refs', [])) or '—'} |"
        for e in ledger_entries
    )
    if not node_rows:
        node_rows = "| _No artifacts indexed yet_ | — | — | — | — |"

    sys_map_md = f"""---
id: doc:system-map
type: domain
status: IMPLEMENTED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: {now_date}
---

# Master System & Traceability Map

## Table of Contents
- [Executive Overview](#executive-overview)
- [End-to-End Traceability Matrix](#end-to-end-traceability-matrix)
- [Cross-Layer Topology Diagram](#cross-layer-topology-diagram)

## Executive Overview
- **Total Indexed Graph Nodes**: {system_graph['summary']['total_nodes']}
- **Total Cross-Layer Edges**: {system_graph['summary']['total_edges']}
- **Last Synchronized**: {now_date}

## End-to-End Traceability Matrix
| Artifact ID | Type | Lifecycle Status | Catalog Path | Upstream Lineage |
| :--- | :--- | :--- | :--- | :--- |
{node_rows}

## Cross-Layer Topology Diagram
```mermaid
flowchart LR
    PRD["PRD (catalog/inception/prd/)"] --> BRD["BRD (catalog/inception/brd/)"]
    BRD --> UI["4-Tier UI & DESIGN.md (catalog/frontend/)"]
    BRD --> API["OpenAPI 3.x Contracts (catalog/openapi/)"]
    UI --> API
    API --> SVC["Microservices & Workflows (catalog/services/)"]
    SVC --> DB[("Database Schemas (catalog/database/schemas/)")]
```
"""
    sys_map_path.write_text(sys_map_md, encoding="utf-8")

    # 2. catalog/database/ER_DIAGRAMS.md
    er_path = kb_root / "catalog" / "database" / "ER_DIAGRAMS.md"
    if not er_path.exists():
        er_md = f"""---
id: doc:database-er-diagrams
type: database
status: IMPLEMENTED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: {now_date}
---

# Master Database Entity-Relationship Diagrams

## Table of Contents
- [Cross-Service Ownership Matrix](#cross-service-ownership-matrix)
- [Entity-Relationship Diagram](#entity-relationship-diagram)

## Cross-Service Ownership Matrix
| Service | Database Engine | Schema Path | Lifecycle Status |
| :--- | :--- | :--- | :--- |
| _Populated by `kb-service-worker`_ | PostgreSQL / SQL | `catalog/database/schemas/` | `PROPOSED` / `IMPLEMENTED` |

## Entity-Relationship Diagram
```mermaid
erDiagram
    USERS ||--o{{ ORDERS : places
    USERS {{
        uuid id PK
        string email UK
        timestamp created_at
    }}
    ORDERS {{
        uuid id PK
        uuid user_id FK
        string status
    }}
```
"""
        er_path.write_text(er_md, encoding="utf-8")

    # 3. catalog/frontend/DESIGN.md
    design_path = kb_root / "catalog" / "frontend" / "DESIGN.md"
    if not design_path.exists():
        design_md = f"""---
id: doc:frontend-design-tokens
type: frontend
status: PROPOSED
owner_agent: product-designer
upstream_refs: []
downstream_services: []
last_verified: {now_date}
---

# Master Frontend Design System & Token Specification (`DESIGN.md`)

## Table of Contents
- [Color Tokens](#color-tokens)
- [Typography Scale](#typography-scale)
- [Spacing & Layout Grid](#spacing--layout-grid)
- [Component Surface Tokens](#component-surface-tokens)

## Color Tokens
| Token Name | Light Mode Hex | Dark Mode Hex | Semantic Usage |
| :--- | :--- | :--- | :--- |
| `--color-primary` | `#2563EB` | `#3B82F6` | Primary CTAs, active navigation |
| `--color-surface` | `#FFFFFF` | `#0F172A` | Cards, sheets, primary backgrounds |
| `--color-status-success` | `#16A34A` | `#22C55E` | `IMPLEMENTED` badges, verified states |
| `--color-status-warning` | `#D97706` | `#F59E0B` | `APPROVED` / `PROPOSED` states |
| `--color-status-danger` | `#DC2626` | `#EF4444` | `DRIFTED` badges, destructive actions |

## Typography Scale
- **Primary Font Family**: `Inter, system-ui, sans-serif`
- **Monospace Font Family**: `JetBrains Mono, monospace`

## Spacing & Layout Grid
- **Base Unit**: `4px` (`0.25rem`) spatial scale (`4px`, `8px`, `12px`, `16px`, `24px`, `32px`, `48px`).

## Component Surface Tokens
- **Tier 4 Shared Atomic Primitives**: Standardized border radii (`6px` controls, `12px` cards), focus rings, and elevation shadows.
"""
        design_path.write_text(design_md, encoding="utf-8")

    # 4. catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md
    oas_guide_path = kb_root / "catalog" / "openapi" / "OPENAPI_SPECIFICATION_GUIDE.md"
    if not oas_guide_path.exists():
        oas_md = f"""---
id: doc:openapi-specification-guide
type: openapi
status: IMPLEMENTED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: {now_date}
---

# OpenAPI 3.0/3.1 Specification & Governance Guide

## Table of Contents
- [Contract Lifecycle Metadata](#contract-lifecycle-metadata)
- [Endpoint Cross-Reference Catalog](#endpoint-cross-reference-catalog)

## Contract Lifecycle Metadata
Every `.openapi.json` file in `catalog/openapi/` includes `info.x-lifecycle-status` (`PROPOSED | APPROVED | IMPLEMENTED | DRIFTED | DEPRECATED`), `info.x-upstream-refs`, and operation extensions `x-backend-module` and `x-handler-function`.

## Endpoint Cross-Reference Catalog
| Service | Method & Path | Lifecycle Status | Handling Backend Module | Calling Tier 2 UI Pages | OpenAPI Spec File |
| :--- | :--- | :--- | :--- | :--- | :--- |
| _Populated by `kb-openapi-worker`_ | `GET /api/v1/...` | `PROPOSED` / `IMPLEMENTED` | `Controller` | `PageComponent` | `catalog/openapi/<service>.openapi.json` |
"""
        oas_guide_path.write_text(oas_md, encoding="utf-8")

    # 5. catalog/FULL_PLATFORM_ARCHITECTURE.md
    full_arch_path = kb_root / "catalog" / "FULL_PLATFORM_ARCHITECTURE.md"
    if not full_arch_path.exists():
        full_arch_md = f"""---
id: doc:full-platform-architecture
type: domain
status: IMPLEMENTED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: {now_date}
---

# Full Platform Architecture & Multi-Layer Lineage

## Table of Contents
- [Diagram 1: Dual-Process Lifecycle & Requirements-to-Code Traceability](#diagram-1-dual-process-lifecycle--requirements-to-code-traceability)
- [Diagram 2: Full System Context & Compute Topology](#diagram-2-full-system-context--compute-topology)
- [Diagram 3: End-to-End 4-Tier Frontend to Backend Controller Module Lineage](#diagram-3-end-to-end-4-tier-frontend-to-backend-controller-module-lineage)
- [Diagram 4: Inter-Microservice Synchronous API Dependency Graph](#diagram-4-inter-microservice-synchronous-api-dependency-graph)
- [Diagram 5: Workflows, Step Functions & Asynchronous Event Pipeline](#diagram-5-workflows-step-functions--asynchronous-event-pipeline)
- [Diagram 6: Data Ownership & Cross-Service Entity Lineage Map](#diagram-6-data-ownership--cross-service-entity-lineage-map)

## Diagram 1: Dual-Process Lifecycle & Requirements-to-Code Traceability
```mermaid
flowchart LR
    PRD["PRD (PROPOSED -> APPROVED)"] --> BRD["BRD & Analytics"]
    BRD --> DESIGN["DESIGN.md & 4-Tier UI"]
    BRD --> OAS["OpenAPI 3.x Contract"]
    BRD --> SQL["Database Schema (.sql)"]
    OAS --> CODE["Target Repos (IMPLEMENTED / DRIFTED)"]
```

## Diagram 2: Full System Context & Compute Topology
```mermaid
flowchart TD
    CDN["Ingress / API Gateway"] --> FE["Angular & Flutter Frontends"]
    CDN --> BE["Backend Microservices"]
    BE --> DB[("PostgreSQL / Databases")]
```

## Diagram 3: End-to-End 4-Tier Frontend to Backend Controller Module Lineage
```mermaid
flowchart LR
    T1["Tier 1: Route"] --> T2["Tier 2: Page / Screen"]
    T2 --> T3["Tier 3: Feature Component"]
    T3 --> T4["Tier 4: Shared Atomic Component"]
    T2 -->|PAGE_CALLS_API| EP["OpenAPI Endpoint"]
    EP -->|API_HANDLED_BY_MODULE| MOD["Backend Controller Module"]
    MOD --> DB[("Database Table")]
```

## Diagram 4: Inter-Microservice Synchronous API Dependency Graph
```mermaid
flowchart LR
    GW["API Gateway"] --> SVC_A["Core Domain Service"]
```

## Diagram 5: Workflows, Step Functions & Asynchronous Event Pipeline
```mermaid
stateDiagram-v2
    [*] --> IngestEvent
    IngestEvent --> ProcessWorkflow
    ProcessWorkflow --> [*]
```

## Diagram 6: Data Ownership & Cross-Service Entity Lineage Map
See [ER_DIAGRAMS.md](database/ER_DIAGRAMS.md) for physical and logical entity tables.
"""
        full_arch_path.write_text(full_arch_md, encoding="utf-8")

    # 6. catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md
    sad_path = kb_root / "catalog" / "SOFTWARE_ARCHITECTURE_DOCUMENT.md"
    if not sad_path.exists():
        sad_md = f"""---
id: doc:software-architecture-document
type: domain
status: PROPOSED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: {now_date}
---

# Corporate Software Architecture Document (SAD)

## Table of Contents
- [1. Introduction](#1-introduction)
- [2. Architectural Goals and Constraints](#2-architectural-goals-and-constraints)
- [3. Architectural Representation](#3-architectural-representation)
- [4. Technology Selection and Technical Stack](#4-technology-selection-and-technical-stack)
- [5. Architectural Key Decisions and Tradeoffs](#5-architectural-key-decisions-and-tradeoffs)

## 1. Introduction
- **1.1 Purpose**: Authoritative corporate architecture specification synthesized via `.agents/skills/kb-sad-generator/SKILL.md`.
- **1.2 Scope**: Dual-Process Forward Specifications + Reverse-Engineered Implementation Reality.

## 2. Architectural Goals and Constraints
> ⚠️ **[PENDING USER INPUT - ID: SAD-Q1]** _Target Availability SLA, RTO/RPO, and regional compliance constraints._

## 3. Architectural Representation
- **3.1 Logical View**: See [FULL_PLATFORM_ARCHITECTURE.md](FULL_PLATFORM_ARCHITECTURE.md).
- **3.1.2 Interface Definitions**: Linked to `catalog/openapi/*.openapi.json`.
- **3.4 Data View**: Linked to [ER_DIAGRAMS.md](database/ER_DIAGRAMS.md).
- **3.5 Cross-Cutting Concerns (All 32 Subsections)**: Error handling, Logging, Auditability, Availability, Backup, Accessibility, Capacity, Compliance, Configuration, Data Integrity, Data Retention, Data Privacy, Deployment, DR, Fault Tolerance, i18n, Interoperability, Modifiability, Performance, Portability, Reliability, Reusability (Tier 4 Atomic Components), Robustness, Scalability, Security, Testability, Throughput, Usability, Volume, Version Control, Upgrades.

## 4. Technology Selection and Technical Stack
Extracted from `state/stack-profiles.json` and `state/workspace-inventory.md`.

## 5. Architectural Key Decisions and Tradeoffs
Evaluated against the **9 Architecture Patterns Matrix** (Traditional Monolith, Modular Monolith, Microservices, SOA, Serverless, Space-Based, Cell-Based, Client-Server, Peer-to-Peer).
"""
        sad_path.write_text(sad_md, encoding="utf-8")

    # 7. catalog/MISSING_SERVICES_AUDIT.md
    missing_audit_path = kb_root / "catalog" / "MISSING_SERVICES_AUDIT.md"
    if not missing_audit_path.exists():
        missing_md = f"""---
id: doc:missing-services-audit
type: domain
status: IMPLEMENTED
owner_agent: kb-drift-auditor
upstream_refs: []
downstream_services: []
last_verified: {now_date}
---

# Missing Services & Infrastructure Reconciliation Audit

## Table of Contents
- [Audit Summary](#audit-summary)

## Audit Summary
Compares services referenced in infrastructure manifests (`catalog/infrastructure/`) and OpenAPI contracts against local sibling repositories in `state/workspace-inventory.md`.
"""
        missing_audit_path.write_text(missing_md, encoding="utf-8")

    # 8. llms.txt at KB root
    llms_lines = [
        "# Platform Knowledge Base (V10 Dual-Process AIDLC + Code Discovery)",
        "",
        "> Deterministic AI-First index of Product Requirements, Business Rules, 4-Tier Frontend Hierarchies, OpenAPI 3.x Contracts, Database Schemas, and Corporate SAD.",
        "",
        "## Core Index Files",
        "- [Master System Map](catalog/SYSTEM_MAP.md)",
        "- [Full Platform Architecture](catalog/FULL_PLATFORM_ARCHITECTURE.md)",
        "- [Corporate Software Architecture Document (SAD)](catalog/SOFTWARE_ARCHITECTURE_DOCUMENT.md)",
        "- [Frontend Design System Tokens (DESIGN.md)](catalog/frontend/DESIGN.md)",
        "- [Database ER Diagrams](catalog/database/ER_DIAGRAMS.md)",
        "- [OpenAPI Specification Guide](catalog/openapi/OPENAPI_SPECIFICATION_GUIDE.md)",
        "- [Workspace Repository Inventory](state/workspace-inventory.md)",
        "- [Feature Lifecycle Ledger](state/feature-lifecycle-ledger.json)",
        "- [System Graph JSON](graph/system-graph.json)",
        "",
        "## Catalog Artifacts",
    ]
    for e in ledger_entries:
        llms_lines.append(f"- [{e['status']}] [{e['id']} ({e['type']})]({e['path']})")
    (kb_root / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Master Knowledge Base Graph & Validate Auto-TOCs")
    parser.add_argument("--kb-root", default="auto", help="Path to the Knowledge Base root (auto-detects `docs/` in single-repo projects or `.` in multi-repo KBs)")
    args = parser.parse_args()

    kb_root = resolve_kb_root(Path(".").resolve(), args.kb_root)
    ledger_entries, _, _, _ = scan_catalog_lifecycle(kb_root)

    # 1. Build requirements-trace.json & inception-lineage.json
    build_requirements_trace_fragment(kb_root, ledger_entries)

    # 2. Merge fragments & stitch cross-layer edges
    system_graph = merge_fragments_and_stitch(kb_root)

    # 3. Generate rollup docs & llms.txt
    generate_catalog_rollups(kb_root, system_graph, ledger_entries)

    # 4. Re-scan catalog so newly created starter docs are recorded in feature-lifecycle-ledger.json
    ledger_entries, protected_contracts, documents_map, contracts_map = scan_catalog_lifecycle(kb_root)
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    save_json(
        kb_root / "state" / "feature-lifecycle-ledger.json",
        {
            "version": "10.0.0",
            "generated_at": now_iso,
            "summary": {
                "total_artifacts": len(ledger_entries),
                "PROPOSED": sum(1 for e in ledger_entries if e["status"] == "PROPOSED"),
                "APPROVED": sum(1 for e in ledger_entries if e["status"] == "APPROVED"),
                "IMPLEMENTED": sum(1 for e in ledger_entries if e["status"] == "IMPLEMENTED"),
                "DRIFTED": sum(1 for e in ledger_entries if e["status"] == "DRIFTED"),
                "DEPRECATED": sum(1 for e in ledger_entries if e["status"] == "DEPRECATED"),
            },
            "protected_contracts": protected_contracts,
            "documents": documents_map,
            "contracts": contracts_map,
            "artifacts": ledger_entries,
        },
    )

    # 5. Validate / Auto-inject or refresh Table of Contents in >50-line catalog/**/*.md, state/**/*.md & root docs
    toc_updated_count = 0
    toc_targets: List[Path] = []
    for root_doc in ["README.md", "plan.md"]:
        rp = kb_root / root_doc
        if rp.exists():
            toc_targets.append(rp)
    for folder in [kb_root / "catalog", kb_root / "state"]:
        if folder.exists():
            toc_targets.extend(sorted(folder.rglob("*.md")))
    for md_file in toc_targets:
        if ensure_markdown_toc(md_file):
            toc_updated_count += 1

    # 6. Invoke bundle_viewer_data.py
    bundler_script = Path(__file__).parent / "bundle_viewer_data.py"
    if bundler_script.exists():
        subprocess.run([sys.executable, str(bundler_script), "--kb-root", str(kb_root)], check=False)

    print(
        f"[build_master_graph] Nodes: {system_graph['summary']['total_nodes']} | "
        f"Edges: {system_graph['summary']['total_edges']} | "
        f"Auto-TOCs injected: {toc_updated_count}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
