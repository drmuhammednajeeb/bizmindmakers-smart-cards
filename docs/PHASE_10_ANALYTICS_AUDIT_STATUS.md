# Phase 10 — Analytics and Audit Trail

**Branch:** `rebuild/clean-foundation`  
**Status:** API and dashboards implemented; CI run 47489407649 passed on the dashboard integration commit. Organization and membership audit coverage is being extended in the current commit.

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
GitHub Actions run **47489407649** passed on commit `7c02038601779295d3c7aaf188d08a55a436aa3d` with all **74 tests**. The current commit adds organization creation and membership-change audit coverage; its CI run is pending. PostgreSQL-backed tests cover daily metric increments, organization-scoped analytics, cross-tenant denial, role-gated audit access, and audit event creation. The customer dashboard and central platform dashboard display analytics/audit data. This is automated verification, not a production analytics accuracy audit.
