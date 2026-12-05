# Phase 27 — Serialize Organization Owner Changes

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47494491312.

## Finding
The previous implementation locked target membership rows before counting active owners. Concurrent requests targeting different owner rows could contend in inconsistent lock order.

## Changes
- Owner/admin membership role changes and membership deactivation now lock the active organization row first inside the existing database transaction.
- Only after acquiring that organization lock do the endpoints load the actor and target memberships.
- The active-owner count is evaluated while the organization lock is held, serializing competing owner changes for the same tenant.
- This preserves the rule that every active organization must retain at least one active owner.

## Verification
GitHub Actions run **47494491312** passed on commit `2e23f11912719127412411d958971bc42d6a6757` using PostgreSQL 16. All **106 tests** passed, including the existing owner-role boundary and last-owner protection tests. No schema migration was required.
