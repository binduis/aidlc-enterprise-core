#!/usr/bin/env python3
"""
sync_models.py - Single-Source-of-Truth Model Registry Synchronizer
Part of the V10.2 Dual-Process Knowledge Base (`kb-orchestrator` skill).

Reads `model_tiers` and per-persona / per-skill `model_tier` assignments from
`.agents/aas-stack.json` and keeps `target_models` synchronized across:
  1. `.agents/aas-stack.json`
  2. `.agents/agents/*.md`
  3. `.agents/skills/*/SKILL.md`

Uses 100% Python 3 Standard Library (zero external dependencies).
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def format_inline_yaml_list(items: List[str]) -> str:
    return "[" + ", ".join(items) + "]"


def update_frontmatter_models(
    file_path: Path,
    models: List[str],
    tier: str,
    include_tier: bool,
    apply_changes: bool,
) -> Tuple[bool, str]:
    content = file_path.read_text(encoding="utf-8")
    newline = "\r\n" if "\r\n" in content else "\n"
    fm_match = re.match(r"^---\r?\n(.*?)\r?\n---", content, flags=re.DOTALL)
    if not fm_match:
        return False, f"SKIP (no YAML frontmatter): {file_path}"

    fm_body = fm_match.group(1)
    lines = fm_body.splitlines()
    new_lines: List[str] = []
    i = 0
    replaced_models = False
    replaced_tier = False
    target_line = f"target_models: {format_inline_yaml_list(models)}"
    tier_line = f"model_tier: {tier}"

    while i < len(lines):
        line = lines[i]
        if re.match(r"^target_models\s*:", line):
            new_lines.append(target_line)
            replaced_models = True
            i += 1
            # Consume multiline YAML list items belonging to target_models
            while i < len(lines) and re.match(r"^\s+-\s+", lines[i]):
                i += 1
            continue
        if include_tier and re.match(r"^model_tier\s*:", line):
            new_lines.append(tier_line)
            replaced_tier = True
            i += 1
            continue
        new_lines.append(line)
        i += 1

    if not replaced_models:
        new_lines.insert(0, target_line)
    if include_tier and not replaced_tier:
        insert_idx = 1 if new_lines and new_lines[0].startswith("target_models:") else 0
        new_lines.insert(insert_idx, tier_line)

    updated_fm = "---" + newline + newline.join(new_lines) + newline + "---"
    updated_content = updated_fm + content[fm_match.end():]
    changed = updated_content != content
    if changed and apply_changes:
        file_path.write_text(updated_content, encoding="utf-8")
    return changed, str(file_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Synchronize target_models across aas-stack.json, agents, and skills from model_tiers."
    )
    parser.add_argument("--kb-root", default=".", help="Path to the Knowledge Base root")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check if all files are synchronized without modifying files (exits 1 if out of sync)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write synchronized target_models to aas-stack.json, agents, and skills",
    )
    args = parser.parse_args()

    if not args.check and not args.apply:
        args.apply = True

    kb_root = Path(args.kb_root).resolve()
    stack_path = kb_root / ".agents" / "aas-stack.json"
    if not stack_path.exists():
        print(f"[sync_models] ERROR: {stack_path} not found.", file=sys.stderr)
        return 1

    stack = json.loads(stack_path.read_text(encoding="utf-8"))
    tiers: Dict[str, List[str]] = stack.get("model_tiers", {})
    if not tiers:
        print("[sync_models] ERROR: 'model_tiers' missing in .agents/aas-stack.json.", file=sys.stderr)
        return 1

    changed_files: List[str] = []
    stack_modified = False

    # 1. Sync personas in aas-stack.json and .agents/agents/*.md
    for persona in stack.get("personas", []):
        tier = persona.get("model_tier", "balanced")
        models = tiers.get(tier)
        if not models:
            print(f"[sync_models] ERROR: Unknown model_tier '{tier}' on persona {persona.get('name')}", file=sys.stderr)
            return 1
        if persona.get("target_models") != models:
            persona["target_models"] = list(models)
            stack_modified = True
        manifest_rel = persona.get("manifest")
        if manifest_rel:
            manifest_path = kb_root / manifest_rel
            if manifest_path.exists():
                changed, label = update_frontmatter_models(
                    manifest_path, models, tier, include_tier=True, apply_changes=args.apply
                )
                if changed:
                    changed_files.append(label)

    # 2. Sync skills in aas-stack.json and .agents/skills/*/SKILL.md
    for skill in stack.get("skills", []):
        tier = skill.get("model_tier", "balanced")
        models = tiers.get(tier)
        if not models:
            print(f"[sync_models] ERROR: Unknown model_tier '{tier}' on skill {skill.get('name')}", file=sys.stderr)
            return 1
        if skill.get("target_models") != models:
            skill["target_models"] = list(models)
            stack_modified = True
        skill_md = kb_root / ".agents" / skill["path"] / "SKILL.md"
        if skill_md.exists():
            changed, label = update_frontmatter_models(
                skill_md, models, tier, include_tier=False, apply_changes=args.apply
            )
            if changed:
                changed_files.append(label)

    if stack_modified:
        changed_files.insert(0, str(stack_path))
        if args.apply:
            stack_path.write_text(json.dumps(stack, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    mode = "CHECK" if args.check else "APPLY"
    print(f"[sync_models] Mode: {mode} | Personas: {len(stack.get('personas', []))} | Skills: {len(stack.get('skills', []))} | Changed: {len(changed_files)}")
    if args.check and changed_files:
        for f in changed_files:
            print(f"  OUT OF SYNC: {f}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
