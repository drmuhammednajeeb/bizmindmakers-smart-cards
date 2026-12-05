# Phase 22 — Account Display Name Settings

**Branch:** `rebuild/clean-foundation`  
**Status:** Authenticated profile update API, dashboard form, and tests committed; PostgreSQL CI verification pending.

## Changes
- Added authenticated `PATCH /api/v1/auth/me/` to update the account display name only.
- Email address and verification status remain read-only in this endpoint.
- Empty display names are allowed because the account model supports a blank display name.
- Changes are CSRF-protected and written to the global audit log.
- Added a profile form to the customer dashboard and updates the visible account header after save.

## Verification
Tests cover authenticated updates and anonymous denial. CI result is pending.
