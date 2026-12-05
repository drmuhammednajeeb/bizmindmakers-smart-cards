# Phase 17 — Customer QR, vCard, and NFC Actions

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation and tests committed; PostgreSQL CI verification pending.

## Changes
- Card management API now returns the canonical `public_url` built from `CARD_PUBLIC_BASE_URL`.
- Customer dashboard displays that canonical URL instead of constructing a potentially incorrect URL from the dashboard host.
- Published cards now expose three direct actions in the customer dashboard:
  - Copy the canonical public URL for writing to an NFC tag.
  - Download the QR code as SVG.
  - Download the vCard contact file.
- These export actions are shown only for published cards; draft and paused cards remain unavailable publicly.

## Verification
Tests assert canonical public URL generation and dashboard rendering of the NFC, QR, and vCard actions. CI result is pending.
