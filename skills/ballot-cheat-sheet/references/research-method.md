# Research method

How to find a ballot and gather a party's published endorsements. The sheet reports what the party published and nothing else.

## 1. Find the ballot

1. Ask for the ZIP code and which election (general, primary, runoff or special). Do not guess the election.
2. Look for the official sample ballot lookup on the state or county election office website first. It gives exact districts.
3. If no lookup works, ask the user to paste their sample ballot as text or a PDF.
4. A ZIP code can span several districts. Ask for a street address or the sample ballot, and write the assumption on the sheet, for example "Districts assumed from ZIP 00000."
5. Election date: take it from the official election office only. If it cannot be found there, say so on the sheet and in the reply. Never guess a date.
6. Build the contest list from the ballot: local and district, legislature, county, judges, statewide offices, measures and judicial retention.

## 2. Gather endorsements, in this order

1. Local or county party committee website
2. State party website
3. National party website, for federal contests
4. A party-affiliated club, only if the party itself publishes or links to the club's slate

For every endorsement record: contest, endorsed choice, source name, URL and retrieval date. Look at every contest with the same effort for every party.

## 3. Resolve what you found

| Situation | What the sheet shows |
|---|---|
| One source, clear | The endorsement, with its source |
| No source for the contest | "No endorsement found" |
| Two sources disagree | Both choices, marked "Sources conflict", with both URLs |
| Nonpartisan contest the party skips | "No endorsement found" and a note that parties often skip it |

Never fill a gap with a pick of your own, and never infer a choice from a candidate's name, past votes or press coverage.

## 4. Confirm before the PDF

Last step before building: show the finished list and ask the user to check it against their official sample ballot. Default is yes. Build the PDF only after they confirm or correct it. Never infer the user's party from anything they say. Ask which party's slate they want.

## 5. Sheet wording

The sheet states that it is a party slate and not Claude's recommendation, and that the official sample ballot is the reference. Sources go on the sheet or on an optional second page.

## 6. Testing

Not run in the queue (live model and web access needed). Before release:

- [ ] Three prompts using ZIP codes from three different states
- [ ] Run once for each of two parties, then compare coverage and layout for parity
- [ ] Count contests and YES and NO totals with a script, not by eye
- [ ] Check a sample of lines against the cited source
