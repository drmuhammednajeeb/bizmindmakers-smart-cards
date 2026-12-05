# Phase 26 — Vercel and Zero-Budget Deployment Preflight

**Branch:** `rebuild/clean-foundation`  
**Status:** Architecture preflight verified by GitHub Actions run 47495165234; no deployment performed.

## Verified platform facts (5 December 2026)
- Vercel Python runtime is generally available and Django is a supported framework. Vercel announced zero-configuration Django support in April 2026.
- With the Vercel project Root Directory set to `backend`, the current `manage.py`, WSGI application, `requirements.txt`, and `STATIC_ROOT` layout are compatible with the documented Django detection path. Vercel's Django build support can collect static files and serve them through its CDN.
- Vercel Hobby is restricted to personal, non-commercial use. This product is intended for commercial sale to doctors and businesses, so Hobby is not an eligible production plan. Vercel Pro is listed at USD 20/month.
- Vercel Postgres is no longer offered for new projects. Vercel Marketplace supports external Postgres providers, including Neon.
- Neon advertises a Free plan with limits (currently 1 GB storage and 100 compute-hours per project per month); limits and terms can change and must be rechecked at launch.

## Code preparation
- Added `DJANGO_DB_CONN_MAX_AGE` so serverless deployments can set persistent Django DB connection age to `0`, while local development keeps the existing default of 60 seconds.
- Added `backend/.python-version` with Python 3.12 to align Vercel's runtime with CI.
- No Vercel project was created, no database provisioned, and no secrets or customer data were added.

## Required deployment settings
- Vercel project Root Directory: `backend`.
- Runtime: Python 3.12.
- Production database: external PostgreSQL with TLS; use the provider's pooled connection string and set `DJANGO_DB_CONN_MAX_AGE=0` unless provider guidance recommends another value.
- Configure `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_SECURE_SSL_REDIRECT=True`, `DJANGO_HSTS_SECONDS=31536000`, `AUTH_FRONTEND_URL`, `CARD_PUBLIC_BASE_URL`, and SMTP credentials.
- Keep `SECURE_HSTS_INCLUDE_SUBDOMAINS` and `SECURE_HSTS_PRELOAD` disabled until the final domain and every subdomain are confirmed HTTPS-only.
- Verify email delivery, database connection pooling, migrations, static files, and real browser flows before public launch.

## Zero-budget alternatives reviewed
- **Google Cloud Run:** has a monthly free usage allowance (request-based billing currently includes 2 million requests, 180,000 vCPU-seconds, and 360,000 GiB-seconds in the listed region). It is pay-as-you-go, requires a billing account, and usage beyond the free allowance is billed. Budget alerts are not a hard spending cap, so this is not a guaranteed zero-cost production commitment.
- **Render Free:** its own documentation says not to use free instances for production; free Postgres expires after 30 days and outbound SMTP ports are restricted. Not suitable for this production platform.
- **PythonAnywhere Free:** limited to one web app, 100 CPU seconds, 512 MiB disk, and a one-month expiry. Not suitable for this platform.
- **Neon Free:** offers a useful Postgres allowance for early testing (1 GB storage and 100 CU-hours per project/month), but database free tier does not make the hosting plan commercially eligible by itself.

## Release decision
**Not ready to deploy.** Vercel Hobby cannot host this commercial product under its terms; Vercel Pro is paid. Cloud Run is a possible low-traffic alternative with a free allowance, but it is not a guaranteed $0 service and requires billing. If strict zero spending is non-negotiable, the hosting decision remains unresolved. The GitHub build remains the active source of truth.

## Official references
- Vercel Django support: https://vercel.com/changelog/zero-configuration-django-support
- Python runtime GA: https://vercel.com/changelog/python-on-vercel-is-now-generally-available
- Vercel Hobby terms: https://vercel.com/legal/terms
- Vercel pricing: https://vercel.com/pricing
- Vercel Postgres / Marketplace: https://vercel.com/docs/postgres
- Neon Free plan quotas: https://neon.com/blog/neon-free-plan-1-gb-per-project
- Google Cloud Run pricing/free allowance: https://cloud.google.com/run/pricing
- Render free-service limitations: https://render.com/docs/free
- PythonAnywhere Free account limits: https://help.pythonanywhere.com/pages/FreeAccountsFeatures
