---
name: generate-automation
description: Generate automated tests for a Jira story's test cases in the project's existing framework (Playwright, Cypress, Selenium, REST Assured, pytest, etc.), reusing its page objects, fixtures and conventions, tagging each test with its Zephyr key, and running them until they pass or a real defect is found. Use when a tester asks to "automate the story", "write automation", "generate scripts" for test cases, or after upload-to-zephyr.
---

# Generate automation

Input: `.stlc/<KEY>/test-cases.json` (+ `zephyr-map.json` if uploaded) and the tester's automation repo.
Output: new/updated test files in the repo, run results, `.stlc/<KEY>/automation.md`.

## 1. Learn the framework before writing anything

Read `automation` from `.stlc/config.yaml`; if absent, detect it:
- `playwright.config.*`, `cypress.config.*`, `pom.xml`/`build.gradle` with selenium/rest-assured,
  `pytest.ini`/`conftest.py`, `wdio.conf.*`, `*.feature` + step definitions (Cucumber/Behave).

Then study 2–3 existing tests closest to this feature and note:
- folder layout and file naming, test naming style;
- page objects / screen objects / API clients and helpers that already exist — **reuse them**;
- fixtures, test-data builders, auth/login helpers, env/base URL handling;
- locator strategy (prefer `data-testid`/role-based locators over CSS/XPath if the repo does);
- tagging/annotation style and how results reach Zephyr (tags, annotations, JUnit properties).

See `references/framework-patterns.md` for per-framework conventions and Zephyr tagging.

## 2. Plan

Select cases with `automationCandidate: true` (ask the user if they want others). Show a short plan:
files to create/modify, new page-object methods, test data needed. Proceed unless the user objects.

## 3. Write the tests

- One automated test per test case; title = `<ZephyrKey or TC-id>: <test case name>`, tagged per
  `automation.tag_format` so results map back to Zephyr.
- Assertions mirror the expected results of the steps; no assertion-free tests.
- Missing locators/selectors: look them up in the app source (if in the repo) or ask the user; never
  invent selectors silently — mark with a clear `TODO(qa-stlc)` if unavoidable and report it.
- No hard waits (`sleep`, `waitForTimeout`); use the framework's auto-wait / explicit conditions.
- No secrets in code; read credentials from the env/config mechanism the repo already uses.
- Keep tests independent: own setup/teardown, no order dependence.

## 4. Run and stabilize

Run only the new tests with `automation.run_command` (or the framework default), e.g.
`npx playwright test tests/e2e/proj-123.spec.ts`. Run long suites in the background.
- Test bug → fix and re-run (max 3 rounds per test).
- App bug (behaviour contradicts the AC) → keep the test, mark it the framework's way as expected
  failure/skip with the reason, and draft a bug description for the user (don't file it unasked).
- Environment issue (no URL, no credentials) → stop and tell the user what's needed.

Run the repo's lint/type-check for the changed files if one exists.

## 5. Report

Write `.stlc/<KEY>/automation.md`: files changed, TC → test mapping, run results, TODOs, suspected
defects. Summarize in chat and offer `/qa-stlc:raise-pr <KEY>`.
