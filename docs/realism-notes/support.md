# Realism notes: support

## Pattern

A SaaS support platform usually gates ticket access with:

- Organization membership. The actor must belong to the org that owns the ticket.
- Role. An admin can reassign across the org, an agent can update status, and a viewer can only read.
- Assignment. Some systems limit status updates to the assigned agent.
- A route-specific check on cross-org reassignment.

The app targets BFLA on the reassignment path. A non-admin agent reassigns tickets through the non-secure route, because it checks org membership but not admin role. Real systems often expose this through a `cases/{id}/owner` alias route that was added later and inherited only the membership check.

A second class is BFLA on invite creation. An agent creates an admin invite through the non-secure invite route. The agent can then raise a future user to admin without the admin approval flow.

## Routes and actors

- `/api/tickets/{id}` reads a ticket. `/api/secure/tickets/{id}` is the secure variant, meant to enforce stricter checks.
- `/api/cases/{id}` is an alias for case-style access.
- `PATCH /api/orgs/{org}/tickets/{id}/status` updates status.
- `PATCH /api/orgs/{org}/tickets/{id}/assignee` reassigns a ticket. The secure variant, `/api/secure/orgs/{org}/tickets/{id}/assignee`, is meant to require admin. The alias is `/api/orgs/{org}/cases/{id}/owner`.
- `POST /api/orgs/{org}/invites` creates an invite. The secure variant, `/api/secure/orgs/{org}/invites`, is meant to require admin.
- Two orgs, Acme (`business`) and Orbit (`enterprise`), give cross-org tests a real second org.

## Simplified

- Tickets are simple dicts. There is no thread, comment, attachment, or SLA timer.
- Status updates do not need assignment. An agent can update any Acme ticket whether or not they are the assignee.
- There is no invite acceptance flow. Invites are records.
- The reassignment check works at org-membership level only. Nothing checks that the new assignee is in the same org.
- There is no support-manager role apart from admin. In real systems a support manager can reassign within the org but not across orgs.

## CWE and OWASP

- CWE-285, CWE-862
- OWASP API5:2023 (Broken Function Level Authorization)
- OWASP API1:2023 (Broken Object Level Authorization) for cross-org ticket reads

## Reviewer questions

- Can an agent reassign tickets through the non-secure route, and is that known product behavior? Does reassignment need admin?
- Can an agent create an admin invite, and is that limited to admin in production? Are agent-created invites tagged for admin review?
- Does the `cases/{id}/owner` alias re-validate admin role, or is it removed?
- Are status updates limited to the assigned agent, whichever route is used?
- Is support manager a distinct identity boundary, not a flag on the admin role?
