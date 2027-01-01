# ballot-cheat-sheet

Builds a one page printable sheet of a party's published endorsements for the contests on your ballot: a checkbox per contest, YES and NO in bold, and a separate list of sources.

It reports a party's slate. It does not recommend anyone, and your official sample ballot is the reference.

## Use it

Say "make a ballot cheat sheet", "party endorsements for my ballot", "voting guide for my ZIP code" or "sample ballot slate". You will be asked for your ZIP code, the election and the party, then asked to check the list before the PDF is built.

Without web access, paste your sample ballot and the party's published list.

## Requirements

Python 3 and ReportLab. Web search is optional.

## Limits

- Democratic and Republican slates only
- PDF only
- Parties often skip nonpartisan contests, which show "No endorsement found"

## Files

| Path | What it holds |
|---|---|
| `SKILL.md` | Flow and rules |
| `references/` | Research method, neutrality checklist, layout spec |
| `scripts/` | PDF builder and its tests |
| `examples/` | Invented ballots only |
