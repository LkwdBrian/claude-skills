# CLAUDE.md for claude-skills

Public repo of Claude skills by So Wired Productions. Everything here is shared with the world, so nothing personal, employer-related or machine-specific belongs in it.

## Layout

```
skills/<name>/SKILL.md      required; frontmatter name must equal the folder name
skills/<name>/scripts/      helper scripts
skills/<name>/references/   long detail loaded on demand
skills/<name>/README.md     human docs
skills/<name>/package-hook.sh   optional; rewrites the staged copy when building a zip
scripts/                    check-skills.sh, package.sh, install.sh
```

## Rules

- Run `scripts/check-skills.sh` before every merge. CI runs it too.
- Descriptions say what the skill does and list explicit trigger phrases. Keep SKILL.md short and move detail into `references/` or `scripts/`.
- Test each skill with three realistic prompts before committing. Verify any script output programmatically.
- Skill names must not contain "claude" or "anthropic".
- Workflow: branch, write locally, test, run `scripts/check-skills.sh`, then ask before pushing or opening a pull request. A scheduled task that pre-approves this in its own prompt is the exception.
- The maintainer merges pull requests, creates release tags per skill as `<skill>/vX.Y.Z` and closes issues. Pull requests use `Refs #N`, not `Closes #N`.
- Backlog lives in GitHub issues. Labels: `new-skill`, `enhancement`, `bug`, `documentation`, `needs-testing`, `good first issue`.

## styleshift sync rule

`skills/styleshift/SKILL.md` is the bundled install and `skills/styleshift/modes/<name>/SKILL.md` are the single-mode installs. The two are written separately. Any change to a mode's rules must be made in both places. `check-skills.sh` verifies that every mode has a section, a README row and a trigger in the bundle, but it cannot compare the rules themselves.

## Prose style (README, SKILL.md, commit messages)

- No em dashes or double hyphens mid-sentence.
- Avoid: delve, straightforward, nuanced, groundbreaking, transformative, game-changing, leverage (as a verb), seamlessly, robust, comprehensive, and filler such as "it's worth noting" or "in conclusion".
- `check-skills.sh` reports these as warnings. Existing styleshift text still has em dashes; clean them up when editing a file.
