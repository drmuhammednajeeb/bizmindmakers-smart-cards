# Phase 03 — Organization Member Management

**Branch:** `rebuild/clean-foundation`  
**Status:** Implemented; included in the successful PostgreSQL-backed CI run 47486584804.  
**Scope:** Tenant-scoped listing and role/deactivation management for existing memberships.

## Implemented

- Manager-only member directory for an active organization.
- Member records are scoped to the organization in the URL and loaded from the database.
- OWNER and ADMIN can manage memberships, subject to role boundaries.
- OWNER can change roles and deactivate other members.
- ADMIN can change or deactivate EDITOR and VIEWER memberships only.
- ADMIN cannot edit OWNER/ADMIN memberships or promote anyone to OWNER/ADMIN.
- A member cannot change or deactivate their own membership through these endpoints.
- Inactive membership records are not exposed as active targets.
- Cross-tenant membership identifiers return 404.
- Owner demotion/deactivation checks retain at least one active OWNER.
- Membership deactivation is soft (sets `is_active=False`); records are not deleted.

## API routes

- `GET /api/v1/organizations/{organization_id}/members/` — OWNER/ADMIN list active members.
- `PATCH /api/v1/organizations/{organization_id}/members/{membership_id}/` — update a permitted member role.
- `DELETE /api/v1/organizations/{organization_id}/members/{membership_id}/` — deactivate a permitted member.

## Automated tests added

Coverage includes manager-only directory access, OWNER role changes, ADMIN restrictions, member self-change prevention, soft deactivation, editor/viewer restrictions, cross-tenant target isolation, and inactive-target denial.

The member-management tests are included in the 34-test suite that passed in GitHub Actions run 47486584804. This verifies the automated test suite, not a production security certification.

## Not yet implemented

- Invitations and invitation acceptance.
- Email delivery and invitation expiry/revocation.
- Account signup, email verification, login/logout UI, and password reset.
- Full permission matrix for card/profile operations.
- Card data models and card-specific tenant isolation.
