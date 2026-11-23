#!/usr/bin/env python3
"""
bundle_viewer_data.py - Self-Contained Offline Viewer Data Bundler (`graph/viewer-bundle.js` + `viewer.html`)
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-orchestrator` skill).
Eliminates CORS errors over `file://` by bundling systemGraph, markdownDocs, openapiSpecs,
sqlSchemas, diffPatches, and sadQuestionnaire into `window.__KB_DATA__`.
Uses 100% Python 3 Standard Library (zero external dependencies).
"""

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Any, Dict

from scan_workspace import load_json, parse_yaml_frontmatter, resolve_kb_root


VIEWER_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Platform Knowledge Base — V10 Dual-Process 5-Tab Portal</title>
  <style>
    :root {
      --bg: #0f172a; --panel: #1e293b; --border: #334155; --text: #f8fafc; --muted: #94a3b8;
      --proposed: #3b82f6; --approved: #f59e0b; --implemented: #10b981; --drifted: #f43f5e; --deprecated: #64748b;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); }
    header { display: flex; justify-content: space-between; align-items: center; padding: 12px 20px; background: var(--panel); border-bottom: 1px solid var(--border); gap: 12px; flex-wrap: wrap; }
    .tabs { display: flex; gap: 8px; flex-wrap: wrap; }
    .tab-btn { background: transparent; color: var(--muted); border: 1px solid var(--border); padding: 8px 14px; border-radius: 6px; cursor: pointer; font-weight: 600; font-size: 13px; }
    .tab-btn.active { background: var(--proposed); color: white; border-color: var(--proposed); }
    .filters { display: flex; gap: 6px; align-items: center; }
    .badge { padding: 3px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; text-transform: uppercase; }
    .badge.PROPOSED { background: rgba(59,130,246,0.2); color: var(--proposed); border: 1px solid var(--proposed); }
    .badge.APPROVED { background: rgba(245,158,11,0.2); color: var(--approved); border: 1px solid var(--approved); }
    .badge.IMPLEMENTED { background: rgba(16,185,129,0.2); color: var(--implemented); border: 1px solid var(--implemented); }
    .badge.DRIFTED { background: rgba(244,63,94,0.2); color: var(--drifted); border: 1px solid var(--drifted); }
    main { display: grid; grid-template-columns: 340px 1fr; height: calc(100vh - 60px); }
    aside { background: var(--panel); border-right: 1px solid var(--border); overflow-y: auto; padding: 14px; }
    section.content { padding: 20px; overflow-y: auto; }
    .item-card { padding: 10px; border: 1px solid var(--border); border-radius: 6px; margin-bottom: 8px; cursor: pointer; }
    .item-card:hover { border-color: var(--proposed); }
    pre { background: #020617; padding: 14px; border-radius: 8px; border: 1px solid var(--border); overflow-x: auto; color: #e2e8f0; line-height: 1.5; }
  </style>
</head>
<body>
  <header>
    <div><strong>Platform Knowledge Base</strong> <span style="color:var(--muted);font-size:13px;">V10 Dual-Process Architecture</span></div>
    <div class="tabs">
      <button class="tab-btn active" onclick="switchTab('graph')">1. Interactive System Graph</button>
      <button class="tab-btn" onclick="switchTab('docs')">2. Markdown Knowledge Reader</button>
      <button class="tab-btn" onclick="switchTab('openapi')">3. OpenAPI Specification Viewer</button>
      <button class="tab-btn" onclick="switchTab('frontend')">4. 4-Tier Frontend & DESIGN.md</button>
      <button class="tab-btn" onclick="switchTab('drift')">5. Workflows, DB Schemas & Drift Audit</button>
    </div>
    <div class="filters">
      <select id="statusFilter" onchange="renderSidebar()" style="background:var(--bg);color:var(--text);border:1px solid var(--border);padding:6px;border-radius:4px;">
        <option value="ALL">All Lifecycle Statuses</option>
        <option value="PROPOSED">PROPOSED (Blue)</option>
        <option value="APPROVED">APPROVED (Amber)</option>
        <option value="IMPLEMENTED">IMPLEMENTED (Emerald)</option>
        <option value="DRIFTED">DRIFTED (Rose)</option>
      </select>
    </div>
  </header>
  <main>
    <aside id="sidebar"></aside>
    <section class="content" id="mainView"></section>
  </main>
  <script src="graph/viewer-bundle.js"></script>
  <script>
    const KB = window.__KB_DATA__ || { systemGraph: { nodes: [], edges: [] }, markdownDocs: {}, openapiSpecs: {}, sqlSchemas: {}, diffPatches: {}, sadQuestionnaire: {} };
    let currentTab = 'graph';
    function switchTab(tab) {
      currentTab = tab;
      document.querySelectorAll('.tab-btn').forEach((b, idx) => {
        b.classList.toggle('active', ['graph','docs','openapi','frontend','drift'][idx] === tab);
      });
      renderSidebar();
    }
    function renderSidebar() {
      const sb = document.getElementById('sidebar');
      const mv = document.getElementById('mainView');
      const filter = document.getElementById('statusFilter').value;
      sb.innerHTML = '';
      if (currentTab === 'graph') {
        const nodes = (KB.systemGraph && KB.systemGraph.nodes) || [];
        const edges = (KB.systemGraph && KB.systemGraph.edges) || [];
        mv.innerHTML = `<h2>End-to-End Traceability Graph (${nodes.length} nodes, ${edges.length} edges)</h2><pre>${escapeHtml(JSON.stringify(KB.systemGraph, null, 2))}</pre>`;
        nodes.forEach(n => {
          const st = n.status || 'IMPLEMENTED';
          if (filter !== 'ALL' && st !== filter) return;
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<div style="display:flex;justify-content:space-between;"><strong>${n.id}</strong><span class="badge ${st}">${st}</span></div><div style="font-size:12px;color:var(--muted)">${n.type} (${n.layer || 'catalog'})</div>`;
          div.onclick = () => { mv.innerHTML = `<h2>Node: ${n.id} <span class="badge ${st}">${st}</span></h2><pre>${escapeHtml(JSON.stringify(n, null, 2))}</pre>`; };
          sb.appendChild(div);
        });
      } else if (currentTab === 'docs') {
        Object.entries(KB.markdownDocs).forEach(([path, doc]) => {
          const st = doc.status || 'IMPLEMENTED';
          if (filter !== 'ALL' && st !== filter) return;
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<div style="display:flex;justify-content:space-between;"><strong>${doc.id || path}</strong><span class="badge ${st}">${st}</span></div><div style="font-size:12px;color:var(--muted);margin-top:4px;">${path}</div>`;
          div.onclick = () => { mv.innerHTML = `<h2>${path} <span class="badge ${st}">${st}</span></h2><pre>${escapeHtml(doc.content)}</pre>`; };
          sb.appendChild(div);
        });
      } else if (currentTab === 'openapi') {
        Object.entries(KB.openapiSpecs).forEach(([path, spec]) => {
          const st = (spec.info && spec.info['x-lifecycle-status']) || 'PROPOSED';
          if (filter !== 'ALL' && st !== filter) return;
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<strong>${(spec.info && spec.info.title) || path}</strong> <span class="badge ${st}">${st}</span><div style="font-size:12px;color:var(--muted)">${path}</div>`;
          div.onclick = () => { mv.innerHTML = `<h2>${path}</h2><pre>${escapeHtml(JSON.stringify(spec, null, 2))}</pre>`; };
          sb.appendChild(div);
        });
      } else if (currentTab === 'frontend') {
        Object.entries(KB.markdownDocs).filter(([p]) => p.startsWith('catalog/frontend/')).forEach(([path, doc]) => {
          const st = doc.status || 'PROPOSED';
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<div style="display:flex;justify-content:space-between;"><strong>${doc.id || path}</strong><span class="badge ${st}">${st}</span></div><div style="font-size:12px;color:var(--muted)">${path}</div>`;
          div.onclick = () => { mv.innerHTML = `<h2>${path} <span class="badge ${st}">${st}</span></h2><pre>${escapeHtml(doc.content)}</pre>`; };
          sb.appendChild(div);
        });
      } else if (currentTab === 'drift') {
        Object.entries(KB.sqlSchemas).forEach(([path, sql]) => {
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<strong>[SQL] ${path}</strong>`;
          div.onclick = () => { mv.innerHTML = `<h2>${path}</h2><pre>${escapeHtml(sql)}</pre>`; };
          sb.appendChild(div);
        });
        Object.entries(KB.diffPatches).forEach(([name, patch]) => {
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<strong>[DRIFT PATCH] ${name}</strong> <span class="badge DRIFTED">DRIFTED</span>`;
          div.onclick = () => { mv.innerHTML = `<h2>state/diffs/${name}</h2><pre>${escapeHtml(patch)}</pre>`; };
          sb.appendChild(div);
        });
      }
    }
    function escapeHtml(s) {
      return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    }
    renderSidebar();
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Bundle Knowledge Base Data into graph/viewer-bundle.js")
    parser.add_argument("--kb-root", default="auto", help="Path to the Knowledge Base root (auto-detects `docs/` in single-repo projects or `.` in multi-repo KBs)")
    args = parser.parse_args()

    kb_root = resolve_kb_root(Path(".").resolve(), args.kb_root)
    system_graph = load_json(kb_root / "graph" / "system-graph.json", {"nodes": [], "edges": []})
    sad_questionnaire = load_json(kb_root / "state" / "sad-questionnaire.json", {})
    lifecycle_ledger = load_json(kb_root / "state" / "feature-lifecycle-ledger.json", {"artifacts": []})

    status_by_path: Dict[str, Dict[str, Any]] = {
        a["path"]: a for a in lifecycle_ledger.get("artifacts", []) if "path" in a
    }

    markdown_docs: Dict[str, Any] = {}
    openapi_specs: Dict[str, Any] = {}
    sql_schemas: Dict[str, str] = {}
    diff_patches: Dict[str, str] = {}

    for root_doc in ["README.md", "plan.md", "AIDLC_BLUEPRINT.md", "KB_PLAYBOOK.md"]:
        rd_path = kb_root / root_doc
        if rd_path.exists():
            txt = rd_path.read_text(encoding="utf-8", errors="ignore")
            fm = parse_yaml_frontmatter(txt)
            markdown_docs[root_doc] = {
                "id": fm.get("id", f"doc:{rd_path.stem}"),
                "type": fm.get("type", "domain"),
                "status": fm.get("status", "IMPLEMENTED"),
                "content": txt,
            }

    for folder_name in ["catalog", "state"]:
        folder = kb_root / folder_name
        if not folder.exists():
            continue
        for f in sorted(folder.rglob("*")):
            if not f.is_file() or f.name == ".gitkeep":
                continue
            rel = f.relative_to(kb_root).as_posix()
            meta = status_by_path.get(rel, {})
            if f.suffix.lower() == ".md":
                txt = f.read_text(encoding="utf-8", errors="ignore")
                fm = parse_yaml_frontmatter(txt)
                markdown_docs[rel] = {
                    "id": meta.get("id") or fm.get("id") or f.stem,
                    "type": meta.get("type") or fm.get("type") or "DOC",
                    "status": meta.get("status") or fm.get("status") or "IMPLEMENTED",
                    "content": txt,
                }
            elif f.suffix.lower() == ".json" and "openapi" in rel:
                openapi_specs[rel] = load_json(f, {})
            elif f.suffix.lower() == ".sql":
                sql_schemas[rel] = f.read_text(encoding="utf-8", errors="ignore")

    diffs_dir = kb_root / "state" / "diffs"
    if diffs_dir.exists():
        for pf in sorted(diffs_dir.glob("*.patch")):
            diff_patches[pf.name] = pf.read_text(encoding="utf-8", errors="ignore")

    payload = {
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "systemGraph": system_graph,
        "markdownDocs": markdown_docs,
        "openapiSpecs": openapi_specs,
        "sqlSchemas": sql_schemas,
        "diffPatches": diff_patches,
        "sadQuestionnaire": sad_questionnaire,
    }

    bundle_path = kb_root / "graph" / "viewer-bundle.js"
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    bundle_js = "window.__KB_DATA__ = " + json.dumps(payload, indent=2, ensure_ascii=False) + ";\n"
    bundle_path.write_text(bundle_js, encoding="utf-8")

    viewer_path = kb_root / "viewer.html"
    if not viewer_path.exists():
        viewer_path.write_text(VIEWER_HTML_TEMPLATE, encoding="utf-8")

    print(
        f"[bundle_viewer_data] Bundled {len(markdown_docs)} docs, {len(openapi_specs)} OpenAPI specs, "
        f"{len(sql_schemas)} SQL schemas, {len(diff_patches)} diff patches -> {bundle_path.name} ({viewer_path.name})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
