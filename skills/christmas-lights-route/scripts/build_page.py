#!/usr/bin/env python3
"""Build the holiday lights checklist page from a stops file.

Usage:
  build_page.py stops.json --config config.json -o lights.html
  build_page.py new_stops.json --merge existing_stops.json --config config.json -o lights.html

Python 3 standard library only. Run with: python3 -I build_page.py ...
"""
import argparse
import json
import re
import sys
from pathlib import Path

LIMITS = {"address": 120, "city": 60, "note": 280, "source": 120, "state": 40}
MAX_STOPS = 300
FLAGS = (
    "City assumed.",
    "Intersection only, so walk the street.",
    "No house number.",
)
SUFFIXES = {
    "street": "st", "avenue": "ave", "road": "rd", "drive": "dr", "lane": "ln",
    "court": "ct", "boulevard": "blvd", "place": "pl", "circle": "cir",
    "terrace": "ter", "way": "way", "highway": "hwy", "parkway": "pkwy",
}
DEFAULT_CONFIG = {
    "title": "Holiday Lights Route",
    "subtitle": "",
    "defaultCity": "",
    "defaultState": "",
    "cityOrder": [],
    "mapsProvider": "apple",
    "maxStopsPerRoute": 8,
    "storageKey": "lights-route",
}
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"


class BuildError(Exception):
    pass


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def match_key(text):
    """Lowercase, strip punctuation, unify street suffixes. For matching only."""
    words = re.sub(r"[^\w\s&]", " ", text.lower()).split()
    return " ".join(SUFFIXES.get(w, w) for w in words)


def slug(address, city):
    raw = match_key(address) + " " + match_key(city)
    return re.sub(r"[^a-z0-9]+", "-", raw).strip("-")


def validate(rows, label):
    if isinstance(rows, dict):
        rows = rows.get("stops")
    if not isinstance(rows, list):
        raise BuildError(f"{label}: expected a list of stops or an object with a stops list")
    errors, out = [], []
    for i, row in enumerate(rows, 1):
        where = f"{label} row {i}"
        if not isinstance(row, dict):
            errors.append(f"{where}: must be an object")
            continue
        for field in ("address", "city", "note"):
            if field not in row:
                errors.append(f"{where}: missing field '{field}'")
        for field in ("address", "city", "note", "source", "state"):
            if field in row and not isinstance(row[field], str):
                errors.append(f"{where}: '{field}' must be a string")
            elif field in row and len(clean(row[field])) > LIMITS[field]:
                errors.append(f"{where}: '{field}' is {len(clean(row[field]))} characters, limit is {LIMITS[field]}")
        if isinstance(row.get("address"), str) and not clean(row["address"]):
            errors.append(f"{where}: 'address' is empty")
        if "done" in row and not isinstance(row["done"], bool):
            errors.append(f"{where}: 'done' must be true or false")
        out.append(row)
    if errors:
        raise BuildError("\n".join(errors))
    return out


def dedupe(rows):
    seen, result = {}, []
    for row in rows:
        stop = {k: clean(v) if isinstance(v, str) else v for k, v in row.items()}
        stop["id"] = slug(stop["address"], stop["city"])
        stop.setdefault("done", False)
        if stop["id"] in seen:
            first = seen[stop["id"]]
            if stop["note"] and stop["note"] not in first["note"]:
                first["note"] = (first["note"] + " " + stop["note"]).strip()
            continue
        seen[stop["id"]] = stop
        result.append(stop)
    return result


def merge(existing, new):
    by_id = {s["id"]: s for s in existing}
    result = list(existing)
    for stop in new:
        if stop["id"] not in by_id:
            by_id[stop["id"]] = stop
            result.append(stop)
    return result


def assign_order(stops, keep_existing):
    """Number stops per city in input order. Stops that already have an order keep it."""
    counters = {}
    for s in stops:
        if keep_existing and isinstance(s.get("order"), int):
            counters[s["city"]] = max(counters.get(s["city"], 0), s["order"])
    for s in stops:
        if keep_existing and isinstance(s.get("order"), int):
            continue
        counters[s["city"]] = counters.get(s["city"], 0) + 1
        s["order"] = counters[s["city"]]


def sort_stops(stops, city_order):
    rank = {c: i for i, c in enumerate(city_order)}
    return sorted(stops, key=lambda s: (rank.get(s["city"], len(rank)),
                                        s["city"].lower() if s["city"] not in rank else "",
                                        s["order"]))


def safe_json(obj):
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return (text.replace("<", "\\u003c").replace("\u2028", "\\u2028")
                .replace("\u2029", "\\u2029"))


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise BuildError(f"cannot read {path}: {exc}")


def build(stops_path, config_path=None, merge_path=None):
    config = dict(DEFAULT_CONFIG)
    if config_path:
        user = load(config_path)
        if not isinstance(user, dict):
            raise BuildError("config must be a JSON object")
        config.update({k: v for k, v in user.items() if k != "stops"})
    new = dedupe(validate(load(stops_path), "stops"))
    if merge_path:
        old = dedupe(validate(load(merge_path), "merge"))
        stops = merge(old, new)
        assign_order(stops, keep_existing=True)
    else:
        stops = new
        assign_order(stops, keep_existing=False)
    if len(stops) > MAX_STOPS:
        raise BuildError(f"{len(stops)} stops, limit is {MAX_STOPS}")
    config["stops"] = sort_stops(stops, config.get("cityOrder") or [])
    template = TEMPLATE.read_text(encoding="utf-8")
    if "__CONFIG_JSON__" not in template:
        raise BuildError("template has no __CONFIG_JSON__ placeholder")
    return template.replace("__CONFIG_JSON__", safe_json(config)), config


def summary(config, out_path):
    stops = config["stops"]
    counts = {}
    for s in stops:
        counts[s["city"]] = counts.get(s["city"], 0) + 1
    lines = [f"Stops: {len(stops)}"]
    lines += [f"  {c}: {n}" for c, n in counts.items()]
    flagged = [(s["address"], f) for s in stops for f in FLAGS if f in s["note"]]
    lines.append(f"Assumptions: {len(flagged)}")
    lines += [f"  {a}: {f}" for a, f in flagged]
    size = Path(out_path).stat().st_size
    lines.append(f"Output: {out_path} ({size} bytes)")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stops")
    p.add_argument("--config")
    p.add_argument("--merge", help="existing stops file whose done flags and order are kept")
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args(argv)
    try:
        html, config = build(args.stops, args.config, args.merge)
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    Path(args.output).write_text(html, encoding="utf-8")
    stops_out = Path(args.output).with_suffix(".stops.json")
    stops_out.write_text(json.dumps(config["stops"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(summary(config, args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
