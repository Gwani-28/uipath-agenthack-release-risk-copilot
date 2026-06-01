# Devpost Submission Draft

## Project Name

Agentic Release Risk Copilot

## Tagline

Risk-ranked release validation for enterprise automation teams using UiPath Test Cloud and coded agents.

## Inspiration

Enterprise automation teams often ship changes without a clear picture of which tests matter most. A small checkout or identity change can break a critical path, while the CI signal only says that something failed. We wanted a governed agentic workflow that turns release artifacts into a clear validation plan.

## What It Does

The copilot ingests requirements, repository diffs, test inventory, and failed-test logs. It identifies changed release areas, scores their risk, recommends regression scenarios, flags brittle UI selectors, and routes high-risk items to a human approval queue.

## How We Built It

The current prototype is a dependency-free Python coded agent with sample inputs and repeatable tests. In the UiPath Labs version, UiPath Automation Cloud and Test Cloud will orchestrate the workflow, run or schedule the selected tests, and persist the release evidence packet.

## UiPath Usage

- UiPath Test Cloud: source of managed test inventory and execution plan.
- UiPath Automation Cloud: orchestration and governance layer.
- Coded agents: deterministic risk analysis and selector-healing recommendations.
- Human-in-the-loop approval: release gates for high-severity findings.

## What's Next

- Wire the prototype to UiPath Labs once access arrives.
- Add Test Cloud execution evidence to the report.
- Add a demo workflow that approves, retries, or blocks release based on the generated risk packet.
