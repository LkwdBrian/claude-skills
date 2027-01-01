#!/usr/bin/env python3
"""Check a recipe card: section order, no empty sections, complete Credit.

Usage: python3 -I check_recipe.py card.md
Exits 0 when the card passes and 1 with one line per problem. Standard library only.
"""
import re
import sys

ORDER = ["Description", "Servings and times", "Ingredients", "Instructions", "Notes", "Credit", "Hashtags"]
CREDIT_FIELDS = ["Creator", "Platform", "Original", "Retrieved", "Recipe text", "Built from"]


def check(text):
    problems = []
    lines = text.strip().splitlines()
    if not lines or not re.match(r"# \S", lines[0]):
        problems.append("first line must be the title (# Title)")
    sections, current = [], None
    for ln in lines[1:]:
        if ln.startswith("## "):
            current = (ln[3:].strip(), [])
            sections.append(current)
        elif current and ln.strip():
            current[1].append(ln.strip())
    names = [n for n, _ in sections]
    for n in names:
        if n not in ORDER:
            problems.append(f"unknown section: {n}")
    known = [ORDER.index(n) for n in names if n in ORDER]
    if known != sorted(set(known)):
        problems.append("sections are out of order or repeated")
    for n, body in sections:
        if not body:
            problems.append(f"empty section: {n}")
    credit = dict(sections).get("Credit")
    if credit is None:
        problems.append("Credit section is missing")
    else:
        for field in CREDIT_FIELDS:
            if not any(re.match(rf"- {field}: *\S", ln) for ln in credit):
                problems.append(f"Credit is missing: {field}")
        for ln in credit:
            if ln.startswith("- Retrieved:") and not re.search(r"\d{4}-\d{2}-\d{2}", ln):
                problems.append("Retrieved must be a YYYY-MM-DD date")
    for i, ln in enumerate(lines):
        if ln.startswith("!["):
            after = lines[i + 1] if i + 1 < len(lines) else ""
            if not (after.startswith("Photo: ") and "](http" in after):
                problems.append("image needs a 'Photo:' credit line with a link right below it")
    return problems


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: check_recipe.py card.md", file=sys.stderr)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            problems = check(fh.read())
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for p in problems:
        print(p)
    if not problems:
        print("ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
