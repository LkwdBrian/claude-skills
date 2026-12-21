# Map links

All map links come from one block in `assets/template.html`, between `ROUTE_LINKS_START` and `ROUTE_LINKS_END`. Version 1 supports Apple Maps only. A provider switch later means changing that block.

## Formats

| Use | URL | Status |
|---|---|---|
| Route, 2 or more stops | `https://maps.apple.com/directions?mode=driving&waypoint=<A>&waypoint=<B>&destination=<C>` | Documented by Apple, not device tested |
| One stop | `https://maps.apple.com/place?address=<A>` | Documented by Apple, not device tested |
| Older OS fallback, one stop | `https://maps.apple.com/?daddr=<A>` | Legacy form, not device tested |

Each value is `encodeURIComponent("<address>, <city>, <state>")`. Leaving `source` out starts from the current location. Source: https://developer.apple.com/documentation/mapkit/unified-map-urls

Do not use the `daddr=<A>+to:<B>` chaining. It is the old Google style, is not in Apple's documentation, and probably routes to the first stop only.

## Requirements

Multi-stop routes need iOS 18.4, macOS 15.4 or watchOS 11.4 or later. Older systems get the per-stop "Older iOS" link on each card.

## Stop cap

`maxStopsPerRoute` defaults to 8 and is provisional. Longer lists are split into legs labeled "Route stops 1 to 8", "Route stops 9 to 16". Apple does not state a waypoint limit, so the device test below sets the final number.

## Device test log (not done yet)

Run on a phone with iOS 18.4 or later and on a Mac, then record results in issue #37.

- [ ] 1, 2, 5, 8, 12 and 16 stops: all stops shown, in order, navigation starts
- [ ] Address with a suite, a hyphenated number, and an ampersand in the street name
- [ ] Intersection-only entry: resolves, or leave it out of route links and say so
- [ ] An older iOS version: what the `?daddr=` fallback does
- [ ] The old `+to:` link on the same phone, to confirm first-stop-only behavior

## Tests

`python3 -I -B scripts/test_route_links.py` runs the block in Node and checks waypoint and destination counts and order, encoding, splitting, and the single and empty cases. It is skipped when Node is missing.
