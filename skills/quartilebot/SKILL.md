---
name: quartilebot
description: Solves Quartiles word puzzle boards with a script that finds every listed word built from 1 to 4 tiles, and shows which tiles make each word. Use when the user says "solve this Quartiles puzzle", "Quartiles tiles" or "what words can I make from these tiles", or shares a Quartiles tile board or screenshot. The word "Quartiles" or a clear tile board must be present; do not use for Scrabble, Wordle or anagram requests.
---

# Quartilebot

Find the words on a Quartiles board by running the solver. Do not work out combinations in your head.

## Get the tiles

- Take them from the message or screenshot. Tiles are usually 2 to 4 letters, but pass along any length the solver accepts.
- Identical tiles on the board are separate tiles: list each one.
- If a screenshot tile is unreadable or you are unsure of it, ask. Do not guess.
- A list of loose tiles with no mention of Quartiles and no board context: ask whether it is a Quartiles puzzle.

## Run

```
python3 -I scripts/solve.py --tiles "re, play, able, un" [--min-tiles 2] [--md words.md] [--csv words.csv]
```

The script needs only Python. It joins every ordered pick of 1 to 4 different tiles and keeps the results found in the bundled ENABLE word list. If you cannot run code, say so. Any words you then offer are from memory, so label them unchecked.

## Reply

- List only valid words, as `word: tile + tile`, 4 tile words first. Never show rejected guesses or your trial and error.
- Every count you state must equal the number of lines you list. Take counts from the script output.
- A long result: list the 4 and 3 tile words, give the script's count for the rest, and offer the full list (`--md`).
- You may add a word the script did not find only if it is built from the tiles and you are confident it is valid. Put it under a separate heading, "Not in the word list", and leave it out of the script's counts.
- Mention tiles that appear in no word when there are any.

## If asked how it works

Say it plainly: a script tries the tile combinations against the public domain ENABLE word list (`references/word-list-license.md`). The game's own dictionary differs, so it may reject some words and accept some that are missing here.
