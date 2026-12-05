# Phase 10 — Analytics and Audit Trail

**Branch:** `rebuild/clean-foundation`  
**Status:** API and dashboards implemented and verified by GitHub Actions run 47489576119.

## Implemented
- Privacy-minimal daily aggregate metrics per card: page views, QR endpoint requests, and vCard downloads.
- No raw IP address, user agent, or visitor identity is stored.
- Public page, QR, and vCard endpoints increment the corresponding daily metric.
- Organization analytics endpoint reports the last 30 days and scopes all card rows to the authenticated user's active organization membership.
- Organization audit log is restricted to OWNER and ADMIN roles.
- Central platform audit log is staff-only.
- Audit events cover organization creation, member role changes/deactivation, card create/update/status/archive, link create/disable, theme updates, and platform user/organization/card status changes.
- Audit metadata stores action context only; it does not store passwords, tokens, or contact field values.

## API routes
- `GET /api/v1/cards/organizations/{organization_id}/analytics/`
- `GET /api/v1/cards/organizations/{organization_id}/audit/`
- `GET /api/v1/platform/audit/`

## Verification
GitHub Actions run **47489576119** completed successfully on commit `b36175e905fbce449e25f1d5a8af7dbc9fe82fcc`. PostgreSQL 16-backed CI passed compilation, Django checks, migration consistency, and all **76 tests** (`Ran 76 tests`, `OK`). PostgreSQL-backed tests cover daily metric increments, organization-scoped analytics, cross-tenant denial, role-gated audit access, and audit event creation. The customer dashboard and central platform dashboard display analytics/audit data. This is automated verification, not a production analytics accuracy audit.
