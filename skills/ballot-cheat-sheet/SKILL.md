---
name: ballot-cheat-sheet
description: Builds a one page printable PDF cheat sheet of the Democratic or Republican Party's published endorsements for every contest on a user's ballot, with a checkbox per contest and a source for each line. Use when the user says "make a ballot cheat sheet", "party endorsements for my ballot", "voting guide for my ZIP code" or "sample ballot slate".
---

# Ballot cheat sheet

Report what a party published, for the contests on the user's ballot, on one US Letter page. This is a party slate, not a recommendation from Claude. Never add a pick, an argument or an opinion about any candidate or measure, in the sheet or the chat.

Read `references/research-method.md` before researching and `references/neutrality-checklist.md` before showing results. This version covers Democratic and Republican slates only. For another party or for the user's own picks, say it is not supported yet.

## Flow

1. Ask for the ZIP code and which election. A ZIP code can span several districts, so also ask for a street address, or ask the user to paste their official sample ballot. Do not store the address or repeat it on the sheet.
2. Ask which party's slate they want: Democratic or Republican. Never infer it, even if the chat hints at one.
3. Find the election date and every contest: federal, state, county, local and district, judges, retention and measures. Use official election office pages only for dates and contest lists.
4. Look up endorsements on the party's local or county, state and national committee sites, plus a club's slate only if the party publishes or links to it.
5. Show the finished list and ask the user to check it against their official sample ballot. Say plainly what was assumed. **Build the PDF only after they confirm or correct it.**
6. Build, verify and deliver.

### Without usable web access

If you cannot search or open pages, say so. Ask the user to paste their sample ballot and the party's published list (with where it came from and the date). Use only what they paste. Never fill a gap from memory. If they paste no election date, write "Date not found".

## What each line shows

| Case | Choice on the sheet |
|---|---|
| Party published an endorsement | Candidate name, or YES or NO |
| Nothing published | `No endorsement found` |
| Sources disagree | `A or B (conflict)`, with both sources listed |

Nonpartisan contests such as judges and school boards are often skipped by parties. Say that in the reply instead of guessing.

## Build the sheet

Write a JSON file in the shape shown in `references/pdf-layout.md` (samples in `examples/`), then run:

```
python3 -I scripts/build_pdf.py ballot.json -o sheet.pdf
```

It needs ReportLab (`pip install reportlab`). JSON rules:

- `title`: for example "Ballot Cheat Sheet: Democratic Party Endorsements"
- `election_date`, `zip`, `city`: all required
- `disclaimer`: one line under 140 characters that keeps the party slate warning and adds any district assumption, for example "Party slate, not a recommendation from Claude. Districts assumed from ZIP. Check your official sample ballot."
- `sections`: in sample ballot order
- Use a `retention` section only for judges the party endorsed YES on, because it prints YES for the whole group. Put any other retention contest in a `measures` or `contests` section.

## Verify after every edit

1. The builder prints `pages` and `counts_match`. Expect 1 page and `true`. If `pages` is above 1, tell the user.
2. Count contests and choices with a script and compare with your confirmed list:

```
python3 -I -c "
import json,sys,collections
d=json.load(open(sys.argv[1])); c=collections.Counter()
for s in d['sections']:
    for r in s.get('rows',[]): c[r['choice'] if r['choice'] in ('YES','NO','No endorsement found') else 'named or conflict']+=1
    for g in s.get('groups',[]): c['YES']+=g['count']
print(sum(c.values()), dict(c))
" ballot.json
```

## Deliver

- `sheet.pdf`
- `sources.md`: one row per contest with the choice, committee name, URL and date retrieved. For "No endorsement found", list the sites checked. The builder does not print sources on the sheet.
- A short note with the assumptions, any gaps or conflicts, and a reminder to check the official sample ballot
