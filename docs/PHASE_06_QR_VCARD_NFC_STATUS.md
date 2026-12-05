# Phase 06 — QR, vCard, and NFC URL

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation committed; PostgreSQL CI verification pending.

## Implemented

- Added `qrcode` Python dependency and SVG QR rendering without a paid QR API.
- Public card JSON now returns the canonical HTTPS public URL, the same NFC payload URL, and QR/vCard endpoint paths.
- QR SVG endpoint encodes the canonical URL configured by `CARD_PUBLIC_BASE_URL`.
- vCard 3.0 download endpoint produces a standards-based contact file.
- vCard respects the same privacy flags as the public profile: email, phone/WhatsApp, and address are omitted unless explicitly enabled.
- vCard text escapes backslashes, line breaks, commas, and semicolons; long lines are folded.
- QR and vCard endpoints return 404 for draft, paused, archived, or inactive-organization cards.
- `CARD_PUBLIC_BASE_URL` must be an absolute HTTPS URL. The example domain is a placeholder.

## API routes

- `GET /api/v1/cards/public/cards/{slug}/`
- `GET /api/v1/cards/public/cards/{slug}/qr.svg`
- `GET /api/v1/cards/public/cards/{slug}/vcard/`

## Important boundary

The QR code and NFC payload currently point to the configured canonical frontend URL, for example `https://cards.example.com/c/{slug}/`. The actual human-facing public card frontend has not been built yet. Do not program real NFC tags with the placeholder domain.

## Verification

Tests cover canonical URL metadata, SVG QR output, unpublished-card denial, vCard privacy, escaping, and vCard publication gating. CI must pass before this phase is marked verified.
