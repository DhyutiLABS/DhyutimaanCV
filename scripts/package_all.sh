#!/usr/bin/env bash
# Repackage all four DhyutimaanCV skills into .skill bundles.
# Usage: bash scripts/package_all.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="$REPO_ROOT/skills"
DIST_DIR="$REPO_ROOT/dist"

SKILLS=(literature-survey-cv cv-problem-spec cv-scaffold cv-analysis-report)

mkdir -p "$DIST_DIR"
rm -f "$DIST_DIR"/*.skill

echo "Packaging skills from $SKILLS_DIR into $DIST_DIR"

for skill in "${SKILLS[@]}"; do
  src="$SKILLS_DIR/$skill"
  out="$DIST_DIR/$skill.skill"
  if [[ ! -d "$src" ]]; then
    echo "  ✗ $skill — source folder missing at $src"
    exit 1
  fi
  if [[ ! -f "$src/SKILL.md" ]]; then
    echo "  ✗ $skill — SKILL.md missing"
    exit 1
  fi
  # .skill files are zip archives. The zip must contain the skill folder
  # at the top level so the unpacked structure is <skill>/SKILL.md.
  (cd "$SKILLS_DIR" && zip -r -q "$out" "$skill" \
      -x '*.DS_Store' -x '*__pycache__*' -x '*.pyc')
  echo "  ✓ $skill → $(basename "$out") ($(du -h "$out" | cut -f1))"
done

echo "Done. Upload .skill files from $DIST_DIR to claude.ai (Settings → Capabilities → Skills)."
