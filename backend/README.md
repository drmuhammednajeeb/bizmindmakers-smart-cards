# Backend

The backend uses Django, Django REST Framework, and PostgreSQL.

## Requirements
- Python 3.12 or newer
- PostgreSQL 15 or newer
- Dependencies listed in `requirements.txt`

## Local setup
1. Create and activate a virtual environment.
2. Install `requirements.txt`.
3. Create a PostgreSQL database and a least-privilege database user.
4. Copy `.env.example` to `.env` and set local-only values.
5. Run `python manage.py check`.
6. Run `python manage.py migrate`.
7. Run `python manage.py test`.

## Browser pages
- `GET /dashboard/` — customer dashboard for cards, team, organization settings, exports, and account security.
- `GET /platform/` — staff-only platform control center.
- `GET /c/{slug}/` — public digital business card.

## Public card exports
- `GET /api/v1/cards/public/cards/{slug}/` — public profile JSON with canonical public URL and NFC payload URL.
- `GET /api/v1/cards/public/cards/{slug}/qr.svg` — SVG QR code containing the canonical HTTPS URL.
- `GET /api/v1/cards/public/cards/{slug}/vcard/` — downloadable vCard 3.0 contact file respecting privacy flags.

Set `CARD_PUBLIC_BASE_URL` to the final HTTPS public-card frontend base, such as `https://cards.example.com/c`. The `.env.example` value is a placeholder. The public profile page is available at `/c/{slug}/` and is not considered production-ready until the final public domain and environment settings are configured.

## Authentication API
- `GET /api/v1/auth/csrf/` — obtain the CSRF cookie before sending browser POST requests.
- `POST /api/v1/auth/register/` — create an unverified account and send verification email.
- `POST /api/v1/auth/verify-email/` — verify the signed token (24-hour validity).
- `POST /api/v1/auth/verification/resend/` — request another verification email without revealing account state.
- `POST /api/v1/auth/login/` — start a Django session after email verification.
- `POST /api/v1/auth/logout/` — end the authenticated session.
- `GET /api/v1/auth/me/` — return the current authenticated account.
- `POST /api/v1/auth/password-reset/` — request a password reset without disclosing account existence.
- `POST /api/v1/auth/password-reset/confirm/` — validate the reset token and set a new password.
- `POST /api/v1/auth/password-change/` — change the authenticated user's password after checking the current password; the session remains active.

Browser clients must first request the CSRF endpoint, retain the CSRF cookie, and send its value in the `X-CSRFToken` header for state-changing requests. Session cookies are HttpOnly and Secure when DEBUG is disabled. Set `SESSION_COOKIE_SAMESITE=None` and `CSRF_COOKIE_SAMESITE=None` only when the final browser frontend and API are on different sites and HTTPS is enforced; configure the exact frontend origin in `DJANGO_CSRF_TRUSTED_ORIGINS`.

Email verification is required before API login. Local development defaults to console email delivery. Production requires a configured SMTP provider, a real sender address, HTTPS frontend URL, and the frontend must implement the verification/reset screens. The production security check fails if the database URL, final hostnames, SMTP settings, secure HTTPS/HSTS settings, or shared database cache are missing or left at development placeholders. No email provider or production database has been provisioned. Organization owners can update the organization display name; member management and invitations are restricted by server-side roles.

Do not use production credentials locally or commit `.env`. Vercel deployment is intentionally deferred.


## Serverless database connections
- `DJANGO_DB_CONN_MAX_AGE` controls Django's persistent database connection lifetime and defaults to `0` unless the local `.env` example explicitly sets `60`.
- Keep it at `0` for the planned Vercel ASGI runtime. Django recommends disabling persistent connections in async mode; use a serverless-compatible provider pooler if connection pooling is required.
- For production PostgreSQL, use the provider's pooled HTTPS/TLS connection details and require SSL (for example, `sslmode=require`). Never commit the database URL.

## Vercel deployment notes

This repository keeps Django inside the `backend/` directory. When importing the repository into Vercel, set the project's **Root Directory** to `backend` so Vercel detects `manage.py`, `requirements.txt`, `config/wsgi.py`, and `STATIC_ROOT` correctly. Current Vercel Django support can detect the framework and collect static files; a custom `api/index.py` or legacy rewrite configuration is not required for the documented zero-configuration path.

For serverless PostgreSQL, configure a provider's pooled TLS connection string and set `DJANGO_DB_CONN_MAX_AGE=0` unless the provider's Django guidance specifies otherwise. The local example defaults to 60 seconds for a conventional persistent development server.

**Commercial-use warning:** Vercel Hobby is for personal, non-commercial use. This platform is intended for commercial use, so do not deploy production on Hobby. Pro is a paid plan; if the budget must remain zero, choose a host whose current terms explicitly permit commercial workloads.
