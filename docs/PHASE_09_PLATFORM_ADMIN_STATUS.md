# Phase 09 — Platform Administration

**Branch:** `rebuild/clean-foundation`  
**Status:** Implemented and verified by GitHub Actions run 47488664462.

## Implemented
- Staff-only central dashboard at `/platform/`; non-staff users are redirected to the Django admin login.
- Staff-only API endpoints for platform overview, organizations, users, and cards.
- Overview counts total/active/verified users, total/active organizations, total cards, and published cards.
- Lists are bounded to the latest 100 records per resource.
- Staff can activate/deactivate organizations and users, and change card publication state.
- Prevents self-deactivation and prevents deactivation of the last active superuser.
- No hard-delete controls are provided; organization deactivation immediately hides its public cards.

## Security boundary
Every API endpoint uses DRF `IsAdminUser`; the dashboard UI is not treated as an authorization boundary. All mutations require session authentication and CSRF protection. Tenant-level customer APIs remain separately scoped.

## Verification
GitHub Actions run **47488664462** completed successfully on commit `d6c2373f4c883c326b53d060ad9fc77e9d865d03`. PostgreSQL 16-backed CI passed compilation, Django system checks, migration consistency, and all **67 tests** (`Ran 67 tests`, `OK`). Tests cover anonymous/non-staff denial, staff access, organization suspension effects, user suspension safeguards, card status changes, and staff-only page access. This is automated verification, not a production security audit.
