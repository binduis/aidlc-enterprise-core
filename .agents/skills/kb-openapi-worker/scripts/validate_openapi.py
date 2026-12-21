#!/usr/bin/env python3
"""
validate_openapi.py - Strict OpenAPI 3.0.3 Structural, Schema & Commit-SHA Validator
Part of the Antigravity V10 Dual-Process Knowledge Base (`kb-openapi-worker` skill).
Uses 100% Python 3 Standard Library (zero external dependencies).

Hard failures:
  - Invalid JSON or unsupported OpenAPI version (strict 3.0.3 unless --allow-31)
  - Swagger 2.0 remnants (consumes, produces, definitions, host, basePath, schemes, inline parameter.type)
  - Missing (template - declared) AND phantom (declared - template) `in: "path"` parameters
  - Unresolved `${...}` placeholders anywhere in spec
  - Broken local `$ref` pointers
  - `allOf` direct property-type conflicts
  - Undefined or unreferenced `securitySchemes`
  - Duplicate `operationId`s
  - Missing required `info.x-*` metadata or invalid/mismatched 40-char `info.x-commit-sha` (when --ledger/--strict-meta is used)

Warnings (reported, non-blocking):
  - `untyped_req`: requestBody schema is generic object / additionalProperties: true with no properties
  - `untyped_resp`: 2xx response schema is generic object / additionalProperties: true with no properties
  - `generic_Request`: schema name suggests an erased/unparameterized wrapper (e.g. `Request`, `BaseRequest`)
  - `assumed_401`: `401` status declared (reminder to confirm middleware actually emits 401 vs 400/403)
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

HTTP_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
SWAGGER2_ROOT_KEYS = {"swagger", "host", "basePath", "schemes", "consumes", "produces", "definitions"}
SWAGGER2_OP_KEYS = {"consumes", "produces", "schemes"}
REQUIRED_INFO_EXTS = [
    "x-lifecycle-status",
    "x-owning-service",
    "x-service-name",
    "x-domain",
    "x-commit-sha",
    "x-source-branch",
    "x-last-verified",
]
SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")
PLACEHOLDER_RE = re.compile(r"\$\{[^}]+\}")
PATH_PARAM_RE = re.compile(r"(?<!\$)\{([^{}]+)\}")


def resolve_local_ref(doc: Dict[str, Any], ref: str) -> Tuple[bool, Any]:
    if not ref.startswith("#/"):
        return False, None
    cur: Any = doc
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False, None
    return True, cur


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


def is_untyped_schema(doc: Dict[str, Any], schema: Any) -> bool:
    if not isinstance(schema, dict):
        return False
    if "$ref" in schema:
        ok, target = resolve_local_ref(doc, schema["$ref"])
        if ok:
            return is_untyped_schema(doc, target)
        return False
    if "allOf" in schema or "oneOf" in schema or "anyOf" in schema:
        return False
    stype = schema.get("type")
    props = schema.get("properties")
    addl = schema.get("additionalProperties")
    if (stype == "object" or (stype is None and addl is not None)) and not props:
        if addl is True or addl is None or (isinstance(addl, dict) and not addl):
            return True
    return False


def collect_schema_props(doc: Dict[str, Any], schema: Any, seen: Optional[Set[str]] = None) -> Dict[str, Set[str]]:
    if seen is None:
        seen = set()
    if not isinstance(schema, dict):
        return {}
    if "$ref" in schema and isinstance(schema["$ref"], str):
        ref = schema["$ref"]
        if ref in seen:
            return {}
        seen.add(ref)
        ok, target = resolve_local_ref(doc, ref)
        return collect_schema_props(doc, target, seen) if ok else {}

    out: Dict[str, Set[str]] = {}
    for pname, pschema in (schema.get("properties") or {}).items():
        pt = None
        if isinstance(pschema, dict):
            if "$ref" in pschema:
                ok, target = resolve_local_ref(doc, pschema["$ref"])
                if ok and isinstance(target, dict):
                    pt = target.get("type")
            else:
                pt = pschema.get("type")
        if isinstance(pt, str):
            out.setdefault(pname, set()).add(pt)

    for sub in schema.get("allOf") or []:
        sub_props = collect_schema_props(doc, sub, seen.copy())
        for pname, ptypes in sub_props.items():
            out.setdefault(pname, set()).update(ptypes)
    return out


def check_allof_conflicts(doc: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    schemas = (doc.get("components") or {}).get("schemas") or {}
    for sname, schema in schemas.items():
        if not isinstance(schema, dict) or "allOf" not in schema:
            continue
        merged: Dict[str, Set[str]] = {}
        for sub in schema.get("allOf") or []:
            sub_props = collect_schema_props(doc, sub)
            for pname, ptypes in sub_props.items():
                merged.setdefault(pname, set()).update(ptypes)
        for pname, ptypes in merged.items():
            if len(ptypes) > 1:
                errors.append(
                    f"allOf property-type conflict in schema '{sname}': property '{pname}' has conflicting types {sorted(ptypes)}"
                )
    return errors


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


def validate_spec(
    spec_path: Path,
    allow_31: bool = False,
    strict_meta: bool = False,
    ledger_commit: Optional[str] = None,
    ledger_branch: Optional[str] = None,
    service_doc_path: Optional[Path] = None,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    try:
        doc = json.loads(spec_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"path": str(spec_path), "valid": False, "errors": [f"Invalid JSON: {exc}"], "warnings": []}

    if not isinstance(doc, dict):
        return {"path": str(spec_path), "valid": False, "errors": ["Root OpenAPI document must be a JSON object"], "warnings": []}

    # 1. Version & Swagger 2.0 root remnants
    oas_ver = str(doc.get("openapi", ""))
    allowed_versions = {"3.0.3"} | ({"3.1.0"} if allow_31 else set())
    if oas_ver not in allowed_versions:
        errors.append(f"OpenAPI version must be {' or '.join(sorted(allowed_versions))}, found '{oas_ver or 'MISSING'}'")

    for key in sorted(SWAGGER2_ROOT_KEYS):
        if key in doc:
            errors.append(f"Swagger 2.0 remnant key at root: '{key}'")

    # 2. Info metadata & 40-char commit SHA
    info = doc.get("info")
    if not isinstance(info, dict):
        errors.append("Missing required 'info' object")
        info = {}
    else:
        for req_key in ("title", "version"):
            if not info.get(req_key):
                errors.append(f"Missing required 'info.{req_key}'")
        if strict_meta:
            for ext in REQUIRED_INFO_EXTS:
                if not info.get(ext):
                    errors.append(f"Missing required metadata 'info.{ext}'")
        sha = info.get("x-commit-sha")
        if sha is not None:
            if not isinstance(sha, str) or not SHA40_RE.match(sha):
                errors.append(f"Invalid 'info.x-commit-sha': must be a full 40-char hex SHA, got '{sha}'")
            elif ledger_commit and SHA40_RE.match(ledger_commit) and sha.lower() != ledger_commit.lower():
                errors.append(
                    f"Commit SHA mismatch: info.x-commit-sha ({sha}) != ledger last_commit ({ledger_commit})"
                )
        elif ledger_commit:
            errors.append(f"Missing 'info.x-commit-sha' (expected ledger commit {ledger_commit})")

        src_branch = info.get("x-source-branch")
        if src_branch is not None:
            if not isinstance(src_branch, str) or not src_branch.strip():
                errors.append("Invalid 'info.x-source-branch': must be a non-empty string")
            elif ledger_branch and src_branch.strip() != ledger_branch:
                errors.append(
                    f"Branch mismatch: info.x-source-branch ('{src_branch}') != ledger branch ('{ledger_branch}')"
                )
        elif ledger_branch:
            warnings.append(
                f"missing_branch: add 'info.x-source-branch': '{ledger_branch}' to match scan-ledger.json"
            )

        if service_doc_path and service_doc_path.exists():
            md_txt = service_doc_path.read_text(encoding="utf-8", errors="ignore")
            doc_sha = parse_frontmatter_key(md_txt, "last_commit")
            if not doc_sha:
                errors.append(f"Service doc '{service_doc_path.name}' is missing 'last_commit' frontmatter key")
            elif not SHA40_RE.match(doc_sha):
                errors.append(f"Service doc '{service_doc_path.name}' has invalid 40-char 'last_commit': '{doc_sha}'")
            elif isinstance(sha, str) and SHA40_RE.match(sha) and doc_sha.lower() != sha.lower():
                errors.append(
                    f"Service doc SHA mismatch: {service_doc_path.name} last_commit ({doc_sha}) != OpenAPI info.x-commit-sha ({sha})"
                )
            elif ledger_commit and SHA40_RE.match(ledger_commit) and doc_sha.lower() != ledger_commit.lower():
                errors.append(
                    f"Service doc SHA mismatch: {service_doc_path.name} last_commit ({doc_sha}) != ledger last_commit ({ledger_commit})"
                )
            doc_branch = parse_frontmatter_key(md_txt, "source_branch")
            expected_b = ledger_branch or (src_branch if isinstance(src_branch, str) else None)
            if doc_branch and expected_b and doc_branch != expected_b:
                errors.append(
                    f"Service doc branch mismatch: {service_doc_path.name} source_branch ('{doc_branch}') != expected ('{expected_b}')"
                )

    # 3. Unresolved ${...} placeholders
    for loc, s in walk_strings(doc):
        # Allow literal description prose explaining placeholder syntax only if ignored? No, fail strictly on `${...}`.
        m = PLACEHOLDER_RE.search(s)
        if m:
            errors.append(f"Unresolved placeholder '{m.group(0)}' at {loc}")

    # 4. Local $ref resolution
    for loc, ref in walk_refs(doc):
        if ref.startswith("#/"):
            ok, _ = resolve_local_ref(doc, ref)
            if not ok:
                errors.append(f"Broken $ref '{ref}' at {loc}")

    # 5. allOf property type conflicts
    errors.extend(check_allof_conflicts(doc))

    # 6. Security schemes definition & usage
    sec_schemes = (doc.get("components") or {}).get("securitySchemes") or {}
    if not isinstance(sec_schemes, dict):
        sec_schemes = {}
    used_schemes: Set[str] = set()

    def check_security_list(sec_list: Any, context: str) -> None:
        if not isinstance(sec_list, list):
            return
        for item in sec_list:
            if isinstance(item, dict):
                for sname in item.keys():
                    used_schemes.add(sname)
                    if sname not in sec_schemes:
                        errors.append(f"Undefined securityScheme '{sname}' referenced at {context}")

    check_security_list(doc.get("security"), "root.security")

    # 7. Paths, bidirectional path params, operationIds, Swagger 2.0 op remnants, req/resp fidelity
    paths = doc.get("paths")
    if not isinstance(paths, dict):
        errors.append("Missing or invalid 'paths' object")
        paths = {}

    seen_op_ids: Dict[str, str] = {}
    untyped_req_count = 0
    untyped_resp_count = 0
    assumed_401_count = 0

    for template, path_item in paths.items():
        if not isinstance(path_item, dict):
            continue
        template_params = set(PATH_PARAM_RE.findall(template))

        # Collect path-level parameters
        path_level_params: List[Dict[str, Any]] = []
        for p in path_item.get("parameters") or []:
            if isinstance(p, dict) and "$ref" in p:
                ok, resolved = resolve_local_ref(doc, p["$ref"])
                if ok and isinstance(resolved, dict):
                    p = resolved
            if isinstance(p, dict):
                path_level_params.append(p)

        for method, op in path_item.items():
            mlow = method.lower()
            if mlow not in HTTP_METHODS or not isinstance(op, dict):
                continue
            op_label = f"{method.upper()} {template}"

            for bad_key in sorted(SWAGGER2_OP_KEYS):
                if bad_key in op:
                    errors.append(f"Swagger 2.0 remnant key '{bad_key}' in {op_label}")

            # operationId uniqueness
            op_id = op.get("operationId")
            if op_id:
                if op_id in seen_op_ids:
                    errors.append(f"Duplicate operationId '{op_id}' in {op_label} (already used in {seen_op_ids[op_id]})")
                else:
                    seen_op_ids[op_id] = op_label

            # Security references
            if "security" in op:
                check_security_list(op.get("security"), op_label)

            # Parameters: check Swagger 2.0 inline type & bidirectional path param parity
            op_params: List[Dict[str, Any]] = []
            for p in op.get("parameters") or []:
                if isinstance(p, dict) and "$ref" in p:
                    ok, resolved = resolve_local_ref(doc, p["$ref"])
                    if ok and isinstance(resolved, dict):
                        p = resolved
                if isinstance(p, dict):
                    op_params.append(p)

            combined_params: Dict[Tuple[str, str], Dict[str, Any]] = {}
            for p in path_level_params + op_params:
                pname = str(p.get("name", ""))
                pin = str(p.get("in", ""))
                if "type" in p:
                    errors.append(f"Swagger 2.0 inline parameter 'type' (use 'schema') for '{pname}' in {op_label}")
                if pin == "path" and p.get("required") is not True:
                    errors.append(f"Path parameter '{pname}' in {op_label} must declare required: true")
                combined_params[(pin, pname)] = p

            declared_path_params = {pname for (pin, pname) in combined_params.keys() if pin == "path"}
            missing_params = sorted(template_params - declared_path_params)
            phantom_params = sorted(declared_path_params - template_params)
            if missing_params:
                errors.append(f"Missing in:path parameter(s) {missing_params} for template in {op_label}")
            if phantom_params:
                errors.append(f"Phantom in:path parameter(s) {phantom_params} not present in template for {op_label}")

            # Request body fidelity
            rb = op.get("requestBody")
            if isinstance(rb, dict):
                if "$ref" in rb:
                    ok, rb = resolve_local_ref(doc, rb["$ref"])
                    rb = rb if ok and isinstance(rb, dict) else {}
                for ctype, media in (rb.get("content") or {}).items():
                    if isinstance(media, dict) and is_untyped_schema(doc, media.get("schema")):
                        untyped_req_count += 1
                        warnings.append(f"untyped_req: generic/untyped request schema for {ctype} in {op_label}")

            # Response fidelity & assumed 401 check
            responses = op.get("responses") or {}
            if isinstance(responses, dict):
                if "401" in responses:
                    assumed_401_count += 1
                    warnings.append(f"assumed_401: verify auth middleware truly emits HTTP 401 (not 400/403) in {op_label}")
                for code, resp in responses.items():
                    if not str(code).startswith("2") or not isinstance(resp, dict):
                        continue
                    if "$ref" in resp:
                        ok, resp = resolve_local_ref(doc, resp["$ref"])
                        resp = resp if ok and isinstance(resp, dict) else {}
                    for ctype, media in (resp.get("content") or {}).items():
                        if isinstance(media, dict) and is_untyped_schema(doc, media.get("schema")):
                            untyped_resp_count += 1
                            warnings.append(f"untyped_resp: generic/untyped {code} response schema for {ctype} in {op_label}")

    unused_schemes = sorted(set(sec_schemes.keys()) - used_schemes)
    if unused_schemes:
        errors.append(f"Unused securitySchemes declared in components.securitySchemes: {unused_schemes}")

    # Check erased generic wrapper schema names
    schemas = (doc.get("components") or {}).get("schemas") or {}
    for sname in schemas.keys():
        if sname in {"Request", "BaseRequest", "GenericRequest", "ApiRequest"}:
            warnings.append(f"generic_Request: schema '{sname}' looks like an erased/unparameterized wrapper")

    return {
        "path": str(spec_path),
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "metrics": {
            "untyped_req": untyped_req_count,
            "untyped_resp": untyped_resp_count,
            "assumed_401": assumed_401_count,
            "operations": len(seen_op_ids),
        },
    }


def load_ledger_entries(ledger_path: Optional[Path]) -> Dict[str, Dict[str, str]]:
    if not ledger_path or not ledger_path.exists():
        return {}
    try:
        raw = json.loads(ledger_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: Dict[str, Dict[str, str]] = {}
    if isinstance(raw, dict):
        for k, v in raw.items():
            if isinstance(v, dict):
                out[k] = {
                    "last_commit": str(v.get("last_commit") or ""),
                    "branch": str(v.get("branch") or ""),
                }
            elif isinstance(v, str):
                out[k] = {"last_commit": v, "branch": ""}
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate OpenAPI 3.0.3 specs strictly against structural, branch & SHA rules")
    parser.add_argument("--spec", help="Path to a single .openapi.json file")
    parser.add_argument("--all", action="store_true", help="Validate all *.openapi.json files under <kb-root>/catalog/openapi/")
    parser.add_argument("--kb-root", default=".", help="Knowledge Base root directory")
    parser.add_argument("--ledger", help="Optional path to state/scan-ledger.json for 40-char commit SHA & branch verification")
    parser.add_argument("--service", help="Service/repo key in scan-ledger.json (defaults to spec filename stem)")
    parser.add_argument("--service-doc", help="Optional path to catalog/services/<service>.md for last_commit & source_branch parity check")
    parser.add_argument("--allow-31", action="store_true", help="Also allow OpenAPI 3.1.0")
    parser.add_argument("--strict-meta", action="store_true", help="Require all info.x-* metadata extensions")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    targets: List[Path] = []
    if args.spec:
        targets.append(Path(args.spec))
    elif args.all:
        oas_dir = Path(args.kb_root) / "catalog" / "openapi"
        if oas_dir.exists():
            targets.extend(sorted(oas_dir.glob("*.openapi.json")))
    else:
        parser.error("Provide --spec <file> or --all")

    ledger_entries = load_ledger_entries(Path(args.ledger)) if args.ledger else {}
    results = []
    has_failure = False

    for t in targets:
        svc_key = args.service or t.name.replace(".openapi.json", "")
        entry = ledger_entries.get(svc_key, {})
        expected_sha = entry.get("last_commit") or None
        expected_branch = entry.get("branch") or None
        svc_doc: Optional[Path] = Path(args.service_doc) if args.service_doc else None
        if not svc_doc and args.all:
            cand = Path(args.kb_root) / "catalog" / "services" / f"{svc_key}.md"
            if cand.exists():
                svc_doc = cand
        res = validate_spec(
            t,
            allow_31=args.allow_31,
            strict_meta=args.strict_meta,
            ledger_commit=expected_sha,
            ledger_branch=expected_branch,
            service_doc_path=svc_doc,
        )
        results.append(res)
        if not res["valid"]:
            has_failure = True

    if args.json:
        print(json.dumps({"pass": not has_failure, "results": results}, indent=2))
    else:
        for res in results:
            tag = "PASS" if res["valid"] else "FAIL"
            print(f"[validate_openapi] {tag} | {res['path']} | errors={len(res['errors'])} warnings={len(res['warnings'])}")
            for e in res["errors"]:
                print(f"  ERROR: {e}")
            for w in res["warnings"]:
                print(f"  WARN:  {w}")
        if not results:
            print("[validate_openapi] PASS | No *.openapi.json files found.")

    return 1 if has_failure else 0


if __name__ == "__main__":
    sys.exit(main())
