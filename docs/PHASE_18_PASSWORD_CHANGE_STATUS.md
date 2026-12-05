# Phase 18 — Authenticated Password Change

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47492052223.

## Changes
- Added an authenticated password-change endpoint requiring the current password.
- New passwords pass Django's configured password validators and minimum length.
- Current-password mismatch is rejected without modifying the account.
- The active session is rotated with Django's `update_session_auth_hash`, so the user remains signed in after a successful change.
- Added a password-change form to the customer dashboard.
- CSRF protection remains enabled for the state-changing request.

## API
- `POST /api/v1/auth/password-change/`

## Verification
GitHub Actions run **47492052223** passed on commit `ba4ad94cc0728a7bddb7539b3af2bbeaecafd3ca` using PostgreSQL 16. All **94 tests** passed (`Ran 94 tests`, `OK`), including successful change, incorrect current password, authentication requirement, and session continuity.
