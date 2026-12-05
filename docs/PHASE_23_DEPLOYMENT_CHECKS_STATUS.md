# Phase 23 — Production Deployment Security Checks

**Branch:** `rebuild/clean-foundation`  
**Status:** CI deployment-check step committed; PostgreSQL verification pending.

## Changes
- CI now runs Django's `manage.py check --deploy` in a production-like environment after the ordinary Django checks.
- The deploy-check step uses a dedicated non-production CI secret and enables HTTPS redirect and one-year HSTS.
- The ordinary test step remains configured separately, so HTTP-based test clients are not redirected.
- This detects missing production security settings before a hosting deployment is considered.

## Boundary
Passing Django's deploy checks does not validate Vercel runtime compatibility, external PostgreSQL availability, SMTP delivery, domain DNS, or provider free-tier limits. Those remain separate release gates.

## Verification
CI result is pending.
