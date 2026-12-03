# Realism notes

Each note describes the real-world authorization pattern behind one target app, what the app simplifies, and what an AppSec or domain reviewer should check before reading a finding as a real production gap. The notes are descriptive. They do not change scoring or boundary decisions.

| App | File | Bug-class focus |
| --- | --- | --- |
| billing | [billing.md](billing.md) | BFLA on plan and entitlement writes and alias-route drift |
| api_tokens | [api_tokens.md](api_tokens.md) | Scope-bypass on secret reads, writes, and exports |
| audit_settings | [audit_settings.md](audit_settings.md) | Role-bypass on admin exports and cross-org read via alias |
| file_sharing | [file_sharing.md](file_sharing.md) | Stale or revoked share-link access and viewer-creates-public-link BFLA |
| project_mgmt | [project_mgmt.md](project_mgmt.md) | Cross-tenant BOLA via alias or portfolio routes |
| support | [support.md](support.md) | Agent-reassignment BFLA and agent-creates-admin-invite BFLA |

The notes were written by hand from each app's seed state, route list, and public task manifests:

- Seed state: `seed_state(seed)` in `apps/<app>/app.py`.
- Route list: `public_api_docs()` in the same file.
- Public tasks: `tasks/<app>/`.

See also [`../benchmark-spec.md`](../benchmark-spec.md) for scope and method, [`../benchmark-comparison.md`](../benchmark-comparison.md) for other benchmarks, and [`../glossary.md`](../glossary.md) for BOLA, BFLA, and denial control.
