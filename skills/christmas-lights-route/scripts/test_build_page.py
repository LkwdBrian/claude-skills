import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_page as bp  # noqa: E402

TEMPLATE_TEXT = bp.TEMPLATE.read_text(encoding="utf-8")


def stop(address, city="Springfield", note="Blue arch.", **extra):
    return dict(address=address, city=city, note=note, **extra)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, data):
        path = self.dir / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def build(self, stops, config=None, merge=None):
        sp = self.write("stops.json", stops)
        cp = self.write("config.json", config or {})
        mp = self.write("merge.json", merge) if merge is not None else None
        return bp.build(sp, cp, mp)

    def config_from(self, html):
        scripts = re.findall(r'<script id="config" type="application/json">(.*?)</script>', html, re.S)
        self.assertEqual(len(scripts), 1)
        return json.loads(scripts[0])


class Validation(Base):
    def test_missing_field(self):
        with self.assertRaisesRegex(bp.BuildError, r"row 1: missing field 'city'"):
            self.build([{"address": "1 Oak Ln", "note": "x"}])

    def test_wrong_type(self):
        with self.assertRaisesRegex(bp.BuildError, r"row 1: 'note' must be a string"):
            self.build([stop("1 Oak Ln", note=5)])

    def test_over_length(self):
        with self.assertRaisesRegex(bp.BuildError, r"'address' is 121 characters, limit is 120"):
            self.build([stop("a" * 121)])

    def test_too_many(self):
        rows = [stop(f"{n} Oak Ln") for n in range(1, 302)]
        with self.assertRaisesRegex(bp.BuildError, "limit is 300"):
            self.build(rows)

    def test_cli_exit_code(self):
        sp = self.write("s.json", [{"address": "1 Oak Ln"}])
        r = subprocess.run([sys.executable, "-I", str(HERE / "build_page.py"), str(sp), "-o", str(self.dir / "o.html")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing field", r.stderr)


class Behavior(Base):
    def test_dedupe_case_and_spacing(self):
        _, cfg = self.build([stop("12 Maple Lane", note="Snowmen."),
                             stop("  12  MAPLE  ln ", note="Snowmen."),
                             stop("12 maple lane", note="Candy canes.")])
        self.assertEqual(len(cfg["stops"]), 1)
        self.assertEqual(cfg["stops"][0]["note"], "Snowmen. Candy canes.")
        self.assertEqual(cfg["stops"][0]["address"], "12 Maple Lane")

    def test_ids_stable(self):
        rows = [stop("12 Maple Lane"), stop("9 Pine Street", city="Shelbyville")]
        a = [s["id"] for s in self.build(rows)[1]["stops"]]
        b = [s["id"] for s in self.build(rows)[1]["stops"]]
        self.assertEqual(a, b)
        self.assertIn("12-maple-ln-springfield", a)

    def test_merge_keeps_done_and_adds_only_new(self):
        old = [dict(stop("12 Maple Lane"), done=True), stop("9 Pine Street")]
        _, first = self.build(old)
        existing = first["stops"]
        existing[0]["done"] = True
        _, cfg = self.build([stop("12 maple ln"), stop("3 Elm Court")], merge=existing)
        by_addr = {s["address"]: s for s in cfg["stops"]}
        self.assertEqual(len(cfg["stops"]), 3)
        self.assertTrue(by_addr["12 Maple Lane"]["done"])
        self.assertFalse(by_addr["3 Elm Court"]["done"])
        self.assertEqual(by_addr["3 Elm Court"]["order"], 3)
        self.assertEqual(by_addr["12 Maple Lane"]["order"], existing[0]["order"])

    def test_script_breakout_blocked(self):
        evil = "</script><script>alert(1)</script><!-- \u2028 \u2029"
        html, cfg = self.build([stop("1 Oak Ln", note=evil)])
        self.assertEqual(html.count("<script"), TEMPLATE_TEXT.count("<script"))
        self.assertEqual(self.config_from(html)["stops"][0]["note"], bp.clean(evil))
        self.assertNotIn("\u2028", html.split('id="config"')[1].split("</script>")[0])

    def test_city_order(self):
        rows = [stop("1 A St", city="Zeta"), stop("2 B St", city="Beta"),
                stop("3 C St", city="Alpha"), stop("4 D St", city="Gamma")]
        _, cfg = self.build(rows, config={"cityOrder": ["Gamma", "Beta"]})
        self.assertEqual([s["city"] for s in cfg["stops"]], ["Gamma", "Beta", "Alpha", "Zeta"])

    def test_order_per_city_in_input_order(self):
        _, cfg = self.build([stop("1 A St"), stop("2 B St", city="Other"), stop("3 C St")])
        orders = {s["address"]: s["order"] for s in cfg["stops"]}
        self.assertEqual((orders["1 A St"], orders["3 C St"], orders["2 B St"]), (1, 2, 1))

    def test_no_new_http(self):
        html, _ = self.build([stop("1 Oak Ln", note="Warm white lights.")])
        self.assertEqual(html.count("http"), TEMPLATE_TEXT.count("http"))
        for m in re.finditer("http", html):
            line = html[:m.start()].count("\n")
            self.assertIn("maps", html.splitlines()[line])

    def test_summary_lists_assumptions(self):
        html, cfg = self.build([stop("1 Oak Ln", note="Arch. City assumed.")])
        out = self.dir / "o.html"
        out.write_text(html, encoding="utf-8")
        text = bp.summary(cfg, out)
        self.assertIn("Stops: 1", text)
        self.assertIn("Springfield: 1", text)
        self.assertIn("1 Oak Ln: City assumed.", text)


if __name__ == "__main__":
    unittest.main()
