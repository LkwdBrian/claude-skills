#!/usr/bin/env python3
"""Build references/wordlist.txt from the NGSL CSV (CC BY-SA 4.0).

usage: build_wordlist.py NGSL_12_stats.csv [--top 1000] [--sup SUP_lemmatized.csv] [--out PATH]

Takes the first column named like "lemma" or "word" (else the first column),
keeps the first N rows (every column of the supplementary file) in file order (the file is sorted by rank), lowercases,
drops duplicates, and writes one word per line with an attribution header.
"""
import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = """# Top {n} words of the New General Service List (NGSL) 1.2
# Browne, C., Culligan, B. and Phillips, J. https://www.newgeneralservicelist.com
# License: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/
# Derived from the NGSL; this file stays under CC BY-SA 4.0. Code in this repo is MIT.
"""


def read_words(path, all_cols=False):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if r and any(c.strip() for c in r)]
    col = 0
    first = [c.strip().lower() for c in rows[0]]
    has_header = not first[0].isalpha() or any(k in first[0] for k in ("lemma", "word", "rank"))
    if has_header:
        for i, c in enumerate(first):
            if "lemma" in c or c == "word":
                col = i
                break
        rows = rows[1:]
    out = []
    for r in rows:
        cells = r if all_cols else r[col : col + 1]
        for c in cells:
            w = c.strip().lower()
            if w.isalpha():
                out.append(w)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--top", type=int, default=1000)
    ap.add_argument("--sup", help="optional supplementary-words CSV, written to extras.txt")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "references", "wordlist.txt"))
    a = ap.parse_args()
    words = list(dict.fromkeys(read_words(a.csv)))[: a.top]
    if len(words) < a.top:
        print(f"error: only {len(words)} words found, expected {a.top}", file=sys.stderr)
        return 1
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(HEADER.format(n=a.top) + "\n".join(words) + "\n")
    print(f"wrote {len(words)} words to {a.out}")
    if a.sup:
        extra = [w for w in dict.fromkeys(read_words(a.sup, all_cols=True)) if w not in set(words)]
        p = os.path.join(os.path.dirname(os.path.abspath(a.out)), "extras.txt")
        with open(p, "w", encoding="utf-8") as f:
            f.write(HEADER.format(n="supplementary").replace("Top supplementary words of", "Supplementary words of") + "\n".join(extra) + "\n")
        print(f"wrote {len(extra)} supplementary words to {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
