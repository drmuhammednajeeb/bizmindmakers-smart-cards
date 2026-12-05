# Phase 26 — Session CSRF Regression Coverage

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47494491312.

## Changes
- Added a regression test proving account display-name updates reject a missing CSRF token and leave the account unchanged.
- Added a regression test proving password changes reject a missing CSRF token and leave the password unchanged.
- Added a regression test proving logout rejects a missing CSRF token and preserves the authenticated session.
- These tests use Django's CSRF-enforcing API client rather than relying on the default test client's CSRF bypass.

## Verification
GitHub Actions run **47494491312** passed on commit `2e23f11912719127412411d958971bc42d6a6757` using PostgreSQL 16. All **106 tests** passed (`Ran 106 tests`, `OK`).
