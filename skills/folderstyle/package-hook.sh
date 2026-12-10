#!/usr/bin/env bash
# Claude Desktop uploads may not keep separate files, so embed the helper script in SKILL.md.
set -euo pipefail
stage="$1"; f="$stage/SKILL.md"
python3 -I - "$f" "$stage/scripts/folderstyle.py" <<'PY'
import sys
skill, script = sys.argv[1], sys.argv[2]
t = open(skill, encoding="utf-8").read()
code = open(script, encoding="utf-8").read().rstrip()
t = t.replace("python3 -I scripts/folderstyle.py", "python3 -I $HOME/bin/folderstyle.py")
note = ("If `$HOME/bin/folderstyle.py` is missing in the shell, write it from the code block "
        "at the end of this file first. Keep the script outside the folder being styled.\n\n")
t = t.replace("## Usage", note + "## Usage", 1)
t = t.rstrip() + "\n\n## Helper script ($HOME/bin/folderstyle.py)\n\n```python\n" + code + "\n```\n"
open(skill, "w", encoding="utf-8").write(t)
PY
rm -rf "$stage/scripts"
