# Stop and config schema

The build script injects one JSON object into `assets/template.html` in place of `__CONFIG_JSON__`. Everything the page shows comes from it.

## Config

| Field | Type | Notes |
|---|---|---|
| `title` | string | Page heading and browser tab |
| `subtitle` | string | Line under the heading |
| `defaultCity` | string | Used when a stop has no city |
| `defaultState` | string | Added to route queries unless a stop sets `state` |
| `cityOrder` | string[] | Cities in drive order. Unlisted cities go last, A to Z |
| `mapsProvider` | `"apple"` | Reserved for a later provider switch. Version 1 is Apple Maps only |
| `maxStopsPerRoute` | number | Remaining stops sent to one route link, default 8, provisional until the device test in `maps-links.md` |
| `storageKey` | string | Key for the `localStorage` tier |
| `stops` | Stop[] | Starting list |

## Stop

| Field | Type | Notes |
|---|---|---|
| `id` | string | Slug of address and city, for example `12-maple-lane-springfield`. Same input gives the same id |
| `address` | string | As given, never invented |
| `city` | string | |
| `state` | string, optional | Overrides `defaultState` |
| `note` | string | What to look for, plus any flag below |
| `done` | boolean | |
| `order` | number | Position inside its city |
| `source` | string, optional | Free text credit |

## Flag wording

Append these to `note`, exactly:

- `City assumed.` The city was missing and `defaultCity` was used.
- `Intersection only, so walk the street.` Only a cross street pair was given.
- `No house number.` The street was given without a number.

## Storage tiers

1. Artifact database, collection `stops`, when `window.claude.use("db")` resolves. Seeding writes each config stop with `set` and its deterministic id, so two devices opening an empty collection cannot create duplicates. Not yet verified in a live artifact.
2. `localStorage` under `storageKey`.
3. Memory only, with the status line "Not saved, use Export".

Export JSON and Import JSON are in the Edit panel in every tier. Import merges by `id` and never clears a `done` flag.

## Safety

Stop text is user content. The page writes it with `textContent` only. The build script must escape `</script>` and `<!--` inside the embedded JSON.
