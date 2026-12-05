# Phase 09 — Platform Administration

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation committed; PostgreSQL CI verification pending.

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
Automated tests cover anonymous/non-staff denial, staff access, organization suspension effects, user suspension safeguards, card status changes, and staff-only page access. CI must pass before this phase is marked verified.
