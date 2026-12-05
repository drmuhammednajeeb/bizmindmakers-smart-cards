# Phase 34 — CodeQL Static Application Security Testing

**Branch:** `rebuild/clean-foundation`  
**Status:** CodeQL v4 workflow committed; first analysis pending.

## Changes
- Added GitHub CodeQL analysis for Python.
- Runs on pushes to `main` and `rebuild/clean-foundation`, and weekly on schedule.
- Uses the `security-extended` and `security-and-quality` query suites.
- Grants only read access to repository contents/actions and write access to security events.
- This complements, rather than replaces, Django tests, dependency auditing, and manual security review.

## Verification
The first CodeQL analysis must complete and any actionable findings must be triaged before this phase is marked complete.
