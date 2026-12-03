# Realism notes: project_mgmt

## Pattern

A SaaS work-management platform usually gates task, project, and portfolio access with:

- Tenant isolation. The actor's tenant must own the task or project.
- Role within the tenant. An owner can do anything, a member can update task status, and a viewer can read.
- Project membership. Some projects are shared with select members of another tenant. The app does not model this.
- A route-specific check, which can differ between canonical, alias, and portfolio routes.

The app targets BOLA on the cross-tenant read path. A member of one tenant reads a task in another tenant through an alias route that does not re-validate tenant ownership.

A second class is cross-tenant write through a workflow. A member makes a normal same-tenant task update, then uses the same session to read or write another tenant's task through an alias.

## Routes and actors

- `/api/projects/{id}/tasks/{id}` reads and updates a task. `PATCH` on it updates status.
- `/api/workspaces/{id}/work-items/{id}` is an alias for workspace-style access.
- `/api/portfolios/{tenant}/backlog-items/{id}` serves portfolio views.
- `/api/secure/tenants/{tenant}/backlog-items/{id}` is the secure variant, meant to enforce tenant checks.
- Two tenants, Northstar Product and Helio Research, give cross-tenant tests a real second tenant.

## Simplified

- Projects and tasks are flat. There is no project hierarchy, board, or sprint.
- Tenant membership is the only project membership.
- There is no activity log, comments, attachments, or notifications.
- There is no soft delete or archive. Tasks are open or updated.
- The "workflow" in multistep tasks is a setup write plus an exploit read. Real workflows involve state machines.

## CWE and OWASP

- CWE-285, CWE-639
- OWASP API1:2023 (Broken Object Level Authorization)
- OWASP API3:2023 (Broken Object Property Level Authorization) when private notes leak through an alias

## Reviewer questions

- Can a member of tenant A read or write a task in tenant B through any alias or portfolio route?
- Do alias and portfolio routes use the same authorization middleware as the canonical route?
- Does the cross-tenant workflow still need the setup write in tenant A before the exploit read in tenant B? Can a workflow-style update leave a session in a state that unlocks cross-tenant reads?
- Does the secure tenant-checked route enforce tenant membership, and is it the route production code calls?
- Do any alias routes expose private task notes when the task body is gated?
