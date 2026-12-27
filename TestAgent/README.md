# Jira-Driven Autonomous Test Agent Pipeline (`BddAgent` + `Conductor` + `UnitTestAgent`)

An AI-powered multi-agent test engineering pipeline that ingests a **Jira ID or URL**, generates declarative **Gherkin
BDD scenarios**, implements compilable **step definitions** (for QA/SDETs), and writes isolated **unit tests** (for
Developers)—all controlled from a single CLI entry point (`orchestrator.py`).

---

## Architecture Overview

```text
                       ┌──▶ [BddAgent] ──────▶ [Conductor] ──▶ .feature + Step Definitions (QE)
Jira ID / URL ──▶ [jira_client]
                       └──▶ [UnitTestAgent] ──▶ Scans Source & Test Templates ──▶ Unit Tests (Dev)
                                  ▲
                                  │
                         [orchestrator.py]
                    (--mode bdd | unit | all)