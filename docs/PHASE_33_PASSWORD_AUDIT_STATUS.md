# Phase 33 — Audit Password Security Events

**Branch:** `rebuild/clean-foundation`  
**Status:** Password-change and password-reset audit events added; PostgreSQL CI verification pending.

## Changes
- Successful authenticated password changes now create a `user.password_changed` audit event.
- Successful password-reset confirmations now create a `user.password_reset` audit event.
- Audit metadata does not contain passwords, tokens, or other secrets.
- Existing tests now verify both audit events are written.

## Verification
CI result is pending. No database schema change.
