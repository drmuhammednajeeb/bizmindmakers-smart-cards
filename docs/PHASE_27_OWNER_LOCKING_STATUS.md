# Phase 27 — Serialize Organization Owner Changes

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47495248631.

## Finding
The previous implementation locked target membership rows before counting active owners. Concurrent requests targeting different owner rows could contend in inconsistent lock order.

## Changes
- Owner/admin membership role changes and membership deactivation now lock the active organization row first inside the existing database transaction.
- Only after acquiring that organization lock do the endpoints load the actor and target memberships.
- The active-owner count is evaluated while the organization lock is held, serializing competing owner changes for the same tenant.
- This preserves the rule that every active organization must retain at least one active owner.

## Verification
GitHub Actions run **47495248631** passed on commit `9fd6cfcd98cc95fd5a9ac699768ca0001b7f55ae` using PostgreSQL 16. All **108 tests** passed, including the existing owner-role boundary and last-owner protection tests plus the new simultaneous two-owner demotion regression test. No schema migration was required.
