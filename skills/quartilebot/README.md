# quartilebot

Placeholder folder for a Quartiles word puzzle helper. The skill text arrives with issue #15. This folder has the solver from issue #27.

```
python3 -I scripts/solve.py --tiles "re, play, able, un, do, ing, cat, er"
python3 -I scripts/solve.py tiles.txt --min-tiles 3 --csv words.csv --md words.md
python3 -I scripts/solve.py tiles.txt --json
```

- Tiles are separated by commas, spaces or newlines. Equal tiles listed twice count as two tiles.
- Output lists 4 tile words first, then alphabetically, as `word: tile1 + tile2`, followed by a total and the tiles that appear in no word.
- Standard library only. Tests: `python3 -I -B scripts/test_solve.py`.

The word list is ENABLE (public domain), see `references/word-list-license.md`. The game's own dictionary differs, so a few words may be rejected by the game, and a few valid game words may be missing.
