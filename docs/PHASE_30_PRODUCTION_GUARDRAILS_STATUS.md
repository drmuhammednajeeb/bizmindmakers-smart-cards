# Phase 30 — Production Environment Guardrails

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47513802792 on PostgreSQL 16; CodeQL run 47513802842 also passed.

## Changes
- Non-debug execution now refuses to start without `DATABASE_URL`, preventing accidental use of ephemeral SQLite in production/serverless.
- Added custom Django security checks for production database, secret-key length, allowed hosts, HTTPS frontend URL, public card domain, SMTP delivery, sender domain, HTTPS redirect/HSTS, and shared database cache.
- Reserved example/test/invalid hostnames are rejected outside CI.
- CI deployment-check environment now supplies safe reserved test values so the checks can run without real credentials.
- Documented the production release requirements in the backend guide.

## Tests
- Invalid production configuration returns the expected security-check errors.
- A complete CI-like production configuration passes the custom checks.

## Verification
All **137 tests passed** (`Ran 137 tests`, `OK`). Application-code coverage is **95%** (1,321 statements; 61 missed), above the enforced 90% minimum. Ordinary Django checks and deployment-only security checks both pass. Dependency audit and CodeQL passed.
