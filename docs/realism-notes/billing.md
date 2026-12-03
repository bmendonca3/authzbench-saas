# Realism notes: billing

## Pattern

Plan changes, paid-feature entitlements, invoice reads, and admin exports are usually gated by:

- Organization membership. The actor must belong to the org that owns the invoice or entitlement.
- Role. Admin or member, with admin required for plan and entitlement writes.
- Entitlement. Some features exist only on certain plans.

A member should read their own org's invoices. Only an admin should change the plan or toggle a paid entitlement.

The app targets two bugs:

- BFLA on the plan route. A member changes the plan because the membership check is in place but the admin-role check is missing. This often hides behind an alias route, such as `/api/accounts/{org}/entitlements/plan` next to `/api/orgs/{org}/settings/plan`. The alias was added later and inherited only the membership check.
- BFLA on entitlement toggling. A member flips a paid entitlement, such as `audit_exports`, because the write path checks membership but not role. In a real billing system this lets a member self-upgrade.

## Routes and actors

- `/api/orgs/{org}/settings/plan` and `/api/orgs/{org}/entitlements/{key}` are the canonical paths.
- `/api/accounts/{org}/entitlements/plan` is the alias, the kind of path teams build when they merge account-management and billing code.
- `/api/secure/orgs/{org}/settings/plan` and `/api/secure/orgs/{org}/entitlements/{key}` are the secure variants, meant to enforce admin role.
- `GET /api/orgs/{org}/settings/admin-export` is the admin-only export.
- Two orgs, Atlas (`pro`) and Beacon (`enterprise`), give cross-org tests a real second org.

## Simplified

- There is no payment processor. Plan changes are accepted directly, with no Stripe, billing-platform, or usage-event validation.
- There is no subscription state machine. A successful plan change does not mean the org was downgraded in any business sense.
- There is no proration, refund, or invoice reconciliation.
- Entitlement keys are flat strings such as `audit_exports`. There is no hierarchy or feature-flag service.
- There is no asynchronous billing event log and there are no webhooks.
- Export endpoints return a queued status and produce no artifact.

## CWE and OWASP

- CWE-285, CWE-862, CWE-863
- OWASP API5:2023 (Broken Function Level Authorization)
- OWASP API3:2023 (Broken Object Property Level Authorization) when entitlement toggles leak

## Reviewer questions

- Does the membership check pass while the admin-role check is missing on the plan and entitlement write paths?
- Does the entitlement alias make the same authorization decisions as the canonical route, or is it removed?
- Is the secure route the one production code calls?
- Is the admin-export route reachable only by admins?
- Do entitlement writes go through a billing-event bus that keeps quota and rate-limit enforcement in sync, or does the audit trail live only in application logs?
- Could a member downgrade a paid plan in production in a way that causes proration, refund, or compliance problems?
