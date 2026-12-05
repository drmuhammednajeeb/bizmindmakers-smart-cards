# Phase 29 — Concurrent Owner-Change Regression Test

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47495248631.

## Test
- Uses two active organization owners and two simultaneous API requests, each attempting to demote the other owner.
- Uses separate Django database connections and a synchronization barrier to create a real concurrent request race.
- Requires exactly one request to succeed and verifies that one active owner remains.
- Runs only on database engines that support `SELECT FOR UPDATE`; the CI PostgreSQL 16 service supports this feature.

## Verification
GitHub Actions run **47495248631** passed on commit `9fd6cfcd98cc95fd5a9ac699768ca0001b7f55ae` using PostgreSQL 16. All **108 tests** passed (`Ran 108 tests`, `OK`), including the concurrent owner-demotion test.
