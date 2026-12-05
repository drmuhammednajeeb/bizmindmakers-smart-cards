# Phase 04 — Account Authentication

**Branch:** `rebuild/clean-foundation`  
**Status:** Implemented and verified by GitHub Actions run 47486584804.  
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

GitHub Actions run **47486584804** completed successfully on commit `9c898e53a9b207a600c75242cc591456350ca5b1`. PostgreSQL 16-backed CI passed Python compilation, Django system checks, migration consistency (`No changes detected`), and all **34 tests** (`Ran 34 tests`, `OK`). The initial test failures were corrected before this successful run.

This verification covers the committed backend code and the full test suite on the stated commit. It is not a production security certification.

## Operational requirements still outstanding

- Configure a real SMTP provider and verified sender address before production use.
- Build frontend verification and password-reset screens.
- Configure the production frontend URL and exact trusted CSRF origins.
- Configure HTTPS and cross-site cookie policy to match the final frontend/backend domains.
- Add resend-verification workflow and account lifecycle audit events.
- Perform security review and abuse/rate-limit testing before public signup.
