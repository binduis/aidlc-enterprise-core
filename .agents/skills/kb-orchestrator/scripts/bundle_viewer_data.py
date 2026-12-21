#!/usr/bin/env python3
"""
bundle_viewer_data.py - Self-Contained Offline Viewer Data Bundler (`graph/viewer-bundle.js` + `viewer.html`)
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-orchestrator` skill).
Eliminates CORS errors over `file://` by bundling systemGraph, markdownDocs, openapiSpecs,
sqlSchemas, diffPatches, and sadQuestionnaire into `window.__KB_DATA__`.
Generates a 100% node-driven Tab 1 Interactive System Graph built directly from
`graph/system-graph.json` nodes and edges (zero hardcoded generic archetypes or placeholders).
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
  <script src="https://unpkg.com/cytoscape@3.30.2/dist/cytoscape.min.js"></script>
  <style>
    :root {
      --bg: #0b1120; --panel: #111827; --panel-2: #1e293b; --border: #334155;
      --text: #f8fafc; --muted: #94a3b8; --accent: #38bdf8;
      --proposed: #3b82f6; --approved: #f59e0b; --implemented: #10b981; --drifted: #f43f5e; --deprecated: #64748b;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: var(--bg); color: var(--text); height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
    header { display: flex; justify-content: space-between; align-items: center; padding: 10px 16px; background: var(--panel); border-bottom: 1px solid var(--border); gap: 10px; flex-wrap: wrap; flex-shrink: 0; }
    .brand { display: flex; align-items: baseline; gap: 8px; }
    .brand strong { font-size: 15px; letter-spacing: 0.2px; }
    .brand span { color: var(--muted); font-size: 12px; }
    .tabs { display: flex; gap: 6px; flex-wrap: wrap; }
    .tab-btn { background: transparent; color: var(--muted); border: 1px solid var(--border); padding: 6px 12px; border-radius: 6px; cursor: pointer; font-weight: 600; font-size: 12px; transition: all 0.15s; }
    .tab-btn:hover { color: var(--text); border-color: var(--accent); }
    .tab-btn.active { background: var(--proposed); color: #fff; border-color: var(--proposed); }
    .header-meta { display: flex; gap: 8px; align-items: center; font-size: 12px; color: var(--muted); }
    select, input[type="search"], input[type="text"] { background: var(--bg); color: var(--text); border: 1px solid var(--border); padding: 6px 9px; border-radius: 6px; font-size: 12px; outline: none; }
    select:focus, input:focus { border-color: var(--accent); }
    .btn { background: var(--panel-2); color: var(--text); border: 1px solid var(--border); padding: 5px 10px; border-radius: 6px; cursor: pointer; font-size: 12px; font-weight: 600; }
    .btn:hover { border-color: var(--accent); color: var(--accent); }
    .btn.active { background: rgba(56, 189, 248, 0.18); border-color: var(--accent); color: var(--accent); }
    .btn-sm { padding: 3px 8px; font-size: 11px; }
    .badge { display: inline-flex; align-items: center; padding: 2px 7px; border-radius: 999px; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.3px; border: 1px solid var(--border); background: rgba(148,163,184,0.14); color: var(--text); }
    .badge.PROPOSED { background: rgba(59,130,246,0.18); color: #60a5fa; border-color: var(--proposed); }
    .badge.APPROVED { background: rgba(245,158,11,0.18); color: #fbbf24; border-color: var(--approved); }
    .badge.IMPLEMENTED { background: rgba(16,185,129,0.18); color: #34d399; border-color: var(--implemented); }
    .badge.DRIFTED { background: rgba(244,63,94,0.18); color: #fb7185; border-color: var(--drifted); }
    .badge.DEPRECATED { background: rgba(100,116,139,0.2); color: #cbd5e1; border-color: var(--deprecated); }

    /* Layouts */
    main { flex: 1; min-height: 0; display: grid; grid-template-columns: 320px 1fr; }
    main.graph-mode { grid-template-columns: 310px 1fr 360px; }
    aside { background: var(--panel); border-right: 1px solid var(--border); overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 12px; }
    aside.inspector { border-right: none; border-left: 1px solid var(--border); }
    section.content { position: relative; overflow-y: auto; padding: 18px; min-width: 0; }
    section.content.graph-canvas-wrap { padding: 0; overflow: hidden; display: flex; flex-direction: column; background: radial-gradient(circle at 1px 1px, #1e293b 1px, transparent 0); background-size: 22px 22px; }

    /* Graph toolbar & canvas */
    .graph-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 8px 12px; background: rgba(17,24,39,0.92); border-bottom: 1px solid var(--border); flex-wrap: wrap; z-index: 5; }
    .toolbar-group { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    .stat-pill { font-size: 11px; color: var(--muted); background: var(--bg); border: 1px solid var(--border); padding: 4px 8px; border-radius: 6px; }
    .stat-pill strong { color: var(--text); }
    #cy { flex: 1; width: 100%; height: 100%; min-height: 360px; }
    #graphFallback { flex: 1; overflow-y: auto; padding: 16px; display: none; }

    /* Sidebar sections */
    .panel-box { border: 1px solid var(--border); border-radius: 8px; background: rgba(15,23,42,0.65); padding: 10px; }
    .panel-title { display: flex; justify-content: space-between; align-items: center; font-size: 11px; text-transform: uppercase; letter-spacing: 0.6px; color: var(--muted); font-weight: 700; margin-bottom: 8px; }
    .preset-grid { display: flex; flex-wrap: wrap; gap: 5px; }
    .preset-btn { background: var(--bg); color: var(--text); border: 1px solid var(--border); padding: 4px 8px; border-radius: 999px; font-size: 11px; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; }
    .preset-btn:hover { border-color: var(--accent); }
    .preset-btn.active { background: rgba(56,189,248,0.18); border-color: var(--accent); color: var(--accent); font-weight: 600; }
    .count-chip { font-size: 10px; padding: 1px 5px; border-radius: 999px; background: var(--panel-2); color: var(--muted); font-variant-numeric: tabular-nums; }

    .layer-group { margin-bottom: 10px; border-bottom: 1px solid rgba(51,65,85,0.5); padding-bottom: 8px; }
    .layer-group:last-child { margin-bottom: 0; border-bottom: none; padding-bottom: 0; }
    .layer-header { display: flex; justify-content: space-between; align-items: center; font-size: 12px; font-weight: 700; margin-bottom: 5px; cursor: pointer; }
    .type-row { display: flex; align-items: center; justify-content: space-between; gap: 6px; padding: 3px 4px; border-radius: 5px; font-size: 12px; cursor: pointer; }
    .type-row:hover { background: rgba(51,65,85,0.35); }
    .type-label { display: flex; align-items: center; gap: 6px; min-width: 0; overflow: hidden; }
    .type-label span.name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .swatch { width: 11px; height: 11px; flex-shrink: 0; display: inline-block; border: 1.5px solid rgba(255,255,255,0.35); }
    .swatch.shape-ellipse { border-radius: 50%; }
    .swatch.shape-diamond { transform: rotate(45deg); width: 9px; height: 9px; margin: 1px; }
    .swatch.shape-round-rectangle, .swatch.shape-cut-rectangle { border-radius: 3px; }
    .swatch.shape-hexagon, .swatch.shape-round-octagon, .swatch.shape-barrel, .swatch.shape-tag, .swatch.shape-vee, .swatch.shape-round-pentagon { border-radius: 2px; }

    /* Search results */
    .search-results { max-height: 180px; overflow-y: auto; margin-top: 6px; display: flex; flex-direction: column; gap: 4px; }
    .search-hit { padding: 6px 8px; border: 1px solid var(--border); border-radius: 6px; background: var(--bg); cursor: pointer; font-size: 11px; }
    .search-hit:hover { border-color: var(--accent); }
    .search-hit .hit-title { font-weight: 600; color: var(--text); display: flex; justify-content: space-between; gap: 6px; }
    .search-hit .hit-sub { color: var(--muted); font-size: 10px; margin-top: 2px; word-break: break-all; }

    /* Inspector */
    .prop-table { width: 100%; border-collapse: collapse; font-size: 12px; }
    .prop-table tr { border-bottom: 1px solid rgba(51,65,85,0.45); }
    .prop-table th { text-align: left; color: var(--muted); font-weight: 600; padding: 6px 6px 6px 0; vertical-align: top; width: 38%; word-break: break-word; }
    .prop-table td { color: var(--text); padding: 6px 0; vertical-align: top; word-break: break-word; }
    .val-chip { display: inline-block; background: var(--panel-2); border: 1px solid var(--border); border-radius: 4px; padding: 1px 6px; margin: 1px 3px 1px 0; font-size: 11px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
    .neighbour-group { margin-bottom: 10px; }
    .neighbour-edge-tag { font-size: 10px; font-weight: 700; color: var(--accent); text-transform: uppercase; letter-spacing: 0.4px; margin-bottom: 4px; }
    .neighbour-item { display: flex; justify-content: space-between; align-items: center; gap: 6px; padding: 6px 8px; border: 1px solid var(--border); border-radius: 6px; margin-bottom: 4px; cursor: pointer; background: var(--bg); font-size: 12px; }
    .neighbour-item:hover { border-color: var(--accent); background: rgba(56,189,248,0.08); }
    .neighbour-meta { font-size: 10px; color: var(--muted); }

    /* Standard list cards for Tabs 2-5 */
    .item-card { padding: 10px; border: 1px solid var(--border); border-radius: 6px; margin-bottom: 8px; cursor: pointer; background: rgba(15,23,42,0.55); }
    .item-card:hover { border-color: var(--accent); }
    pre { background: #020617; padding: 14px; border-radius: 8px; border: 1px solid var(--border); overflow-x: auto; color: #e2e8f0; line-height: 1.5; font-size: 12px; white-space: pre-wrap; word-break: break-word; }
    .empty-state { padding: 24px; text-align: center; color: var(--muted); font-size: 13px; border: 1px dashed var(--border); border-radius: 8px; }
    @media (max-width: 1100px) {
      main.graph-mode { grid-template-columns: 260px 1fr 300px; }
    }
    @media (max-width: 860px) {
      main, main.graph-mode { grid-template-columns: 1fr; overflow-y: auto; }
      aside.inspector { border-left: none; border-top: 1px solid var(--border); }
    }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <strong>Platform Knowledge Base</strong>
      <span id="kbSubtitle">V10 Dual-Process Portal</span>
    </div>
    <div class="tabs">
      <button class="tab-btn active" onclick="switchTab('graph')">1. System Graph</button>
      <button class="tab-btn" onclick="switchTab('docs')">2. Markdown Reader</button>
      <button class="tab-btn" onclick="switchTab('openapi')">3. OpenAPI Studio</button>
      <button class="tab-btn" onclick="switchTab('frontend')">4. 4-Tier Frontend &amp; DESIGN.md</button>
      <button class="tab-btn" onclick="switchTab('drift')">5. Schemas &amp; Drift Audit</button>
    </div>
    <div class="header-meta">
      <select id="statusFilter" onchange="onStatusFilterChange()" title="Filter by discovered lifecycle status">
        <option value="ALL">All Statuses</option>
      </select>
    </div>
  </header>

  <main id="appMain" class="graph-mode">
    <aside id="sidebar"></aside>
    <section class="content" id="mainView"></section>
    <aside class="inspector" id="inspectorPanel"></aside>
  </main>

  <script src="graph/viewer-bundle.js"></script>
  <script>
    const KB = window.__KB_DATA__ || { systemGraph: { nodes: [], edges: [] }, markdownDocs: {}, openapiSpecs: {}, sqlSchemas: {}, diffPatches: {}, sadQuestionnaire: {} };

    // Deterministic palettes driven purely by the project's discovered node.type and node.layer values
    const TYPE_PALETTE = [
      '#38bdf8', '#818cf8', '#34d399', '#fbbf24', '#c084fc', '#fb7185',
      '#2dd4bf', '#fb923c', '#60a5fa', '#e879f9', '#a3e635', '#f472b6',
      '#22d3ee', '#facc15', '#f87171', '#94a3b8'
    ];
    const LAYER_SHAPES = [
      'round-rectangle', 'ellipse', 'hexagon', 'diamond', 'barrel',
      'tag', 'cut-rectangle', 'round-octagon', 'vee', 'round-pentagon'
    ];
    const STATUS_COLORS = {
      PROPOSED: '#3b82f6',
      APPROVED: '#f59e0b',
      IMPLEMENTED: '#10b981',
      DRIFTED: '#f43f5e',
      DEPRECATED: '#64748b'
    };

    let currentTab = 'graph';
    let cyInstance = null;
    let graphModel = null;
    let graphState = {
      activePreset: 'ALL',
      enabledTypes: new Set(),
      enabledEdgeTypes: new Set(),
      statusFilter: 'ALL',
      searchQuery: '',
      selectedNodeId: null,
      lineageMode: 'full', // 'full' | '1hop'
      layoutName: 'breadthfirst'
    };

    function escapeHtml(s) {
      return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function jsArg(s) {
      return escapeHtml(String(s == null ? '' : s).replace(/\\\\/g, '\\\\\\\\').replace(/'/g, "\\\\'"));
    }

    function stableHash(str) {
      let h = 2166136261;
      for (let i = 0; i < str.length; i++) {
        h ^= str.charCodeAt(i);
        h = Math.imul(h, 16777619);
      }
      return Math.abs(h);
    }

    function formatLabel(raw) {
      return String(raw || 'unclassified').replace(/[_-]+/g, ' ').replace(/\\b\\w/g, c => c.toUpperCase());
    }

    function flattenSearchValues(obj, prefix = '') {
      const parts = [];
      if (obj == null) return parts;
      if (typeof obj !== 'object') {
        parts.push(String(obj));
        if (prefix) parts.push(prefix + ':' + String(obj));
        return parts;
      }
      if (Array.isArray(obj)) {
        obj.forEach(item => parts.push(...flattenSearchValues(item, prefix)));
        return parts;
      }
      Object.entries(obj).forEach(([k, v]) => {
        const nextPrefix = prefix ? `${prefix}.${k}` : k;
        parts.push(...flattenSearchValues(v, nextPrefix));
      });
      return parts;
    }

    function buildGraphModel() {
      const sg = KB.systemGraph || { nodes: [], edges: [] };
      const rawNodes = Array.isArray(sg.nodes) ? sg.nodes : [];
      const rawEdges = Array.isArray(sg.edges) ? sg.edges : [];

      const nodesById = new Map();
      const layerMap = new Map();       // layer -> { name, count, types: Set, shape }
      const typeMap = new Map();        // type -> { name, count, layers: Set, color, shape }
      const statusMap = new Map();      // status -> count
      const edgeTypeMap = new Map();    // edge.type -> count
      const schemaFields = new Set();
      const searchIndex = new Map();    // nodeId -> lowercased searchable string

      rawNodes.forEach(raw => {
        if (!raw || !raw.id) return;
        const id = String(raw.id);
        const type = String(raw.type || 'UNCLASSIFIED');
        const layer = String(raw.layer || 'unclassified');
        const status = raw.status ? String(raw.status) : 'UNKNOWN';
        const label = String(raw.label || raw.name || raw.title || id);

        const node = Object.assign({}, raw, { id, label, type, layer, status });
        nodesById.set(id, node);

        Object.keys(raw).forEach(k => schemaFields.add(k));
        searchIndex.set(id, flattenSearchValues(node).join(' ').toLowerCase());

        if (!layerMap.has(layer)) layerMap.set(layer, { name: layer, count: 0, types: new Set(), typeCounts: new Map(), shape: 'round-rectangle' });
        const lObj = layerMap.get(layer);
        lObj.count += 1;
        lObj.types.add(type);
        lObj.typeCounts.set(type, (lObj.typeCounts.get(type) || 0) + 1);

        if (!typeMap.has(type)) typeMap.set(type, { name: type, count: 0, layers: new Set(), primaryLayer: layer, color: '#38bdf8', shape: 'round-rectangle' });
        const tObj = typeMap.get(type);
        tObj.count += 1;
        tObj.layers.add(layer);

        statusMap.set(status, (statusMap.get(status) || 0) + 1);
      });

      // Deterministically assign shapes per discovered layer and colors per discovered type
      const sortedLayers = Array.from(layerMap.values()).sort((a, b) => b.count - a.count || a.name.localeCompare(b.name));
      sortedLayers.forEach((lObj, idx) => {
        lObj.shape = LAYER_SHAPES[idx % LAYER_SHAPES.length];
        lObj.typesList = Array.from(lObj.types).sort((a, b) => (typeMap.get(b).count - typeMap.get(a).count) || a.localeCompare(b));
      });

      const sortedTypes = Array.from(typeMap.values()).sort((a, b) => b.count - a.count || a.name.localeCompare(b.name));
      sortedTypes.forEach((tObj, idx) => {
        tObj.color = TYPE_PALETTE[idx % TYPE_PALETTE.length];
        const lObj = layerMap.get(tObj.primaryLayer);
        tObj.shape = lObj ? lObj.shape : LAYER_SHAPES[stableHash(tObj.name) % LAYER_SHAPES.length];
      });

      // Validate real edges and build adjacency maps
      const validEdges = [];
      let danglingEdges = 0;
      const incoming = new Map(); // nodeId -> [{ edge, peerId }]
      const outgoing = new Map(); // nodeId -> [{ edge, peerId }]
      const connectedNodeIds = new Set();
      const crossLayerNodeIds = new Set();

      rawEdges.forEach((rawE, idx) => {
        if (!rawE || !rawE.source || !rawE.target) return;
        const src = String(rawE.source);
        const tgt = String(rawE.target);
        if (!nodesById.has(src) || !nodesById.has(tgt)) {
          danglingEdges += 1;
          return;
        }
        const etype = String(rawE.type || 'RELATED_TO');
        const edge = Object.assign({}, rawE, {
          id: rawE.id || `e:${idx}:${src}->${tgt}:${etype}`,
          source: src,
          target: tgt,
          type: etype
        });
        validEdges.push(edge);
        edgeTypeMap.set(etype, (edgeTypeMap.get(etype) || 0) + 1);
        connectedNodeIds.add(src);
        connectedNodeIds.add(tgt);

        if (nodesById.get(src).layer !== nodesById.get(tgt).layer) {
          crossLayerNodeIds.add(src);
          crossLayerNodeIds.add(tgt);
        }

        if (!outgoing.has(src)) outgoing.set(src, []);
        if (!incoming.has(tgt)) incoming.set(tgt, []);
        outgoing.get(src).push({ edge, peerId: tgt });
        incoming.get(tgt).push({ edge, peerId: src });
      });

      // Build dynamic group presets exclusively from discovered node.layer values & real edge connectivity
      const presets = [{ id: 'ALL', label: 'All Nodes', kind: 'all', count: nodesById.size }];
      sortedLayers.forEach(lObj => {
        presets.push({ id: `layer:${lObj.name}`, label: formatLabel(lObj.name), kind: 'layer', layer: lObj.name, count: lObj.count });
      });
      if (connectedNodeIds.size > 0 && connectedNodeIds.size < nodesById.size) {
        presets.push({ id: 'CONNECTED', label: 'Connected Only', kind: 'connected', count: connectedNodeIds.size });
      }
      if (crossLayerNodeIds.size > 0 && sortedLayers.length > 1) {
        presets.push({ id: 'CROSS_LAYER', label: 'Cross-Layer Bridges', kind: 'cross_layer', count: crossLayerNodeIds.size });
      }

      return {
        nodesById,
        nodes: Array.from(nodesById.values()),
        edges: validEdges,
        danglingEdges,
        layerMap,
        sortedLayers,
        typeMap,
        sortedTypes,
        statusMap,
        edgeTypeMap,
        sortedEdgeTypes: Array.from(edgeTypeMap.entries()).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])),
        schemaFields: Array.from(schemaFields).sort(),
        searchIndex,
        incoming,
        outgoing,
        connectedNodeIds,
        crossLayerNodeIds,
        presets
      };
    }

    function populateStatusSelect() {
      const sel = document.getElementById('statusFilter');
      const statuses = new Map(graphModel.statusMap);
      Object.values(KB.markdownDocs || {}).forEach(d => {
        const s = (d && d.status) ? String(d.status) : 'IMPLEMENTED';
        if (!statuses.has(s)) statuses.set(s, 0);
      });
      const current = sel.value || 'ALL';
      sel.innerHTML = `<option value="ALL">All Statuses (${graphModel.nodes.length})</option>`;
      Array.from(statuses.entries()).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).forEach(([st, cnt]) => {
        const opt = document.createElement('option');
        opt.value = st;
        opt.textContent = `${st} (${cnt})`;
        sel.appendChild(opt);
      });
      if (Array.from(sel.options).some(o => o.value === current)) sel.value = current;
    }

    function matchesSearch(nodeId, query) {
      if (!query) return true;
      const hay = graphModel.searchIndex.get(nodeId) || '';
      const tokens = query.toLowerCase().trim().split(/\\s+/).filter(Boolean);
      return tokens.every(tok => hay.includes(tok));
    }

    function computeFilteredGraph() {
      const visibleNodeIds = new Set();
      const preset = graphModel.presets.find(p => p.id === graphState.activePreset) || graphModel.presets[0];

      graphModel.nodes.forEach(node => {
        if (!graphState.enabledTypes.has(node.type)) return;
        if (graphState.statusFilter !== 'ALL' && node.status !== graphState.statusFilter) return;
        if (preset.kind === 'layer' && node.layer !== preset.layer) return;
        if (preset.kind === 'connected' && !graphModel.connectedNodeIds.has(node.id)) return;
        if (preset.kind === 'cross_layer' && !graphModel.crossLayerNodeIds.has(node.id)) return;
        if (!matchesSearch(node.id, graphState.searchQuery)) return;
        visibleNodeIds.add(node.id);
      });

      const visibleEdges = graphModel.edges.filter(e =>
        graphState.enabledEdgeTypes.has(e.type) &&
        visibleNodeIds.has(e.source) &&
        visibleNodeIds.has(e.target)
      );

      return { visibleNodeIds, visibleEdges };
    }

    function computeLineage(nodeId, mode) {
      const upstreamNodes = new Set();
      const downstreamNodes = new Set();
      const upstreamEdges = new Set();
      const downstreamEdges = new Set();
      if (!nodeId || !graphModel.nodesById.has(nodeId)) {
        return { upstreamNodes, downstreamNodes, upstreamEdges, downstreamEdges };
      }

      const maxDepth = mode === '1hop' ? 1 : Infinity;

      // Upstream BFS (incoming edges)
      const qUp = [{ id: nodeId, depth: 0 }];
      const seenUp = new Set([nodeId]);
      while (qUp.length) {
        const cur = qUp.shift();
        if (cur.depth >= maxDepth) continue;
        (graphModel.incoming.get(cur.id) || []).forEach(({ edge, peerId }) => {
          if (!graphState.enabledEdgeTypes.has(edge.type)) return;
          upstreamEdges.add(edge.id);
          if (!seenUp.has(peerId)) {
            seenUp.add(peerId);
            upstreamNodes.add(peerId);
            qUp.push({ id: peerId, depth: cur.depth + 1 });
          }
        });
      }

      // Downstream BFS (outgoing edges)
      const qDown = [{ id: nodeId, depth: 0 }];
      const seenDown = new Set([nodeId]);
      while (qDown.length) {
        const cur = qDown.shift();
        if (cur.depth >= maxDepth) continue;
        (graphModel.outgoing.get(cur.id) || []).forEach(({ edge, peerId }) => {
          if (!graphState.enabledEdgeTypes.has(edge.type)) return;
          downstreamEdges.add(edge.id);
          if (!seenDown.has(peerId)) {
            seenDown.add(peerId);
            downstreamNodes.add(peerId);
            qDown.push({ id: peerId, depth: cur.depth + 1 });
          }
        });
      }

      return { upstreamNodes, downstreamNodes, upstreamEdges, downstreamEdges };
    }

    function getStatusColor(status) {
      return STATUS_COLORS[status] || TYPE_PALETTE[stableHash(String(status)) % TYPE_PALETTE.length];
    }

    function switchTab(tab) {
      currentTab = tab;
      const order = ['graph', 'docs', 'openapi', 'frontend', 'drift'];
      document.querySelectorAll('.tab-btn').forEach((b, idx) => b.classList.toggle('active', order[idx] === tab));
      const mainEl = document.getElementById('appMain');
      const inspEl = document.getElementById('inspectorPanel');
      const mvEl = document.getElementById('mainView');

      if (tab === 'graph') {
        mainEl.classList.add('graph-mode');
        inspEl.style.display = 'flex';
        mvEl.classList.add('graph-canvas-wrap');
        renderGraphPage();
      } else {
        mainEl.classList.remove('graph-mode');
        inspEl.style.display = 'none';
        mvEl.classList.remove('graph-canvas-wrap');
        if (cyInstance) { cyInstance.destroy(); cyInstance = null; }
        renderSecondaryTab();
      }
    }

    function onStatusFilterChange() {
      graphState.statusFilter = document.getElementById('statusFilter').value;
      if (currentTab === 'graph') {
        refreshGraphView();
      } else {
        renderSecondaryTab();
      }
    }

    function applyPreset(presetId) {
      graphState.activePreset = presetId;
      const preset = graphModel.presets.find(p => p.id === presetId);
      if (preset && preset.kind === 'layer') {
        const lObj = graphModel.layerMap.get(preset.layer);
        graphState.enabledTypes = new Set(lObj ? lObj.typesList : []);
      } else {
        graphState.enabledTypes = new Set(graphModel.sortedTypes.map(t => t.name));
      }
      refreshGraphView();
    }

    function toggleLayer(layerName) {
      const lObj = graphModel.layerMap.get(layerName);
      if (!lObj) return;
      const allOn = lObj.typesList.every(t => graphState.enabledTypes.has(t));
      lObj.typesList.forEach(t => allOn ? graphState.enabledTypes.delete(t) : graphState.enabledTypes.add(t));
      graphState.activePreset = 'ALL';
      refreshGraphView();
    }

    function toggleType(typeName) {
      if (graphState.enabledTypes.has(typeName)) graphState.enabledTypes.delete(typeName);
      else graphState.enabledTypes.add(typeName);
      graphState.activePreset = 'ALL';
      refreshGraphView();
    }

    function toggleEdgeType(edgeType) {
      if (graphState.enabledEdgeTypes.has(edgeType)) graphState.enabledEdgeTypes.delete(edgeType);
      else graphState.enabledEdgeTypes.add(edgeType);
      refreshGraphView();
    }

    function selectNode(nodeId, focusCanvas = true) {
      graphState.selectedNodeId = nodeId;
      applyLineageHighlighting();
      renderNodeInspector();
      if (focusCanvas && cyInstance && nodeId) {
        const ele = cyInstance.getElementById(nodeId);
        if (ele && ele.length) {
          cyInstance.animate({ center: { eles: ele }, zoom: Math.max(cyInstance.zoom(), 1.1) }, { duration: 240 });
        }
      }
    }

    function clearSelection() {
      graphState.selectedNodeId = null;
      applyLineageHighlighting();
      renderNodeInspector();
    }

    function setLineageMode(mode) {
      graphState.lineageMode = mode;
      document.getElementById('btnLineageFull')?.classList.toggle('active', mode === 'full');
      document.getElementById('btnLineage1Hop')?.classList.toggle('active', mode === '1hop');
      applyLineageHighlighting();
      renderNodeInspector();
    }

    function runLayout(layoutName) {
      graphState.layoutName = layoutName;
      if (!cyInstance) return;
      const opts = layoutName === 'breadthfirst'
        ? { name: 'breadthfirst', directed: true, padding: 30, spacingFactor: 1.35, animate: false }
        : layoutName === 'cose'
        ? { name: 'cose', padding: 30, nodeRepulsion: 8000, idealEdgeLength: 90, animate: false }
        : layoutName === 'concentric'
        ? { name: 'concentric', padding: 30, minNodeSpacing: 40, animate: false }
        : { name: 'grid', padding: 30, animate: false };
      cyInstance.layout(opts).run();
      cyInstance.fit(undefined, 30);
    }

    function renderGraphPage() {
      const mv = document.getElementById('mainView');
      mv.innerHTML = `
        <div class="graph-toolbar">
          <div class="toolbar-group">
            <span class="stat-pill">Nodes: <strong id="visibleNodeCount">0</strong> / ${graphModel.nodes.length}</span>
            <span class="stat-pill">Edges: <strong id="visibleEdgeCount">0</strong> / ${graphModel.edges.length}</span>
            <span class="stat-pill">Layers: <strong>${graphModel.sortedLayers.length}</strong></span>
            <span class="stat-pill">Types: <strong>${graphModel.sortedTypes.length}</strong></span>
          </div>
          <div class="toolbar-group">
            <button id="btnLineageFull" class="btn btn-sm ${graphState.lineageMode === 'full' ? 'active' : ''}" onclick="setLineageMode('full')">Lineage: Full Chain</button>
            <button id="btnLineage1Hop" class="btn btn-sm ${graphState.lineageMode === '1hop' ? 'active' : ''}" onclick="setLineageMode('1hop')">Lineage: 1-Hop</button>
            <select id="layoutSelect" onchange="runLayout(this.value)" title="Graph layout">
              <option value="breadthfirst" ${graphState.layoutName === 'breadthfirst' ? 'selected' : ''}>Layout: Hierarchy</option>
              <option value="cose" ${graphState.layoutName === 'cose' ? 'selected' : ''}>Layout: Force (COSE)</option>
              <option value="concentric" ${graphState.layoutName === 'concentric' ? 'selected' : ''}>Layout: Concentric</option>
              <option value="grid" ${graphState.layoutName === 'grid' ? 'selected' : ''}>Layout: Grid</option>
            </select>
            <button class="btn btn-sm" onclick="cyInstance && cyInstance.fit(undefined, 30)">Fit</button>
            <button class="btn btn-sm" onclick="clearSelection()">Reset Highlight</button>
          </div>
        </div>
        <div id="cy"></div>
        <div id="graphFallback"></div>
      `;
      refreshGraphView();
    }

    function renderGraphSidebar(visibleNodeIds, visibleEdges) {
      const sb = document.getElementById('sidebar');

      // Compute live visible counts per (layer, type), layer, and edge type
      const visByLayerType = new Map();
      const visByLayer = new Map();
      visibleNodeIds.forEach(id => {
        const n = graphModel.nodesById.get(id);
        if (!n) return;
        const ltKey = `${n.layer}::${n.type}`;
        visByLayerType.set(ltKey, (visByLayerType.get(ltKey) || 0) + 1);
        visByLayer.set(n.layer, (visByLayer.get(n.layer) || 0) + 1);
      });
      const visByEdgeType = new Map();
      visibleEdges.forEach(e => visByEdgeType.set(e.type, (visByEdgeType.get(e.type) || 0) + 1));

      const searchMatches = graphState.searchQuery.trim()
        ? graphModel.nodes.filter(n => visibleNodeIds.has(n.id)).slice(0, 40)
        : [];

      const presetsHtml = graphModel.presets.map(p => `
        <button class="preset-btn ${graphState.activePreset === p.id ? 'active' : ''}" onclick="applyPreset('${jsArg(p.id)}')">
          <span>${escapeHtml(p.label)}</span>
          <span class="count-chip">${p.count}</span>
        </button>
      `).join('');

      const layersHtml = graphModel.sortedLayers.length ? graphModel.sortedLayers.map(lObj => {
        const lVis = visByLayer.get(lObj.name) || 0;
        const rows = lObj.typesList.map(tName => {
          const tObj = graphModel.typeMap.get(tName);
          const tTotalInLayer = lObj.typeCounts.get(tName) || 0;
          const tVisInLayer = visByLayerType.get(`${lObj.name}::${tName}`) || 0;
          const checked = graphState.enabledTypes.has(tName) ? 'checked' : '';
          return `
            <label class="type-row">
              <span class="type-label">
                <input type="checkbox" ${checked} onchange="toggleType('${jsArg(tName)}')" />
                <span class="swatch shape-${escapeHtml(lObj.shape)}" style="background:${tObj.color}"></span>
                <span class="name" title="${escapeHtml(tName)}">${escapeHtml(tName)}</span>
              </span>
              <span class="count-chip">${tVisInLayer}/${tTotalInLayer}</span>
            </label>
          `;
        }).join('');
        return `
          <div class="layer-group">
            <div class="layer-header" onclick="toggleLayer('${jsArg(lObj.name)}')" title="Click to toggle all types in layer '${escapeHtml(lObj.name)}'">
              <span>${escapeHtml(formatLabel(lObj.name))} <span style="color:var(--muted);font-weight:400;font-size:10px;">(${escapeHtml(lObj.shape)})</span></span>
              <span class="count-chip">${lVis}/${lObj.count}</span>
            </div>
            ${rows}
          </div>
        `;
      }).join('') : '<div class="empty-state">No nodes found in <code>graph/system-graph.json</code>.</div>';

      const edgeTypesHtml = graphModel.sortedEdgeTypes.length ? graphModel.sortedEdgeTypes.map(([eType, total]) => {
        const eVis = visByEdgeType.get(eType) || 0;
        const checked = graphState.enabledEdgeTypes.has(eType) ? 'checked' : '';
        return `
          <label class="type-row">
            <span class="type-label">
              <input type="checkbox" ${checked} onchange="toggleEdgeType('${jsArg(eType)}')" />
              <span class="name" title="${escapeHtml(eType)}">${escapeHtml(eType)}</span>
            </span>
            <span class="count-chip">${eVis}/${total}</span>
          </label>
        `;
      }).join('') : '<div style="font-size:11px;color:var(--muted);">No edges defined in graph.</div>';

      const searchResultsHtml = graphState.searchQuery.trim() ? `
        <div class="search-results">
          ${searchMatches.length ? searchMatches.map(n => {
            const tObj = graphModel.typeMap.get(n.type);
            const lObj = graphModel.layerMap.get(n.layer);
            return `
              <div class="search-hit" onclick="selectNode('${jsArg(n.id)}', true)">
                <div class="hit-title">
                  <span><span class="swatch shape-${escapeHtml(lObj ? lObj.shape : tObj.shape)}" style="background:${tObj.color};margin-right:5px;vertical-align:middle;"></span>${escapeHtml(n.label)}</span>
                  <span class="count-chip">${escapeHtml(n.type)}</span>
                </div>
                <div class="hit-sub">${escapeHtml(n.id)} · ${escapeHtml(n.layer)}</div>
              </div>
            `;
          }).join('') : '<div style="font-size:11px;color:var(--muted);padding:6px;">No matching nodes across real node properties.</div>'}
        </div>
      ` : '';

      sb.innerHTML = `
        <div class="panel-box">
          <div class="panel-title">
            <span>Search Real Node Fields</span>
            <span class="count-chip">${graphModel.schemaFields.length} fields</span>
          </div>
          <div style="display:flex;gap:6px;">
            <input id="graphSearchInput" type="search" value="${escapeHtml(graphState.searchQuery)}" placeholder="Search id, path, field:val..." style="flex:1;" oninput="onSearchInput(this.value)" />
            ${graphState.searchQuery ? '<button class="btn btn-sm" onclick="onSearchInput(\\'\\')">×</button>' : ''}
          </div>
          ${searchResultsHtml}
        </div>

        <div class="panel-box">
          <div class="panel-title"><span>Dynamic Layer &amp; Graph Presets</span></div>
          <div class="preset-grid">${presetsHtml}</div>
        </div>

        <div class="panel-box">
          <div class="panel-title">
            <span>Node Types by Layer</span>
            <button class="btn btn-sm" onclick="applyPreset('ALL')">All</button>
          </div>
          ${layersHtml}
        </div>

        <div class="panel-box">
          <div class="panel-title"><span>Edge Types (${graphModel.sortedEdgeTypes.length})</span></div>
          ${edgeTypesHtml}
        </div>
      `;

      // Restore cursor position if user is actively typing in search
      const inputEl = document.getElementById('graphSearchInput');
      if (inputEl && document.activeElement?.id === 'graphSearchInput') {
        inputEl.setSelectionRange(inputEl.value.length, inputEl.value.length);
      }
    }

    function onSearchInput(val) {
      graphState.searchQuery = val;
      const { visibleNodeIds, visibleEdges } = computeFilteredGraph();
      renderGraphCanvas(visibleNodeIds, visibleEdges);
      updateCountsAndResultsOnly(visibleNodeIds, visibleEdges);
    }

    function updateCountsAndResultsOnly(visibleNodeIds, visibleEdges) {
      const nEl = document.getElementById('visibleNodeCount');
      const eEl = document.getElementById('visibleEdgeCount');
      if (nEl) nEl.textContent = String(visibleNodeIds.size);
      if (eEl) eEl.textContent = String(visibleEdges.length);
      // Re-render sidebar preserving focus inside search input
      const hadFocus = document.activeElement && document.activeElement.id === 'graphSearchInput';
      const pos = hadFocus ? document.activeElement.selectionStart : null;
      renderGraphSidebar(visibleNodeIds, visibleEdges);
      if (hadFocus) {
        const inp = document.getElementById('graphSearchInput');
        if (inp) { inp.focus(); if (pos != null) inp.setSelectionRange(pos, pos); }
      }
      renderNodeInspector();
    }

    function refreshGraphView() {
      const { visibleNodeIds, visibleEdges } = computeFilteredGraph();
      const nEl = document.getElementById('visibleNodeCount');
      const eEl = document.getElementById('visibleEdgeCount');
      if (nEl) nEl.textContent = String(visibleNodeIds.size);
      if (eEl) eEl.textContent = String(visibleEdges.length);
      renderGraphSidebar(visibleNodeIds, visibleEdges);
      renderGraphCanvas(visibleNodeIds, visibleEdges);
      renderNodeInspector();
    }

    function renderGraphCanvas(visibleNodeIds, visibleEdges) {
      const cyContainer = document.getElementById('cy');
      const fallbackEl = document.getElementById('graphFallback');
      if (!cyContainer) return;

      if (typeof window.cytoscape !== 'function') {
        cyContainer.style.display = 'none';
        fallbackEl.style.display = 'block';
        renderOfflineFallbackGraph(fallbackEl, visibleNodeIds, visibleEdges);
        return;
      }

      cyContainer.style.display = 'block';
      fallbackEl.style.display = 'none';

      const elements = [];
      visibleNodeIds.forEach(id => {
        const n = graphModel.nodesById.get(id);
        const tObj = graphModel.typeMap.get(n.type);
        const lObj = graphModel.layerMap.get(n.layer);
        elements.push({
          data: {
            id: n.id,
            label: n.label,
            type: n.type,
            layer: n.layer,
            status: n.status,
            bgColor: tObj ? tObj.color : '#38bdf8',
            shape: lObj ? lObj.shape : (tObj ? tObj.shape : 'round-rectangle'),
            borderColor: getStatusColor(n.status)
          }
        });
      });
      visibleEdges.forEach(e => {
        elements.push({
          data: {
            id: e.id,
            source: e.source,
            target: e.target,
            type: e.type
          }
        });
      });

      if (cyInstance) {
        cyInstance.destroy();
        cyInstance = null;
      }

      cyInstance = cytoscape({
        container: cyContainer,
        elements,
        style: [
          {
            selector: 'node',
            style: {
              'label': 'data(label)',
              'shape': 'data(shape)',
              'background-color': 'data(bgColor)',
              'border-color': 'data(borderColor)',
              'border-width': 3,
              'color': '#f8fafc',
              'font-size': 11,
              'font-weight': 600,
              'text-valign': 'bottom',
              'text-halign': 'center',
              'text-margin-y': 6,
              'text-background-color': '#0b1120',
              'text-background-opacity': 0.85,
              'text-background-padding': 3,
              'text-wrap': 'ellipsis',
              'text-max-width': 150,
              'width': 38,
              'height': 38,
              'transition-property': 'opacity, border-width, width, height',
              'transition-duration': '150ms'
            }
          },
          {
            selector: 'edge',
            style: {
              'width': 1.8,
              'line-color': '#475569',
              'target-arrow-color': '#64748b',
              'target-arrow-shape': 'triangle',
              'curve-style': 'bezier',
              'label': '',
              'font-size': 9,
              'color': '#cbd5e1',
              'text-background-color': '#0b1120',
              'text-background-opacity': 0.9,
              'text-background-padding': 2,
              'transition-property': 'opacity, line-color, width',
              'transition-duration': '150ms'
            }
          },
          { selector: '.dimmed', style: { 'opacity': 0.14 } },
          { selector: 'node.selected-node', style: { 'border-color': '#ffffff', 'border-width': 5, 'width': 48, 'height': 48, 'z-index': 20 } },
          { selector: 'node.upstream-node', style: { 'border-color': '#fbbf24', 'border-width': 4, 'z-index': 15 } },
          { selector: 'node.downstream-node', style: { 'border-color': '#34d399', 'border-width': 4, 'z-index': 15 } },
          { selector: 'edge.upstream-edge', style: { 'line-color': '#fbbf24', 'target-arrow-color': '#fbbf24', 'width': 3, 'label': 'data(type)', 'z-index': 15 } },
          { selector: 'edge.downstream-edge', style: { 'line-color': '#34d399', 'target-arrow-color': '#34d399', 'width': 3, 'label': 'data(type)', 'z-index': 15 } }
        ]
      });

      cyInstance.on('tap', 'node', evt => selectNode(evt.target.id(), false));
      cyInstance.on('tap', evt => { if (evt.target === cyInstance) clearSelection(); });

      runLayout(graphState.layoutName);
      applyLineageHighlighting();
    }

    function renderOfflineFallbackGraph(container, visibleNodeIds, visibleEdges) {
      const grouped = new Map();
      visibleNodeIds.forEach(id => {
        const n = graphModel.nodesById.get(id);
        if (!grouped.has(n.layer)) grouped.set(n.layer, []);
        grouped.get(n.layer).push(n);
      });
      const lineage = computeLineage(graphState.selectedNodeId, graphState.lineageMode);
      container.innerHTML = `
        <div style="font-size:12px;color:var(--muted);margin-bottom:12px;">
          Offline mode (Cytoscape CDN unavailable) — rendering node-driven layer grid directly from <code>system-graph.json</code> (${visibleNodeIds.size} nodes, ${visibleEdges.length} edges).
        </div>
        ${Array.from(grouped.entries()).map(([layer, nodes]) => `
          <div class="panel-box" style="margin-bottom:12px;">
            <div class="panel-title"><span>${escapeHtml(formatLabel(layer))}</span><span class="count-chip">${nodes.length}</span></div>
            <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px;">
              ${nodes.map(n => {
                const tObj = graphModel.typeMap.get(n.type);
                const isSel = graphState.selectedNodeId === n.id;
                const isUp = lineage.upstreamNodes.has(n.id);
                const isDown = lineage.downstreamNodes.has(n.id);
                const outline = isSel ? '#fff' : isUp ? '#fbbf24' : isDown ? '#34d399' : 'var(--border)';
                return `
                  <div class="item-card" style="margin:0;border-color:${outline};border-width:${isSel || isUp || isDown ? '2px' : '1px'};" onclick="selectNode('${jsArg(n.id)}', false)">
                    <div style="display:flex;justify-content:space-between;gap:6px;align-items:center;">
                      <strong><span class="swatch shape-${escapeHtml(tObj.shape)}" style="background:${tObj.color};margin-right:6px;vertical-align:middle;"></span>${escapeHtml(n.label)}</strong>
                      <span class="badge ${escapeHtml(n.status)}">${escapeHtml(n.status)}</span>
                    </div>
                    <div style="font-size:11px;color:var(--muted);margin-top:4px;">${escapeHtml(n.type)} · ${escapeHtml(n.id)}</div>
                  </div>
                `;
              }).join('')}
            </div>
          </div>
        `).join('') || '<div class="empty-state">No nodes match the active filters.</div>'}
      `;
    }

    function applyLineageHighlighting() {
      if (!cyInstance) {
        const fallbackEl = document.getElementById('graphFallback');
        if (fallbackEl && fallbackEl.style.display === 'block') {
          const { visibleNodeIds, visibleEdges } = computeFilteredGraph();
          renderOfflineFallbackGraph(fallbackEl, visibleNodeIds, visibleEdges);
        }
        return;
      }

      cyInstance.elements().removeClass('dimmed selected-node upstream-node downstream-node upstream-edge downstream-edge');
      if (!graphState.selectedNodeId) return;

      const selected = cyInstance.getElementById(graphState.selectedNodeId);
      if (!selected || !selected.length) return;

      const { upstreamNodes, downstreamNodes, upstreamEdges, downstreamEdges } = computeLineage(graphState.selectedNodeId, graphState.lineageMode);
      cyInstance.elements().addClass('dimmed');
      selected.removeClass('dimmed').addClass('selected-node');

      upstreamNodes.forEach(id => {
        const el = cyInstance.getElementById(id);
        if (el.length) el.removeClass('dimmed').addClass('upstream-node');
      });
      downstreamNodes.forEach(id => {
        const el = cyInstance.getElementById(id);
        if (el.length) el.removeClass('dimmed').addClass('downstream-node');
      });
      upstreamEdges.forEach(id => {
        const el = cyInstance.getElementById(id);
        if (el.length) el.removeClass('dimmed').addClass('upstream-edge');
      });
      downstreamEdges.forEach(id => {
        const el = cyInstance.getElementById(id);
        if (el.length) el.removeClass('dimmed').addClass('downstream-edge');
      });
    }

    function findLinkedArtifact(node) {
      const p = node && node.path ? String(node.path) : '';
      if (p && KB.markdownDocs && KB.markdownDocs[p]) return { tab: 'docs', key: p, label: 'Open Markdown Doc' };
      if (p && KB.openapiSpecs && KB.openapiSpecs[p]) return { tab: 'openapi', key: p, label: 'Open OpenAPI Spec' };
      if (p && KB.sqlSchemas && KB.sqlSchemas[p]) return { tab: 'drift', key: p, label: 'Open SQL Schema' };
      return null;
    }

    function openLinkedArtifact(tab, key) {
      switchTab(tab);
      setTimeout(() => {
        const mv = document.getElementById('mainView');
        if (tab === 'docs' && KB.markdownDocs[key]) {
          const doc = KB.markdownDocs[key];
          mv.innerHTML = `<h2>${escapeHtml(key)} <span class="badge ${escapeHtml(doc.status || '')}">${escapeHtml(doc.status || '')}</span></h2><pre>${escapeHtml(doc.content)}</pre>`;
        } else if (tab === 'openapi' && KB.openapiSpecs[key]) {
          mv.innerHTML = `<h2>${escapeHtml(key)}</h2><pre>${escapeHtml(JSON.stringify(KB.openapiSpecs[key], null, 2))}</pre>`;
        } else if (tab === 'drift' && KB.sqlSchemas[key]) {
          mv.innerHTML = `<h2>${escapeHtml(key)}</h2><pre>${escapeHtml(KB.sqlSchemas[key])}</pre>`;
        }
      }, 20);
    }

    function formatPropValue(val) {
      if (val == null) return '<span style="color:var(--muted);">null</span>';
      if (typeof val === 'boolean' || typeof val === 'number') return `<span class="val-chip">${escapeHtml(val)}</span>`;
      if (typeof val === 'string') return escapeHtml(val);
      if (Array.isArray(val)) {
        if (!val.length) return '<span style="color:var(--muted);">[]</span>';
        return val.map(v => typeof v === 'object' ? `<pre style="margin:4px 0;padding:6px;">${escapeHtml(JSON.stringify(v, null, 2))}</pre>` : `<span class="val-chip">${escapeHtml(v)}</span>`).join('');
      }
      return `<pre style="margin:2px 0;padding:6px;">${escapeHtml(JSON.stringify(val, null, 2))}</pre>`;
    }

    function renderNeighboursSection(title, entries, badgeColor) {
      if (!entries.length) {
        return `<div style="font-size:11px;color:var(--muted);margin-bottom:8px;">No ${escapeHtml(title.toLowerCase())} edges.</div>`;
      }
      const byEdgeType = new Map();
      entries.forEach(item => {
        if (!byEdgeType.has(item.edge.type)) byEdgeType.set(item.edge.type, []);
        byEdgeType.get(item.edge.type).push(item);
      });
      return Array.from(byEdgeType.entries()).map(([etype, list]) => `
        <div class="neighbour-group">
          <div class="neighbour-edge-tag" style="color:${badgeColor};">${escapeHtml(etype)} (${list.length})</div>
          ${list.map(({ peerId }) => {
            const peer = graphModel.nodesById.get(peerId);
            if (!peer) return '';
            const tObj = graphModel.typeMap.get(peer.type);
            const lObj = graphModel.layerMap.get(peer.layer);
            return `
              <div class="neighbour-item" onclick="selectNode('${jsArg(peer.id)}', true)">
                <div style="min-width:0;">
                  <div style="font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">
                    <span class="swatch shape-${escapeHtml(lObj ? lObj.shape : tObj.shape)}" style="background:${tObj.color};margin-right:6px;vertical-align:middle;"></span>${escapeHtml(peer.label)}
                  </div>
                  <div class="neighbour-meta">${escapeHtml(peer.type)} · ${escapeHtml(peer.layer)}</div>
                </div>
                <span class="badge ${escapeHtml(peer.status)}">${escapeHtml(peer.status)}</span>
              </div>
            `;
          }).join('')}
        </div>
      `).join('');
    }

    function renderNodeInspector() {
      const panel = document.getElementById('inspectorPanel');
      if (!panel) return;

      const node = graphState.selectedNodeId ? graphModel.nodesById.get(graphState.selectedNodeId) : null;
      if (!node) {
        panel.innerHTML = `
          <div class="panel-box">
            <div class="panel-title"><span>Live System Graph Schema</span></div>
            <p style="font-size:12px;color:var(--muted);margin:0 0 10px 0;">
              Click any node on the canvas or in search results to inspect its real properties, schema fields, upstream/downstream lineage, and connected neighbours.
            </p>
            <table class="prop-table">
              <tr><th>Total Nodes</th><td>${graphModel.nodes.length}</td></tr>
              <tr><th>Valid Edges</th><td>${graphModel.edges.length}${graphModel.danglingEdges ? ` <span style="color:var(--muted);">(${graphModel.danglingEdges} unresolved skipped)</span>` : ''}</td></tr>
              <tr><th>Discovered Layers</th><td>${graphModel.sortedLayers.map(l => `<span class="val-chip">${escapeHtml(l.name)} (${l.count})</span>`).join('') || '—'}</td></tr>
              <tr><th>Discovered Types</th><td>${graphModel.sortedTypes.map(t => `<span class="val-chip">${escapeHtml(t.name)} (${t.count})</span>`).join('') || '—'}</td></tr>
              <tr><th>Node Schema Fields</th><td>${graphModel.schemaFields.map(f => `<span class="val-chip">${escapeHtml(f)}</span>`).join('') || '—'}</td></tr>
            </table>
          </div>
        `;
        return;
      }

      const tObj = graphModel.typeMap.get(node.type);
      const lineage = computeLineage(node.id, graphState.lineageMode);
      const inc = graphModel.incoming.get(node.id) || [];
      const out = graphModel.outgoing.get(node.id) || [];
      const linked = findLinkedArtifact(node);

      // Render strictly the node's own real properties (no hardcoded placeholders)
      const propRows = Object.entries(node)
        .filter(([_, v]) => v !== '' && v !== undefined && !(Array.isArray(v) && v.length === 0))
        .map(([k, v]) => `<tr><th>${escapeHtml(k)}</th><td>${formatPropValue(v)}</td></tr>`)
        .join('');

      panel.innerHTML = `
        <div class="panel-box">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
            <div>
              <div style="font-size:15px;font-weight:700;word-break:break-word;">${escapeHtml(node.label)}</div>
              <div style="font-size:11px;color:var(--muted);margin-top:2px;word-break:break-all;">${escapeHtml(node.id)}</div>
            </div>
            <button class="btn btn-sm" onclick="clearSelection()" title="Close inspector">×</button>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:8px;">
            <span class="badge" style="border-color:${tObj.color};color:${tObj.color};">${escapeHtml(node.type)}</span>
            <span class="badge">${escapeHtml(node.layer)}</span>
            <span class="badge ${escapeHtml(node.status)}">${escapeHtml(node.status)}</span>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:10px;">
            ${linked ? `<button class="btn btn-sm active" onclick="openLinkedArtifact('${jsArg(linked.tab)}','${jsArg(linked.key)}')">${escapeHtml(linked.label)}</button>` : ''}
            <span class="stat-pill">Upstream: <strong style="color:#fbbf24;">${lineage.upstreamNodes.size}</strong></span>
            <span class="stat-pill">Downstream: <strong style="color:#34d399;">${lineage.downstreamNodes.size}</strong></span>
          </div>
        </div>

        <div class="panel-box">
          <div class="panel-title"><span>Real Properties &amp; Schema Fields</span></div>
          <table class="prop-table">${propRows || '<tr><td colspan="2" style="color:var(--muted);">No additional properties.</td></tr>'}</table>
        </div>

        <div class="panel-box">
          <div class="panel-title"><span>Incoming / Upstream Neighbours</span><span class="count-chip">${inc.length}</span></div>
          ${renderNeighboursSection('Incoming', inc, '#fbbf24')}
        </div>

        <div class="panel-box">
          <div class="panel-title"><span>Outgoing / Downstream Neighbours</span><span class="count-chip">${out.length}</span></div>
          ${renderNeighboursSection('Outgoing', out, '#34d399')}
        </div>
      `;
    }

    function renderSecondaryTab() {
      const sb = document.getElementById('sidebar');
      const mv = document.getElementById('mainView');
      const filter = graphState.statusFilter;
      sb.innerHTML = '';

      if (currentTab === 'docs') {
        const entries = Object.entries(KB.markdownDocs || {}).filter(([_, doc]) => filter === 'ALL' || (doc.status || 'IMPLEMENTED') === filter);
        mv.innerHTML = entries.length ? `<h2>Markdown Knowledge Reader (${entries.length} documents)</h2><p style="color:var(--muted);font-size:13px;">Select a document on the left to read its full contents.</p>` : '<div class="empty-state">No Markdown documents match the active status filter.</div>';
        entries.forEach(([path, doc]) => {
          const st = doc.status || 'IMPLEMENTED';
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<div style="display:flex;justify-content:space-between;gap:6px;"><strong>${escapeHtml(doc.id || path)}</strong><span class="badge ${escapeHtml(st)}">${escapeHtml(st)}</span></div><div style="font-size:11px;color:var(--muted);margin-top:4px;word-break:break-all;">${escapeHtml(path)}</div>`;
          div.onclick = () => { mv.innerHTML = `<h2>${escapeHtml(path)} <span class="badge ${escapeHtml(st)}">${escapeHtml(st)}</span></h2><pre>${escapeHtml(doc.content)}</pre>`; };
          sb.appendChild(div);
        });
      } else if (currentTab === 'openapi') {
        const entries = Object.entries(KB.openapiSpecs || {}).filter(([_, spec]) => {
          const st = (spec.info && spec.info['x-lifecycle-status']) || 'PROPOSED';
          return filter === 'ALL' || st === filter;
        });
        mv.innerHTML = entries.length ? `<h2>OpenAPI Specifications (${entries.length})</h2><p style="color:var(--muted);font-size:13px;">Select a specification on the left to inspect endpoints and schemas.</p>` : '<div class="empty-state">No OpenAPI specifications bundled yet.</div>';
        entries.forEach(([path, spec]) => {
          const st = (spec.info && spec.info['x-lifecycle-status']) || 'PROPOSED';
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<div style="display:flex;justify-content:space-between;gap:6px;"><strong>${escapeHtml((spec.info && spec.info.title) || path)}</strong><span class="badge ${escapeHtml(st)}">${escapeHtml(st)}</span></div><div style="font-size:11px;color:var(--muted);margin-top:4px;">${escapeHtml(path)}</div>`;
          div.onclick = () => { mv.innerHTML = `<h2>${escapeHtml(path)}</h2><pre>${escapeHtml(JSON.stringify(spec, null, 2))}</pre>`; };
          sb.appendChild(div);
        });
      } else if (currentTab === 'frontend') {
        const entries = Object.entries(KB.markdownDocs || {}).filter(([p]) => p.startsWith('catalog/frontend/'));
        mv.innerHTML = entries.length ? `<h2>4-Tier Frontend &amp; DESIGN.md (${entries.length} docs)</h2><p style="color:var(--muted);font-size:13px;">Select a frontend catalog or token specification on the left.</p>` : '<div class="empty-state">No catalog/frontend/ documents bundled yet.</div>';
        entries.forEach(([path, doc]) => {
          const st = doc.status || 'PROPOSED';
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<div style="display:flex;justify-content:space-between;gap:6px;"><strong>${escapeHtml(doc.id || path)}</strong><span class="badge ${escapeHtml(st)}">${escapeHtml(st)}</span></div><div style="font-size:11px;color:var(--muted);margin-top:4px;">${escapeHtml(path)}</div>`;
          div.onclick = () => { mv.innerHTML = `<h2>${escapeHtml(path)} <span class="badge ${escapeHtml(st)}">${escapeHtml(st)}</span></h2><pre>${escapeHtml(doc.content)}</pre>`; };
          sb.appendChild(div);
        });
      } else if (currentTab === 'drift') {
        const sqlEntries = Object.entries(KB.sqlSchemas || {});
        const patchEntries = Object.entries(KB.diffPatches || {});
        mv.innerHTML = `<h2>Database Schemas (${sqlEntries.length}) &amp; Drift Patches (${patchEntries.length})</h2><p style="color:var(--muted);font-size:13px;">Select a SQL schema or drift patch from the left sidebar.</p>`;
        sqlEntries.forEach(([path, sql]) => {
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<strong>[SQL] ${escapeHtml(path)}</strong>`;
          div.onclick = () => { mv.innerHTML = `<h2>${escapeHtml(path)}</h2><pre>${escapeHtml(sql)}</pre>`; };
          sb.appendChild(div);
        });
        patchEntries.forEach(([name, patch]) => {
          const div = document.createElement('div');
          div.className = 'item-card';
          div.innerHTML = `<strong>[DRIFT PATCH] ${escapeHtml(name)}</strong> <span class="badge DRIFTED">DRIFTED</span>`;
          div.onclick = () => { mv.innerHTML = `<h2>state/diffs/${escapeHtml(name)}</h2><pre>${escapeHtml(patch)}</pre>`; };
          sb.appendChild(div);
        });
        if (!sqlEntries.length && !patchEntries.length) {
          sb.innerHTML = '<div class="empty-state">No SQL schemas or drift patches found.</div>';
        }
      }
    }

    function initApp() {
      graphModel = buildGraphModel();
      graphState.enabledTypes = new Set(graphModel.sortedTypes.map(t => t.name));
      graphState.enabledEdgeTypes = new Set(graphModel.sortedEdgeTypes.map(([t]) => t));
      populateStatusSelect();
      if (KB.generatedAt) {
        document.getElementById('kbSubtitle').textContent = `Synced ${KB.generatedAt}`;
      }
      switchTab('graph');
    }

    initApp();
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Bundle Knowledge Base Data into graph/viewer-bundle.js")
    parser.add_argument("--kb-root", default="auto", help="Path to the Knowledge Base root (auto-detects `docs/` in single-repo projects or `.` in multi-repo KBs)")
    parser.add_argument("--refresh-viewer", action="store_true", help="Overwrite existing viewer.html with the latest node-driven System Graph portal template")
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
    asyncapi_specs: Dict[str, Any] = {}
    event_schemas: Dict[str, Any] = {}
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
            elif f.suffix.lower() == ".json" and f.name.endswith(".asyncapi.json"):
                asyncapi_specs[rel] = load_json(f, {})
            elif f.suffix.lower() == ".json" and "asyncapi/schemas/" in rel:
                event_schemas[rel] = load_json(f, {})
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
        "asyncapiSpecs": asyncapi_specs,
        "eventSchemas": event_schemas,
        "sqlSchemas": sql_schemas,
        "diffPatches": diff_patches,
        "sadQuestionnaire": sad_questionnaire,
    }

    bundle_path = kb_root / "graph" / "viewer-bundle.js"
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    bundle_js = "window.__KB_DATA__ = " + json.dumps(payload, indent=2, ensure_ascii=False) + ";\n"
    bundle_path.write_text(bundle_js, encoding="utf-8")

    viewer_path = kb_root / "viewer.html"
    if args.refresh_viewer or not viewer_path.exists():
        viewer_path.write_text(VIEWER_HTML_TEMPLATE, encoding="utf-8")

    print(
        f"[bundle_viewer_data] Bundled {len(markdown_docs)} docs, {len(openapi_specs)} OpenAPI specs, "
        f"{len(asyncapi_specs)} AsyncAPI specs, {len(event_schemas)} event schemas, "
        f"{len(sql_schemas)} SQL schemas, {len(diff_patches)} diff patches -> {bundle_path.name} ({viewer_path.name})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
