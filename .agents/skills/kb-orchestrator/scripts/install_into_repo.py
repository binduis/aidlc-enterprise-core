#!/usr/bin/env python3
"""
install_into_repo.py - Non-Destructive Framework & Knowledge Base Installer
Part of the V10.2.2 Dual-Process Knowledge Base (`kb-orchestrator` skill).

Safely installs `.agents/` at repo root and the Knowledge Base skeleton (`catalog/`,
`state/`, `graph/`, `framework/`) under `--kb-dir`:
  - `--mode single-repo` (default `--kb-dir docs`): Keeps app root clean with ONLY `.agents/`
    and `docs/` (`docs/catalog/`, `docs/state/`, `docs/graph/`, `docs/framework/`).
  - `--mode multi-repo` (default `--kb-dir .`): Dedicated KB repo (`catalog/`, `state/`, `graph/`
    at repo root).

NEVER overwrites existing app code, `README.md`, `.gitignore`, or user specifications.
Uses 100% Python 3 Standard Library (zero external dependencies).
"""

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import List


PROTECTED_TARGET_FILES = {
    "README.md",
    ".gitignore",
    "pubspec.yaml",
    "pubspec.lock",
    "package.json",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "pyproject.toml",
    "requirements.txt",
}

CATALOG_SUBDIRS = [
    "catalog/inception/prd",
    "catalog/inception/brd",
    "catalog/inception/analytics",
    "catalog/change-requests",
    "catalog/domains",
    "catalog/database/schemas",
    "catalog/openapi",
    "catalog/services",
    "catalog/frontend",
    "catalog/workflows",
    "catalog/infrastructure",
    "catalog/qa",
    "catalog/guides",
    "catalog/runbooks",
    "state/diffs",
    "graph/fragments",
]


def copy_tree_safe(src_dir: Path, dst_dir: Path, overwrite_agents: bool, dry_run: bool, actions: List[str]) -> None:
    if not src_dir.exists():
        return
    for src_file in sorted(src_dir.rglob("*")):
        if src_file.is_dir():
            continue
        if "__pycache__" in src_file.parts or src_file.suffix == ".pyc":
            continue
        rel = src_file.relative_to(src_dir)
        dst_file = dst_dir / rel
        if dst_file.exists() and not overwrite_agents:
            actions.append(f"SKIP (exists): {dst_file}")
            continue
        actions.append(f"COPY: {dst_file}")
        if not dry_run:
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dst_file)


