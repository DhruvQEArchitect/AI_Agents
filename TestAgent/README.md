# Jira-to-BDD Autonomous Agent Pipeline (`BddAgent` + `Conductor`)

An AI-powered two-agent test automation pipeline that ingests a **Jira ID or URL**, generates declarative **Gherkin BDD
scenarios**, inspects your existing automation repository to avoid duplicate bindings, and implements compilable **step
definitions** on a new Git branch.

---

## Architecture Overview

```text
Jira ID / URL ──▶ [BddAgent] ──▶ BddSpec (JSON) ──▶ [Conductor] ──▶ .feature + Step Code
                      │                                  │
               Jira REST API v3                 Scans Existing Steps & POMs
            (Summary, Desc, AC)                 Creates Branch & Writes Files