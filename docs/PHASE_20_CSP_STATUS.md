# Phase 20 — Content Security Policy Baseline

**Branch:** `rebuild/clean-foundation`  
**Status:** Middleware, configuration, and tests committed; PostgreSQL CI verification pending.

## Changes
- Added a configurable Content-Security-Policy response header to every Django response.
- Default policy restricts scripts, styles, connections, forms, and base URLs to the same origin, while allowing HTTPS/data images for customer avatar assets.
- Blocks object/embed content and all framing.
- Inline script and style allowances remain enabled because the current pages contain inline JavaScript and CSS; this is a documented compatibility baseline, not a strict nonce-based CSP.
- Policy can be overridden through `DJANGO_CSP_POLICY` after validating the production frontend requirements.

## Verification
HTTPS security-header tests now assert the CSP header in addition to HSTS, Referrer-Policy, COOP, nosniff, and frame denial. CI result is pending.
