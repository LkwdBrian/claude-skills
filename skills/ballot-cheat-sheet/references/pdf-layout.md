# PDF layout

`scripts/build_pdf.py` draws the sheet with ReportLab from a JSON file. Run it with `python3 -I scripts/build_pdf.py ballot.json -o sheet.pdf`. It prints a JSON summary and exits 2 if the footer counts and the rows drawn differ.

## Page

- US Letter, portrait, two columns, one page
- Bold title top left, grey subtitle line (description | contest count | "Check each box as you vote"), heavy rule under it
- Header line: election date, ZIP code and city, then a small grey line that says the sheet is a party slate and not Claude's recommendation
- Grayscale only, Helvetica (Arial-like), so it prints well

## Left column, in sample ballot order

Local and district, federal and legislature, county, Superior Court judges by office number, statewide offices. Sections are whatever the JSON lists, in order.

## Right column

- State measures: one row each. YES in bold, NO in a black pill with white text.
- A recap line under the measures, built from the rows ("YES: Prop 1, Prop 2 NO: Prop 3")
- Judicial retention: a heading with the rule ("YES ON ALL 12"), grouped rows with counts, and an optional small grey detail line per group

## Rows

Empty checkbox, grey contest name (wraps if long), bold choice right aligned, thin divider. Section headings are bold capitals with a rule.

## Footer

One small grey line with counts by section that add up to the total, for example `4 local, 2 legislative, ... = 37`. The script counts the rows it draws and compares them with the footer.

## Fit rules

1. Try font sizes from 9.5 down to 5.5 points and take the largest that fits one page.
2. Only if 5.5 still does not fit, add pages, and print a note in the header saying so.

## JSON shape

See `examples/example-ballot.json`. Top level: `title`, `description`, `election_date`, `zip`, `city`, optional `disclaimer`, and `sections`. Each section has `heading`, `short` (used in the footer), `column` (`left` or `right`) and `type`:

| type | fields |
|---|---|
| `contests` | `rows`: list of `contest` and `choice` |
| `measures` | `rows`: list of `contest` (for example "Prop 1") and `choice` (`YES` or `NO`) |
| `retention` | optional `rule`, and `groups`: list of `name`, integer `count`, optional `detail` |

`examples/example-ballot-large.json` forces the font to shrink. All names and contests in the examples are invented.

## Build checks

- [x] Page count is read back from the PDF and is 1 for both examples
- [x] Footer counts equal rows drawn, checked in the script and in the tests
- [ ] Cropped high resolution checks of tight areas: done by eye for the large example; repeat after layout edits
- [ ] A note or image output, and the optional sources page, are not built yet
