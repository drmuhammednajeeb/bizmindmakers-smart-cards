# Phase 15 — Public Card Social Sharing Metadata

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47491189714.

## Changes
- Added Open Graph metadata for card title, description, profile type, site name, locale, canonical URL, and optional avatar image.
- Added Twitter/X card metadata, using a large image preview when an avatar exists.
- Added a canonical link to the configured public card URL.
- User-provided content remains rendered through Django template autoescaping.

## Verification
GitHub Actions run **47491189714** passed on commit `be215d49614218944d3b220ced5481825d7c4636` using PostgreSQL 16. All **91 tests** passed (`Ran 91 tests`, `OK`), including canonical URL, Open Graph title/description, default Twitter summary, and optional avatar preview.