def detect_app_source_roots(target_root: Path) -> List[str]:
    candidates = [
        "lib", "src", "app", "android", "ios", "web", "assets",
        "services", "backend", "frontend", "apps", "test", "tests", "integration_test",
    ]
    return [c for c in candidates if (target_root / c).is_dir()]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Safely install V10.2.2 AIDLC agents, skills, and Knowledge Base skeleton into a target repo."
    )
    parser.add_argument(
        "--source",
        default=str(Path(__file__).resolve().parents[4]),
        help="Path to the source framework repo (defaults to this repo's root)",
    )
    parser.add_argument("--target", required=True, help="Path to the target repository root")
    parser.add_argument(
        "--mode",
        choices=["single-repo", "multi-repo"],
        default="single-repo",
        help="Topology mode: single-repo (embedded KB under docs/) or multi-repo (dedicated KB repo at .)",
    )
    parser.add_argument(
        "--kb-dir",
        default="auto",
        help="Relative folder inside target for KB artifacts (catalog/, state/, graph/). Default: `docs` in single-repo mode, `.` in multi-repo mode.",
    )
    parser.add_argument(
        "--update-agents",
        action="store_true",
        help="Update existing files inside target `.agents/` (never touches app code, catalog/, state/, README.md, or .gitignore)",
    )
    parser.add_argument(
        "--skip-framework-docs",
        action="store_true",
        help="Do not copy AIDLC_BLUEPRINT.md / KB_PLAYBOOK.md into <kb-dir>/framework/",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview all actions without writing any files",
    )
    args = parser.parse_args()

    src_root = Path(args.source).resolve()
    dst_root = Path(args.target).resolve()

    if src_root == dst_root:
        print("[install_into_repo] ERROR: --source and --target cannot be the same directory.", file=sys.stderr)
        return 1
    if not (src_root / ".agents" / "aas-stack.json").exists():
        print(f"[install_into_repo] ERROR: Invalid source framework repo: {src_root}", file=sys.stderr)
        return 1
    if not dst_root.exists():
        print(f"[install_into_repo] ERROR: Target directory does not exist: {dst_root}", file=sys.stderr)
        return 1

    kb_rel = ("docs" if args.mode == "single-repo" else ".") if args.kb_dir == "auto" else args.kb_dir.strip("/\\") or "."
    kb_dst = dst_root if kb_rel == "." else (dst_root / kb_rel)

    actions: List[str] = []

    # 1. Copy `.agents/` at target repo root (required for IDE/Antigravity discovery)
    copy_tree_safe(src_root / ".agents", dst_root / ".agents", args.update_agents, args.dry_run, actions)

    # 2. Ensure non-destructive KB directory skeleton inside `kb_dst` (`docs/catalog/`, `docs/state/`, `docs/graph/` in single-repo)
    for rel_dir in CATALOG_SUBDIRS:
        target_dir = kb_dst / rel_dir
        if not target_dir.exists():
            actions.append(f"MKDIR: {target_dir}")
            if not args.dry_run:
                target_dir.mkdir(parents=True, exist_ok=True)

    # 3. Copy non-colliding starter templates inside `kb_dst`
    starter_files = [
        (src_root / "state" / "project-config.template.json", kb_dst / "state" / "project-config.template.json"),
        (src_root / "catalog" / "change-requests" / "README.md", kb_dst / "catalog" / "change-requests" / "README.md"),
    ]
    if not args.skip_framework_docs:
        docs_target = kb_dst if args.mode == "multi-repo" else (kb_dst / "framework")
        starter_files.extend(
            [
                (src_root / "AIDLC_BLUEPRINT.md", docs_target / "AIDLC_BLUEPRINT.md"),
                (src_root / "KB_PLAYBOOK.md", docs_target / "KB_PLAYBOOK.md"),
            ]
        )

    for src_f, dst_f in starter_files:
        if not src_f.exists():
            continue
        if dst_f.name in PROTECTED_TARGET_FILES and dst_f.parent == dst_root:
            actions.append(f"PROTECTED (skipped): {dst_f}")
            continue
        if dst_f.exists():
            actions.append(f"SKIP (exists): {dst_f}")
            continue
        actions.append(f"COPY: {dst_f}")
        if not args.dry_run:
            dst_f.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_f, dst_f)

    # 4. Seed initial `<kb-dir>/state/project-config.json` ONLY if it does not exist yet
    cfg_dst = kb_dst / "state" / "project-config.json"
    cfg_tpl = src_root / "state" / "project-config.template.json"
    if not cfg_dst.exists() and cfg_tpl.exists():
        cfg = json.loads(cfg_tpl.read_text(encoding="utf-8"))
        topo = "single_repo" if args.mode == "single-repo" else "multi_repo"
        ws = cfg.setdefault("workspace", {})
        ws["repo_topology"] = topo
        ws["kb_root"] = kb_rel
        ws["kb_repo"] = dst_root.name
        ws["parent_workspace_path"] = "." if topo == "single_repo" else ".."
        if topo == "single_repo":
            ws["app_source_roots"] = detect_app_source_roots(dst_root)
        actions.append(f"SEED CONFIG ({topo}, kb_root={kb_rel}): {cfg_dst}")
        if not args.dry_run:
            cfg_dst.parent.mkdir(parents=True, exist_ok=True)
            cfg_dst.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        actions.append(f"SKIP (exists): {cfg_dst}")

    copied = sum(1 for a in actions if a.startswith("COPY:") or a.startswith("SEED CONFIG"))
    created_dirs = sum(1 for a in actions if a.startswith("MKDIR:"))
    skipped = sum(1 for a in actions if a.startswith("SKIP") or a.startswith("PROTECTED"))
    prefix = "[install_into_repo][DRY-RUN]" if args.dry_run else "[install_into_repo]"
    print(f"{prefix} Source: {src_root.name} -> Target: {dst_root} (mode={args.mode}, kb_root={kb_rel})")
    print(f"{prefix} Files copied/seeded: {copied} | Directories created: {created_dirs} | Existing files preserved: {skipped}")
    print(f"{prefix} Protected root files (README.md, .gitignore, app manifests/code) were NOT modified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
