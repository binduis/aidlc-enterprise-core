#!/usr/bin/env python3
"""
validate_aidlc_gate.py - Automated AIDLC Phase 1 -> Phase 2 Verification Gate
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-orchestrator` skill).
Verifies end-to-end lineage (`PRD -> BRD -> UI Route/Design -> DB Schema -> OpenAPI Contract`)
and promotes validated `PROPOSED` specifications to `APPROVED`.
Uses 100% Python 3 Standard Library (zero external dependencies).
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

from scan_workspace import parse_yaml_frontmatter, resolve_kb_root, save_json, scan_catalog_lifecycle


REQUIRED_FRONTMATTER_KEYS = ["id", "type", "status"]


def promote_artifact_status(file_path: Path, today_str: str) -> bool:
    """Promotes a PROPOSED artifact to APPROVED in-place on disk."""
    suffix = file_path.suffix.lower()
    try:
        if suffix == ".md":
            content = file_path.read_text(encoding="utf-8")
            updated = re.sub(
                r"(?m)^status:\s*PROPOSED(\s*(?:#.*)?)$",
                r"status: APPROVED\1",
                content,
                count=1,
            )
            updated = re.sub(
                r"(?m)^last_verified:\s*.*$",
                f"last_verified: {today_str}",
                updated,
                count=1,
            )
            if updated != content:
                file_path.write_text(updated, encoding="utf-8")
                return True
        elif suffix == ".json":
            spec = json.loads(file_path.read_text(encoding="utf-8"))
            info = spec.setdefault("info", {})
            if str(info.get("x-lifecycle-status", "PROPOSED")).upper() == "PROPOSED":
                info["x-lifecycle-status"] = "APPROVED"
                info["x-last-verified"] = today_str
                file_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                return True
        elif suffix == ".sql":
            content = file_path.read_text(encoding="utf-8")
            updated = re.sub(
                r"(?i)(--\s*@status:\s*)PROPOSED",
                r"\g<1>APPROVED",
                content,
                count=1,
            )
            if updated != content:
                file_path.write_text(updated, encoding="utf-8")
                return True
    except Exception:
        return False
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AIDLC Phase 1 -> Phase 2 Lineage Gate")
    parser.add_argument("--kb-root", default="auto", help="Path to the Knowledge Base root (auto-detects `docs/` in single-repo projects or `.` in multi-repo KBs)")
    parser.add_argument(
        "--promote",
        action="store_true",
        help="Automatically promote validated PROPOSED artifacts to APPROVED when gate passes",
    )
    args = parser.parse_args()

    kb_root = resolve_kb_root(Path(".").resolve(), args.kb_root)
    ledger_entries, _, _, _ = scan_catalog_lifecycle(kb_root)
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    artifacts_by_id: Dict[str, Dict[str, Any]] = {e["id"]: e for e in ledger_entries}
    known_ids: Set[str] = set(artifacts_by_id.keys()) | {e["path"] for e in ledger_entries}

    errors: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []
    lineage_chains: List[Dict[str, Any]] = []

    for entry in ledger_entries:
        art_id = entry["id"]
        art_type = entry["type"].upper()
        art_path = entry["path"]
        upstream_refs = entry.get("upstream_refs", [])

        if art_path.endswith(".md"):
            full_md = (kb_root / art_path).read_text(encoding="utf-8", errors="ignore")
            fm = parse_yaml_frontmatter(full_md)
            missing_keys = [k for k in REQUIRED_FRONTMATTER_KEYS if not fm.get(k)]
            if missing_keys:
                errors.append(
                    {
                        "artifact_id": art_id,
                        "path": art_path,
                        "issue": f"Missing required YAML frontmatter keys: {', '.join(missing_keys)}",
                    }
                )
            md_lines = full_md.splitlines()
            if len(md_lines) > 50 and "## Table of Contents" not in full_md and "## Contents & Quick Index" not in full_md:
                warnings.append(
                    {
                        "artifact_id": art_id,
                        "path": art_path,
                        "issue": f"Markdown file has {len(md_lines)} lines (>50) and is missing a `## Table of Contents` section.",
                    }
                )

        if art_type not in ("PRD", "FRS", "SDD", "CR_BRIEF", "HLE", "WBS", "DECK", "PROPOSAL", "SAD", "ADR", "DESIGN_TOKENS", "INFRA", "DOMAIN", "DATABASE", "FRONTEND", "OPENAPI", "QA", "GUIDE", "RUNBOOK", "PLAYBOOK") and not upstream_refs:
            warnings.append(
                {
                    "artifact_id": art_id,
                    "path": art_path,
                    "issue": f"Artifact of type {art_type} has no upstream_refs defined.",
                }
            )

        for ref_id in upstream_refs:
            if ref_id not in known_ids:
                errors.append(
                    {
                        "artifact_id": art_id,
                        "path": art_path,
                        "issue": f"Broken upstream_ref: '{ref_id}' does not exist in catalog/.",
                    }
                )

        lineage_chains.append(
            {
                "id": art_id,
                "type": art_type,
                "status": entry["status"],
                "upstream_refs": upstream_refs,
                "downstream_services": entry.get("downstream_services", []),
                "path": art_path,
            }
        )

    gate_passed = len(errors) == 0
    promoted_ids: List[str] = []

    if gate_passed and args.promote:
        for entry in ledger_entries:
            if entry["status"] == "PROPOSED" and entry["path"].startswith("catalog/"):
                target_file = kb_root / entry["path"]
                if promote_artifact_status(target_file, today_str):
                    entry["status"] = "APPROVED"
                    promoted_ids.append(entry["id"])

    gate_report = {
        "version": "10.2.0",
        "evaluated_at": now_iso,
        "gate_status": "PASS" if gate_passed else "BLOCKED",
        "total_artifacts_checked": len(ledger_entries),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "promoted_to_approved": promoted_ids,
        "errors": errors,
        "warnings": warnings,
        "lineage_chains": lineage_chains,
    }

    save_json(kb_root / "state" / "aidlc-gate-status.json", gate_report)

    print(
        f"[validate_aidlc_gate] Status: {gate_report['gate_status']} | "
        f"Checked: {len(ledger_entries)} | Errors: {len(errors)} | "
        f"Promoted: {len(promoted_ids)}"
    )
    return 0 if gate_passed else 1


if __name__ == "__main__":
    sys.exit(main())
