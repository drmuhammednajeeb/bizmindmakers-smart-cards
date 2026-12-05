# Phase 02 — Accounts, Organizations, Memberships

**Branch:** `rebuild/clean-foundation`  
**Status:** Foundation implemented; automated CI passed.  
**Scope:** Account identity, tenant organization records, memberships, role model, tenant-scoped organization API.

## Implemented
- Custom Django user model with unique normalized email identity and standard Django password hashing.
- User manager for regular users and platform superusers.
- Organization model with UUID primary key, unique slug, active/inactive state, and timestamps.
- Membership model with OWNER, ADMIN, EDITOR, VIEWER roles.
- Database constraints for one membership per user per organization and valid role values.
- Indexes supporting user membership and organization membership lookups.
- Server-side access helpers that derive tenant access from the authenticated user and active database membership.
- Organization list endpoint returns only active organizations the current user belongs to.
- Organization creation endpoint creates the organization and grants OWNER to the authenticated request user in one database transaction.
- Organization detail endpoint returns 404 for cross-tenant or inactive membership access.
- Django admin registrations for users, organizations, and memberships.

## API routes
- `GET /api/v1/organizations/` — list the authenticated user's active organizations.
- `POST /api/v1/organizations/` — create an organization; the caller becomes OWNER.
- `GET /api/v1/organizations/{uuid}/` — retrieve an organization only through active membership.

All three routes require authentication. Tenant identifiers and roles supplied by clients are not used to grant access.

## Automated verification
GitHub Actions run **47485428481** completed successfully against the implementation commit:
- Django system check: passed.
- Migration consistency check: passed (no model/migration drift).
- PostgreSQL 16 service: initialized and used by CI.
- Automated tests: **9 passed**.

Coverage includes:
- Organization list isolation between two users.
- Cross-tenant detail lookup returns 404.
- Inactive membership denied.
- Inactive organization hidden.
- Duplicate membership rejected by database constraint.
- Organization creation assigns OWNER to the authenticated caller.
- Anonymous organization listing rejected.

Run: https://github.com/drmuhammednajeeb/bizmindmakers-smart-cards/actions/runs/47485428481

## Not yet implemented
- Self-service signup, email verification, password reset, and login/logout UI.
- Tenant member invitation and role-management endpoints.
- Owner/admin/editor/viewer permission matrix for card operations.
- Card models and card-specific tenant isolation.
- Frontend customer dashboard.
- Production database and deployment.

The passing CI result verifies the current backend foundation and these tests only; it is not a production security certification.
