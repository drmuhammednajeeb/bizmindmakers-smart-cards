# Phase 11 — Production Security Configuration

**Branch:** `rebuild/clean-foundation`  
**Status:** Configuration and tests committed; PostgreSQL CI verification pending.

## Implemented
- Explicit HTTPS redirect setting, enabled by default when `DJANGO_DEBUG=False`.
- Trusted reverse-proxy HTTPS detection using `X-Forwarded-Proto`, for deployment behind a trusted TLS-terminating proxy.
- HSTS defaults to one year in production; subdomain inclusion is opt-in and preload remains disabled.
- Strict referrer policy and same-origin opener policy.
- Secure session and CSRF cookies in production; CSRF cookie remains readable by the same-origin dashboard JavaScript, while session cookie stays HttpOnly.
- CI explicitly disables HTTPS redirect/HSTS because its test client runs on HTTP.
- Security header tests cover HTTPS redirect and HSTS, Referrer-Policy, COOP, nosniff, and frame denial.

## Production environment requirements
Set a strong secret, exact allowed hosts, exact HTTPS CSRF origins, HTTPS public-card base URL, production database URL with SSL, SMTP credentials, and the public frontend URL. Never reuse the example secrets or placeholder domains.

## Deployment boundary
This phase hardens Django configuration but does not certify a Vercel deployment or provide a production database/email provider. Deployment remains deferred until hosting compatibility and free-tier limits are validated.
