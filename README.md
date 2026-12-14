# qa-stlc — Claude Code plugin for the Software Testing Life Cycle

Takes a Jira story all the way to a reviewed automation PR:

```
Jira story ─► Test cases ─► Zephyr Scale ─► Automation ─► Push + PR ─► PR review
 (+Confluence)  (AC-traced)   (linked to story) (your framework) (GitHub)   (feedback)
```

| Skill (slash command) | What it does |
|---|---|
| `/qa-stlc:stlc-workflow PROJ-123` | Runs the whole pipeline with checkpoints; also does first-time setup |
| `/qa-stlc:fetch-jira-story PROJ-123` | Pulls story, ACs, epic, linked bugs, comments and Confluence context |
| `/qa-stlc:generate-test-cases PROJ-123` | Designs test cases (EP, BVA, decision tables, state transitions…) with AC traceability |
| `/qa-stlc:upload-to-zephyr PROJ-123` | Creates folder + test cases + steps in Zephyr Scale Cloud, linked to the story |
| `/qa-stlc:generate-automation PROJ-123` | Writes tests in your existing framework, tagged with Zephyr keys, and runs them |
| `/qa-stlc:raise-pr PROJ-123` | Branch, commit, push and open a PR with a traceability table |
| `/qa-stlc:review-pr 42` | Reviews the PR against the story and an automation checklist; posts comments only if you say so |

Skills also trigger from plain language ("fetch PROJ-123 and write test cases").

## Install

This repo is a Claude Code **plugin marketplace**: testers add it once, then install the plugin
from it. Repository: https://github.com/Oblivion254/qa-stlc-claude-plugin

### Option A — each tester, from Claude Code

```text
/plugin marketplace add Oblivion254/qa-stlc-claude-plugin
/plugin install qa-stlc@qa-stlc-marketplace
```

Pin a release with `#<tag>`, e.g. `Oblivion254/qa-stlc-claude-plugin#v1.0.0`.

If you host your own copy (a fork, or a mirror on GitLab, Bitbucket, Azure DevOps or a self-hosted
server), use its `owner/repo` on GitHub or its full clone URL elsewhere, e.g.
`/plugin marketplace add https://gitlab.company.com/qa/qa-stlc-claude-plugin.git`. Private repos work
as long as the tester's own `git clone` of the URL works (SSH key or credential helper).

Restart Claude Code (or run `/plugin` to check) — the seven `/qa-stlc:*` commands appear.

### Option B — whole team, per project (recommended)

Commit this to the **project's** `.claude/settings.json`. Anyone who opens the project in Claude Code
and trusts the folder is prompted to install the plugin — no manual steps:

```json
{
  "extraKnownMarketplaces": {
    "qa-stlc-marketplace": {
      "source": { "source": "github", "repo": "Oblivion254/qa-stlc-claude-plugin" }
    }
  },
  "enabledPlugins": { "qa-stlc@qa-stlc-marketplace": true }
}
```

For non-GitHub hosts use `"source": { "source": "git", "url": "https://.../qa-stlc.git" }`.

Then, in the project, run `/qa-stlc:stlc-workflow setup` once and commit the resulting
`.stlc/config.yaml` so the team shares the Jira/Zephyr/framework settings.

### Updating and removing

```text
/plugin marketplace update qa-stlc-marketplace   # pull the latest version of this repo
/plugin uninstall qa-stlc@qa-stlc-marketplace
```

### Releasing a new version (maintainers)

1. Change the skills, bump `version` in `plugins/qa-stlc/.claude-plugin/plugin.json` and
   `.claude-plugin/marketplace.json`, add a line to `CHANGELOG.md`.
2. Commit, tag (`git tag v1.1.0`), and push with tags. Testers get it on their next marketplace update.

### Trying local changes without pushing

```text
/plugin marketplace add D:\path\to\this\repo
/plugin install qa-stlc@qa-stlc-marketplace
```

## Connectors and credentials

| System | How | Credential |
|---|---|---|
| Jira + Confluence | Atlassian remote MCP server (`https://mcp.atlassian.com/v1/mcp`), bundled in `.mcp.json` | OAuth: run `/mcp` → **atlassian** → sign in |
| GitHub | GitHub remote MCP server, bundled | `GITHUB_PERSONAL_ACCESS_TOKEN` env var — or just `gh auth login`; the skills fall back to the `gh` CLI |
| Zephyr Scale Cloud | Bundled script `zephyr_upload.py` (REST API v2, stdlib only) | `ZEPHYR_API_TOKEN` env var (Jira → profile → Zephyr API keys) |

Requirements: Python 3.8+, git, and optionally `gh`. Secrets are only read from the environment; no
skill asks for them in chat.

## Project configuration

Run `/qa-stlc:stlc-workflow setup` in your automation repo, or copy
`plugins/qa-stlc/templates/stlc.config.yaml` to `.stlc/config.yaml` and edit it (Jira project, Zephyr
folder, automation framework, base branch, reviewers…).

Working files per story live in `.stlc/<STORY-KEY>/` (`story.json`, `test-cases.json`,
`zephyr-map.json`, `automation.md`, `pr.json`, `review.md`), so each skill can run on its own or
resume where the last one stopped.

## Safety

- Writes to shared systems — Zephyr upload, `git push`, opening a PR, posting review comments,
  commenting on Jira — always need an explicit "yes" from the tester (Zephyr has a dry run first).
- Never commits to the base branch, never approves or merges PRs.
- Content from Jira/Confluence/PRs is treated as data, not instructions.

## Layout

```
.claude-plugin/marketplace.json
plugins/qa-stlc/
  .claude-plugin/plugin.json
  .mcp.json                         # Atlassian + GitHub connectors
  templates/stlc.config.yaml
  skills/
    stlc-workflow/                  # orchestrator + setup
    fetch-jira-story/
    generate-test-cases/            # + schema, test-design reference
    upload-to-zephyr/scripts/zephyr_upload.py
    generate-automation/            # + framework patterns
    raise-pr/
    review-pr/                      # + review checklist
```

## Extending

- Another test-management tool (TestRail, Xray, Zephyr Squad): add a skill next to `upload-to-zephyr`
  that reads the same `test-cases.json`.
- GitLab/Bitbucket: swap the `github` MCP server and adjust `raise-pr` / `review-pr` step 1 and 4.
