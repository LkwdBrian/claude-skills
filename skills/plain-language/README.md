# plain-language

Writes or rewrites text using only the 1,000 most common English words, and checks the result with a script.

## Use

- `/plain` turns the mode on. `/plain relaxed` also allows names and numbers. `/normal` turns it off.
- Paste text after `/plain` to have it rewritten.

## Check text yourself

```bash
python3 -I scripts/check_words.py draft.txt
```

Exit 0 means every word is on the list. Exit 1 lists the misses with line numbers.

## Install

See the repo README. Word list setup and licensing: `references/README.md`.

## Test prompts

Check the last line of each reply. It must be part of the answer, never a note about the checker, the mode or word swaps.

1. `/plain` How does a bicycle stay up when it moves?
2. `/plain strict` Explain what a rainbow is.
3. `/plain` Rewrite this: "Please remain seated until the vehicle has come to a complete stop."

## Tests

```bash
python3 -I -m unittest discover -s tests
```

## License

Code and instructions: MIT. Word list files under `references/`: CC BY-SA 4.0 (NGSL, Browne, Culligan and Phillips).
