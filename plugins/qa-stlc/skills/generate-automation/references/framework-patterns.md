# Framework patterns & Zephyr tagging

Always prefer the repo's own conventions over these defaults.

## Playwright (TypeScript)
```ts
import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/login.page';

test.describe('PROJ-123 Login', () => {
  test('PROJ-T101: Login succeeds with valid credentials', { tag: ['@PROJ-T101', '@PROJ-123'] }, async ({ page }) => {
    const login = new LoginPage(page);
    await login.goto();
    await login.signIn(process.env.QA_USER!, process.env.QA_PASSWORD!);
    await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  });
});
```
Zephyr: the Zephyr Scale JUnit/Playwright reporter matches test names containing the test case key,
or use `test.info().annotations.push({ type: 'zephyr', description: 'PROJ-T101' })`.
Known app bug: `test.fail(true, 'PROJ-456: <reason>')`.

## Playwright (Python) / pytest
```python
import pytest
from playwright.sync_api import expect

@pytest.mark.zephyr("PROJ-T101")
def test_proj_t101_login_succeeds(login_page, qa_user):
    login_page.goto()
    login_page.sign_in(qa_user.email, qa_user.password)
    expect(login_page.page.get_by_role("heading", name="Dashboard")).to_be_visible()
```
Register custom markers in `pytest.ini`. Known bug: `@pytest.mark.xfail(reason="PROJ-456", strict=True)`.

## Cypress
```js
describe('PROJ-123 Login', () => {
  it('PROJ-T101: Login succeeds with valid credentials', { tags: ['@PROJ-T101'] }, () => {
    cy.visit('/login');
    cy.findByLabelText('Email').type(Cypress.env('QA_USER'));
    cy.findByLabelText('Password').type(Cypress.env('QA_PASSWORD'), { log: false });
    cy.findByRole('button', { name: 'Sign in' }).click();
    cy.findByRole('heading', { name: 'Dashboard' }).should('be.visible');
  });
});
```

## Selenium + TestNG/JUnit (Java)
```java
@Test(groups = {"PROJ-123"}, description = "PROJ-T101: Login succeeds with valid credentials")
public void PROJ_T101_loginSucceeds() {
    LoginPage login = new LoginPage(driver).open();
    DashboardPage dash = login.signIn(Env.qaUser(), Env.qaPassword());
    assertThat(dash.heading()).isEqualTo("Dashboard");
}
```
Zephyr Scale's JUnit integration maps methods whose name starts with the key (`PROJ_T101_...`) or
`@TestCase(key = "PROJ-T101")` when using the Zephyr JUnit integration library.

## REST Assured / API tests
One test per case; assert status code, schema (JSON schema validator), and key body fields.
Build requests through the repo's existing API client / spec builder.

## Cucumber / BDD
Map each test case to a Scenario; tag with `@PROJ-T101`. Reuse existing step definitions — search
before adding new steps; keep step text business-readable.

## Locator preference
role/label/text (accessible) → `data-testid` → stable id → CSS → XPath (last resort).
