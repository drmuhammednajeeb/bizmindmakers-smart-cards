# Phase 14 — Public Card Location and Privacy Controls

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47490983634.

## Changes
- The public card now displays the full street address when `show_address` is enabled.
- City and country remain part of the location display.
- A Google Maps search link is generated from the address fields.
- The entire location block remains hidden when `show_address` is disabled.
- The vCard export already follows the same `show_address` privacy flag.

## Verification
GitHub Actions run **47490983634** passed on commit `77065da627d8ea6438f3b2b4ffd8b1c77bce7ed3` using PostgreSQL 16. All **90 tests** passed (`Ran 90 tests`, `OK`), including hidden address data by default and visible address/map link only after explicit opt-in.
