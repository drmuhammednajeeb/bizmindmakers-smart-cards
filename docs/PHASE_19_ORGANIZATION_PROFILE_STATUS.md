# Phase 19 — Organization Profile Settings

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47492344448.

## Changes
- Added owner-only organization name updates through the existing organization detail endpoint.
- Admins, Editors, and Viewers cannot rename the organization.
- Cross-tenant updates return 404.
- Blank names are rejected; the organization slug remains unchanged.
- Successful changes create an organization audit event.
- Added an owner-only organization settings form in the customer dashboard; other roles do not see it.

## API
- `PATCH /api/v1/organizations/{organization_id}/` with `{"name":"New organization name"}`

## Verification
GitHub Actions run **47492344448** passed on commit `0a2f1ebcc04c51b6df67673c0e7e9b7105ac9f35` using PostgreSQL 16. All **98 tests** passed (`Ran 98 tests`, `OK`), including owner success, lower-role denial, cross-tenant denial, and blank-name validation.
