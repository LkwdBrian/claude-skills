import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
EX = HERE.parent / "examples"
sys.path.insert(0, str(HERE))
import build_pdf as bp  # noqa: E402


def load(name):
    return json.loads((EX / name).read_text(encoding="utf-8"))


class BuildPdf(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = str(Path(self.tmp.name) / "sheet.pdf")

    def tearDown(self):
        self.tmp.cleanup()

    def pdf_text_pages(self):
        raw = Path(self.out).read_bytes()
        return len(re.findall(rb"/Type\s*/Page\b", raw))

    def test_example_is_one_page_at_full_size(self):
        r = bp.build(load("example-ballot.json"), self.out)
        self.assertEqual((r["pages"], self.pdf_text_pages()), (1, 1))
        self.assertEqual(r["font_size"], bp.FONT_SIZES[0])
        self.assertTrue(r["counts_match"])

    def test_footer_counts_equal_rows_drawn_and_sum_to_total(self):
        data = load("example-ballot.json")
        r = bp.build(data, self.out)
        parts = [int(m) for m in re.findall(r"(\d+) [a-z ]+(?:,| =)", r["footer"])]
        total = int(r["footer"].rsplit("= ", 1)[1])
        self.assertEqual(sum(parts), total)
        self.assertEqual(r["rows_drawn"], total)
        self.assertEqual(total, 4 + 2 + 2 + 4 + 5 + 8 + 12)

    def test_large_ballot_shrinks_font_before_adding_a_page(self):
        r = bp.build(load("example-ballot-large.json"), self.out)
        self.assertEqual(r["pages"], 1)
        self.assertLess(r["font_size"], bp.FONT_SIZES[0])
        self.assertTrue(r["counts_match"])

    def test_huge_ballot_adds_page_last_and_says_so(self):
        data = load("example-ballot.json")
        for i in range(400):
            data["sections"][0]["rows"].append({"contest": f"Invented Contest {i}", "choice": "Name"})
        r = bp.build(data, self.out)
        self.assertEqual(r["font_size"], bp.FONT_SIZES[-1])
        self.assertGreater(r["pages"], 1)
        self.assertIn("pages", r["note"])
        self.assertTrue(r["counts_match"])
        self.assertEqual(self.pdf_text_pages(), r["pages"])

    def test_small_ballot_stays_one_page(self):
        data = load("example-ballot.json")
        data["sections"] = data["sections"][:2]
        r = bp.build(data, self.out)
        self.assertEqual(r["pages"], 1)
        self.assertTrue(r["counts_match"])

    def test_recap_matches_measure_rows(self):
        sec = load("example-ballot.json")["sections"][5]
        self.assertEqual(bp.recap(sec), "YES: Prop 1, Prop 2, Prop 4, Prop 5, Prop 8   NO: Prop 3, Prop 6, Prop 7")

    def test_header_fields_in_pdf(self):
        bp.build(load("example-ballot.json"), self.out)
        try:
            import pypdf
        except ImportError:
            self.skipTest("pypdf not installed")
        text = pypdf.PdfReader(self.out).pages[0].extract_text()
        for needle in ("Election date: November 3, 2026", "ZIP 00000, Exampleville", "37 contests",
                       "Check each box as you vote", "not a recommendation from Claude"):
            self.assertIn(needle, text)

    def test_grayscale_only(self):
        bp.build(load("example-ballot.json"), self.out)
        raw = Path(self.out).read_bytes()
        self.assertNotIn(b"DeviceRGB", raw)
        self.assertNotIn(b"DeviceCMYK", raw)

    def test_bad_data_exit_code_and_message(self):
        bad = Path(self.tmp.name) / "bad.json"
        data = load("example-ballot.json")
        del data["zip"]
        bad.write_text(json.dumps(data), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "build_pdf.py"), str(bad), "-o", self.out],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing field 'zip'", r.stderr)

    def test_cli_under_isolated_mode(self):
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "build_pdf.py"), str(EX / "example-ballot.json"), "-o", self.out],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["pages"], 1)


if __name__ == "__main__":
    unittest.main()
