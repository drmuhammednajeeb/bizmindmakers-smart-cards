# Phase 13 — Platform Staff Account Safeguards

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47490747692.

## Changes
- Platform staff account deactivation is now transaction-protected.
- Active staff rows are locked in a stable order before deactivation checks.
- A staff member cannot deactivate their own account.
- The platform cannot deactivate its final active staff account.
- The platform cannot deactivate its final active superuser, even if another staff account remains.
- Existing audit logging remains active for successful status changes.

## Verification
GitHub Actions run **47490747692** passed on commit `4533b2ad78c2b5007116d59ed620dcb6f93a08b8` using PostgreSQL 16. All **89 tests** passed (`Ran 89 tests`, `OK`), including self-deactivation denial, preservation of at least one active staff account, and preservation of at least one active superuser.
