# Phase 13 — Platform Staff Account Safeguards

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation and tests committed; PostgreSQL CI verification pending.

## Changes
- Platform staff account deactivation is now transaction-protected.
- Active staff rows are locked in a stable order before deactivation checks.
- A staff member cannot deactivate their own account.
- The platform cannot deactivate its final active staff account.
- The platform cannot deactivate its final active superuser, even if another staff account remains.
- Existing audit logging remains active for successful status changes.

## Verification
Tests cover self-deactivation denial, preservation of at least one active staff account, and preservation of at least one active superuser. CI result is pending.
