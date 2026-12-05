# Phase 29 — Concurrent Owner-Change Regression Test

**Branch:** `rebuild/clean-foundation`  
**Status:** PostgreSQL concurrency regression test committed; CI verification pending.

## Test
- Uses two active organization owners and two simultaneous API requests, each attempting to demote the other owner.
- Uses separate Django database connections and a synchronization barrier to create a real concurrent request race.
- Requires exactly one request to succeed and verifies that one active owner remains.
- Runs only on database engines that support `SELECT FOR UPDATE`; the CI PostgreSQL 16 service supports this feature.

## Verification
CI result is pending. This test exercises the organization-row lock added in Phase 27.
