# Phase 30 — Nonce-Based Content Security Policy

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47495896717.

## Changes
- Generates a fresh cryptographically random nonce for every request.
- Replaces `script-src 'unsafe-inline'` with `script-src 'self' 'nonce-{nonce}'`.
- Adds the request nonce to inline scripts on the public card, customer dashboard, and platform dashboard.
- Keeps `style-src 'unsafe-inline'` temporarily because the current templates still use inline CSS; JavaScript no longer has that exception.
- Adds regression tests that validate nonce/header matching, verify the nonce changes per response, and cover all three pages.

## Verification
GitHub Actions run **47495896717** passed on commit `3596a1999709ceb788703690b667405c7385e087` using PostgreSQL 16. All **111 tests** passed (`Ran 111 tests`, `OK`), including nonce/header matching on all three browser pages and per-response nonce rotation. No database schema changes.
