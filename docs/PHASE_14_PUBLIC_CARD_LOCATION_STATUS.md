# Phase 14 — Public Card Location and Privacy Controls

**Branch:** `rebuild/clean-foundation`  
**Status:** Implementation and tests committed; PostgreSQL CI verification pending.

## Changes
- The public card now displays the full street address when `show_address` is enabled.
- City and country remain part of the location display.
- A Google Maps search link is generated from the address fields.
- The entire location block remains hidden when `show_address` is disabled.
- The vCard export already follows the same `show_address` privacy flag.

## Verification
Public-page tests cover hidden address data by default and visible address/map link only after explicit opt-in. CI result is pending.
