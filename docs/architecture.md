# Architecture

```mermaid
flowchart TD
  A["GitHub / CI artifacts"] --> B["UiPath workflow trigger"]
  C["Requirements note"] --> B
  D["UiPath Test Cloud inventory"] --> B
  B --> E["Coded risk-analysis agent"]
  E --> F["Risk-ranked test plan"]
  E --> G["Brittle selector remediation list"]
  F --> H["UiPath Test Cloud execution"]
  G --> I["Human review checkpoint"]
  H --> J["Release evidence package"]
  I --> J
  J --> K["Approve, retry, or block release"]
```

## Agent Roles

- Intake agent: collects diff, requirements, test inventory, and CI failure logs.
- Risk analyzer: scores changed areas and selects regression tests.
- Test healer: identifies fragile selectors and recommends stable replacements.
- Human approval router: blocks high-risk releases until a reviewer approves the evidence packet.

## Governance Fit

The prototype keeps deterministic scoring in code and makes all recommendations auditable. UiPath provides orchestration, permissioning, long-running workflow state, and human checkpoints.
