#!/usr/bin/env python3
"""
validate_asyncapi.py - AsyncAPI 3.0.0, Draft 2020-12 Schema & Commit-SHA Validator
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-asyncapi-worker` skill).
Uses 100% Python 3 Standard Library (zero external dependencies).

Checks:
  1. Valid JSON & `"asyncapi": "3.0.0"` in `catalog/asyncapi/*.asyncapi.json`
  2. Valid Draft 2020-12 JSON Schemas in `catalog/asyncapi/schemas/*.schema.json`
  3. Internal (`#/...`) and external file (`./schemas/...#/...`) `$ref` resolution
  4. Unresolved `${...}` placeholders
  5. Full 40-char commit SHA parity between `state/asyncapi-ledger.json`,
     `info.x-service-commits`, schema `x-source-commit`, and service doc `kafka_last_commit`
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")
PLACEHOLDER_RE = re.compile(r"\$\{[^}]+\}")


def load_json(path: Path) -> Tuple[Optional[Any], Optional[str]]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except Exception as exc:
        return None, str(exc)


def resolve_pointer(doc: Any, fragment: str) -> bool:
    if not fragment or fragment == "/":
        return True
    cur = doc
    for part in fragment.lstrip("/").split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False
    return True


def walk_refs(obj: Any, path: str = "$"):
    if isinstance(obj, dict):
        if "$ref" in obj and isinstance(obj["$ref"], str):
            yield path, obj["$ref"]
        for k, v in obj.items():
            if k != "$ref":
                yield from walk_refs(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from walk_refs(item, f"{path}[{idx}]")


def walk_strings(obj: Any, path: str = "$"):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str):
                yield f"{path}.<key:{k}>", k
            yield from walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from walk_strings(item, f"{path}[{idx}]")


def parse_frontmatter_key(md_text: str, key: str) -> Optional[str]:
    if not md_text.startswith("---"):
        return None
    end = md_text.find("\n---", 3)
    if end == -1:
        return None
    for line in md_text[3:end].splitlines():
        m = re.match(rf"^\s*{re.escape(key)}\s*:\s*([^\r\n#]+)", line)
        if m:
            return m.group(1).strip().strip("'\"")
    return None


def load_ledger_entries(ledger_path: Path) -> Tuple[Dict[str, str], Dict[str, str]]:
    doc, _ = load_json(ledger_path) if ledger_path.exists() else (None, None)
    shas: Dict[str, str] = {}
    branches: Dict[str, str] = {}
    if not isinstance(doc, dict):
        return shas, branches
    for section in ("repositories", "shared_libraries", "infra_repos"):
        sec = doc.get(section, {})
        if isinstance(sec, dict):
            for name, meta in sec.items():
                if isinstance(meta, dict):
                    if meta.get("last_commit"):
                        shas[name] = str(meta["last_commit"])
                    if meta.get("branch"):
                        branches[name] = str(meta["branch"])
    return shas, branches


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AsyncAPI 3.0.0 specs, JSON Schemas, $refs & 40-char commit SHAs")
    parser.add_argument("--kb-root", default=".", help="Path to Knowledge Base root")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    kb_root = Path(args.kb_root).resolve()
    async_dir = kb_root / "catalog" / "asyncapi"
    schemas_dir = async_dir / "schemas"
    ledger_path = kb_root / "state" / "asyncapi-ledger.json"
    ledger_shas, ledger_branches = load_ledger_entries(ledger_path)

    errors: List[str] = []
    warnings: List[str] = []
    checked_specs = 0
    checked_schemas = 0
    checked_services = 0

    def check_ref(base_file: Path, doc: Any, loc: str, ref: str) -> None:
        if ref.startswith("#/"):
            if not resolve_pointer(doc, ref[1:]):
                errors.append(f"{base_file.name}: Broken internal $ref '{ref}' at {loc}")
        elif not ref.startswith(("http://", "https://")):
            if "#" in ref:
                file_part, frag = ref.split("#", 1)
            else:
                file_part, frag = ref, ""
            target_path = (base_file.parent / file_part).resolve()
            if not target_path.exists():
                errors.append(f"{base_file.name}: Broken external $ref '{ref}' at {loc} (file not found)")
            else:
                tdoc, terr = load_json(target_path)
                if terr or not resolve_pointer(tdoc, frag):
                    errors.append(f"{base_file.name}: Broken external $ref '{ref}' at {loc}")

    # 1. Validate AsyncAPI 3.0.0 spec files
    if async_dir.exists():
        for spec_file in sorted(async_dir.glob("*.asyncapi.json")):
            checked_specs += 1
            doc, err = load_json(spec_file)
            if err or not isinstance(doc, dict):
                errors.append(f"{spec_file.name}: Invalid JSON ({err})")
                continue
            if str(doc.get("asyncapi", "")) != "3.0.0":
                errors.append(f"{spec_file.name}: 'asyncapi' must be '3.0.0', got '{doc.get('asyncapi')}'")

            for loc, s in walk_strings(doc):
                m = PLACEHOLDER_RE.search(s)
                if m:
                    errors.append(f"{spec_file.name}: Unresolved placeholder '{m.group(0)}' at {loc}")

            for loc, ref in walk_refs(doc):
                check_ref(spec_file, doc, loc, ref)

            info = doc.get("info") or {}
            svc_commits = info.get("x-service-commits")
            if isinstance(svc_commits, dict):
                for svc, sha in svc_commits.items():
                    if not isinstance(sha, str) or not SHA40_RE.match(sha):
                        errors.append(f"{spec_file.name}: Invalid 40-char SHA for x-service-commits['{svc}']: '{sha}'")
                    elif svc in ledger_shas and sha.lower() != ledger_shas[svc].lower():
                        errors.append(
                            f"{spec_file.name}: SHA mismatch for '{svc}': x-service-commits ({sha}) != asyncapi-ledger ({ledger_shas[svc]})"
                        )
            elif ledger_shas:
                warnings.append(f"{spec_file.name}: Missing info.x-service-commits map")

            svc_branches = info.get("x-service-branches")
            if isinstance(svc_branches, dict):
                for svc, br in svc_branches.items():
                    if svc in ledger_branches and str(br).strip() != ledger_branches[svc]:
                        errors.append(
                            f"{spec_file.name}: Branch mismatch for '{svc}': x-service-branches ('{br}') != asyncapi-ledger ('{ledger_branches[svc]}')"
                        )
            elif ledger_branches:
                warnings.append(f"{spec_file.name}: Missing info.x-service-branches map (ledger tracks branches)")

    # 2. Validate Draft 2020-12 JSON Schemas
    if schemas_dir.exists():
        for sch_file in sorted(schemas_dir.glob("*.schema.json")):
            checked_schemas += 1
            sdoc, err = load_json(sch_file)
            if err or not isinstance(sdoc, dict):
                errors.append(f"{sch_file.name}: Invalid JSON ({err})")
                continue
            if "$schema" not in sdoc:
                warnings.append(f"{sch_file.name}: Missing '$schema' (recommend Draft 2020-12 URI)")
            for loc, ref in walk_refs(sdoc):
                check_ref(sch_file, sdoc, loc, ref)
            src_commit = sdoc.get("x-source-commit")
            if src_commit is not None and (not isinstance(src_commit, str) or not SHA40_RE.match(src_commit)):
                errors.append(f"{sch_file.name}: Invalid 40-char 'x-source-commit': '{src_commit}'")

    # 3. Validate kafka_last_commit in catalog/services/*.md for repos tracked in asyncapi-ledger.json
    svc_dir = kb_root / "catalog" / "services"
    if svc_dir.exists() and ledger_shas:
        for svc_md in sorted(svc_dir.glob("*.md")):
            repo_name = svc_md.stem
            if repo_name not in ledger_shas:
                continue
            checked_services += 1
            txt = svc_md.read_text(encoding="utf-8", errors="ignore")
            ksha = parse_frontmatter_key(txt, "kafka_last_commit")
            if not ksha:
                errors.append(f"catalog/services/{svc_md.name}: Missing 'kafka_last_commit' frontmatter key (tracked in asyncapi-ledger.json)")
            elif not SHA40_RE.match(ksha):
                errors.append(f"catalog/services/{svc_md.name}: Invalid 40-char 'kafka_last_commit': '{ksha}'")
            elif ksha.lower() != ledger_shas[repo_name].lower():
                errors.append(
                    f"catalog/services/{svc_md.name}: kafka_last_commit ({ksha}) != asyncapi-ledger ({ledger_shas[repo_name]})"
                )
            doc_branch = parse_frontmatter_key(txt, "source_branch")
            if doc_branch and repo_name in ledger_branches and doc_branch != ledger_branches[repo_name]:
                errors.append(
                    f"catalog/services/{svc_md.name}: source_branch ('{doc_branch}') != asyncapi-ledger branch ('{ledger_branches[repo_name]}')"
                )

    ok = len(errors) == 0
    if args.json:
        print(
            json.dumps(
                {
                    "pass": ok,
                    "checked_specs": checked_specs,
                    "checked_schemas": checked_schemas,
                    "checked_services": checked_services,
                    "errors": errors,
                    "warnings": warnings,
                },
                indent=2,
            )
        )
    else:
        tag = "PASS" if ok else "FAIL"
        print(
            f"[validate_asyncapi] {tag} | specs={checked_specs} schemas={checked_schemas} "
            f"services={checked_services} | errors={len(errors)} warnings={len(warnings)}"
        )
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
