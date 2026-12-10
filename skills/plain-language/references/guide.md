# Plain language guide

## Workflow for a hard topic

1. Write the idea in one normal sentence first.
2. Mark every word that is off the list.
3. For each one, pick: a simple swap, a short picture ("a tool that cuts"), or a listed word used in a new way.
4. Split any sentence over about 15 words.
5. Run `scripts/check_words.py` and fix every miss.

## More swaps

| Instead of | Say |
|---|---|
| approximately | about |
| assist | help |
| consequently | so |
| however | but |
| individual | person |
| inform | tell |
| numerous | many |
| possess | have |
| reside | live |
| terminate | end |
| therefore | so |

Check each swap against the list. If a swap is not on it, the checker will say so.

## What the checker cannot judge

It checks spelling against the list, not meaning. It will pass "I will bank the river" even though that is odd. Read the result once as a person.
