---
name: generate-test-cases
description: Design manual/automatable test cases for a Jira story from its acceptance criteria plus project context (Confluence, existing tests, codebase, linked bugs) using standard test design techniques, and save them as Zephyr-ready JSON and a readable markdown table with AC traceability. Use when a tester asks to "create test cases", "design tests", "write scenarios" for a story, or after fetch-jira-story.
---

# Generate test cases

Input: `.stlc/<KEY>/story.json` (run the `fetch-jira-story` skill first if it's missing).
Output: `.stlc/<KEY>/test-cases.json` (schema: `${CLAUDE_PLUGIN_ROOT}/skills/generate-test-cases/test-case.schema.json`)
and `.stlc/<KEY>/test-cases.md`.

## 1. Build project context (keep it short)

Gather only what changes the test design:
- `story.json`: ACs, decisions, linked bugs, Confluence excerpts, gaps.
- Existing tests in the repo (`automation.tests_dir` from config, or search for `*.spec.*`, `*_test.*`,
  `features/*.feature`): reuse naming conventions and avoid duplicating covered scenarios.
- Relevant app code if it's in the repo (routes, validators, enums, feature flags): this is where
  boundaries and error messages really live.
- Any `docs/test-strategy*`, `TESTING.md`, or Confluence test-strategy page pinned in config.

If a gap in `story.json` blocks meaningful design (e.g. no rule for a limit), ask the user once,
listing all blocking questions together. Otherwise proceed and record assumptions.

## 2. Design

Apply the techniques in `references/test-design-techniques.md`. For every AC cover at least:
- the main positive flow,
- the relevant negative / validation cases,
- boundaries for any numeric, length, date, or count rule,
- state/role variations when the story mentions statuses, permissions, or user types.

Then add, where relevant: regression cases from linked bugs, cross-cutting checks (accessibility,
localization, audit/logging, API contract) only if the story touches them.

Prioritize: **High** = core AC flow or data-loss/security risk, **Normal** = other AC coverage,
**Low** = cosmetic or rare edge. Mark `automationCandidate: true` for stable, repeatable, high-value cases.

Keep cases atomic (one behaviour each), steps concrete (real field names, real test data), and every
expected result observable. Avoid "verify it works".

## 3. Write output

`test-cases.json`:

```json
{
  "storyKey": "PROJ-123",
  "generatedAt": "<ISO date>",
  "assumptions": ["..."],
  "testCases": [
    {
      "id": "TC-01",
      "name": "Login succeeds with valid email and password",
      "objective": "Covers AC1 main flow",
      "precondition": "User 'qa.user@example.com' exists and is active",
      "priority": "High",
      "type": "Functional",
      "technique": "Use case",
      "labels": ["PROJ-123", "login"],
      "automationCandidate": true,
      "acceptanceCriteria": ["AC1"],
      "steps": [
        {"description": "Open /login", "testData": "", "expectedResult": "Login form is shown"},
        {"description": "Enter email and password, click Sign in", "testData": "qa.user@example.com / <valid pw>", "expectedResult": "Dashboard loads and shows the user's name"}
      ]
    }
  ]
}
```

Validate it before reporting:

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/upload-to-zephyr/scripts/zephyr_upload.py" --validate-only --file .stlc/<KEY>/test-cases.json
```

`test-cases.md`: a traceability matrix (AC → test IDs), then one table per test case.

## 4. Review with the tester

Show: count by priority and type, the AC coverage matrix (flag any AC with zero cases), assumptions, and
automation candidates. Ask whether to adjust anything. Then offer `/qa-stlc:upload-to-zephyr <KEY>`.

## Rules
- Never put real customer data or real passwords in test data; use placeholders like `<valid pw>`.
- Every test case traces to at least one AC (or to a linked bug key in `acceptanceCriteria`).
- Re-running on an existing file: keep existing IDs stable, append new ones, and say what changed.
