# Phase 18 — Authenticated Password Change

**Branch:** `rebuild/clean-foundation`  
**Status:** API, dashboard form, and tests committed; PostgreSQL CI verification pending.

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
Tests cover successful change, incorrect current password, authentication requirement, and session continuity. CI result is pending.
