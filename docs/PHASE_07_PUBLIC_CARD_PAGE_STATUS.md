# Phase 07 — Public Digital Card Page

**Branch:** `rebuild/clean-foundation`  
**Status:** Implemented and verified by GitHub Actions run 47488027531.

## Implemented
- Responsive public profile page at `/c/{slug}/`, Arabic-first with an Arabic/English toggle.
- Theme colors are applied from the validated card theme.
- Displays public identity fields and active social links only.
- Contact actions are rendered only when the corresponding privacy flag is enabled.
- Save Contact downloads the vCard 3.0 file.
- QR panel loads the server-generated SVG QR code.
- Share and copy-link actions use browser capabilities with a copy/prompt fallback.
- Draft, paused, archived, and inactive-organization cards remain inaccessible (404).
- User-entered text is rendered through Django template autoescaping.

## Canonical URL
The page route matches the configured `CARD_PUBLIC_BASE_URL` suffix, e.g. `https://cards.example.com/c/{slug}/`. Keep this setting pointed at the eventual HTTPS domain before QR/NFC production use.

## Verification
GitHub Actions run **47488027531** completed successfully on commit `6ca2d5e8590453d89ed5537ac654bbac41671cda`. PostgreSQL 16-backed CI passed Python compilation, Django system checks, migration consistency, and all **58 tests** (`Ran 58 tests`, `OK`). Public page tests cover Arabic-first rendering, canonical URL metadata, contact privacy, active-link filtering, unpublished/archived/inactive organization denial, and HTML escaping. This confirms automated behavior, not a production browser/device QA certification.
