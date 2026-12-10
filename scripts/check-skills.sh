#!/usr/bin/env bash
# Validate every skill in this repo. Exit 1 on errors; style findings are warnings.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
errors=0; warnings=0
err()  { echo "ERROR: $*"; errors=$((errors+1)); }
warn() { echo "warn:  $*"; warnings=$((warnings+1)); }

fm_get() { # fm_get file key -> first-line value or folded block, from YAML frontmatter
  awk -v key="$2" '
    NR==1 && $0!="---" {exit}
    NR>1 && $0=="---" {exit}
    NR>1 { if (found) { if ($0 ~ /^[ \t]+/) {sub(/^[ \t]+/,""); val=val" "$0; next} else exit }
           if ($0 ~ "^"key":") {found=1; sub("^"key":[ \t]*",""); val=$0; if (val==">"||val=="|") val=""} }
    END {print val}' "$1"
}

check_skill_file() { # file expected_name
  local f="$1" want="$2" name desc
  [ "$(head -1 "$f")" = "---" ] || { err "$f: missing frontmatter"; return; }
  name="$(fm_get "$f" name)"; desc="$(fm_get "$f" description)"
  [ -n "$name" ] || err "$f: frontmatter has no name"
  [ -n "$desc" ] || err "$f: frontmatter has no description"
  [ "$name" = "$want" ] || err "$f: name '$name' should be '$want'"
  [ "${#desc}" -le 1024 ] || err "$f: description is ${#desc} chars, limit is 1024"
  case "$name" in *claude*|*anthropic*) err "$f: name must not contain claude or anthropic";; esac
  [ "${#name}" -le 64 ] || err "$f: name longer than 64 chars"
}

[ -d skills ] || { echo "no skills/ directory"; exit 1; }
for d in skills/*/; do
  s="$(basename "$d")"
  [ -f "$d/SKILL.md" ] || { err "$d: no SKILL.md"; continue; }
  check_skill_file "$d/SKILL.md" "$s"
  lines=$(wc -l < "$d/SKILL.md")
  [ "$lines" -le 500 ] || warn "$d/SKILL.md is $lines lines; move detail into references/"
  [ -f "$d/README.md" ] || warn "$d: no README.md"
done

# styleshift: individual mode files, and sync with the bundled SKILL.md
if [ -d skills/styleshift/modes ]; then
  bundle=skills/styleshift/SKILL.md
  for m in skills/styleshift/modes/*/; do
    n="$(basename "$m")"
    [ -f "$m/SKILL.md" ] || { err "$m: no SKILL.md"; continue; }
    check_skill_file "$m/SKILL.md" "styleshift-$n"
    grep -q "^### \`/mode $n\`" "$bundle" || err "bundle has no section for mode '$n'"
    fm_get "$bundle" description | grep -q "/$n" || err "bundle description does not list /$n"
    grep -q "\`/$n\`" skills/styleshift/README.md || err "README mode table is missing /$n"
  done
  # every bundle section must have a mode file
  grep -o '^### `/mode [a-z]*`' "$bundle" | sed 's/.*\/mode \([a-z]*\)`/\1/' | while read -r n; do
    [ "$n" = normal ] && continue
    [ -f "skills/styleshift/modes/$n/SKILL.md" ] || echo "ERROR: bundle section '$n' has no modes/$n/SKILL.md"
  done | tee /tmp/ss_orphans.$$ ; [ -s /tmp/ss_orphans.$$ ] && errors=$((errors+1)); rm -f /tmp/ss_orphans.$$
fi

# scripts must parse
for p in skills/*/scripts/*.py; do
  [ -e "$p" ] || continue
  python3 -I -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "$p" || err "$p: python syntax error"
done
for s in scripts/*.sh skills/*/scripts/*.sh; do
  [ -e "$s" ] || continue
  bash -n "$s" || err "$s: shell syntax error"
done

# public repo guard: nothing personal or employer-specific inside skills/
pat='LADA|District Attorney|Los Angeles County|LA County|LACERA|/Users/[A-Za-z]|/home/[a-z]+/|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}|BEGIN (RSA|OPENSSH|PRIVATE)|ghp_[A-Za-z0-9]{20,}'
hits="$(grep -rnIE "$pat" skills --exclude-dir=.git || true)"
if [ -n "$hits" ]; then echo "$hits" | while IFS= read -r l; do echo "ERROR: personal-data scan: $l"; done; errors=$((errors+1)); fi

# prose style (warnings): banned words, em dashes
banned='delve|straightforward|nuanced|groundbreaking|transformative|game-changing|seamlessly|robust|comprehensive|it.s worth noting|at the end of the day|it.s important to note'
sty="$(grep -rniEo "\b($banned)\b" README.md skills --include=*.md 2>/dev/null | head -50 || true)"
[ -z "$sty" ] || { echo "$sty" | while IFS= read -r l; do echo "warn:  banned wording: $l"; done; warnings=$((warnings+1)); }
em="$(grep -rlE '—' README.md CLAUDE.md skills --include=*.md 2>/dev/null || true)"
[ -z "$em" ] || { echo "$em" | while IFS= read -r l; do echo "warn:  em dash in $l"; done; warnings=$((warnings+1)); }

echo "check-skills: $errors error(s), $warnings warning group(s)"
[ "$errors" -eq 0 ]
