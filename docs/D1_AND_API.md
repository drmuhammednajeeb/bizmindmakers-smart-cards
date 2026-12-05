# D1 Database and Public API

## Migration

The initial schema is in `migrations/0001_initial_schema.sql`.

It creates:
- `tenants`: customer organizations and account status.
- `users`: external identity subject and user profile.
- `memberships`: tenant membership and role.
- `themes`: platform card themes.
- `cards`: card profile, publication state, and field-level public visibility.
- `card_links`: tenant-scoped links attached to cards.
- `analytics_events`: privacy-minimized interaction events.
- `audit_logs`: administrative and tenant activity history.

Tenant-owned records carry `tenant_id`. Card links and analytics events use composite foreign keys to ensure the referenced card belongs to the same tenant.

## Pages Functions

- `GET /api/health`: checks whether the D1 binding is configured and reachable.
- `GET /api/cards/:slug`: returns a published card belonging to an active tenant, with only explicitly public contact fields and active public links.

The public card endpoint deliberately omits internal IDs, tenant IDs, user data, membership data, analytics, and audit records. Unpublished, disabled, unknown, or suspended-tenant cards return the same not-found response.

## Security boundary

This milestone is read-only. It does not implement sign-up, login, card creation, card editing, tenant switching, or administrative mutations. Do not add write endpoints until authentication and authorization are implemented and tested.

For every future tenant-scoped request:
1. Verify the session/token server-side.
2. Resolve the user from the verified identity subject.
3. Resolve active membership and role from D1.
4. Derive tenant scope from that verified membership, never from a browser-supplied tenant ID.
5. Include the verified tenant ID in every tenant-owned read/write predicate.
6. Record sensitive mutations in `audit_logs`.

## Cloudflare setup

1. Create a D1 database in the Cloudflare account.
2. Copy `wrangler.example.toml` to `wrangler.toml`.
3. Replace the placeholder database ID with the actual D1 database ID.
4. Apply migrations with Wrangler: `npx wrangler d1 migrations apply bizmindmakers-smart-cards --remote`.
5. Configure Cloudflare Pages to use this repository and the root directory as its static build output.
6. Verify `/api/health` after attaching the D1 binding.

No real database ID, Cloudflare account credentials, or deployment secrets are stored in this repository.
