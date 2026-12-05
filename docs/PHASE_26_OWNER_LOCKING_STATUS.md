# Phase 26 — Serialize Organization Owner Changes

**Branch:** `rebuild/clean-foundation`  
**Status:** Organization-row locking added to owner role changes and membership deactivation; PostgreSQL CI verification pending.

## Finding
The previous implementation locked target membership rows before counting active owners. Concurrent requests targeting different owner rows could contend in inconsistent lock order. The invariant should be serialized at the organization boundary.

## Changes
- Owner/admin membership role changes and membership deactivation now lock the active organization row first inside the existing database transaction.
- Only after acquiring that organization lock do the endpoints load the actor and target memberships.
- The active-owner count is evaluated while the organization lock is held, serializing competing owner changes for the same tenant.
- This preserves the rule that every active organization must retain at least one active owner.

## Verification
CI result is pending. No schema migration or public API contract change.
