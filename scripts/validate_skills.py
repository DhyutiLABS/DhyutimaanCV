#!/usr/bin/env python3
"""
Standalone skill validator for DhyutimaanCV.

Validates each skill in skills/ for:
  - SKILL.md exists
  - YAML frontmatter parses correctly
  - Required fields: name, description
  - Description length ≤ 1024 characters
  - File line count under a soft cap (warning only)

Exits non-zero on any error. Used by CI on every PR.
Has no external dependencies beyond PyYAML.
"""
from __future__ import annotations
import sys
import re
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML not installed. Run: pip install pyyaml")
    sys.exit(2)

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"

MAX_DESCRIPTION_CHARS = 1024
SOFT_LINE_CAP = 500  # warning only

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def validate_skill(skill_dir: Path) -> list[str]:
    """Return list of error strings; empty list means OK."""
    errors: list[str] = []
    name = skill_dir.name

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{name}: SKILL.md missing"]

    text = skill_md.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        return [f"{name}: SKILL.md has no YAML frontmatter (must start with --- ... ---)"]

    try:
        meta = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        return [f"{name}: YAML frontmatter does not parse — {e}"]

    if not isinstance(meta, dict):
        return [f"{name}: frontmatter must be a YAML mapping"]

    # Required fields
    if "name" not in meta:
        errors.append(f"{name}: frontmatter missing required field 'name'")
    elif meta["name"] != name:
        errors.append(
            f"{name}: frontmatter name '{meta['name']}' does not match folder name '{name}'"
        )

    if "description" not in meta:
        errors.append(f"{name}: frontmatter missing required field 'description'")
    else:
        desc = str(meta["description"])
        if len(desc) > MAX_DESCRIPTION_CHARS:
            errors.append(
                f"{name}: description is {len(desc)} chars (max {MAX_DESCRIPTION_CHARS})"
            )

    # Soft line cap (warning only)
    line_count = text.count("\n") + 1
    if line_count > SOFT_LINE_CAP:
        print(f"  ⚠  {name}: SKILL.md has {line_count} lines (soft cap {SOFT_LINE_CAP})")

    return errors


def main() -> int:
    if not SKILLS_DIR.is_dir():
        print(f"ERROR: {SKILLS_DIR} not found")
        return 2

    skill_dirs = sorted([p for p in SKILLS_DIR.iterdir() if p.is_dir()])
    if not skill_dirs:
        print(f"ERROR: no skills found in {SKILLS_DIR}")
        return 2

    print(f"Validating {len(skill_dirs)} skill(s) in {SKILLS_DIR}\n")
    total_errors: list[str] = []
    for skill_dir in skill_dirs:
        errors = validate_skill(skill_dir)
        if errors:
            for e in errors:
                print(f"  ✗ {e}")
            total_errors.extend(errors)
        else:
            print(f"  ✓ {skill_dir.name}")

    print()
    if total_errors:
        print(f"FAILED: {len(total_errors)} error(s)")
        return 1
    print("OK: all skills valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
