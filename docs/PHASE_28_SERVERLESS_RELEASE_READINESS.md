# Phase 28 — Vercel and Serverless Database Readiness

**Branch:** `rebuild/clean-foundation`  
**Status:** Database connection lifetime made configurable with a zero-second default; CI verification pending.

## Vercel deployment shape
- Set the Vercel project's Root Directory to `backend/`, where `manage.py`, `requirements.txt`, and the Django project live.
- Vercel currently detects Django projects from `manage.py`; no custom `vercel.json` is planned unless the final build requires one.
- `STATIC_ROOT` is configured. Vercel's Django integration can collect static assets during build and serve them through its CDN.
- This is preparation only. No Vercel project has been linked and no deployment has been created.

## Database connection lifecycle
- The project exports both ASGI and WSGI entrypoints. Vercel's Python runtime prefers ASGI when both are configured.
- Django advises disabling persistent `CONN_MAX_AGE` connections in async mode. `DB_CONN_MAX_AGE` is now configurable and defaults to `0` for the serverless target.
- If needed, use a serverless-compatible PostgreSQL pooler and test connection behavior under concurrent invocations.
- Production PostgreSQL must use TLS; set the provider's connection URL with `sslmode=require`.

## Required production environment values
- `DJANGO_SECRET_KEY`: unique high-entropy secret stored only in Vercel environment settings.
- `DJANGO_DEBUG=False`.
- `DJANGO_ALLOWED_HOSTS`: final Vercel/custom hostnames only.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: exact HTTPS browser origins.
- `DJANGO_SECURE_SSL_REDIRECT=True` and `DJANGO_HSTS_SECONDS=31536000`.
- `DATABASE_URL`: external PostgreSQL pooled URL with SSL.
- `DB_CONN_MAX_AGE=0`.
- `CARD_PUBLIC_BASE_URL`: final HTTPS origin plus `/c`.
- `AUTH_FRONTEND_URL`: final HTTPS origin used in verification and reset links.
- SMTP variables and a real `DEFAULT_FROM_EMAIL`; production email provider is not selected yet.

## Release gates
1. Select a PostgreSQL provider only after checking current free-tier limits, region, backup, and pooler availability.
2. Select and verify an email provider; do not use the console backend in production.
3. Add production secrets in Vercel, never in GitHub files.
4. Run migrations once against the provisioned production database, then create the first platform superuser securely.
5. Smoke-test registration/email verification, login/CSRF, dashboard, public card, QR, vCard, and platform admin.
6. Confirm the final domain before enabling HSTS subdomains or preload.
7. Deploy only after all GitHub checks and the release review are green.

## Verification
CI result is pending. No production database, email provider, Vercel project, or deployment was created.
