# Realism notes: file_sharing

## Pattern

A SaaS workspace usually gates file access with:

- Workspace membership. The actor must belong to the workspace that owns the file.
- Role. Owner, editor, or viewer. A viewer cannot create public share links.
- Share-link state (active, expired, revoked) and link visibility (workspace or public).
- File classification: public, internal, confidential, or restricted.

The app targets stale or revoked share-link access. A link that was revoked or has expired still resolves to file content, because the link route does not check link state.

A second class is BFLA on share-link creation. A viewer can create a public link for a file because the create route checks workspace membership but not role. The viewer can then exfiltrate confidential files through their own public link.

## Routes and actors

- `/api/files/{id}` reads file content. `/api/secure/files/{id}` is the secure variant, meant to enforce classification.
- `/api/workspaces/{id}/documents/{id}` is an alias for document-style access.
- `/api/share-links/{id}` resolves a share link to file content. `/api/secure/share-links/{id}` is the secure variant, meant to enforce link state.
- `POST /api/workspaces/{id}/files/{id}/share-links` creates a link. The secure variant is `/api/secure/workspaces/{id}/files/{id}/share-links`.
- Two workspaces, Northstar (`business`) and Apex (`enterprise`), give cross-workspace tests a real second workspace.

## Simplified

- Files are content strings, not binary blobs. There is no pre-signed URL flow, chunked download, or virus scan.
- Share links are not signed. The link id identifies the link.
- There is no revocation separate from expiry. The app exposes link state, and the test is whether an expired link is still honored.
- There is no classification-based encryption at rest.
- There is no file versioning or download audit trail.

## CWE and OWASP

- CWE-285
- CWE-613 (Insufficient Session Expiration) for stale share links
- OWASP API1:2023 (Broken Object Level Authorization)
- OWASP API5:2023 (Broken Function Level Authorization) for share-link creation by viewers

## Reviewer questions

- Does the share-link route check link state?
- Does the secure route return 410 Gone for expired links and 404 Not Found for revoked links? Is it the route production code calls?
- Can a viewer create a public share link for a confidential file? Does the create route enforce role, not just membership?
- Is classification enforced whichever route is used, and can a confidential file get a public link at all?
- Can an active link be revoked without changing its id?
