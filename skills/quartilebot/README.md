# quartilebot

A Quartiles word puzzle helper. Give it your tiles and it lists the words you can build from 1 to 4 of them, with the tiles used for each.

## Use it

- "Solve this Quartiles puzzle: re, play, able, un, do, ing, cat, er"
- "What words can I make from these tiles?" with a Quartiles screenshot

## How it works

`scripts/solve.py` tries every ordered pick of 1 to 4 different tiles and keeps the words found in ENABLE, a public domain list (`references/word-list-license.md`). Nothing is searched on the web.

**The game's own dictionary may differ.** It can reject a few listed words and accept a few that are missing.

## Run the solver yourself

```
python3 -I scripts/solve.py --tiles "re, play, able, un, do, ing, cat, er"
python3 -I scripts/solve.py tiles.txt --min-tiles 3 --csv words.csv --md words.md
python3 -I scripts/solve.py tiles.txt --json
```

Tiles are separated by commas, spaces or newlines. Equal tiles listed twice count as two tiles. Standard library only. Tests: `python3 -I -B scripts/test_solve.py`.
