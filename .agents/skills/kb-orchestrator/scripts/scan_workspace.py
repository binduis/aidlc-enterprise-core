#!/usr/bin/env python3
"""
scan_workspace.py - 3-Tier Incremental Git-Diff & Lifecycle-Aware Scanner
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-orchestrator` skill).
Uses 100% Python 3 Standard Library (zero external dependencies).
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


DEFAULT_STACK_PROFILES: Dict[str, Any] = {
    "version": "10.0.0",
    "profiles": {
        "python": {
            "markers": ["pyproject.toml", "requirements.txt", "Pipfile", "manage.py"],
            "high_signal_globs": [
                "*router*.py", "*views*.py", "*api*.py", "*main*.py", "*app*.py",
                "*schemas*.py", "*models*.py", "*tasks*.py", "*consumer*.py", "*client*.py",
                "alembic/**", "migrations/**", "*.sql"
            ],
            "ignore_globs": ["*test*.py", "tests/**", "__pycache__/**", "*.pyc", ".venv/**"]
        },
        "step-functions-monorepo": {
            "markers": ["serverless.yml", "template.yaml", "cdk.json"],
            "high_signal_globs": [
                "*.asl.json", "*statemachine*.json", "*stepfunction*.yml", "serverless.yml",
                "template.yaml", "cdk.json", "*stack*.py", "*stack*.ts", "handlers/**",
                "functions/**", "lambdas/**", "*schedule*.yml", "*cron*.py"
            ],
            "ignore_globs": ["*.test.ts", "*.spec.ts", "tests/**", "node_modules/**", ".serverless/**"]
        },
        "angular": {
            "markers": ["angular.json", "nx.json"],
            "high_signal_globs": [
                "angular.json", "package.json", "tsconfig*.json", "*routing.module.ts", "*.routes.ts",
                "**/pages/**/*.component.ts", "**/pages/**/*.component.html",
                "**/views/**/*.component.ts", "**/views/**/*.component.html",
                "**/features/**/*.component.ts", "**/features/**/*.component.html",
                "**/components/**/*.component.ts", "**/components/**/*.component.html",
                "**/shared/**/*.component.ts", "**/shared/**/*.component.html",
                "**/ui/**/*.component.ts", "**/ui/**/*.component.html",
                "**/design-system/**/*.ts", "*service.ts", "*store*.ts", "*state*.ts",
                "*facade*.ts", "*interceptor.ts", "*guard.ts", "*resolver.ts",
                "*.directive.ts", "*.pipe.ts", "styles.scss", "theme*.scss", "tokens*.json"
            ],
            "ignore_globs": ["*.spec.ts", "e2e/**", "node_modules/**", "dist/**", ".angular/**"]
        },
        "flutter": {
            "markers": ["pubspec.yaml"],
            "high_signal_globs": [
                "pubspec.yaml", "lib/**/router*.dart", "lib/**/routes*.dart", "lib/**/app_router*.dart",
                "lib/**/screens/**/*.dart", "lib/**/pages/**/*.dart", "lib/**/views/**/*.dart",
                "lib/**/features/**/presentation/**/*.dart", "lib/**/features/**/widgets/**/*.dart",
                "lib/**/widgets/**/*.dart", "lib/**/shared/**/*.dart", "lib/**/core/widgets/**/*.dart",
                "lib/**/design_system/**/*.dart", "lib/**/theme/**/*.dart", "lib/**/*bloc*.dart",
                "lib/**/*cubit*.dart", "lib/**/*provider*.dart", "lib/**/*notifier*.dart",
                "lib/**/*controller*.dart", "lib/**/*repository*.dart", "lib/**/*service*.dart",
                "lib/**/*client*.dart"
            ],
            "ignore_globs": ["test/**", "*_test.dart", ".dart_tool/**", "build/**"]
        },
        "android": {
            "markers": ["app/src/main/AndroidManifest.xml", "app/build.gradle.kts", "app/build.gradle"],
            "high_signal_globs": [
                "app/build.gradle*", "settings.gradle*", "app/src/main/AndroidManifest.xml",
                "app/src/main/java/**/*.kt", "app/src/main/java/**/*.java",
                "app/src/main/kotlin/**/*.kt", "app/src/main/res/navigation/*.xml"
            ],
            "ignore_globs": ["**/build/**", "**/.gradle/**", "**/src/test/**", "**/src/androidTest/**"]
        },
        "java": {
            "markers": ["pom.xml", "build.gradle", "build.gradle.kts"],
            "high_signal_globs": [
                "pom.xml", "build.gradle*", "**/application*.yml", "*Controller.java",
                "*Resource.java", "*Client.java", "*Feign*.java", "*Listener.java",
                "*Entity.java", "*.proto", "db/migration/**", "*.sql"
            ],
            "ignore_globs": ["src/test/**", "*Test.java", "target/**", "build/**"]
        },
        "golang": {
            "markers": ["go.mod"],
            "high_signal_globs": [
                "go.mod", "*.proto", "*handler*.go", "*router*.go", "*client*.go",
                "*consumer*.go", "*model*.go", "migrations/**", "*.sql", "cmd/**"
            ],
            "ignore_globs": ["*_test.go", "vendor/**", "mocks/**"]
        },
        "php": {
            "markers": ["composer.json"],
            "high_signal_globs": [
                "composer.json", "routes/*.php", "*Controller.php", "*Service.php",
                "*Repository.php", "*Model.php", "*Entity.php", "database/migrations/*.php",
                "config/*.php", "openapi*.yaml"
            ],
            "ignore_globs": ["tests/**", "*Test.php", "vendor/**"]
        },
        "infra": {
            "markers": ["Chart.yaml", "kustomization.yaml", "main.tf", "terraform.tf"],
            "high_signal_globs": [
                "*.tf", "*.tfvars", "Chart.yaml", "values*.yaml", "kustomization.yaml",
                "*.ksql", "serverless.yml", "template.yaml", "prometheus*.yml", "splunk*",
                "k8s/**", "helm/**", "**/Dockerfile"
            ],
            "ignore_globs": [".terraform/**", "*.tfstate*"]
        }
    }
}


def ensure_directories(kb_root: Path) -> None:
    dirs = [
        kb_root / "state" / "diffs",
        kb_root / "catalog" / "inception" / "prd",
        kb_root / "catalog" / "inception" / "brd",
        kb_root / "catalog" / "inception" / "analytics",
        kb_root / "catalog" / "change-requests",
        kb_root / "catalog" / "domains",
        kb_root / "catalog" / "database" / "schemas",
        kb_root / "catalog" / "openapi",
        kb_root / "catalog" / "asyncapi" / "schemas",
        kb_root / "catalog" / "services",
        kb_root / "catalog" / "frontend",
        kb_root / "catalog" / "workflows",
        kb_root / "catalog" / "infrastructure",
        kb_root / "catalog" / "qa",
        kb_root / "catalog" / "guides",
        kb_root / "catalog" / "runbooks",
        kb_root / "graph" / "fragments",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)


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


def parse_yaml_frontmatter(md_text: str) -> Dict[str, Any]:
    """Lightweight stdlib YAML frontmatter parser for catalog Markdown files."""
    if not md_text.startswith("---"):
        return {}
    lines = md_text.splitlines()
    end_idx = -1
    for i in range(1, min(len(lines), 60)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx == -1:
        return {}

    result: Dict[str, Any] = {}
    current_list_key: Optional[str] = None
    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key:
            val = stripped[2:].strip().strip("'\"")
            result.setdefault(current_list_key, []).append(val)
            continue
        if ":" in line:
            key, raw_val = line.split(":", 1)
            key = key.strip()
            val_part = raw_val.split("#", 1)[0].strip()
            if not val_part:
                current_list_key = key
                result[key] = []
            elif val_part.startswith("[") and val_part.endswith("]"):
                current_list_key = None
                items = [x.strip().strip("'\"") for x in val_part[1:-1].split(",") if x.strip()]
                result[key] = items
            else:
                current_list_key = None
                result[key] = val_part.strip("'\"")
    return result


def scan_catalog_lifecycle(kb_root: Path) -> Tuple[List[Dict[str, Any]], List[str], Dict[str, Any], Dict[str, Any]]:
    """
    Scans catalog/ for Markdown, OpenAPI JSON, and SQL files.
    Returns (ledger_entries, protected_contract_paths, documents_map, contracts_map).
    Protected contracts are artifacts with status PROPOSED or APPROVED that must never
    be overwritten by unimplemented code scans.
    """
    catalog_dir = kb_root / "catalog"
    ledger: List[Dict[str, Any]] = []
    protected: List[str] = []
    documents_map: Dict[str, Any] = {}
    contracts_map: Dict[str, Any] = {}

    if not catalog_dir.exists():
        return ledger, protected, documents_map, contracts_map

    for file_path in sorted(catalog_dir.rglob("*")):
        if not file_path.is_file() or file_path.name == ".gitkeep":
            continue
        rel_path = file_path.relative_to(kb_root).as_posix()
        suffix = file_path.suffix.lower()

        if suffix == ".md":
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            fm = parse_yaml_frontmatter(text)
            if fm.get("id") or fm.get("status"):
                status = str(fm.get("status", "PROPOSED")).upper()
                owner = fm.get("owner_agent") or fm.get("owner_role") or "principal-architect"
                entry = {
                    "id": fm.get("id", f"doc:{file_path.stem}"),
                    "type": fm.get("type", "domain"),
                    "status": status,
                    "path": rel_path,
                    "owner_role": owner,
                    "upstream_refs": fm.get("upstream_refs", []),
                    "downstream_services": fm.get("downstream_services", []),
                    "last_verified": fm.get("last_verified", ""),
                }
                ledger.append(entry)
                documents_map[rel_path] = entry
                if status in ("PROPOSED", "APPROVED"):
                    protected.append(rel_path)

        elif suffix == ".json" and "openapi" in rel_path:
            try:
                spec = json.loads(file_path.read_text(encoding="utf-8"))
                info = spec.get("info", {})
                status = str(info.get("x-lifecycle-status", "PROPOSED")).upper()
                spec_id = info.get("x-contract-id", f"openapi:{file_path.stem}")
                upstream = info.get("x-upstream-refs", [])
                entry = {
                    "id": spec_id,
                    "type": "openapi",
                    "status": status,
                    "path": rel_path,
                    "owner_role": "principal-architect",
                    "upstream_refs": upstream,
                    "downstream_services": [file_path.stem.replace(".openapi", "")],
                    "last_verified": info.get("x-last-verified", ""),
                }
                ledger.append(entry)
                contracts_map[rel_path] = entry
                if status in ("PROPOSED", "APPROVED"):
                    protected.append(rel_path)
            except Exception:
                pass

        elif suffix == ".json" and ("asyncapi" in rel_path or file_path.name.endswith(".asyncapi.json")):
            try:
                spec = json.loads(file_path.read_text(encoding="utf-8"))
                info = spec.get("info", {})
                status = str(info.get("x-lifecycle-status", "IMPLEMENTED")).upper()
                spec_id = info.get("x-contract-id", f"asyncapi:{file_path.stem}")
                upstream = info.get("x-upstream-refs", [])
                entry = {
                    "id": spec_id,
                    "type": "asyncapi",
                    "status": status,
                    "path": rel_path,
                    "owner_role": "principal-architect",
                    "upstream_refs": upstream,
                    "downstream_services": sorted((info.get("x-service-commits") or {}).keys()),
                    "last_verified": info.get("x-last-verified", ""),
                }
                ledger.append(entry)
                contracts_map[rel_path] = entry
                if status in ("PROPOSED", "APPROVED"):
                    protected.append(rel_path)
            except Exception:
                pass

        elif suffix == ".sql":
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            status_match = re.search(r"--\s*@status:\s*(\w+)", text, re.IGNORECASE)
            id_match = re.search(r"--\s*@id:\s*([\w\-:]+)", text, re.IGNORECASE)
            refs_match = re.search(r"--\s*@upstream_refs:\s*([^\n\r]+)", text, re.IGNORECASE)
            status = status_match.group(1).upper() if status_match else "PROPOSED"
            sql_id = id_match.group(1) if id_match else f"db:{file_path.stem}"
            upstream = (
                [r.strip() for r in refs_match.group(1).split(",") if r.strip()]
                if refs_match
                else []
            )
            entry = {
                "id": sql_id,
                "type": "database",
                "status": status,
                "path": rel_path,
                "owner_role": "principal-architect",
                "upstream_refs": upstream,
                "downstream_services": [file_path.stem],
                "last_verified": "",
            }
            ledger.append(entry)
            contracts_map[rel_path] = entry
            if status in ("PROPOSED", "APPROVED"):
                protected.append(rel_path)

    return ledger, protected, documents_map, contracts_map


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
    """Returns live branch name, 'DETACHED' on detached HEAD, or 'UNKNOWN' if unavailable."""
    b = run_git(repo_dir, ["rev-parse", "--abbrev-ref", "HEAD"])
    if not b:
        return "UNKNOWN"
    return "DETACHED" if b == "HEAD" else b


KB_OWNED_PREFIXES = (
    ".agents/",
    "catalog/",
    "state/",
    "graph/",
    "docs/catalog/",
    "docs/state/",
    "docs/graph/",
    "docs/framework/",
    "docs/viewer.html",
    "docs/llms.txt",
    "viewer.html",
    "llms.txt",
    "AIDLC_BLUEPRINT.md",
    "KB_PLAYBOOK.md",
)


def is_kb_owned_path(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lstrip("./")
    return any(norm == p or norm.startswith(p) for p in KB_OWNED_PREFIXES)


def resolve_kb_root(base_root: Path, explicit_kb_root: Optional[str] = None) -> Path:
    """
    Resolves the Knowledge Base root directory:
    - Dedicated multi-repo KB: `.` (catalog/, state/, graph/ at repo root)
    - Embedded single-repo/monorepo KB: `docs/` (docs/catalog/, docs/state/, docs/graph/)
    Honors explicit non-default `--kb-root` paths; when omitted or `.`, auto-detects `docs/`
    if `docs/state/project-config.json` or `docs/catalog/` exists.
    """
    base = base_root.resolve()
    if explicit_kb_root and explicit_kb_root not in (".", "auto"):
        cand = Path(explicit_kb_root)
        return cand.resolve() if cand.is_absolute() else (base / cand).resolve()

    if (base / "docs" / "state" / "project-config.json").exists():
        return (base / "docs").resolve()

    root_cfg_path = base / "state" / "project-config.json"
    if root_cfg_path.exists():
        cfg = load_json(root_cfg_path, {})
        kb_rel = str(cfg.get("workspace", {}).get("kb_root", ".")).strip() or "."
        return (base / kb_rel).resolve()

    if (base / "docs" / "catalog").exists() and not (base / "catalog").exists():
        return (base / "docs").resolve()

    return base


def classify_changed_files(changed_files: List[str]) -> List[str]:
    targets: Set[str] = set()
    for f in changed_files:
        if is_kb_owned_path(f):
            continue
        low = f.lower()
        if any(p in low for p in (".sql", ".prisma", "migration", "entity", "models.py", "dbcontext", "drift", "dao", "database")):
            targets.update(["database", "service"])
        if any(p in low for p in ("controller", "route", "router", "api", "openapi", "swagger", "endpoint", "views.py")):
            targets.update(["openapi", "service"])
        if any(p in low for p in ("kafka", "pubsub", "asyncapi", "rabbit", "sqs", "sns", "event", "consumer", "producer", "listener", "configmap", "application.yml", "application.yaml", "application.properties")):
            targets.update(["asyncapi", "service"])
        if any(p in low for p in (".component.ts", ".component.html", ".dart", ".kt", ".tsx", ".jsx", ".vue", ".scss", "theme", "tokens", "androidmanifest.xml")):
            targets.add("frontend")
        if any(p in low for p in ("dockerfile", "docker-compose", ".tf", "k8s/", "helm/", "cloudbuild", ".github/workflows")):
            targets.add("infra")
        if any(p in low for p in ("service", "repository", "handler", "usecase", "domain", ".asl.json", "statemachine")):
            targets.add("service")
    return sorted(targets)


def detect_repo_stacks_and_archetype(repo_dir: Path) -> Tuple[List[str], str]:
    stacks: List[str] = []
    if (repo_dir / "angular.json").exists() or (repo_dir / "nx.json").exists():
        stacks.append("angular")
    if (repo_dir / "pubspec.yaml").exists():
        stacks.append("flutter")
    if (
        (repo_dir / "app" / "src" / "main" / "AndroidManifest.xml").exists()
        or ((repo_dir / "app" / "build.gradle.kts").exists() and "flutter" not in stacks)
        or ((repo_dir / "app" / "build.gradle").exists() and "flutter" not in stacks)
    ):
        stacks.append("android")
    if (
        (repo_dir / "pom.xml").exists()
        or ((repo_dir / "build.gradle").exists() and "android" not in stacks and "flutter" not in stacks)
        or ((repo_dir / "build.gradle.kts").exists() and "android" not in stacks and "flutter" not in stacks)
    ):
        stacks.append("java")
    if (repo_dir / "go.mod").exists():
        stacks.append("golang")
    if (repo_dir / "pyproject.toml").exists() or (repo_dir / "requirements.txt").exists() or (repo_dir / "manage.py").exists():
        stacks.append("python")
    if (repo_dir / "composer.json").exists():
        stacks.append("php")
    if list(repo_dir.glob("*.asl.json")) or (repo_dir / "serverless.yml").exists():
        stacks.append("step-functions-monorepo")
    if list(repo_dir.glob("*.tf")) or (repo_dir / "Chart.yaml").exists() or (repo_dir / "kustomization.yaml").exists():
        stacks.append("infra")

    if "angular" in stacks or "flutter" in stacks or "android" in stacks:
        archetype = "frontend"
    elif "step-functions-monorepo" in stacks:
        archetype = "step-functions-monorepo"
    elif "infra" in stacks:
        archetype = "infra"
    else:
        archetype = "microservice"

    return (stacks or ["generic"], archetype)


def resolve_repo_topology(workspace_root: Path, kb_root: Path, cli_mode: str) -> str:
    if cli_mode in ("single-repo", "single_repo"):
        return "single_repo"
    if cli_mode in ("multi-repo", "multi_repo"):
        return "multi_repo"
    cfg = load_json(kb_root / "state" / "project-config.json", {})
    topo = str(cfg.get("workspace", {}).get("repo_topology", "")).strip().lower()
    if topo in ("single_repo", "single-repo"):
        return "single_repo"
    if topo in ("multi_repo", "multi-repo"):
        return "multi_repo"
    if kb_root.resolve() != workspace_root.resolve():
        return "single_repo"
    # Auto-detect single_repo if application source markers exist at workspace_root itself
    app_markers = [
        "pubspec.yaml", "package.json", "go.mod", "pom.xml",
        "pyproject.toml", "requirements.txt", "composer.json",
        "app/src/main/AndroidManifest.xml", "angular.json",
    ]
    if any((workspace_root / m).exists() for m in app_markers):
        return "single_repo"
    return "multi_repo"


def discover_repositories(workspace_root: Path, kb_root: Path, topology: str) -> List[Path]:
    if topology == "single_repo":
        return [workspace_root]

    repos: List[Path] = []
    for candidate_parent in [workspace_root, workspace_root.parent]:
        if not candidate_parent.exists():
            continue
        for child in sorted(candidate_parent.iterdir()):
            if not child.is_dir() or child.name.startswith(".") or child.name in ("New_Agents_Skills", "Skills_BK", "node_modules", "state", "catalog", "graph", "docs"):
                continue
            if child.resolve() == workspace_root.resolve() or child.resolve() == kb_root.resolve():
                continue
            if (child / ".git").exists() and child not in repos:
                repos.append(child)
    return repos


def main() -> int:
    parser = argparse.ArgumentParser(description="3-Tier Incremental Git-Diff & Lifecycle-Aware Scanner")
    parser.add_argument("--workspace-root", default=".", help="Path to the repository or workspace root")
    parser.add_argument(
        "--kb-root",
        default="auto",
        help="Path to the Knowledge Base root (default: auto -> detects `docs/` in single-repo projects or `.` in dedicated KB repos)",
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "single-repo", "multi-repo"],
        default="auto",
        help="Repository topology mode: auto (reads state/project-config.json or detects app markers), single-repo (scan only this repo, never ../), or multi-repo (scan sibling repos in ../)",
    )
    parser.add_argument("--force-full", action="store_true", help="Force full scan of all repositories")
    parser.add_argument(
        "--commit-ledger",
        action="store_true",
        help="Advance state/scan-ledger.json last_commit SHAs & branch to live HEAD (pass ONLY after workers finish verifying docs/specs so failed runs are never skipped)",
    )
    parser.add_argument(
        "--expected-branch",
        help="Optional expected branch name override for all scanned repos (defaults to state/project-config.json workspace.repo_branches.<repo> / workspace.tracked_branch)",
    )
    parser.add_argument(
        "--allow-branch-switch",
        action="store_true",
        help="Allow --commit-ledger to overwrite the recorded branch in state/scan-ledger.json when a repo is checked out on a different branch",
    )
    args = parser.parse_args()

    workspace_root = Path(args.workspace_root).resolve()
    kb_root = resolve_kb_root(workspace_root, args.kb_root)
    topology = resolve_repo_topology(workspace_root, kb_root, args.mode)
    ensure_directories(kb_root)

    # 1. Ensure state/stack-profiles.json and state/scan-ledger.json exist
    stack_profiles_path = kb_root / "state" / "stack-profiles.json"
    if not stack_profiles_path.exists():
        save_json(stack_profiles_path, DEFAULT_STACK_PROFILES)

    scan_ledger_path = kb_root / "state" / "scan-ledger.json"
    scan_ledger: Dict[str, Any] = load_json(scan_ledger_path, {})

    # 2. Tier 3: Scan catalog/ for lifecycle statuses & protected contracts
    ledger_entries, protected_contracts, documents_map, contracts_map = scan_catalog_lifecycle(kb_root)
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    ledger_data = {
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
    }
    save_json(kb_root / "state" / "feature-lifecycle-ledger.json", ledger_data)

    # 3. Tier 1 & Tier 2: Scan Git repositories incrementally across scan statuses + branch parity
    project_cfg = load_json(kb_root / "state" / "project-config.json", {})
    ws_cfg = project_cfg.get("workspace", {}) if isinstance(project_cfg, dict) else {}
    default_tracked_branch = str(ws_cfg.get("tracked_branch") or "").strip()
    repo_branches_map = ws_cfg.get("repo_branches") if isinstance(ws_cfg.get("repo_branches"), dict) else {}

    work_queue_path = kb_root / "state" / "work-queue.json"
    discovered_repos = discover_repositories(workspace_root, kb_root, topology)
    new_repos_queue: Dict[str, Any] = {}
    inventory_rows: List[str] = []
    branch_mismatches: List[str] = []

    for repo_dir in discovered_repos:
        repo_name = repo_dir.name
        head_commit = run_git(repo_dir, ["rev-parse", "HEAD"]) or "UNCOMMITTED"
        current_branch = get_git_branch(repo_dir)
        prev_entry = scan_ledger.get(repo_name, {})
        last_indexed = prev_entry.get("last_commit") if isinstance(prev_entry, dict) else prev_entry
        last_branch = prev_entry.get("branch", "") if isinstance(prev_entry, dict) else ""
        expected_branch = (
            args.expected_branch
            or str(repo_branches_map.get(repo_name) or "").strip()
            or default_tracked_branch
            or last_branch
        )
        branch_mismatch = bool(expected_branch and current_branch != expected_branch)
        if branch_mismatch:
            branch_mismatches.append(f"{repo_name} (on '{current_branch}', expected '{expected_branch}')")

        stacks, archetype = detect_repo_stacks_and_archetype(repo_dir)
        repo_protected = [p for p in protected_contracts if repo_name in p or "DESIGN.md" in p]
        branch_badge = f"`{current_branch}` ⚠️" if branch_mismatch else f"`{current_branch}`"
        inventory_rows.append(f"| `{repo_name}` | `{archetype}` | `{', '.join(stacks)}` | {branch_badge} | `{head_commit[:8]}` |")

        if branch_mismatch and not args.allow_branch_switch:
            new_repos_queue[repo_name] = {
                "repo_name": repo_name,
                "path": repo_dir.as_posix(),
                "archetype": archetype,
                "stacks": stacks,
                "last_indexed_commit": last_indexed,
                "last_indexed_branch": last_branch,
                "current_commit": head_commit,
                "current_branch": current_branch,
                "expected_branch": expected_branch,
                "branch_mismatch": True,
                "status": "BRANCH_MISMATCH",
                "mode": "SKIP_COMMIT_UNTIL_BRANCH_ALIGNED",
                "changed_files": [],
                "affected_targets": [],
                "protected_contracts": repo_protected,
                "updated_at": now_iso,
            }
            continue

        if not args.force_full and last_indexed and last_indexed == head_commit and not branch_mismatch:
            scan_status = "CONTRACT_AUDIT_ONLY" if repo_protected else "SKIPPED"
            new_repos_queue[repo_name] = {
                "repo_name": repo_name,
                "path": repo_dir.as_posix(),
                "archetype": archetype,
                "stacks": stacks,
                "last_indexed_commit": head_commit,
                "last_indexed_branch": last_branch or current_branch,
                "current_commit": head_commit,
                "current_branch": current_branch,
                "expected_branch": expected_branch,
                "branch_mismatch": False,
                "status": scan_status,
                "mode": "NON_DESTRUCTIVE_VERIFY" if repo_protected else "NONE",
                "changed_files": [],
                "affected_targets": [],
                "protected_contracts": repo_protected,
                "updated_at": now_iso,
            }
            if args.commit_ledger and not last_branch:
                scan_ledger[repo_name] = {
                    "last_commit": head_commit,
                    "branch": current_branch,
                    "updated_at": now_iso,
                    "status": scan_status,
                }
            continue

        changed_files: List[str] = []
        scan_status = "FULL_SCAN" if not last_indexed else "DELTA_SCAN"
        if not args.force_full and last_indexed and last_indexed != "UNCOMMITTED" and head_commit != "UNCOMMITTED":
            diff_out = run_git(repo_dir, ["diff", "--name-status", f"{last_indexed}..{head_commit}"])
            if diff_out:
                for line in diff_out.splitlines():
                    parts = line.split("\t")
                    if len(parts) >= 2:
                        cand = parts[-1].strip()
                        if topology == "single_repo" and is_kb_owned_path(cand):
                            continue
                        changed_files.append(cand)

        if not changed_files:
            tracked_out = run_git(repo_dir, ["ls-files"])
            if tracked_out:
                tracked = [f.strip() for f in tracked_out.splitlines() if f.strip()]
                if topology == "single_repo":
                    tracked = [f for f in tracked if not is_kb_owned_path(f)]
                changed_files = tracked[:500]

        affected_targets = classify_changed_files(changed_files)
        if not affected_targets:
            if scan_status == "DELTA_SCAN":
                scan_status = "TRIVIAL_BUMP"
            else:
                affected_targets = ["service", "frontend", "openapi", "database"]

        new_repos_queue[repo_name] = {
            "repo_name": repo_name,
            "path": repo_dir.as_posix(),
            "archetype": archetype,
            "stacks": stacks,
            "last_indexed_commit": last_indexed,
            "last_indexed_branch": last_branch,
            "current_commit": head_commit,
            "current_branch": current_branch,
            "expected_branch": expected_branch,
            "branch_mismatch": branch_mismatch,
            "status": scan_status,
            "mode": "NON_DESTRUCTIVE_VERIFY",
            "changed_files": changed_files[:200],
            "affected_targets": affected_targets,
            "protected_contracts": repo_protected,
            "updated_at": now_iso,
        }
        if args.commit_ledger or (scan_status == "TRIVIAL_BUMP" and not branch_mismatch):
            scan_ledger[repo_name] = {
                "last_commit": head_commit,
                "branch": current_branch,
                "updated_at": now_iso,
                "status": scan_status,
            }

    save_json(scan_ledger_path, scan_ledger)

    # 4. Ensure state/workspace-inventory.md exists and is updated
    inv_path = kb_root / "state" / "workspace-inventory.md"
    rows_md = "\n".join(inventory_rows) if inventory_rows else "| _No external sibling repositories detected yet_ | — | — | — | — |"
    inv_md = f"""---
