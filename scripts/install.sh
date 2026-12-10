#!/usr/bin/env bash
# Link skills into Claude Code's personal skills folder. Usage: scripts/install.sh [skill ...]
# Set CLAUDE_SKILLS_DIR to install somewhere else. Existing non-link folders are never overwritten.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
dest="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"; mkdir -p "$dest"
names=("$@"); [ ${#names[@]} -gt 0 ] || names=($(ls "$ROOT/skills"))
for n in "${names[@]}"; do
  src="$ROOT/skills/$n"; [ -f "$src/SKILL.md" ] || { echo "skip $n"; continue; }
  if [ -e "$dest/$n" ] && [ ! -L "$dest/$n" ]; then echo "keep $dest/$n (exists, not a link)"; continue; fi
  ln -sfn "$src" "$dest/$n"; echo "linked $dest/$n -> $src"
done
