#!/usr/bin/env python3
"""Build the one page ballot cheat sheet PDF from a JSON file.

Usage: python3 -I build_pdf.py ballot.json -o sheet.pdf

Needs ReportLab. Grayscale only. Prints a JSON summary: pages, font size,
rows drawn, footer total. Exits 2 if the footer counts and the rows drawn differ.
"""
import argparse
import json
import re
import sys

from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

W, H = letter
MARGIN, GUTTER = 36, 24
COL_W = (W - 2 * MARGIN - GUTTER) / 2
COL_X = {"left": MARGIN, "right": MARGIN + COL_W + GUTTER}
REG, BOLD = "Helvetica", "Helvetica-Bold"
BLACK, GREY, LIGHT = 0, 0.45, 0.8
FONT_SIZES = [9.5, 9, 8.5, 8, 7.5, 7, 6.5, 6, 5.5]
HEADER_H = 78
FOOTER_H = 26


class DataError(Exception):
    pass


def check(data):
    for key in ("title", "description", "election_date", "zip", "city", "sections"):
        if key not in data:
            raise DataError(f"missing field '{key}'")
    for i, sec in enumerate(data["sections"]):
        for key in ("heading", "short", "column", "type"):
            if key not in sec:
                raise DataError(f"section {i + 1}: missing field '{key}'")
        if sec["column"] not in COL_X or sec["type"] not in ("contests", "measures", "retention"):
            raise DataError(f"section {i + 1}: bad column or type")
        if sec["type"] == "retention":
            if not all("name" in g and isinstance(g.get("count"), int) and g["count"] > 0 for g in sec.get("groups", [])):
                raise DataError(f"section {i + 1}: retention groups need name and a positive integer count")
        elif not all("contest" in r and "choice" in r for r in sec.get("rows", [])):
            raise DataError(f"section {i + 1}: every row needs contest and choice")


def section_count(sec):
    if sec["type"] == "retention":
        return sum(g["count"] for g in sec["groups"])
    return len(sec["rows"])


def footer_text(data):
    parts = [f"{section_count(s)} {s['short']}" for s in data["sections"]]
    total = sum(section_count(s) for s in data["sections"])
    return ", ".join(parts) + f" = {total}", total


def recap(sec):
    yes = [r["contest"] for r in sec["rows"] if r["choice"].upper() == "YES"]
    no = [r["contest"] for r in sec["rows"] if r["choice"].upper() == "NO"]
    bits = []
    if yes:
        bits.append("YES: " + ", ".join(yes))
    if no:
        bits.append("NO: " + ", ".join(no))
    return "   ".join(bits)


class Flow:
    """Places items down a column and moves to a new page when one does not fit."""

    def __init__(self, c, fs, top, bottom, draw):
        self.c, self.fs, self.top, self.bottom, self.draw = c, fs, top, bottom, draw
        self.y = {"left": top, "right": top}
        self.page = {"left": 0, "right": 0}
        self.ops = []
        self.drawn = {}

    def place(self, col, height, fn, *args):
        if self.y[col] - height < self.bottom and self.y[col] != self.top:
            self.page[col] += 1
            self.y[col] = self.top
        self.ops.append((self.page[col], COL_X[col], self.y[col], fn, args))
        self.y[col] -= height

    def render(self, on_new_page):
        """Replay the placed items page by page, so both columns land on the right page."""
        for pg in range(self.pages):
            if pg:
                self.c.showPage()
                on_new_page()
            for page, x, y, fn, args in self.ops:
                if page == pg:
                    fn(x, y, *args)

    @property
    def pages(self):
        return max(self.page.values()) + 1


def lines_for(text, font, size, width):
    return simpleSplit(text, font, size, width) or [""]


