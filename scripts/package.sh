#!/usr/bin/env bash
# Build upload-ready zips into dist/. Usage: scripts/package.sh [skill ...]
# A skill may ship skills/<name>/package-hook.sh; it is called with the staging dir
# and may rewrite files there (for example to embed a helper script for Claude Desktop).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
mkdir -p dist
names=("$@"); [ ${#names[@]} -gt 0 ] || names=($(ls skills))
for n in "${names[@]}"; do
  src="skills/$n"; [ -f "$src/SKILL.md" ] || { echo "skip $n (no SKILL.md)"; continue; }
  stage="$(mktemp -d)"; mkdir -p "$stage/$n"
  cp "$src/SKILL.md" "$stage/$n/"
  for sub in scripts references assets; do [ -d "$src/$sub" ] && cp -R "$src/$sub" "$stage/$n/"; done
  [ "$n" = styleshift ] && cp -R "$src/modes" "$stage/$n/"
  [ -f "$src/package-hook.sh" ] && bash "$src/package-hook.sh" "$stage/$n"
  rm -f "dist/$n.zip"
  (cd "$stage" && zip -qr "$ROOT/dist/$n.zip" "$n" -x '*.DS_Store')
  rm -rf "$stage"
  echo "built dist/$n.zip ($(unzip -Z1 "dist/$n.zip" | wc -l | tr -d ' ') files)"
done
