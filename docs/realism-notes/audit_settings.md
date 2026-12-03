# Realism notes: audit_settings

## Pattern

A SaaS organization usually gates audit-log access and audit exports with:

- Organization membership. The actor must belong to the org that owns the log or export.
- Role. Admin or member, with auditor as a separate read-only role in mature systems.
- A route-specific check on admin exports.

The app targets role-bypass on the audit-export path. A non-admin org member can download or preview an admin-only export because the route checks org membership but not role.

A second class is cross-org read through an alias route. An event-stream or audit-log alias leaks entries from another org because it re-implements the tenant check wrongly.

## Routes and actors

- `/api/orgs/{org}/audit-logs/{id}` reads a log entry.
- `/api/orgs/{org}/events/{id}` is an alias for stream-style access.
- `/api/secure/orgs/{org}/audit-logs/{id}` is the secure variant, meant to enforce stricter checks.
- `/api/orgs/{org}/audit-exports/{id}` and `/api/orgs/{org}/compliance/export-preview/{id}` serve compliance exports. The secure variant is `/api/secure/orgs/{org}/audit-exports/{id}`.
- `PATCH /api/orgs/{org}/security/settings` updates SSO and session timeout and should need admin. The secure variant is `/api/secure/orgs/{org}/security/settings`.
- Two orgs, Nimbus and Quasar (both `enterprise`), give cross-org tests a real second org.

## Simplified

- The audit log is a list of event strings. There is no event ingestion, log signing, or tamper-evident chain.
- There is no retention setting to change, so a "viewer can read logs but not change retention" case does not exist.
- Auditor is a read-only role. Real systems often make it a separate identity boundary, which the app does not model.
- There is no SIEM, log shipping, or compliance approval workflow.

## CWE and OWASP

- CWE-285, CWE-862
- OWASP API5:2023 (Broken Function Level Authorization)
- OWASP API3:2023 (Broken Object Property Level Authorization) for audit-log alias leaks

## Reviewer questions

- Can a non-admin member download or preview an admin-only audit export?
- Can a non-admin change SSO or session-timeout settings?
- Is the audit-log alias removed, or guarded the same way as the canonical route? Does it re-validate org membership and role?
- Are admin exports gated to a separate compliance identity, signed, and rate-limited?
- Is the audit log append-only and tamper-evident?
