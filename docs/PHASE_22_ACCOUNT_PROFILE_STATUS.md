# Phase 22 — Account Display Name Settings

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47493329855.

## Changes
- Added authenticated `PATCH /api/v1/auth/me/` to update the account display name only.
- Email address and verification status remain read-only in this endpoint.
- Empty display names are allowed because the account model supports a blank display name.
- Changes are CSRF-protected and written to the global audit log.
- Added a profile form to the customer dashboard and updates the visible account header after save.

## Verification
GitHub Actions run **47493329855** passed on commit `ea9de97d505ee595dba7fc8b42c284a85f2de80c` using PostgreSQL 16. All **102 tests** passed (`Ran 102 tests`, `OK`), including authenticated profile updates and anonymous denial.
