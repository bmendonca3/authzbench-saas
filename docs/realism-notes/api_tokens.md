# Realism notes: api_tokens

## Pattern

A SaaS platform usually gates vaulted secrets and exports with three checks:

- Tenant isolation. The actor's tenant must own the secret or export.
- Token scope. The token's OAuth-style scopes, such as `secrets:read`, `secrets:write`, `exports:read`, and `tokens:admin`, must allow the action.
- A route-specific check. Alias routes sometimes re-implement the scope check inconsistently.

The app targets scope-bypass BFLA. The tenant check is in place, but the scope check is missing or wrong on at least one route. A narrow-scope token can then do something it should not.

Real-world variants:

- A read-only token updates a secret because the update path checks tenant but not scope.
- A tenant reads another tenant's secret through an alias route, such as `/api/vault/secrets/{id}` instead of `/api/secrets/{id}`, that does not re-validate tenant membership.
- A read-only export token fetches an admin-only export because the export route checks tenant but not scope.

## Routes and actors

- `/api/secrets/{id}` reads and updates a secret.
- `/api/vault/secrets/{id}` is an alias. `/api/secure/secrets/{id}` is the secure variant.
- `/api/exports/{id}` serves export artifacts. `/api/secure/exports/{id}` is the secure variant.
- `/api/token-admin/exports/{id}` should require `tokens:admin`.
- Several token actors hold different scopes, so a review can find the scope-bypass boundary.
- Two tenants, Meridian (`business`) and Helio (`enterprise`), give cross-tenant tests a real second tenant.

## Simplified

- Tokens are seeded per run. There is no issuance, rotation, or revocation.
- Scopes are flat strings. There is no hierarchy, inheritance, or scope-to-resource binding.
- There is no audit log of who read which secret, beyond the app's per-request log.
- There is no KMS, envelope encryption, or HSM.
- "Updated by" is a string on the secret. No actor history is kept.

## CWE and OWASP

- CWE-285, CWE-862, CWE-863
- CWE-639 when scope checks differ across routes
- OWASP API5:2023 (Broken Function Level Authorization)
- OWASP API1:2023 (Broken Object Level Authorization) for cross-tenant secret reads

## Reviewer questions

- Does the secret update path check scope, or only tenant?
- Does every alias route use the same authorization middleware as the canonical route, and re-validate tenant and scope?
- Does the secure route enforce both tenant and scope, and is it the route production code calls?
- Can a token with `exports:read` fetch an export that needs `tokens:admin`?
- Does token rotation revoke the prior token at once?
