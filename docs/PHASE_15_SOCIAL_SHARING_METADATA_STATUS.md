# Phase 15 — Public Card Social Sharing Metadata

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation and tests committed; PostgreSQL CI verification pending.

## Changes
- Added Open Graph metadata for card title, description, profile type, site name, locale, canonical URL, and optional avatar image.
- Added Twitter/X card metadata, using a large image preview when an avatar exists.
- Added a canonical link to the configured public card URL.
- User-provided content remains rendered through Django template autoescaping.

## Verification
Public-page tests cover canonical URL, Open Graph title/description, default Twitter summary, and optional avatar preview. CI result is pending.
