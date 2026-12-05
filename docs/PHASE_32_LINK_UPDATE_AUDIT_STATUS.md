# Phase 32 — Audit Card-Link Updates

**Branch:** `rebuild/clean-foundation`  
**Status:** Card-link update audit event and regression test committed; PostgreSQL CI verification pending.

## Changes
- Successful card-link PATCH requests now create a `card.link_updated` audit event.
- The event records the organization, card-link target, card ID, and updated field names.
- It intentionally does not copy the link URL or other potentially sensitive values into audit metadata.
- Added an API regression test that updates a link and verifies the audit record.

## Verification
CI result is pending. No schema migration required.
