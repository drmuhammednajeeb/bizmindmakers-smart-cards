# Phase 28 — Private Response Cache-Control

**Branch:** `rebuild/clean-foundation`  
**Status:** Cache-control middleware and tests committed; PostgreSQL CI verification pending.

## Security change
- Adds `Cache-Control: private, no-store` and `Pragma: no-cache` to all versioned API responses.
- Applies the same protection to Django Admin, the platform control center, and the customer dashboard shell.
- This includes public API endpoints as a conservative choice; public card pages under `/c/{slug}/` remain independently cacheable because they contain only explicitly published profile data.

## Tests
- Customer dashboard and CSRF endpoint.
- Public card API response.
- Platform dashboard and Django Admin.

## Verification
CI result and coverage delta are pending.
