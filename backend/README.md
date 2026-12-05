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

## Public card exports
- `GET /api/v1/cards/public/cards/{slug}/` — published public profile JSON and canonical HTTPS/NFC URL metadata.
- `GET /api/v1/cards/public/cards/{slug}/qr.svg` — downloadable SVG QR code encoding the canonical public URL.
- `GET /api/v1/cards/public/cards/{slug}/vcard/` — downloadable vCard 3.0 contact file that respects contact visibility flags.

Set `CARD_PUBLIC_BASE_URL` to the final HTTPS public-card frontend base (for example, `https://cards.example.com/c`) before generating QR codes or writing NFC tags. The current `.env.example` value is a placeholder; the public frontend page is not implemented yet.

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

Browser clients must first request the CSRF endpoint, retain the CSRF cookie, and send its value in the `X-CSRFToken` header for state-changing requests. Session cookies are HttpOnly and Secure when DEBUG is disabled. Set `SESSION_COOKIE_SAMESITE=None` and `CSRF_COOKIE_SAMESITE=None` only when the final browser frontend and API are on different sites and HTTPS is enforced; configure the exact frontend origin in `DJANGO_CSRF_TRUSTED_ORIGINS`.

Email verification is required before API login. Local development defaults to console email delivery. Production requires a configured SMTP provider, a real sender address, HTTPS frontend URL, and the frontend must implement the verification/reset screens. No email provider or production database has been provisioned.

Do not use production credentials locally or commit `.env`. Vercel deployment is intentionally deferred.
