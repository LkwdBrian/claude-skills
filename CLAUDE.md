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
- Workflow: branch, write locally, test, merge, push. Tag releases per skill as `<skill>/vX.Y.Z`.
- Backlog lives in GitHub issues. Labels: `new-skill`, `enhancement`, `bug`, `documentation`, `needs-testing`, `good first issue`.

## styleshift sync rule

`skills/styleshift/SKILL.md` is the bundled install and `skills/styleshift/modes/<name>/SKILL.md` are the single-mode installs. The two are written separately. Any change to a mode's rules must be made in both places. `check-skills.sh` verifies that every mode has a section, a README row and a trigger in the bundle, but it cannot compare the rules themselves.

## Prose style (README, SKILL.md, commit messages)

- No em dashes or double hyphens mid-sentence.
- Avoid: delve, straightforward, nuanced, groundbreaking, transformative, game-changing, leverage (as a verb), seamlessly, robust, comprehensive, and filler such as "it's worth noting" or "in conclusion".
- `check-skills.sh` reports these as warnings. Existing styleshift text still has em dashes; clean them up when editing a file.

## Cloud build sessions

Skills are built in Claude Code cloud sessions or project threads. Start one with `/build-skill <issue number>`. If the command is missing, read `.claude/commands/build-skill.md` and follow it by hand. Setup and kickoff prompts are in `docs/cloud-builds.md`.

- Work from the roadmap issue (#32). Build only the issue you were given. Never reorder the roadmap.
- Branch `build/<skill>` from main. Never push to main. Open a pull request and leave the merge to the maintainer.
- A cloud session cannot push tags. Say in the pull request that `<skill>/vX.Y.Z` is still to be tagged. Use `Refs #N`, not `Closes #N`, until the tag exists.
- `gh pr` and `gh issue` fail here because GraphQL is blocked. Use `gh api repos/LkwdBrian/claude-skills/...` (`pulls`, `issues/N`, `issues/N/comments`).
- Source material that is not in the repo or the issue (an existing SKILL.md, a prompt, a sample) is a blocker. Comment on the issue with what is missing and stop. Do not rebuild it from memory.
- Examples and tests use invented data only. Before every commit, scan the diff for names, addresses, handles, employers and private paths.
- Python helpers are stdlib only. For dev checks, `pip install reportlab pypdf playwright` if an import fails. For browser tests use the preinstalled Chrome: `chromium.launch(executable_path=os.environ["CHROME_PATH"])`.
- Hosts outside the package registries need the environment allowlist (see `docs/cloud-builds.md`). A 403 from a blocked host is not a bug in the skill. Say which host is needed and stop that step.
- Done means: `scripts/check-skills.sh` passes, `scripts/package.sh <skill>` builds a zip that lists SKILL.md, tests pass, three realistic prompts are written down with what was checked, and the pull request describes assumptions and anything that needs a manual check on a real device.
