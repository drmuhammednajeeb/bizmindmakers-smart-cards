# Phase 28 — Private Response Cache-Control

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47512385099 on PostgreSQL 16; CodeQL run 47512385149 also passed.

## Security change
- Adds `Cache-Control: private, no-store` and `Pragma: no-cache` to all versioned API responses.
- Applies the same protection to Django Admin, the platform control center, and the customer dashboard shell.
- This includes public API endpoints as a conservative choice; public card pages under `/c/{slug}/` remain independently cacheable because they contain only explicitly published profile data.

## Tests
- Customer dashboard and CSRF endpoint.
- Public card API response.
- Platform dashboard and Django Admin.

## Verification
All **132 tests passed** (`Ran 132 tests`, `OK`). Application-code coverage increased from **95% to 96%** (1,271 statements; 57 missed), above the enforced 90% minimum. Private and administrative response paths now explicitly prevent browser and proxy caching.
