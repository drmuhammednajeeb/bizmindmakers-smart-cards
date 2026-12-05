# Phase 29 — Shared Database Cache for Rate Limits

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47513119079 on PostgreSQL 16; CodeQL run 47513119021 also passed.

## Changes
- Production configuration uses Django's built-in `DatabaseCache` whenever `DATABASE_URL` is configured.
- Local development without a PostgreSQL URL continues to use `LocMemCache`.
- Added the `django_cache` table through a Django migration; no Redis service or paid add-on is required.
- Database-backed cache values are shared across application workers connected to the same PostgreSQL database, improving DRF throttling consistency in multi-instance/serverless deployments.
- Added tests for backend selection and visibility of cache values across two independent cache instances.

## Limits
Database-backed throttling is suitable for the expected low-volume MVP, but it adds database reads/writes. A high-traffic release may need a dedicated shared cache such as Redis. This does not provide a WAF or replace edge-level abuse controls.

## Verification
The migration and Django system checks passed. All **134 tests passed** (`Ran 134 tests`, `OK`), including two independent cache instances reading the same stored value. Application-code coverage is **95%** (1,280 statements; 58 missed), above the enforced 90% minimum. Dependency audit and CodeQL both passed.
