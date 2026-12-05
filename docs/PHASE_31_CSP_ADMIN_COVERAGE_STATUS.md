# Phase 31 — CSP Nonce Encoding and Django Admin Coverage

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47496297792.

## Changes
- Generate CSP nonces using standard Base64 encoding rather than URL-safe Base64.
- Extend CSP tests to check nonce syntax and ensure same-origin external scripts do not unnecessarily require a nonce.
- Add a regression test for the built-in Django Admin page so any inline scripts must satisfy the nonce policy.
- Preserve the existing nonce policy on the public card, customer dashboard, and platform dashboard.

## Verification
GitHub Actions run **47496297792** passed on commit `eeab47d1dc68f3a31ea0d8d0fafedf0636f6d333` using PostgreSQL 16. All **112 tests** passed (`Ran 112 tests`, `OK`), including the Django Admin page CSP regression test. No database schema changes.
