# Phase 08 — Customer Dashboard

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation committed; PostgreSQL CI verification pending.

## Implemented
- Same-origin workspace at `/dashboard/` with CSRF cookie initialization.
- Registration and session login/logout through existing CSRF-protected APIs.
- Lists only organizations available to the authenticated user and supports organization creation.
- Loads cards within the selected organization only.
- Creates and edits card profiles and privacy controls.
- Publishes, pauses, and archives cards.
- Adds social links and updates validated theme presets and colors.
- Uses same-origin API requests and the backend remains authoritative for tenant and role authorization.

## Boundaries
- Registration requires email verification; production email delivery still needs configuration.
- Password reset and member invitation UI are not part of this dashboard milestone.
- Profile photos are HTTPS image URLs, not uploaded files.
- Browser/device QA and accessibility review remain outstanding.

## Verification
CI tests cover route availability and CSRF cookie issuance. Existing API tests cover tenant and role enforcement. Mark verified only after CI passes.
