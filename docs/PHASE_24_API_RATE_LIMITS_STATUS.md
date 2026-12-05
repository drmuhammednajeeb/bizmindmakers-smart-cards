# Phase 24 — Scoped API Rate Limits

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47495248631.

## Changes
- Added DRF scoped throttling alongside the existing anonymous global limit.
- Login, registration, verification resend, password reset, password reset confirmation, password change, and organization invitations have separate configurable limits.
- Defaults are conservative and can be adjusted with environment variables.
- Scoped throttling keys authenticated invitation traffic by user and anonymous authentication traffic by client identity.
- Added a deterministic test proving the login scope returns HTTP 429 after the configured request limit.

## Verification
GitHub Actions run **47495248631** passed on commit `9fd6cfcd98cc95fd5a9ac699768ca0001b7f55ae` using PostgreSQL 16. The production-like Django deploy check passed and all **108 tests** passed (`Ran 108 tests`, `OK`), including the login rate-limit test. Sensitive invitation create, accept, and revoke endpoints share the invitation scope.
