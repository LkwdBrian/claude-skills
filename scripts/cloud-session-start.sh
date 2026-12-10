#!/usr/bin/env bash
# SessionStart hook. Does nothing outside cloud sessions. In a cloud session it prints
# a short baseline so the session knows the tooling and repo state before it starts.
# Project threads do not run hooks, so CLAUDE.md carries the same instructions.
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
echo "claude-skills cloud session. Build with /build-skill <issue>. See CLAUDE.md and docs/cloud-builds.md."
echo "branch: $(git rev-parse --abbrev-ref HEAD 2>/dev/null)"
for m in reportlab pypdf playwright; do
  if python3 -c "import $m" 2>/dev/null; then echo "python $m: ok"; else echo "python $m: missing (pip install $m)"; fi
done
[ -n "${CHROME_PATH:-}" ] && echo "chrome: $CHROME_PATH"
status=$(scripts/check-skills.sh 2>&1 | tail -1 | sed "s/^check-skills: //")
echo "check-skills: ${status:-no output}"
exit 0
