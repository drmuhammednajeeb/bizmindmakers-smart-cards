# Phase 24 — Session CSRF Regression Coverage (renumbered)

**Branch:** `rebuild/clean-foundation`  
**Status:** Three authenticated-session CSRF regression tests added; PostgreSQL CI verification pending.

## Changes
- Added a regression test proving account display-name updates reject a missing CSRF token and leave the account unchanged.
- Added a regression test proving password changes reject a missing CSRF token and leave the password unchanged.
- Added a regression test proving logout rejects a missing CSRF token and preserves the authenticated session.
- These tests use Django's CSRF-enforcing API client rather than relying on the default test client's CSRF bypass.

## Verification
CI result is pending. No application behavior or database schema was changed; this phase strengthens security regression coverage.


**Documentation note:** This work is tracked as Phase 25 to keep the API rate-limit implementation as Phase 24. See `docs/PHASE_25_SESSION_CSRF_TESTS_STATUS.md` for the verified result.
