# Test automation PR review checklist

## Coverage & traceability
- [ ] Each test is tagged/named with its Zephyr key (or TC id) and story key
- [ ] All High-priority, automation-candidate cases are automated or the PR explains why not
- [ ] Negative and boundary cases are present, not just happy paths
- [ ] Known app defects are marked as expected-fail with the bug key, not deleted or skipped silently

## Correctness
- [ ] Each test asserts the expected result of the test case (not just "page loaded")
- [ ] Assertions are specific (exact text/value/status), not `toBeTruthy()` on a locator
- [ ] No test that passes when the feature is broken (try mentally removing the feature)
- [ ] API tests check status code, schema and key fields

## Reliability (flakiness)
- [ ] No hard waits (`sleep`, `waitForTimeout`, `Thread.sleep`, `cy.wait(<ms>)`)
- [ ] Tests are independent: own data setup/cleanup, can run in any order and in parallel
- [ ] Unique test data (timestamps/UUIDs) where collisions are possible
- [ ] Locators are stable (role/label/test-id), not positional XPath/nth-child chains
- [ ] No dependence on local time zone, locale, screen size unless intended
- [ ] Retries are not used to hide real failures

## Maintainability
- [ ] Reuses existing page objects/helpers/fixtures; new ones follow the same pattern
- [ ] No duplicated flows across tests (extract helpers)
- [ ] Clear names; test data in builders/fixtures, not magic values scattered in tests
- [ ] Follows repo lint/format rules; no dead code

## Security & hygiene
- [ ] No secrets, tokens, real passwords or real customer data
- [ ] No focused/disabled leftovers: `.only`, `fit`, `fdescribe`, `@Ignore` without reason
- [ ] No `console.log` / `print` / `debugger` / `page.pause()` left in
- [ ] No large artifacts committed (videos, traces, reports)

## CI
- [ ] Pipeline green, or failures explained and unrelated
- [ ] New tests run in the intended suite/tag
