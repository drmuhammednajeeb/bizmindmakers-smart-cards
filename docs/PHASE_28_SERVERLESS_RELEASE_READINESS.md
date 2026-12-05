# Phase 28 — Serverless Database Connection Lifecycle

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47495248631.

## Changes
- Standardized on the single environment variable `DJANGO_DB_CONN_MAX_AGE`.
- PostgreSQL and SQLite configurations now use the same setting.
- The application default is `0`, closing database connections at request end. The local example explicitly sets `60` for a conventional persistent local server.
- Production/serverless deployments should set `DJANGO_DB_CONN_MAX_AGE=0`; use a provider-managed PostgreSQL pooler when connection pooling is needed.
- Added a test that asserts the default database connection lifetime is zero.

## Rationale
The project exposes both ASGI and WSGI entrypoints. Vercel's Python runtime prefers ASGI when both are present, and Django recommends disabling persistent database connections in async mode.

## Verification
GitHub Actions run **47495248631** passed on commit `9fd6cfcd98cc95fd5a9ac699768ca0001b7f55ae` using PostgreSQL 16. All **108 tests** passed (`Ran 108 tests`, `OK`), and `pip-audit` reported no known vulnerabilities. No database schema changes, credentials, Vercel project, or deployment were created.
