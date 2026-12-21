#!/usr/bin/env python3
"""
scan_asyncapi_changes.py - Incremental Messaging/AsyncAPI-Only Git-Diff Scanner
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-asyncapi-worker` skill).
Uses 100% Python 3 Standard Library (zero external dependencies).

Tracks full 40-character live `git rev-parse HEAD` SHAs in `state/asyncapi-ledger.json`
across services, shared messaging libraries, and infra/ConfigMap repos. Never modifies
source repositories.
"""

import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

MSG_SUFFIXES = (".go", ".java", ".kt", ".ts", ".js", ".py", ".cs", ".sql", ".proto", ".avsc")
MSG_NAME_TOKENS = (
    "application",
    "config.properties",
    "configmap",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "package.json",
    "pyproject.toml",
    "kafka",
    "pubsub",
    "asyncapi",
    "rabbit",
    "sqs",
    "event",
    "queue",
    "topic",
    "consumer",
    "producer",
    "listener",
    "values",
)
MSG_PATH_PREFIXES = ("kube-config/", "helm/", "k8s/", "deploy/", "environments/")


def load_json(path: Path, default: Any) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default
    return default


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run_git(repo_dir: Path, args: List[str]) -> Optional[str]:
    try:
        res = subprocess.run(
            ["git"] + args,
            cwd=str(repo_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            return res.stdout.strip()
    except Exception:
        pass
    return None


def get_git_branch(repo_dir: Path) -> str:
    b = run_git(repo_dir, ["rev-parse", "--abbrev-ref", "HEAD"])
    if not b:
        return "UNKNOWN"
    return "DETACHED" if b == "HEAD" else b


def is_messaging_relevant(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lower()
    if any(norm.endswith(ext) for ext in MSG_SUFFIXES):
        return True
    name = Path(norm).name
    if any(tok in name for tok in MSG_NAME_TOKENS):
        return True
    if any(p in norm for p in MSG_PATH_PREFIXES) and norm.endswith((".yml", ".yaml", ".properties", ".json")):
        return True
    return False


def resolve_tracked_repos(kb_root: Path, ledger: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[str]]:
    """
    Resolves tracked repos from `state/asyncapi-ledger.json` or `state/project-config.json`
    + sibling git repositories. Returns (repo_entries, shared_or_infra_names).
    """
    cfg = load_json(kb_root / "state" / "project-config.json", {})
    ws = cfg.get("workspace", {}) if isinstance(cfg, dict) else {}
    shared_names = set(ws.get("backend_library_repos", []) or [])
    infra_names = set(ws.get("infra_repos", []) or [])

    tracked: Dict[str, Dict[str, Any]] = {}
    for section, kind in (("repositories", "service"), ("shared_libraries", "shared_library"), ("infra_repos", "infra")):
        sec_data = ledger.get(section, {})
        if isinstance(sec_data, dict):
            for name, meta in sec_data.items():
                if isinstance(meta, dict):
                    p = Path(meta["path"]) if meta.get("path") else (kb_root.parent / name)
                    role = meta.get("role", kind)
                    tracked[name] = {
                        "name": name,
                        "path": p,
                        "role": role,
                        "last_commit": meta.get("last_commit", ""),
                        "last_branch": meta.get("branch", ""),
                    }
                    if role in ("shared_library", "infra"):
                        (shared_names if role == "shared_library" else infra_names).add(name)

    # Fallback discovery if ledger is empty: discover sibling git repos relative to kb_root
    if not tracked:
        parent = kb_root.parent
        topo = str(ws.get("repo_topology", "")).lower()
        if topo in ("single_repo", "single-repo") or kb_root.name == "docs":
            app_root = kb_root.parent if kb_root.name == "docs" else kb_root
            if (app_root / ".git").exists():
                tracked[app_root.name] = {"name": app_root.name, "path": app_root, "role": "service", "last_commit": ""}
        elif parent.exists():
            for child in sorted(parent.iterdir()):
                if not child.is_dir() or child.resolve() == kb_root.resolve() or child.name.startswith("."):
                    continue
                if (child / ".git").exists():
                    role = "shared_library" if child.name in shared_names else ("infra" if child.name in infra_names else "service")
                    tracked[child.name] = {"name": child.name, "path": child, "role": role, "last_commit": ""}

    ripple_names = sorted(shared_names | infra_names)
    return list(tracked.values()), ripple_names


def main() -> int:
    parser = argparse.ArgumentParser(description="Incremental AsyncAPI/Kafka-only git diff scanner")
    parser.add_argument("--kb-root", default=".", help="Path to the Knowledge Base root")
    parser.add_argument("--repo", help="Filter scan/diff to a single repository name")
    parser.add_argument("--show-diff", action="store_true", help="Print filtered git diff for changed files")
    parser.add_argument("--init-ledger", action="store_true", help="Write/refresh state/asyncapi-ledger.json with live 40-char HEAD SHAs & branch names")
    parser.add_argument("--expected-branch", help="Optional expected branch override (defaults to project-config workspace.repo_branches / tracked_branch or ledger branch)")
    parser.add_argument("--allow-branch-switch", action="store_true", help="Allow --init-ledger to overwrite recorded branch when checked out on a different branch")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report")
    args = parser.parse_args()

    kb_root = Path(args.kb_root).resolve()
    ledger_path = kb_root / "state" / "asyncapi-ledger.json"
    ledger = load_json(ledger_path, {"version": "10.4.1", "repositories": {}, "shared_libraries": {}, "infra_repos": {}})
    proj_cfg = load_json(kb_root / "state" / "project-config.json", {})
    ws_cfg = proj_cfg.get("workspace", {}) if isinstance(proj_cfg, dict) else {}
    default_branch = str(ws_cfg.get("tracked_branch") or "").strip()
    repo_branches = ws_cfg.get("repo_branches") if isinstance(ws_cfg.get("repo_branches"), dict) else {}

    repo_entries, ripple_names = resolve_tracked_repos(kb_root, ledger)
    if args.repo:
        repo_entries = [r for r in repo_entries if r["name"] == args.repo]

    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    results: List[Dict[str, Any]] = []
    ripple_changed: List[str] = []
    branch_mismatches: List[str] = []

    for entry in repo_entries:
        name = entry["name"]
        rpath: Path = entry["path"]
        last_sha = entry.get("last_commit", "")
        last_branch = entry.get("last_branch", "")
        role = entry.get("role", "service")
        expected_branch = (
            args.expected_branch
            or str(repo_branches.get(name) or "").strip()
            or default_branch
            or last_branch
        )

        if not rpath.exists() or not (rpath / ".git").exists():
            results.append({"repo": name, "role": role, "status": "MISSING", "branch": "", "expected_branch": expected_branch, "head_commit": "", "last_commit": last_sha, "changed_files": []})
            continue

        head_sha = run_git(rpath, ["rev-parse", "HEAD"]) or ""
        current_branch = get_git_branch(rpath)
        dirty = bool(run_git(rpath, ["status", "--porcelain"]))
        branch_mismatch = bool(expected_branch and current_branch != expected_branch)
        if branch_mismatch:
            branch_mismatches.append(f"{name} (on '{current_branch}', expected '{expected_branch}')")

        changed_files: List[str] = []
        status = "UP_TO_DATE"

        if branch_mismatch and not args.allow_branch_switch:
            status = "BRANCH_MISMATCH"
        elif not last_sha:
            status = "UNTRACKED"
        elif last_sha != head_sha:
            raw_diff = run_git(rpath, ["diff", "--name-only", f"{last_sha}..{head_sha}"]) or ""
            changed_files = [f.strip() for f in raw_diff.splitlines() if f.strip() and is_messaging_relevant(f.strip())]
            status = "CHANGED" if changed_files else "TRIVIAL_BUMP"
            if name in ripple_names:
                ripple_changed.append(name)

        item = {
            "repo": name,
            "role": role,
            "status": status,
            "branch": current_branch,
            "last_branch": last_branch,
            "expected_branch": expected_branch,
            "branch_mismatch": branch_mismatch,
            "head_commit": head_sha,
            "last_commit": last_sha,
            "dirty": dirty,
            "changed_files": changed_files,
        }
        results.append(item)

        if args.show_diff and changed_files and last_sha and head_sha:
            diff_text = run_git(rpath, ["diff", f"{last_sha}..{head_sha}", "--"] + changed_files) or ""
            item["diff"] = diff_text

        if args.init_ledger and head_sha and (not branch_mismatch or args.allow_branch_switch):
            bucket = "shared_libraries" if role == "shared_library" else ("infra_repos" if role == "infra" else "repositories")
            ledger.setdefault(bucket, {})[name] = {
                "last_commit": head_sha,
                "branch": current_branch,
                "role": role,
                "updated_at": now_iso,
            }

    if args.init_ledger:
        ledger["version"] = "10.4.1"
        ledger["updated_at"] = now_iso
        save_json(ledger_path, ledger)

    report = {
        "generated_at": now_iso,
        "ledger_updated": bool(args.init_ledger),
        "ripple_invalidation_sources": ripple_changed,
        "branch_mismatches": branch_mismatches,
        "repositories": results,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[scan_asyncapi_changes] Scanned {len(results)} repos | ledger_updated={bool(args.init_ledger)}")
        if branch_mismatches:
            print(f"  BRANCH_MISMATCH WARNING: {', '.join(branch_mismatches)}")
        if ripple_changed:
            print(f"  RIPPLE WARNING: Shared/infra repo(s) changed ({', '.join(ripple_changed)}) — re-verify dependent services!")
        for r in results:
            dirty_tag = " [DIRTY]" if r.get("dirty") else ""
            bm_tag = f" [expected={r['expected_branch']}]" if r.get("branch_mismatch") else ""
            print(f"  - {r['repo']} ({r['role']}): {r['status']}{dirty_tag} | branch={r.get('branch','?')}{bm_tag} | head={r['head_commit'][:10]} | msg_files={len(r['changed_files'])}")
            for f in r["changed_files"][:20]:
                print(f"      * {f}")
            if args.show_diff and r.get("diff"):
                print(r["diff"])

    return 0


if __name__ == "__main__":
    sys.exit(main())
