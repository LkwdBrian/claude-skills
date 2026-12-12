# christmas-lights-route

Work in progress. Part of issue #34.

Planned: a tap-friendly checklist page of holiday light displays to drive past, grouped by city, with progress and one-tap map routes.

Done so far (issue #35):

- `assets/template.html`: single file page, system fonts, no network requests, three storage tiers (artifact database, `localStorage`, memory) with Export and Import JSON.
- `references/stop-schema.md`: config and stop fields, flag wording.

Added by issue #36:

- `SKILL.md`: first-run questions, intake rules, city ordering, build and delivery steps.
- `scripts/build_page.py`: validates and dedupes stops, merges into an existing list, and injects them into the template. Python 3 standard library only.
- `scripts/test_build_page.py`: unit tests, run with `python3 -I -B scripts/test_build_page.py`.

Share a built page only with people you trust. It lists private homes, and it is a checklist for driving past, not for stopping or going up to a house.
