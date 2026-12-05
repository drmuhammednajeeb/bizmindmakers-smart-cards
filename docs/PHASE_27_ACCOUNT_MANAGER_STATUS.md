# Phase 27 — Account Manager Validation

**Branch:** `rebuild/clean-foundation`  
**Status:** Manager validation and tests committed; PostgreSQL CI verification pending.

## Changes
- User creation now normalizes and trims the email before checking whether it is empty.
- Whitespace-only email values are rejected by the model manager rather than reaching persistence.
- Added tests for email normalization, empty/whitespace rejection, superuser staff-flag validation, and superuser-flag validation.
- Tests also exercise the account's email-verification property and string representation.

## Verification
CI result and updated coverage are pending.
