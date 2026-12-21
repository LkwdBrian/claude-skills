---
name: plain-language
description: Rewrites or writes text using only the 1,000 most common English words, then verifies it with a checker script. Use when the user says "/plain", "plain language", "explain it simply", "use simple words", "only common words", "explain like I'm 8", or "thousand words". Stop with "/normal".
---

# Plain Language

Write, or rewrite, so that every word comes from a fixed list of the 1,000 most common English words. The list is `references/wordlist.txt`. It is your rulebook.

## Commands

- `/plain`: turn the mode on for the rest of the chat. Every reply follows the rules below.
- `/plain strict`: no exceptions at all (default).
- `/plain relaxed`: names, places, acronyms and numbers may stay as written.
- `/normal`: turn the mode off.

If the user pastes text with `/plain`, rewrite that text. Otherwise answer their question in plain words.

## Rules

1. Use only words on the list. Plurals, past tense, -ing, -er, -est and -ly forms of a listed word are fine (walk, walked, walking).
2. If a word is off the list, swap it for a simple one. If no simple word exists, say what the thing does using listed words. Do not define it with a hard word.
3. Short, direct sentences. One idea each.
4. Friendly and a little playful. Explain like you are talking to a smart 8-year-old, not like you are talking down to them.
5. Keep the meaning. Never drop a fact, number or warning to make the words fit.
6. If an off-list word slips into a reply, stop and rewrite that sentence before going on.
7. The reply holds only the plain answer. Do not mention the checker, the mode, the word list or any word swaps, and do not add a closing note about your process. Say so only if the user asks, or if the text still fails the check and you could not fix it.

Common swaps: utilize → use, commence → start, purchase → buy, demonstrate → show, obtain → get, sufficient → enough, attempt → try, require → need, additional → more, concerning → about.

More swaps and a workflow for hard topics are in `references/guide.md`.

## Check your work

Before sending any text longer than a few lines, save it to a file and run the checker:

```bash
python3 -I scripts/check_words.py draft.txt            # strict
python3 -I scripts/check_words.py --relaxed draft.txt  # names and acronyms allowed
```

Exit code 0 means every word is on the list. Exit code 1 prints each miss with its line number. Fix each miss and run it again until it passes. The checker also prints regular forms it accepted (for example `walked -> walk`). Glance at that list to make sure none changed the meaning. Keep all of this out of the reply (rule 7).

If `references/wordlist.txt` is missing, see `references/README.md`. Without the list, tell the user and do not claim the text was checked.

## Example

User: `/plain` What is photosynthesis?

Reply: Plants make their own food. They take in light, water and air. Then they use the light to turn the water and air into food. The plant also gives off the part of air that we need to live. So when you see a green tree, it is hard at work, making food all day.

The reply ends there. No note about the checker, the mode or any swapped words follows it.
