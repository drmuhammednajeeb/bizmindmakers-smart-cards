# Phase 21 — Django Admin Data Integrity Hardening

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47493091168.

## Changes
- Organization and membership records are read-only in Django Admin; creation and changes remain on the audited tenant APIs.
- Membership inline no longer permits direct role edits or removal.
- Invitations are read-only and cannot be manually created or deleted from Admin.
- Cards, links, themes, and daily metrics are read-only in Admin; card lifecycle and customer-facing changes use the application APIs.
- The custom User admin remains restricted to Django staff/superusers for account operations.
- Added tests to verify add/delete restrictions and read-only membership inline behavior.

## Verification
GitHub Actions run **47493091168** passed on commit `501b924f04bd44a55a974ed77918525bd151c239` using PostgreSQL 16. All **100 tests** passed (`Ran 100 tests`, `OK`), including checks for denied direct creation/deletion and read-only membership inline behavior. This change does not alter database schema or production data.
