# Phase 27 — Account Manager Validation

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47512017956 on PostgreSQL 16; CodeQL run 47512017960 also passed.

## Changes
- User creation now normalizes and trims the email before checking whether it is empty.
- Whitespace-only email values are rejected by the model manager rather than reaching persistence.
- Added tests for email normalization, empty/whitespace rejection, superuser staff-flag validation, and superuser-flag validation.
- Tests also exercise the account's email-verification property and string representation.

## Verification
All **129 tests passed** (`Ran 129 tests`, `OK`). Application-code coverage remains **95%** (1,260 statements; 57 missed), above the enforced 90% minimum. Email normalization and manager validation are now explicitly tested.
