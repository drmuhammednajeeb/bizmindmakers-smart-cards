# Phase 30 — Nonce-Based Content Security Policy

**Branch:** `rebuild/clean-foundation`  
**Status:** Per-response CSP nonces implemented for all three browser pages; PostgreSQL CI verification pending.

## Changes
- Generates a fresh cryptographically random nonce for every request.
- Replaces `script-src 'unsafe-inline'` with `script-src 'self' 'nonce-{nonce}'`.
- Adds the request nonce to inline scripts on the public card, customer dashboard, and platform dashboard.
- Keeps `style-src 'unsafe-inline'` temporarily because the current templates still use inline CSS; JavaScript no longer has that exception.
- Adds regression tests that validate nonce/header matching, verify the nonce changes per response, and cover all three pages.

## Verification
CI result is pending. No database schema changes.
