import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import solve as sv  # noqa: E402

TILES = "re, play, able, un, do, ing, cat, er, s, fish, walk, ed, ist, ly, zz".split(", ")
MINI_WORDS = {"replay", "players", "unable", "redoing", "fish", "catwalks", "cats", "fishing", "doers"}
MINI_EXPECTED = [  # tile count desc, then alphabetical
    ("catwalks", ["cat", "walk", "s"]),
    ("fishing", ["fish", "ing"]),
    ("players", ["play", "er", "s"]),
    ("redoing", ["re", "do", "ing"]),
    ("replay", ["re", "play"]),
    ("unable", ["un", "able"]),
    ("doers", ["do", "er", "s"]),
    ("cats", ["cat", "s"]),
    ("fish", ["fish"]),
]


def segmentations(word, tiles, used=(), depth=0):
    """Independent check: split a word into 1 to 4 distinct tiles, found by walking the word."""
    if not word:
        yield []
        return
    if depth == sv.MAX_TILES:
        return
    for i, t in enumerate(tiles):
        if i not in used and word.startswith(t):
            for rest in segmentations(word[len(t):], tiles, used + (i,), depth + 1):
                yield [t] + rest


class Solver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.words = sv.load_words(sv.DEFAULT_WORDS)

    def test_mini_list_known_answer_and_order(self):
        results, unused = sv.solve(TILES, MINI_WORDS)
        self.assertEqual([(w, p) for w, p in results], sorted(MINI_EXPECTED, key=lambda r: (-len(r[1]), r[0])))
        self.assertEqual(set(unused), {"ed", "ist", "ly", "zz"})

    def test_matches_independent_segmentation_on_bundled_list(self):
        results, _ = sv.solve(TILES, self.words)
        got = {(w, tuple(p)) for w, p in results}
        expected = set()
        for w in self.words:
            if w[0] in {t[0] for t in TILES}:
                for seg in segmentations(w, TILES):
                    expected.add((w, tuple(seg)))
        self.assertEqual(got, expected)
        self.assertGreater(len(got), 100)

    def test_every_result_is_a_real_word_built_from_distinct_tiles(self):
        results, _ = sv.solve(TILES, self.words)
        for word, parts in results:
            self.assertIn(word, self.words)
            self.assertEqual("".join(parts), word)
            self.assertLessEqual(len(parts), 4)
            for t in set(parts):
                self.assertLessEqual(parts.count(t), TILES.count(t))

    def test_sorted_by_tile_count_then_alpha(self):
        results, _ = sv.solve(TILES, self.words)
        keys = [(-len(p), w) for w, p in results]
        self.assertEqual(keys, sorted(keys))

    def test_min_tiles_filters_but_keeps_unused_report(self):
        full, unused_full = sv.solve(TILES, self.words)
        part, unused_part = sv.solve(TILES, self.words, min_tiles=3)
        self.assertTrue(part)
        self.assertTrue(all(len(p) >= 3 for _, p in part))
        self.assertEqual(part, [r for r in full if len(r[1]) >= 3])
        self.assertEqual(unused_full, unused_part)

    def test_unused_tiles_reported(self):
        _, unused = sv.solve(["xq", "re", "play"], self.words)
        self.assertEqual(unused, ["xq"])

    def test_duplicate_tiles_count_twice(self):
        res, _ = sv.solve(["no", "no"], {"nono", "no"})
        self.assertEqual({w for w, _ in res}, {"nono", "no"})
        res, _ = sv.solve(["no"], {"nono", "no"})
        self.assertEqual({w for w, _ in res}, {"no"})

    def test_parse_tiles(self):
        self.assertEqual(sv.parse_tiles("Re,play  able\nun"), ["re", "play", "able", "un"])
        with self.assertRaises(ValueError):
            sv.parse_tiles("re, p1ay")
        with self.assertRaises(ValueError):
            sv.parse_tiles("  ")

    def test_twenty_tiles_run(self):
        tiles = [a + b for a, b in zip("abcdefghij", "klmnopqrst")]
        results, _ = sv.solve(tiles, self.words)
        self.assertIsInstance(results, list)


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", "-B", str(HERE / "solve.py"), *args], capture_output=True, text=True)

    def test_text_format_and_summary(self):
        r = self.run_cli("--tiles", ", ".join(TILES))
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertIn("catwalks: cat + walk + s", lines)
        self.assertTrue(lines[-1].startswith("Tiles in no word:"))
        self.assertIn("zz", lines[-1])
        total = int(next(l for l in lines if l.startswith("Total:")).split()[1])
        self.assertEqual(total, len([l for l in lines if ": " in l and not l.startswith(("Total", "Tiles"))]))

    def test_json_csv_md_and_stdin_file(self):
        with tempfile.TemporaryDirectory() as d:
            tf = Path(d) / "t.txt"
            tf.write_text("\n".join(TILES), encoding="utf-8")
            c, m = Path(d) / "o.csv", Path(d) / "o.md"
            r = self.run_cli(str(tf), "--json", "--csv", str(c), "--md", str(m), "--min-tiles", "2")
            self.assertEqual(r.returncode, 0, r.stderr)
            data = json.loads(r.stdout)
            self.assertEqual(data["count"], len(data["words"]))
            self.assertTrue(all(w["tile_count"] >= 2 for w in data["words"]))
            with c.open(encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
            self.assertEqual(rows[0], ["word", "tile_count", "tiles"])
            self.assertEqual(len(rows) - 1, data["count"])
            md = m.read_text(encoding="utf-8").splitlines()
            self.assertEqual(md[0], "| Word | Tiles | Used |")
            self.assertEqual(len(md) - 2, data["count"])

    def test_bad_input_exits_1(self):
        r = self.run_cli("--tiles", "re, 4")
        self.assertEqual(r.returncode, 1)
        self.assertIn("letters only", r.stderr)


class WordList(unittest.TestCase):
    def test_bundled_list_clean(self):
        words = sv.DEFAULT_WORDS.read_text(encoding="utf-8").split("\n")
        words = [w for w in words if w]
        self.assertEqual(len(words), 172823)
        self.assertTrue(all(w.isalpha() and w.islower() and w.isascii() for w in words))
        self.assertTrue((HERE.parent / "references" / "word-list-license.md").exists())


if __name__ == "__main__":
    unittest.main()
