# Phase 32 — Public Card Rate-Limit Balance

**Branch:** `rebuild/clean-foundation`  
**Status:** Anonymous rate-limit adjustment and regression test committed; PostgreSQL CI verification pending.

## Change
- Raised the configurable global anonymous API default from 20/hour to 600/hour.
- Login, registration, verification, password reset, and invitation endpoints retain their stricter scoped limits.
- The 600/hour default reduces the risk of blocking legitimate card visitors who share a clinic, office, or event Wi-Fi IP address while retaining a per-IP abuse ceiling.
- The value remains configurable through `DRF_ANON_RATE`.

## Test
- A focused test sets the anonymous rate to 2/hour and verifies that the third public-card page request receives HTTP 429.

## Verification
CI result and coverage delta are pending.
