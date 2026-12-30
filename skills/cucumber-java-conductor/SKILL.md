---
name: cucumber-java-conductor
description: Implements Cucumber-Java step definitions using Playwright and RestAssured Page Objects without duplicate bindings.
---

# Cucumber-Java Conductor Skill

## Rules
1. **Reuse First:** Check `EXISTING STEP DEFINITIONS` before generating any new method. Reuse exact Cucumber parameter expressions (`{string}`, `{int}`) if an equivalent step already exists.
2. **Page Object / Service Delegation:** Keep step definition methods thin—delegate browser actions to Page Object classes and HTTP calls to API client classes.
3. **Assertions:** Use AssertJ (`assertThat(...)`) for all `@Then` validations.
4. **Compilable Output:** Include all required imports and package declarations with zero `TODO` stubs.