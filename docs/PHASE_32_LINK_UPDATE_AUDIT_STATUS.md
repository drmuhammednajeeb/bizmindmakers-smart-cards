# Phase 32 — Audit Card-Link Updates

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47496696539.

## Changes
- Successful card-link PATCH requests now create a `card.link_updated` audit event.
- The event records the organization, card-link target, card ID, and updated field names.
- It intentionally does not copy the link URL or other potentially sensitive values into audit metadata.
- Added an API regression test that updates a link and verifies the audit record.

## Verification
GitHub Actions run **47496696539** passed on commit `1f278df8050060451f9493f92f9b45be50dae859` using PostgreSQL 16. All **113 tests** passed (`Ran 113 tests`, `OK`), including the card-link update audit assertion. No schema migration required.
