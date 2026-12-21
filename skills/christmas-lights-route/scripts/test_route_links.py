"""Tests for the route link builder in assets/template.html. Needs Node.js; skipped without it."""
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

sys.dont_write_bytecode = True
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"
BLOCK = re.search(r"/\* ROUTE_LINKS_START.*?\*/(.*?)/\* ROUTE_LINKS_END \*/", TEMPLATE.read_text(encoding="utf-8"), re.S).group(1)


def run(js_expr, cfg=None):
    program = ("var cfg=%s;%s;console.log(JSON.stringify(%s));" % (json.dumps(cfg or {}), BLOCK, js_expr))
    out = subprocess.run(["node", "-e", program], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def stops(n, address="{n} Oak Ln"):
    return [{"address": address.format(n=i), "city": "Springfield", "state": "ZZ"} for i in range(1, n + 1)]


@unittest.skipUnless(shutil.which("node"), "node not installed")
class RouteLinks(unittest.TestCase):
    def test_n_stops_give_n_minus_1_waypoints_and_one_destination_in_order(self):
        for n in (2, 5, 8, 12):
            url = run("routeUrl(%s)" % json.dumps(stops(n)))
            parts = urlsplit(url)
            self.assertEqual(parts.path, "/directions")
            q = parse_qsl(parts.query)
            self.assertEqual([k for k, _ in q if k == "waypoint"].__len__(), n - 1)
            self.assertEqual([k for k, _ in q].count("destination"), 1)
            self.assertEqual(q[-1][0], "destination")
            self.assertEqual([v for k, v in q if k in ("waypoint", "destination")],
                             ["%d Oak Ln, Springfield, ZZ" % i for i in range(1, n + 1)])
            self.assertNotIn("source", dict(q))
            self.assertNotIn("+to:", url)

    def test_special_characters_encoded(self):
        s = [{"address": "1 A&B St #2 + Zoë", "city": "X", "state": "ZZ"}, {"address": "2 C St", "city": "X"}]
        url = run("routeUrl(%s)" % json.dumps(s))
        self.assertEqual(url.count("&"), 2)  # separators between mode, waypoint and destination only
        q = dict(parse_qsl(urlsplit(url).query))
        self.assertEqual(q["waypoint"], "1 A&B St #2 + Zoë, X, ZZ")
        self.assertIn("%26", url)
        self.assertIn("%23", url)
        self.assertIn("%2B", url)
        self.assertIn("%C3%AB", url)

    def test_split_has_no_empty_leg_and_no_repeat(self):
        for n, cap in ((16, 8), (17, 8), (9, 8), (8, 8), (3, 8), (10, 3)):
            legs = run("routeLegs(%s)" % json.dumps(stops(n)), {"maxStopsPerRoute": cap})
            seen = []
            for leg in legs:
                q = parse_qsl(urlsplit(leg["url"]).query)
                if urlsplit(leg["url"]).path == "/place":
                    addrs = [q[0][1]]
                else:
                    addrs = [v for k, v in q if k in ("waypoint", "destination")]
                self.assertTrue(addrs)
                self.assertLessEqual(len(addrs), cap)
                seen += addrs
            self.assertEqual(seen, ["%d Oak Ln, Springfield, ZZ" % i for i in range(1, n + 1)])
            self.assertEqual(len(legs), -(-n // cap))

    def test_leg_labels(self):
        legs = run("routeLegs(%s)" % json.dumps(stops(10)), {"maxStopsPerRoute": 8})
        self.assertEqual([l["label"] for l in legs], ["Route stops 1 to 8", "Route stops 9 to 10"])
        self.assertEqual(run("routeLegs(%s)" % json.dumps(stops(3)))[0]["label"], "Route")

    def test_single_stop_uses_place_form_and_zero_gives_no_link(self):
        url = run("routeUrl(%s)" % json.dumps(stops(1)))
        self.assertEqual(urlsplit(url).path, "/place")
        self.assertEqual(dict(parse_qsl(urlsplit(url).query))["address"], "1 Oak Ln, Springfield, ZZ")
        self.assertEqual(run("routeUrl([])"), "#")
        self.assertEqual(run("routeLegs([])"), [])

    def test_legacy_fallback(self):
        url = run("legacyUrl(%s)" % json.dumps(stops(1)[0]))
        self.assertEqual(dict(parse_qsl(urlsplit(url).query))["daddr"], "1 Oak Ln, Springfield, ZZ")


if __name__ == "__main__":
    unittest.main()
