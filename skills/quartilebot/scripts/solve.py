#!/usr/bin/env python3
"""Find every word that can be built from 1 to 4 Quartiles tiles.

Usage:
  python3 -I solve.py tiles.txt
  python3 -I solve.py --tiles "re, play, able, un" --min-tiles 2 --csv out.csv --md out.md
  python3 -I solve.py --tiles "..." --json

Tiles are separated by commas, spaces or newlines. Each tile is used at most once per word
(two equal tiles in the input count as two tiles). Python standard library only.
Output is sorted by tile count (4 tile words first), then alphabetically.
"""
import argparse
import csv
import itertools
import json
import re
import sys
from pathlib import Path

DEFAULT_WORDS = Path(__file__).resolve().parent.parent / "references" / "enable1.txt"
MAX_TILES = 4


def parse_tiles(text):
    tiles = [t.lower() for t in re.split(r"[,\s]+", text.strip()) if t]
    bad = [t for t in tiles if not re.fullmatch(r"[a-z]+", t)]
    if bad:
        raise ValueError("tiles must be letters only, got: " + ", ".join(bad))
    if not tiles:
        raise ValueError("no tiles given")
    return tiles


def load_words(path):
    with open(path, encoding="utf-8") as fh:
        return {w.strip().lower() for w in fh if w.strip()}


def solve(tiles, words, min_tiles=1):
    """Return (results, unused). results: list of (word, [tiles]). unused: tiles in no word."""
    found = {}
    used = set()
    for n in range(max(1, min_tiles), MAX_TILES + 1):
        for combo in itertools.permutations(range(len(tiles)), n):
            parts = [tiles[i] for i in combo]
            word = "".join(parts)
            if word in words:
                key = (word, tuple(parts))
                found[key] = (word, parts)
                used.update(combo)
    results = sorted(found.values(), key=lambda r: (-len(r[1]), r[0], r[1]))
    # tiles in no word: judged over every word length so --min-tiles does not hide them
    if min_tiles > 1:
        used = set()
        for n in range(1, MAX_TILES + 1):
            for combo in itertools.permutations(range(len(tiles)), n):
                if "".join(tiles[i] for i in combo) in words:
                    used.update(combo)
    unused = [tiles[i] for i in range(len(tiles)) if i not in used]
    return results, unused


def line(word, parts):
    return f"{word}: " + " + ".join(parts)


def render_text(results, unused):
    out = [line(w, p) for w, p in results]
    counts = {}
    for _, p in results:
        counts[len(p)] = counts.get(len(p), 0) + 1
    by = ", ".join(f"{n} tiles: {counts[n]}" for n in sorted(counts, reverse=True))
    out += ["", f"Total: {len(results)}" + (f" ({by})" if by else ""),
            "Tiles in no word: " + (", ".join(unused) if unused else "none")]
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tiles_file", nargs="?", help="file with tiles, or - for stdin")
    p.add_argument("--tiles", help="tiles as a string instead of a file")
    p.add_argument("--words", default=str(DEFAULT_WORDS), help="word list, one word per line")
    p.add_argument("--min-tiles", type=int, default=1, choices=range(1, MAX_TILES + 1))
    p.add_argument("--csv", help="also write a CSV file")
    p.add_argument("--md", help="also write a Markdown table")
    p.add_argument("--json", action="store_true", help="print JSON instead of text")
    a = p.parse_args(argv)
    try:
        if a.tiles is not None:
            raw = a.tiles
        elif a.tiles_file == "-":
            raw = sys.stdin.read()
        elif a.tiles_file:
            raw = Path(a.tiles_file).read_text(encoding="utf-8")
        else:
            p.error("give a tiles file or --tiles")
        tiles = parse_tiles(raw)
        words = load_words(a.words)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    results, unused = solve(tiles, words, a.min_tiles)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["word", "tile_count", "tiles"])
            for word, parts in results:
                w.writerow([word, len(parts), " + ".join(parts)])
    if a.md:
        rows = ["| Word | Tiles | Used |", "|---|---|---|"]
        rows += [f"| {word} | {len(parts)} | {' + '.join(parts)} |" for word, parts in results]
        Path(a.md).write_text("\n".join(rows) + "\n", encoding="utf-8")
    if a.json:
        print(json.dumps({"tiles": tiles, "count": len(results),
                          "words": [{"word": w, "tile_count": len(p), "tiles": p} for w, p in results],
                          "tiles_in_no_word": unused}, indent=2))
    else:
        print(render_text(results, unused))
    return 0


if __name__ == "__main__":
    sys.exit(main())
