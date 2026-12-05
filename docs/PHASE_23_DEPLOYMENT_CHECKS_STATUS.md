# Phase 23 — Production Deployment Security Checks

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47493628968.

## Changes
- CI now runs Django's `manage.py check --deploy` in a production-like environment after the ordinary Django checks.
- The deploy-check step uses a dedicated non-production CI secret and enables HTTPS redirect and one-year HSTS.
- The ordinary test step remains configured separately, so HTTP-based test clients are not redirected.
- This detects missing production security settings before a hosting deployment is considered.

## Boundary
Passing Django's deploy checks does not validate Vercel runtime compatibility, external PostgreSQL availability, SMTP delivery, domain DNS, or provider free-tier limits. Those remain separate release gates.

## Verification
GitHub Actions run **47493628968** passed on commit `294d1109ca1629f5cb245d5007c6507b487237ee` using PostgreSQL 16. The production-like `manage.py check --deploy` step completed successfully and all **102 tests** passed (`Ran 102 tests`, `OK`).

The deploy check reports two warnings: `SECURE_HSTS_INCLUDE_SUBDOMAINS` and `SECURE_HSTS_PRELOAD` remain disabled intentionally. We should enable them only after confirming every subdomain is HTTPS-only and the final production domain is eligible for HSTS preload. These are release decisions, not warnings to silence blindly.
