# Phase 08 — Customer Dashboard

**Branch:** `rebuild/clean-foundation`  
**Status:** Implemented and verified by GitHub Actions run 47488412957.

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
GitHub Actions run **47488412957** completed successfully on commit `8890f97815a57d3bb97a9f9f4e2dd92efdb8e0bf`. PostgreSQL 16-backed CI passed Python compilation, Django checks, migration consistency, and all **60 tests** (`Ran 60 tests`, `OK`). Dashboard tests cover route availability and CSRF cookie issuance; API tests cover tenant and role enforcement. This is automated backend verification; no full manual browser QA has been performed.
