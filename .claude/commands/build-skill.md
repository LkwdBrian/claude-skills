---
description: Build one skill from its GitHub issue, test it, and open a pull request
argument-hint: <issue number>
---

Build the skill described in issue #$ARGUMENTS of LkwdBrian/claude-skills. Follow these steps in order and stop at the first blocker.

1. **Read.** Fetch the issue and every issue it links with `gh api repos/LkwdBrian/claude-skills/issues/N` and `.../comments`. Read the roadmap issue #32 for order, blockers and open decisions. Read CLAUDE.md in this repo.
2. **Check for blockers.** If the issue needs source material that is not in the repo or the issue, or a decision marked open, comment on the issue naming exactly what is missing, then stop and report. Do not guess.
3. **Branch.** `git switch -c build/<skill-name>` from main. The skill name must not contain "claude" or "anthropic" and must match its folder.
4. **Write the skill.** Use the skill-creator skill if it is available. Layout: `skills/<name>/SKILL.md`, `README.md`, and `scripts/`, `references/`, `assets/` as needed. Frontmatter `name` equals the folder. The description says what the skill does and lists explicit trigger phrases, 1024 characters at most. Keep SKILL.md short and move detail into `references/`. First-run questions replace any personal value.
5. **Scripts and tests.** Python stdlib only. Write `unittest` tests for every script and run them. Verify generated output programmatically (counts, parsing, page counts, escaping), not by eye.
6. **Three realistic prompts.** Write three prompts a stranger would type, using invented data. Work each one by following SKILL.md exactly as a fresh reader would, and check the result with a script where possible. Save them in `skills/<name>/tests/prompts.md` with what you checked and the result.
7. **Repo hygiene.** Add the skill to the table in the root README. Run `scripts/check-skills.sh` and fix every error and style warning in files you touched. Run `scripts/package.sh <name>` and confirm the zip lists SKILL.md. Grep your files for em dashes, double hyphens mid-sentence and the banned words in CLAUDE.md. Scan the diff for personal data.
8. **Commit and push.** Small commits with plain messages in the repo's prose style. `git -c push.negotiate=true push -u origin build/<name>`.
9. **Open the pull request** with `gh api repos/LkwdBrian/claude-skills/pulls -f title=... -f head=build/<name> -f base=main -f body=...`. The body has: summary, `Refs #N` for each issue, the three prompts and results, assumptions, anything needing a manual check on a real device or in the Claude app, and the tag still to be created (`<name>/vX.Y.Z`). Do not merge. Do not tag.
10. **Report.** Comment on the issue with the pull request link. Finish with at most ten lines: what was built, what passed, what is blocked, what the maintainer must do.

Never edit the roadmap issue, other skills, or other people's open pull requests.
