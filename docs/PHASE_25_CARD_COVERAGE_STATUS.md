# Phase 25 — Card API and Export Coverage Improvements

**Branch:** `rebuild/clean-foundation`  
**Status:** Targeted tests committed; PostgreSQL CI and updated coverage report pending.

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
CI result and coverage delta are pending.
