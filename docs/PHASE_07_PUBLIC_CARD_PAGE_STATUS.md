# Phase 07 — Public Digital Card Page

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation committed; PostgreSQL CI verification pending.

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
Automated tests cover public rendering, Arabic-first document metadata, contact privacy, active-link filtering, unpublished/archived/inactive organization denial, and HTML escaping. CI must pass before this phase is marked verified.
