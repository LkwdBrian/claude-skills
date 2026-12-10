#!/usr/bin/env python3
"""Check text against a plain-word list.

usage: check_words.py [FILE ...] [--wordlist PATH ...] [--relaxed] [--exact] [--json]

Reads FILEs (or stdin), lists every word that is not on the word list, and exits
1 if any are found. Regular forms of listed words (dogs, walked, running, bigger,
happily) and common contractions count as listed unless --exact is given. The
accepted forms are printed so a person can judge them. Code blocks, inline code
and URLs are skipped. Digits are ignored.

--relaxed also allows capitalized words that are not at the start of a sentence
(names and places) and all-capital acronyms.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "references")
TOKEN = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)*")

IRREGULAR = {
    "am": "be", "is": "be", "are": "be", "was": "be", "were": "be", "been": "be", "being": "be",
    "has": "have", "had": "have", "having": "have",
    "does": "do", "did": "do", "done": "do", "doing": "do",
    "goes": "go", "went": "go", "gone": "go", "going": "go",
    "said": "say", "says": "say", "made": "make", "took": "take", "taken": "take",
    "came": "come", "saw": "see", "seen": "see", "knew": "know", "known": "know",
    "got": "get", "gotten": "get", "gave": "give", "given": "give", "found": "find",
    "told": "tell", "thought": "think", "felt": "feel", "left": "leave", "kept": "keep",
    "began": "begin", "begun": "begin", "ran": "run", "ate": "eat", "eaten": "eat",
    "wrote": "write", "written": "write", "brought": "bring", "bought": "buy",
    "sat": "sit", "stood": "stand", "heard": "hear", "held": "hold", "met": "meet",
    "paid": "pay", "sold": "sell", "sent": "send", "spent": "spend", "built": "build",
    "children": "child", "men": "man", "women": "woman", "feet": "foot", "teeth": "tooth",
    "mice": "mouse", "people": "person", "lives": "life", "wives": "wife", "knives": "knife",
    "better": "good", "best": "good", "worse": "bad", "worst": "bad",
    "an": "a", "my": "i", "me": "i", "him": "he", "his": "he", "her": "she", "hers": "she",
    "us": "we", "our": "we", "ours": "we", "their": "they", "theirs": "they", "them": "they",
    "your": "you", "yours": "you", "its": "it", "these": "this", "those": "that",
    "more": "much", "most": "much", "less": "little", "least": "little",
}
SPECIAL = {"won't": ["will", "not"], "can't": ["can", "not"], "shan't": ["shall", "not"],
           "ain't": ["be", "not"], "let's": ["let", "us"]}
CONTRACTION_SUFFIXES = ("n't", "'s", "'re", "'ve", "'ll", "'d", "'m")


def load_words(paths):
    words = set()
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for line in f:
                for w in re.split(r"[,\s]+", line.split("#", 1)[0]):
                    w = w.strip().lower()
                    if w:
                        words.add(w)
    return words


def blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


def clean(text):
    text = text.replace("’", "'").replace("‘", "'")
    text = re.sub(r"```.*?```", blank, text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", blank, text)
    text = re.sub(r"https?://\S+", blank, text)
    return text


def stems(w):
    out = []
    for suf in ("ies", "ied", "ier", "iest", "ily"):
        if w.endswith(suf) and len(w) - len(suf) >= 2:
            out.append(w[: -len(suf)] + "y")
    for suf in ("ing", "ed", "er", "est", "es", "s", "ly", "d", "r", "st"):
        need = 2 if suf in ("s", "es") else 3
        if w.endswith(suf) and len(w) - len(suf) >= need:
            st = w[: -len(suf)]
            if suf in ("d", "r", "st") and not st.endswith("e"):
                continue
            out.append(st)
            if suf == "ing":
                out.append(st + "e")
            if suf in ("ing", "ed", "er", "est") and len(st) >= 2 and st[-1] == st[-2] and st[-1] not in "aeiou":
                out.append(st[:-1])
    return out


def is_listed(w, words, exact):
    """Return (ok, base). base is None for an exact match."""
    if w in words:
        return True, None
    if exact:
        return False, None
    if w in IRREGULAR and IRREGULAR[w] in words:
        return True, IRREGULAR[w]
    for s in stems(w):
        if s in words:
            return True, s
    return False, None


def parts_of(w):
    """Split a contraction into the words it stands for."""
    if "'" not in w:
        return [w]
    if w in SPECIAL:
        return SPECIAL[w]
    for suf in CONTRACTION_SUFFIXES:
        if w.endswith(suf) and len(w) > len(suf):
            stem = w[: -len(suf)]
            return [stem, "not"] if suf == "n't" else [stem]
    return [w]


def check(text, words, relaxed=False, exact=False):
    text = clean(text)
    missing, forms, total = {}, {}, 0
    for m in TOKEN.finditer(text):
        raw = m.group(0)
        prefix = text[: m.start()].rstrip(" \t\"'([*_#>-")
        sentence_start = prefix[-1:] in ("", ".", "!", "?", "\n", ":")
        if relaxed and len(raw) > 1 and raw.isupper():
            continue
        if relaxed and raw[0].isupper() and not sentence_start and raw.lower() not in words:
            continue
        total += 1
        line = text.count("\n", 0, m.start()) + 1
        for part in parts_of(raw.lower()):
            ok, base = is_listed(part, words, exact)
            if not ok:
                missing.setdefault(part, []).append(line)
            elif base:
                forms.setdefault(part, base)
    return total, missing, forms


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check text against a plain-word list.")
    ap.add_argument("files", nargs="*", help="files to check; stdin if none")
    ap.add_argument("--wordlist", action="append", help="word list file (repeatable)")
    ap.add_argument("--relaxed", action="store_true", help="allow names and acronyms")
    ap.add_argument("--exact", action="store_true", help="no regular word forms")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args(argv)

    paths = a.wordlist or [p for p in (os.path.join(REF, "wordlist.txt"), os.path.join(REF, "extras.txt")) if os.path.exists(p)]
    if not paths:
        print("error: no word list found. Put one at references/wordlist.txt or pass --wordlist.", file=sys.stderr)
        return 2
    try:
        words = load_words(paths)
        text = "".join(open(f, encoding="utf-8").read() + "\n" for f in a.files) if a.files else sys.stdin.read()
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    total, missing, forms = check(text, words, a.relaxed, a.exact)
    if a.json:
        print(json.dumps({"ok": not missing, "words_checked": total, "not_on_list": missing, "forms_accepted": forms}, indent=2, sort_keys=True))
    else:
        if missing:
            print(f"FAIL: {len(missing)} word(s) not on the list ({total} words checked)")
            for w in sorted(missing):
                lines = sorted(set(missing[w]))
                print(f"  {w}  (line {', '.join(map(str, lines))})")
        else:
            print(f"PASS: every word is on the list ({total} words checked)")
        if forms:
            print("Accepted as forms of listed words (check that each one is right):")
            for w in sorted(forms):
                print(f"  {w} -> {forms[w]}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
