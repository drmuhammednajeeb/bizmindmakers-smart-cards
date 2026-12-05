# Phase 31 — CSP Nonce Encoding and Django Admin Coverage

**Branch:** `rebuild/clean-foundation`  
**Status:** Standard Base64 nonce generation and Django Admin CSP regression coverage committed; CI verification pending.

## Changes
- Generate CSP nonces using standard Base64 encoding rather than URL-safe Base64.
- Extend CSP tests to check nonce syntax and ensure same-origin external scripts do not unnecessarily require a nonce.
- Add a regression test for the built-in Django Admin page so any inline scripts must satisfy the nonce policy.
- Preserve the existing nonce policy on the public card, customer dashboard, and platform dashboard.

## Verification
CI result is pending. No database schema changes.
