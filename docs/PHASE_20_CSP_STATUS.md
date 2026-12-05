# Phase 20 — Content Security Policy Baseline

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47492652915.

## Changes
- Added a configurable Content-Security-Policy response header to every Django response.
- Default policy restricts scripts, styles, connections, forms, and base URLs to the same origin, while allowing HTTPS/data images for customer avatar assets.
- Blocks object/embed content and all framing.
- Inline script and style allowances remain enabled because the current pages contain inline JavaScript and CSS; this is a documented compatibility baseline, not a strict nonce-based CSP.
- Policy can be overridden through `DJANGO_CSP_POLICY` after validating the production frontend requirements.

## Verification
GitHub Actions run **47492652915** passed on commit `b048cc7e9f9ab554c55f0df5fa8826d5c0ad7676` using PostgreSQL 16. All **98 tests** passed (`Ran 98 tests`, `OK`). HTTPS security-header tests assert CSP, HSTS, Referrer-Policy, COOP, nosniff, and frame denial.


## Subsequent hardening — Phase 30
The initial compatibility policy allowed `unsafe-inline` for scripts because the three browser pages contain inline JavaScript. Phase 30 replaces that script allowance with a cryptographically random per-response nonce and adds regression tests for the customer dashboard, public card, and platform dashboard. Inline styles remain allowed because the templates still use inline CSS.
