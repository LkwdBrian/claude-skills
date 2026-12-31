# Claude Skills by So Wired Productions

Public, free-to-use skills for Claude. Each skill is a folder with a `SKILL.md` and, where needed, helper scripts. They work in Claude Code and, uploaded as zips, in Claude Desktop.

## Skills

| Skill | What it does | Trigger examples |
|---|---|---|
| [styleshift](skills/styleshift) | Switches a conversation into a named creative writing style with strict structural rules: Yoda, sonnet, play, Seuss, haiku, limerick, epic, noir, Hemingway | `/mode list`, `/haiku`, `/normal` |
| [folderstyle](skills/folderstyle) | Sets a Finder tint and an SF Symbol or emoji on macOS Tahoe folders | "Create folders for my taxes and color-code them" |
| [plain-language](skills/plain-language) | Writes or rewrites text using only the 1,000 most common English words and checks it with a script | "/plain explain how vaccines work" |
| [christmas-lights-route](skills/christmas-lights-route) | Builds a tap-friendly checklist page of holiday light displays, grouped by city, with progress and map routes | "Plan a lights drive" |
| [ballot-cheat-sheet](skills/ballot-cheat-sheet) | In progress: a one page sheet of a party's published endorsements. Only the research notes and PDF builder exist so far | "Make a ballot cheat sheet" |
| [quartilebot](skills/quartilebot) | In progress: solves the Quartiles word puzzle. Only the solver script and word list exist so far | "Find all the Quartiles words" |

More skills are tracked as [issues](../../issues?q=label%3Anew-skill).

## Install

### Claude Code

```
git clone https://github.com/LkwdBrian/claude-skills
cd claude-skills
scripts/install.sh              # link every skill into ~/.claude/skills
scripts/install.sh folderstyle  # or just one
```

Set `CLAUDE_SKILLS_DIR` to install somewhere else. `git pull` updates linked skills.

### Claude Desktop and claude.ai

Download a zip from the [Releases](../../releases) page, or build them yourself with `scripts/package.sh` (zips land in `dist/`). Then upload the zip under Settings, Skills. Uploading skills may depend on your plan and organization settings.

## Repository layout

```
skills/<name>/SKILL.md     the skill itself
skills/<name>/scripts/     helper scripts the skill runs
skills/<name>/README.md    human-facing docs for that skill
scripts/check-skills.sh    validation, run in CI on every push and pull request
scripts/package.sh         builds upload zips into dist/
scripts/install.sh         links skills into Claude Code
```

## Contributing

Open an issue first for a new skill or a larger change. Before a pull request, run `scripts/check-skills.sh`. A skill must be useful to a stranger: no personal data, employer details or machine-specific paths. Ask for those at first use instead.

## License

MIT. See [LICENSE](LICENSE). Not affiliated with Apple or Anthropic.

Built and maintained by [Brian Cosgrove](https://www.sowired.info), So Wired Productions.
