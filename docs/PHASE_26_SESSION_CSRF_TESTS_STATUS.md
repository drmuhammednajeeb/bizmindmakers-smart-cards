# Phase 26 — Session CSRF Regression Coverage

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47495248631.

## Changes
- Added a regression test proving account display-name updates reject a missing CSRF token and leave the account unchanged.
- Added a regression test proving password changes reject a missing CSRF token and leave the password unchanged.
- Added a regression test proving logout rejects a missing CSRF token and preserves the authenticated session.
- These tests use Django's CSRF-enforcing API client rather than relying on the default test client's CSRF bypass.

## Verification
GitHub Actions run **47495248631** passed on commit `9fd6cfcd98cc95fd5a9ac699768ca0001b7f55ae` using PostgreSQL 16. All **108 tests** passed (`Ran 108 tests`, `OK`).
