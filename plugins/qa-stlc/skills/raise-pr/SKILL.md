---
name: raise-pr
description: Commit the generated test automation for a Jira story on a feature branch, push it, and open a pull request (GitHub MCP or gh CLI) with a description linking the Jira story, Zephyr test cases and run results. Use when a tester says "push my changes", "raise a PR", "create pull request" for the automation, or after generate-automation.
---

# Push and raise a PR

Input: working-tree changes from `generate-automation`, `.stlc/<KEY>/automation.md`, `zephyr-map.json`.
Output: a pushed branch and an open PR; `.stlc/<KEY>/pr.json` with the PR number and URL.

## 1. Inspect

```bash
git status --porcelain
git rev-parse --abbrev-ref HEAD
git remote -v
```
- Show the list of changed files. Only stage files that belong to this story's automation (tests, page
  objects, fixtures, test data). **Do not stage** `.env`, credentials, `.stlc/` (unless the team commits
  it — ask), reports, `node_modules`, `test-results/`, screenshots/videos.
- If unrelated changes are present, leave them unstaged and mention them.

## 2. Branch

Read `git` settings from `.stlc/config.yaml`. If on `base_branch` (or any protected branch),
create a branch from `branch_pattern`, e.g. `test/PROJ-123-login-validation`. Never commit to the
base branch directly.

## 3. Commit

Message: `<commit_prefix> <short summary>` e.g. `test(PROJ-123): automate login validation cases`,
body listing Zephyr keys covered. End with the attribution trailer your environment requires.
Don't skip hooks; if a pre-commit hook fails, fix the cause and commit again.

## 4. Confirm, then push and open the PR

Pushing and opening a PR are visible to the team: show the branch name, commit, files and PR title,
and **wait for the user's yes** before running:

```bash
git push -u origin <branch>
```

Then create the PR against `base_branch`:
- Preferred: GitHub MCP tool (`create_pull_request`) from the plugin's `github` server.
- Fallback: `gh pr create --base <base> --head <branch> --title "<title>" --body-file <tmpfile>`.
- Non-GitHub host: push only and print the compare URL the remote returns.

PR body template:

```markdown
## Summary
Automation for [PROJ-123](https://<site>/browse/PROJ-123): <story summary>

## Test cases covered
| Zephyr | Test | File |
|---|---|---|
| PROJ-T101 | Login succeeds with valid credentials | tests/e2e/login.spec.ts |

## Results
<passed / failed / expected-fail counts and command used>

## Notes
- TODOs / suspected defects / assumptions
```

Add configured `reviewers` and `labels` if set. Optionally add a comment on the Jira story with the PR
link via the Atlassian connector — ask first, it's visible to others.

## 5. Report

Save `{ "number": .., "url": "..", "branch": ".." }` to `.stlc/<KEY>/pr.json`, give the user the PR
link, and offer `/qa-stlc:review-pr <number>`.
