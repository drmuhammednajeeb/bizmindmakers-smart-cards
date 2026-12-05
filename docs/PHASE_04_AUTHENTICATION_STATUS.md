# Phase 04 — Account Authentication

**Branch:** `rebuild/clean-foundation`  
**Status:** Code and automated tests committed; CI verification pending.  
**Scope:** Browser-session authentication, email verification, and password reset.

## Implemented

- Added `email_verified_at` to the custom user model with migration `0002_user_email_verified_at`.
- Added CSRF bootstrap endpoint for browser clients.
- Added account registration with Django password validators.
- Added a generic resend-verification endpoint; it does not reveal whether an email is registered or already verified.
- Registration creates an unverified account and sends a signed email-verification link.
- Verification tokens are signed, bound to the account ID and email, and expire after 24 hours.
- Login uses Django's session authentication and is denied until email verification is complete.
- Logout is POST-only and CSRF-protected.
- Added authenticated current-user endpoint.
- Password-reset requests return a generic response to reduce account enumeration.
- Password reset uses Django's one-time token generator and validates the new password.
- Added anonymous-request throttling configuration.
- Added environment configuration for SMTP, frontend URL, and trusted CSRF origins.
- Session cookies are HttpOnly; session and CSRF cookies become Secure when DEBUG is disabled.
- SameSite cookie policy is configurable for the final frontend/API topology.
- No JWT or client-provided role/tenant authorization was introduced.

## API routes

- `GET /api/v1/auth/csrf/`
- `POST /api/v1/auth/register/`
- `POST /api/v1/auth/verification/resend/`
- `POST /api/v1/auth/verify-email/`
- `POST /api/v1/auth/login/`
- `POST /api/v1/auth/logout/`
- `GET /api/v1/auth/me/`
- `POST /api/v1/auth/password-reset/`
- `POST /api/v1/auth/password-reset/confirm/`

Browser clients must fetch the CSRF endpoint first, retain its cookie, and send the token in the `X-CSRFToken` header on state-changing requests.

## Automated tests added

The repository test suite currently contains 34 tests, including account coverage for CSRF cookie issuance and enforcement, registration, duplicate registration response, email verification and resend, invalid tokens, unverified login denial, verified login, session logout, generic password-reset response, password reset completion, and anonymous profile denial. The first auth CI attempt exposed four test issues (URL-encoding expectation and shared anonymous throttle state); those test issues were corrected. The rerun is pending.

The code and tests are committed. This phase must not be marked verified until GitHub Actions confirms Django checks, migration consistency, and the full PostgreSQL-backed test suite.

## Operational requirements still outstanding

- Configure a real SMTP provider and verified sender address before production use.
- Build frontend verification and password-reset screens.
- Configure the production frontend URL and exact trusted CSRF origins.
- Configure HTTPS and cross-site cookie policy to match the final frontend/backend domains.
- Add resend-verification workflow and account lifecycle audit events.
- Perform security review and abuse/rate-limit testing before public signup.
