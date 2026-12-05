# Phase 11 — Production Security Configuration

**Branch:** `rebuild/clean-foundation`  
**Status:** Implemented and verified by GitHub Actions run 47489936406.

## Implemented
- Explicit HTTPS redirect setting, enabled by default when `DJANGO_DEBUG=False`.
- Trusted reverse-proxy HTTPS detection using `X-Forwarded-Proto`, for deployment behind a trusted TLS-terminating proxy.
- HSTS defaults to one year in production; subdomain inclusion is opt-in and preload remains disabled.
- Strict referrer policy and same-origin opener policy.
- Secure session and CSRF cookies in production; CSRF cookie remains readable by the same-origin dashboard JavaScript, while session cookie stays HttpOnly.
- CI explicitly disables HTTPS redirect/HSTS because its test client runs on HTTP. Email verification and password-reset links now return to the same-origin dashboard flow, where tokens are processed through the CSRF-protected API.
- GitHub Actions run **47489936406** completed successfully on commit `324cdc76b76e117724e732d23174b158082395b5`. PostgreSQL-backed CI passed compilation, Django checks, migration consistency, and all **78 tests** (`Ran 78 tests`, `OK`). Security header tests cover HTTPS redirect and HSTS, Referrer-Policy, COOP, nosniff, and frame denial. Account-flow tests also verify the updated dashboard verification/reset links.

## Production environment requirements
Set a strong secret, exact allowed hosts, exact HTTPS CSRF origins, HTTPS public-card base URL, production database URL with SSL, SMTP credentials, and the public frontend URL. Never reuse the example secrets or placeholder domains.

## Deployment boundary
This phase hardens Django configuration but does not certify a Vercel deployment or provide a production database/email provider. Deployment remains deferred until hosting compatibility and free-tier limits are validated.
