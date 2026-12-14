---
name: stlc-workflow
description: Run the full STLC pipeline for a Jira story end to end — fetch story and context, generate test cases, upload to Zephyr, generate automation, push and raise a PR, and review it — with a checkpoint for the tester between stages. Also sets up a project for the plugin. Use when a tester says "run the STLC for PROJ-123", "take this story from Jira to PR", "set up qa-stlc", or asks what the plugin can do.
---

# STLC workflow (orchestrator)

Pipeline and the artifact each stage leaves in `.stlc/<KEY>/`:

| # | Stage | Skill | Produces |
|---|---|---|---|
| 1 | Requirement analysis | `fetch-jira-story` | `story.json`, `story.md` |
| 2 | Test design | `generate-test-cases` | `test-cases.json`, `test-cases.md` |
| 3 | Test management | `upload-to-zephyr` | `zephyr-map.json` |
| 4 | Automation | `generate-automation` | test files, `automation.md` |
| 5 | Delivery | `raise-pr` | branch, PR, `pr.json` |
| 6 | Review | `review-pr` | `review.md` (+ PR comments if approved) |

## Setup (first run in a repo, or "set up qa-stlc")

1. Create `.stlc/config.yaml` from `${CLAUDE_PLUGIN_ROOT}/templates/stlc.config.yaml`; fill in what can
   be detected (git base branch, automation framework, tests dir) and ask for the rest in one message.
2. Check connectors and tell the user what's missing:
   - Atlassian (Jira + Confluence): plugin MCP server `atlassian`, signed in via `/mcp` (OAuth).
   - GitHub: plugin MCP server `github` with `GITHUB_PERSONAL_ACCESS_TOKEN` set, **or** `gh auth status` OK.
   - Zephyr Scale: `ZEPHYR_API_TOKEN` (or configured env var) set; check presence only, never print it.
3. Suggest adding `.stlc/*/` working files to `.gitignore` unless the team wants them versioned
   (keep `.stlc/config.yaml` committed so the whole team shares it).

## Running the pipeline

1. Determine the story key(s) and the starting stage: resume from the first stage whose artifact is
   missing, unless the user asks to redo one.
2. Run each stage by following its skill's instructions. After each stage, show a 3–5 line summary
   and ask to continue, adjust, or stop. Mandatory confirmations inside stages (Zephyr upload, git
   push/PR, posting review comments) are never skipped, even in a full run.
3. If a stage fails, stop there, explain the cause and the fix, and keep earlier artifacts.
4. For several stories, finish stages 1–3 for each, then automate them on one branch per story.

## Final report

Story → #test cases (by priority) → Zephyr keys → automated tests (pass/fail/xfail) → PR link →
review verdict, plus open questions/gaps for the PO and suspected defects.
