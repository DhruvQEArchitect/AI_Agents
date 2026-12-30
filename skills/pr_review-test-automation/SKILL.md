---
name: pr-review-test-automation
description: Reviews Pull Requests modifying Gherkin .feature files, step definitions, Page Objects, or unit tests.
---

# Test Automation PR Review Skill

## Rules
1. **Gherkin Hygiene:** Flag imperative UI locators, hardcoded URLs, or credentials in `.feature` files.
2. **No Hardcoded Waits:** Flag `Thread.sleep()`, `time.sleep()`, or `waitForTimeout()` and suggest explicit condition waits.
3. **Assertions:** Verify every `@Then` step and `@Test` method contains a meaningful assertion.