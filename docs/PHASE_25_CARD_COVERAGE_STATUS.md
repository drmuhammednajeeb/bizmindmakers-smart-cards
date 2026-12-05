# Phase 25 — Card API and Export Coverage Improvements

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47511380872 on PostgreSQL 16.

## Tests added
- Owner creates a card link; response and audit event are verified.
- Owner disables a card link; soft-disable state and audit event are verified.
- Dashboard API creates a missing default theme on read.
- Owner updates theme preset/colors; returned values and audit event are verified.
- Public card API returns a null theme safely when no theme record exists.
- vCard line folding is checked against the 75-octet limit using Arabic UTF-8 text.

## Quality objective
Increase coverage in `apps/cards/views.py` and the public serializer while preserving the 90% application coverage floor. No production behavior or schema is changed in this phase.

## Verification
All **119 tests passed** (`Ran 119 tests`, `OK`). Application-code coverage increased from **92% to 94%** (1,260 statements; 71 missed), exceeding the enforced 90% minimum. CodeQL also passed on the same commit.