def run(c, data, fs, draw):
    top, bottom = H - MARGIN - HEADER_H, MARGIN + FOOTER_H
    f = Flow(c, fs, top, bottom, draw)
    rowh = fs * 1.9
    for idx, sec in enumerate(data["sections"]):
        col = sec["column"]
        f.drawn[idx] = 0

        def heading(x, y, text=sec["heading"]):
            c.setFillGray(BLACK)
            c.setFont(BOLD, fs)
            c.drawString(x, y - fs * 1.2, text.upper())
            c.setStrokeGray(BLACK)
            c.setLineWidth(0.8)
            c.line(x, y - fs * 1.6, x + COL_W, y - fs * 1.6)

        f.place(col, fs * 2.5, heading)
        if sec["type"] == "retention":
            note = sec.get("rule", "")

            def rule(x, y, text=note):
                c.setFillGray(BLACK)
                c.setFont(BOLD, fs + 1)
                c.drawString(x, y - fs * 1.1, text)

            if note:
                f.place(col, fs * 1.8, rule)
            for g in sec["groups"]:
                def grow(x, y, g=g, idx=idx):
                    box(c, x, y, fs)
                    c.setFillGray(GREY)
                    c.setFont(REG, fs)
                    c.drawString(x + fs + 5, y - fs * 1.25, f"{g['name']} ({g['count']})")
                    c.setFillGray(BLACK)
                    c.setFont(BOLD, fs)
                    c.drawRightString(x + COL_W, y - fs * 1.25, "YES")
                    divider(c, x, y - rowh, COL_W)
                    f.drawn[idx] += g["count"]

                f.place(col, rowh, grow)
                if g.get("detail"):
                    small = max(fs - 1.5, 4.5)
                    dl = lines_for(g["detail"], REG, small, COL_W - fs - 5)

                    def dtl(x, y, dl=dl, small=small):
                        c.setFillGray(GREY)
                        c.setFont(REG, small)
                        for k, ln in enumerate(dl):
                            c.drawString(x + fs + 5, y - small * (1 + 1.15 * k), ln)

                    f.place(col, small * 1.2 * len(dl) + 1, dtl)
            continue
        for row in sec["rows"]:
            cw = COL_W - fs - 5 - max(stringWidth(row["choice"], BOLD, fs) + 12, 34)
            ls = lines_for(row["contest"], REG, fs, cw)
            h = rowh + (len(ls) - 1) * fs * 1.15

            def rrow(x, y, row=row, ls=ls, h=h, idx=idx, sec=sec):
                box(c, x, y, fs)
                c.setFillGray(GREY)
                c.setFont(REG, fs)
                for k, ln in enumerate(ls):
                    c.drawString(x + fs + 5, y - fs * 1.25 - k * fs * 1.15, ln)
                choice(c, x + COL_W, y - fs * 1.25, row["choice"], fs, sec["type"] == "measures")
                divider(c, x, y - h, COL_W)
                f.drawn[idx] += 1

            f.place(col, h, rrow)
        if sec["type"] == "measures" and sec["rows"]:
            text = recap(sec)
            rl = lines_for(text, BOLD, fs - 0.5, COL_W)

            def rc(x, y, rl=rl):
                c.setFillGray(BLACK)
                c.setFont(BOLD, fs - 0.5)
                for k, ln in enumerate(rl):
                    c.drawString(x, y - fs * 1.2 - k * fs * 1.15, ln)

            f.place(col, fs * 1.2 * len(rl) + fs, rc)
        f.place(col, fs * 0.8, lambda x, y: None)
    if draw:
        f.render(lambda: None)
    return f


def box(c, x, y, fs):
    c.setStrokeGray(BLACK)
    c.setLineWidth(0.8)
    c.rect(x, y - fs * 1.35, fs * 0.9, fs * 0.9, stroke=1, fill=0)


def divider(c, x, y, w):
    c.setStrokeGray(LIGHT)
    c.setLineWidth(0.4)
    c.line(x, y, x + w, y)


def choice(c, xr, y, text, fs, measure):
    if measure and text.upper() == "NO":
        tw = stringWidth("NO", BOLD, fs)
        c.setFillGray(BLACK)
        c.roundRect(xr - tw - 10, y - fs * 0.3, tw + 10, fs * 1.3, fs * 0.65, stroke=0, fill=1)
        c.setFillGray(1)
        c.setFont(BOLD, fs)
        c.drawRightString(xr - 5, y, "NO")
    else:
        c.setFillGray(BLACK)
        c.setFont(BOLD, fs)
        c.drawRightString(xr, y, text)


def header(c, data, total, pages_note):
    top = H - MARGIN
    c.setFillGray(BLACK)
    c.setFont(BOLD, 18)
    c.drawString(MARGIN, top - 16, data["title"])
    c.setFillGray(GREY)
    c.setFont(REG, 9)
    c.drawString(MARGIN, top - 30, f"{data['description']}  |  {total} contests  |  Check each box as you vote")
    c.setStrokeGray(BLACK)
    c.setLineWidth(2.2)
    c.line(MARGIN, top - 36, W - MARGIN, top - 36)
    c.setFillGray(BLACK)
    c.setFont(BOLD, 10)
    c.drawString(MARGIN, top - 51, f"Election date: {data['election_date']}   ZIP {data['zip']}, {data['city']}")
    c.setFillGray(GREY)
    c.setFont(REG, 7)
    c.drawString(MARGIN, top - 62, data.get("disclaimer", "Party slate, not a recommendation from Claude. Check your official sample ballot."))
    if pages_note:
        c.drawString(MARGIN, top - 71, pages_note)


def build(data, out):
    check(data)
    text, total = footer_text(data)
    chosen = FONT_SIZES[-1]
    for fs in FONT_SIZES:
        if run(None, data, fs, False).pages == 1:
            chosen = fs
            break
    pages = run(None, data, chosen, False).pages
    note = "" if pages == 1 else f"Too many contests for one page at the smallest font, so this sheet runs {pages} pages."
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle(data["title"])
    header(c, data, total, note)
    c.setFillGray(GREY)
    c.setFont(REG, 7)
    c.drawString(MARGIN, MARGIN, text)
    f = run(c, data, chosen, True)
    c.save()
    drawn = sum(f.drawn.values())
    with open(out, "rb") as fh:
        page_count = len(re.findall(rb"/Type\s*/Page\b", fh.read()))
    return {"pages": page_count, "font_size": chosen, "rows_drawn": drawn, "footer": text,
            "footer_total": total, "counts_match": drawn == total, "note": note}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data")
    p.add_argument("-o", "--output", required=True)
    a = p.parse_args(argv)
    try:
        with open(a.data, encoding="utf-8") as fh:
            data = json.load(fh)
        result = build(data, a.output)
    except (OSError, ValueError, DataError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["counts_match"] else 2


if __name__ == "__main__":
    sys.exit(main())
