---
name: jira-gherkin-authoring
description: Converts Jira user stories and acceptance criteria into declarative Gherkin BDD feature files.
---

# Jira-to-Gherkin Authoring Skill

## Rules
1. **Tagging:** Always tag the `Feature:` header with `@{jira_key}` plus relevant domain tags (`@smoke`, `@regression`, `@api`, or `@ui`).
2. **Declarative Steps:** Write business-intent steps (`When the user submits valid login credentials`)—never expose CSS selectors, XPaths, JSON payloads, or endpoint URLs inside Gherkin.
3. **Coverage:** Generate scenarios for Happy Path, Negative/Validation errors, and Boundary conditions.
4. **Data Tables:** Use `Scenario Outline` + `Examples` whenever testing 3 or more input variations.