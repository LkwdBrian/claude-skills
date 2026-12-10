# Word list

`wordlist.txt` is the top 1,000 words of the New General Service List (NGSL) 1.2 by Browne, Culligan and Phillips, https://www.newgeneralservicelist.com, licensed CC BY-SA 4.0.

Because of ShareAlike, `wordlist.txt` and `extras.txt` stay under CC BY-SA 4.0. The code and instructions in this skill are MIT like the rest of the repo.

## Build or rebuild it

1. Download `NGSL_12_stats.csv` (and optionally `SUP_lemmatized.csv`) from the NGSL site.
2. Run:

```bash
python3 -I scripts/build_wordlist.py NGSL_12_stats.csv --sup SUP_lemmatized.csv
```

This writes `references/wordlist.txt` (first 1,000 rows) and `references/extras.txt` (supplementary words not already in the list). The checker reads both, plus any file you pass with `--wordlist`.

## Use your own list

```bash
python3 -I scripts/check_words.py --wordlist mylist.txt draft.txt
```

One word per line, or comma separated. Lines may carry `#` comments.
