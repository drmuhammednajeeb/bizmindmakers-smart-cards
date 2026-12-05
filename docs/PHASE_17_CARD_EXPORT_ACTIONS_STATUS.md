# Phase 17 — Customer QR, vCard, and NFC Actions

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47491802290.

## Changes
- Card management API now returns the canonical `public_url` built from `CARD_PUBLIC_BASE_URL`.
- Customer dashboard displays that canonical URL instead of constructing a potentially incorrect URL from the dashboard host.
- Published cards now expose three direct actions in the customer dashboard:
  - Copy the canonical public URL for writing to an NFC tag.
  - Download the QR code as SVG.
  - Download the vCard contact file.
- These export actions are shown only for published cards; draft and paused cards remain unavailable publicly.

## Verification
GitHub Actions run **47491802290** passed on commit `4248d8e67ae44789cecb65f7f0763590b1d493c4` using PostgreSQL 16. All **91 tests** passed (`Ran 91 tests`, `OK`). Tests verify canonical URL generation, trailing-slash normalization, and dashboard rendering of the NFC, QR, and vCard actions.
