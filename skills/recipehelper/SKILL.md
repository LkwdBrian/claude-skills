---
name: recipehelper
description: Finds, rebuilds and credits a recipe from a link, social post, screenshot or pasted text, as a fixed-structure Markdown recipe card. Use when the user shares a recipe link or recipe screenshot, or says "save this recipe", "format this recipe", "get the recipe from this video" or "make a recipe card".
---

# Recipehelper

Turn a recipe the user found into a clean card that credits its creator. Read `references/template.md` before writing the card.

## First run

Ask once, then reuse for the chat: "Want dietary flags, such as high sodium with a lower-sodium swap?" Default is off. Do not hold up the recipe to get an answer.

## Find the recipe

Inputs: a recipe page, a social post or video, a screenshot (caption, pinned comment, on-screen text, video frames) or pasted text.

1. Open the link. If it is blocked, paywalled or needs a sign-in, say so plainly. Do not work around a paywall.
2. Look for the creator's own written version: a linked blog, the video description, a pinned comment. Prefer it. If search finds only someone else's copy, say it is a copy.
3. You cannot watch or listen to video. Never imply you did. If the video is the only source, ask for the caption, comments, screenshots of on-screen text or a transcript.
4. Several recipes on the page: list them and ask which. A cut-off screenshot: ask for the rest, or build from what is visible and say what is missing.

## Rules

- Never invent quantities, times, temperatures or servings. Write "amount not given" beside an ingredient, or leave a time out. Suggest typical amounts only if asked, labeled as your suggestion and not the creator's.
- Ingredients: as written, in source order.
- Steps: restate briefly in your own words. Do not copy the creator's instructions.
- Convert units only if asked, and keep the original beside the conversion.
- Unknown creator: "Creator not identified". Never guess from a username in a repost.
- With dietary flags on, put the flag and swap under Notes, marked as your addition.

## Image

Use the creator's own image from the post or recipe page, with a credit line and link, as a Markdown image tag. Never use a stock, third party or substitute image. If it cannot be fetched or shown (hotlinks often fail), give a plain link and say so. No image found: leave the image out and say nothing about it in the card.

## Output

1. Write `<recipe-title>.md` following the template. Sections with nothing verified are left out. Credit is always there.
2. Check it: `python3 -I scripts/check_recipe.py <file>.md`. Fix any errors. Without code execution, check the order against the template by eye and say so.
3. If artifacts are available, also publish one page with identical content, keeping it private unless the user shares it. If the page cannot show the image, both show the plain link.
4. Reply with what the card was built from, and what is missing or not given.
