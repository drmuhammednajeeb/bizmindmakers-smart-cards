# Phase 33 — Audit Password Security Events

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47496863930.

## Changes
- Successful authenticated password changes now create a `user.password_changed` audit event.
- Successful password-reset confirmations now create a `user.password_reset` audit event.
- Audit metadata does not contain passwords, tokens, or other secrets.
- Existing tests now verify both audit events are written.

## Verification
GitHub Actions run **47496863930** passed on commit `3285c8b8fd6b7c0a51792d28fd721965449ef6ec` using PostgreSQL 16. All **113 tests** passed (`Ran 113 tests`, `OK`), including assertions for both password security audit events. No database schema change.
