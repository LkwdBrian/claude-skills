# recipehelper

Finds, rebuilds and credits a recipe from a link, social post, screenshot or pasted text. You get a Markdown recipe card with the same sections every time, and a matching page where artifacts are available.

## Use it

- "Save this recipe: <link>"
- "Format this recipe" with a screenshot of a caption
- "Get the recipe from this video", then paste the caption if asked

## What to expect

- Many social pages block access. You will be asked for a caption, screenshot or transcript.
- Videos are not watched or heard.
- Missing amounts and times are marked or left out, never guessed.
- Ingredients are kept as written, steps are restated briefly, and the creator is credited with links.
- Dietary flags are off unless you turn them on.

## Files

| Path | What it holds |
|---|---|
| `SKILL.md` | Flow and rules |
| `references/` | Card template and a fictional example |
| `scripts/` | Card checker and its tests (`python3 -I -B scripts/test_check_recipe.py`) |
