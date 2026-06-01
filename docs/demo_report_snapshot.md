# Agentic Release Risk Report

Highest severity: **high**
Risk areas: **4**

## Risk Items

### checkout - high (115)

Rationale:
- Recent code changes touched this area (+35).
- Maximum test criticality is 5.
- Recent failures exist: TC-CHECKOUT-002.
- One or more UI selectors look brittle and should be healed.

Recommended tests:
- TC-CHECKOUT-001: Payment retry does not create a duplicate charge
- TC-CHECKOUT-002: Rejected coupon explains the reason to the user

Brittle selectors:
- `.cart-row:nth-child(2) > .coupon input`
- `:contains('Coupon rejected')`

### notification - high (70)

Rationale:
- Recent code changes touched this area (+30).
- Maximum test criticality is 5.

Recommended tests:
- TC-NOTIFY-001: Receipt email is gated by successful payment capture

### identity - low (32)

Rationale:
- Maximum test criticality is 4.

Recommended tests:
- TC-IDENTITY-001: Session refresh preserves active cart

### test-cloud - low (32)

Rationale:
- Maximum test criticality is 4.

Recommended tests:
- TC-EVIDENCE-001: Release-risk report is attached to approval packet

## UiPath Integration Next Steps

- Create a UiPath workflow that collects diff, requirement, test inventory, and CI log artifacts.
- Run this coded analysis step as a UiPath-governed agent action.
- Send the recommended test set to UiPath Test Cloud.
- Route high-severity findings to Action Center or equivalent human approval before release.
- Persist the JSON report as auditable release evidence.
