# Building skills in the cloud

How this repo is set up for Claude Code cloud sessions, so skills can be built and tested in the background and arrive as pull requests.

## What lives where

| Piece | Where it lives | Reaches cloud sessions |
|---|---|---|
| Build rules | `CLAUDE.md` | Yes, plain sessions and project threads |
| `/build-skill <issue>` | `.claude/commands/build-skill.md` | Yes, unless a thread skips repository commands. Fallback: tell Claude to read the file |
| Baseline check at start | `.claude/settings.json` hook and `scripts/cloud-session-start.sh` | Plain sessions only. Project threads do not run hooks |
| Network access, setup script, variables | The cloud environment in claude.ai/code | Set once, below |
| Backlog, order, blockers | GitHub issues, roadmap issue #32 | Read with `gh api` |

## Create the environment

At claude.ai/code, open the environment selector under the message box, choose **New environment**, and fill in:

- **Name:** `claude-skills`
- **Network access:** Limited, with **Allow package managers** checked
- **Allowed domains** (one per line):
  ```
  www.newgeneralservicelist.com
  developer.apple.com
  ```
  The first is the word list source for plain-language. The second is Apple's documentation, used to check URL formats and Shortcuts details. Add a host only when a skill needs it, and note why in the issue.
- **Environment variables:** optional. `BASH_DEFAULT_TIMEOUT_MS=600000` lets a long test run in the foreground.
- **Setup script:**
  ```bash
  #!/bin/bash
  pip install --quiet reportlab pypdf playwright || true
  exit 0
  ```
  It must exit zero and finish in about five minutes so the environment can be cached. Chrome is preinstalled, so Playwright needs no browser download.

No secrets are needed. GitHub access goes through the session's proxy.

To use the environment in a Claude Code project, open **Project settings > Environment** and select it there.

## Limits to plan around

- **No tags or releases.** The proxy rejects tag pushes. Each pull request says which `<skill>/vX.Y.Z` tag is left to do.
- **No `gh pr` or `gh issue`.** They use GraphQL, which is blocked. Use `gh api repos/LkwdBrian/claude-skills/...`.
- **Missing source material stops the build.** Cloud sessions do not see your local files or chats. A migration needs its current SKILL.md committed to a branch or pasted into the issue first.
- **Real-device checks stay manual.** A cloud session cannot test Apple Maps links on a phone or upload a skill to the Claude app. Pull requests list these checks.
- **Account skills.** Skills enabled on your claude.ai account (such as skill-creator) load in cloud sessions. Skills only on your machine do not.

## Kickoff prompts

### One skill

```
Run /build-skill 34
```

If the command is not available in the thread:

```
Read .claude/commands/build-skill.md in LkwdBrian/claude-skills and follow it for issue #34.
```

### A whole wave (Claude Code project)

```
Work through Wave 1 of the roadmap in issue #32 of LkwdBrian/claude-skills, in the order listed there.

For each skill whose issue has no open blocker, start one thread that runs /build-skill <issue number>. Run at most three threads at a time. Skip any skill that needs input from me and list it at the end with exactly what is missing.

Do not merge pull requests, create tags, or edit the roadmap. If two pull requests conflict in the README skills table, have the later thread rebase onto main and keep both rows.

When every thread has finished, give me one summary: a table of skill, pull request link, tests run, and open items, then a short list of manual checks I need to do on a real device or in the Claude app.
```

### Fix or extend an existing skill

```
Work on issue #<number>. Read CLAUDE.md first, then follow .claude/commands/build-skill.md, but modify the existing skill in place instead of creating a new one. Bump nothing and tag nothing. Say in the pull request which version the maintainer should tag after merge.
```

## Reviewing a pull request from a cloud session

1. Read the pull request description first: assumptions, blockers, manual checks.
2. Open the three prompts in `skills/<name>/tests/prompts.md` and judge whether they are realistic.
3. Run `scripts/check-skills.sh` and `scripts/package.sh <name>` locally if you want to be sure.
4. Do the manual checks listed.
5. Merge, then tag `<name>/vX.Y.Z` and close the issue.
