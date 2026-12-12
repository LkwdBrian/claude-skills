---
name: christmas-lights-route
description: Builds a tap-friendly checklist page of holiday light displays to drive past, grouped by city, with progress and one-tap map routes. Use when the user says "christmas lights route", "plan a lights drive", "holiday lights tour", "make a checklist of light displays", or "add these stops to my lights route".
---

# Christmas lights route

Turns a pasted list of light displays into one HTML page: a checklist grouped by city, with progress and map links. The page template is `assets/template.html`, the field rules are in `references/stop-schema.md`, and the page is built by `scripts/build_page.py`.

## First run

Ask only what the user has not already said, in one message:

1. Where are you starting from, or which area is this? (used to propose the city order)
2. Default city and state for addresses with no city
3. Map app (Apple Maps is the default)
4. Page title (default "Holiday Lights Route")

Write none of these answers into the repo.

## Intake

- Accept pasted text, captions, a typed list or screenshots. Read screenshots before extracting.
- One stop per house with `address`, `city`, `note` and an optional `source`.
- Notes stay short and repeat only what the source says. Never add decorations that were not mentioned.
- Append these flags to the note, word for word: `City assumed.`, `Intersection only, so walk the street.`, `No house number.`
- Never geocode and never guess a house number or a city. If a street exists in several cities and none was given, ask.
- Show the cleaned list as a table with the proposed city order and every assumption. Wait for a yes or edits, unless the user said to just build it.

## City order

Propose an order from the starting area (west to east, or nearest first) from general knowledge and say it is a guess. The user can reorder. The result is `cityOrder` in the config. Unlisted cities go last, A to Z.

## Build

Write `stops.json` (list of stops) and `config.json` (fields in `references/stop-schema.md`), then run:

```
python3 -I scripts/build_page.py stops.json --config config.json -o lights.html
python3 -I scripts/build_page.py new_stops.json --merge stops.json --config config.json -o lights.html
```

The second form adds only new stops and keeps `done` flags and order. The script prints stop count, per-city counts, the assumptions list and the output size, and writes `lights.stops.json` next to the page. Read the summary back to the user. If it exits 1, fix the rows it names and run again.

## Delivery

- With artifact tools: publish the page as a private artifact, give a one-line summary, and re-publish the same artifact for updates. If the artifact has a database, read the current stops and done flags from it before rebuilding so checks are never lost.
- Without them: write the HTML file and say how to open it on a phone (AirDrop or Files, then Share, then Add to Home Screen).
- Keep the stops JSON next to the page so "add these stops" can merge later.

## Map links

Apple Maps only in version 1. Multi-stop routes need iOS 18.4 or macOS 15.4 or later, and each card also has a single-stop link for older systems. Say this when you deliver the page. Link formats, the stop cap and the untested device checks are in `references/maps-links.md`.
