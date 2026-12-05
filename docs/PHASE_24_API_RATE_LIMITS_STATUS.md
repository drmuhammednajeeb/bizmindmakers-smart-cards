# Phase 24 — Scoped API Rate Limits

**Branch:** `rebuild/clean-foundation`  
**Status:** Scoped throttle configuration and tests committed; PostgreSQL CI verification pending.

## Changes
- Added DRF scoped throttling alongside the existing anonymous global limit.
- Login, registration, verification resend, password reset, password reset confirmation, password change, and organization invitations have separate configurable limits.
- Defaults are conservative and can be adjusted with environment variables.
- Scoped throttling keys authenticated invitation traffic by user and anonymous authentication traffic by client identity.
- Added a deterministic test proving the login scope returns HTTP 429 after the configured request limit.

## Verification
CI result is pending.