id: doc:workspace-inventory
type: domain
status: IMPLEMENTED
owner_agent: kb-drift-auditor
upstream_refs: []
downstream_services: []
last_verified: {today_str}
---

# Workspace Repository & Tech-Stack Inventory

## Table of Contents
- [Discovered Sibling Repositories](#discovered-sibling-repositories)

## Discovered Sibling Repositories
| Repository Name | Archetype | Detected Tech Stacks | Branch | HEAD Commit |
| :--- | :--- | :--- | :--- | :--- |
{rows_md}
"""
    inv_path.write_text(inv_md, encoding="utf-8")

    work_queue_payload = {
        "version": "10.4.1",
        "repo_topology": topology,
        "generated_at": now_iso,
        "protected_contracts": protected_contracts,
        "branch_mismatches": branch_mismatches,
        "repositories": new_repos_queue,
    }
    save_json(work_queue_path, work_queue_payload)

    pending_count = sum(1 for r in new_repos_queue.values() if r.get("status") in ("FULL_SCAN", "DELTA_SCAN", "CONTRACT_AUDIT_ONLY"))
    mismatch_note = f" | BRANCH_MISMATCH: {len(branch_mismatches)}" if branch_mismatches else ""
    print(
        f"[scan_workspace] Mode: {topology} | Completed scan: {len(new_repos_queue)} repos ({pending_count} queued){mismatch_note}, "
        f"{len(ledger_entries)} catalog artifacts ({len(protected_contracts)} protected contracts)."
    )
    if branch_mismatches:
        for bm in branch_mismatches:
            print(f"  WARN: BRANCH_MISMATCH -> {bm}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
