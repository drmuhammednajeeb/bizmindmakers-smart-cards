# Phase 05 — Digital Card Domain

**Branch:** `rebuild/clean-foundation`  
**Status:** Implemented and verified by GitHub Actions run 47487190310.

## Scope

Build the tenant-owned card domain and its initial authenticated management/public read APIs.

## Implemented in this phase

- Card records are owned by an organization and use a globally unique, stable public slug.
- Card lifecycle states: DRAFT, PUBLISHED, PAUSED; archived records are soft-archived.
- Card profile fields include name, title, company, bio, contact channels, website, address, and avatar URL.
- Contact visibility is private by default; email, phone/WhatsApp, and address fields are returned publicly only when their explicit visibility flags are enabled.
- Card links support common social platforms and website URLs; only active links appear on public cards.
- Card theme supports three named presets and validated six-digit hex colors.
- OWNER, ADMIN, and EDITOR can create, update, archive cards and manage links/themes; VIEWER can read tenant cards only.
- Every tenant API resolves membership from the authenticated user and database, then scopes card/link/theme queries to the organization.
- Public card endpoint returns only published, non-archived cards belonging to active organizations.
- Public serializer is allow-listed and excludes tenant identifiers, lifecycle state, archive state, and private contact fields.
- Website, avatar, and social URLs are restricted to HTTP/HTTPS at both model and API serializer validation boundaries.

## API routes

- `GET/POST /api/v1/cards/organizations/{organization_id}/cards/`
- `GET/PATCH/DELETE /api/v1/cards/organizations/{organization_id}/cards/{card_id}/`
- `GET/POST /api/v1/cards/organizations/{organization_id}/cards/{card_id}/links/`
- `PATCH/DELETE /api/v1/cards/organizations/{organization_id}/cards/{card_id}/links/{link_id}/`
- `GET/PATCH /api/v1/cards/organizations/{organization_id}/cards/{card_id}/theme/`
- `GET /api/v1/cards/public/cards/{slug}/`

## Verification

GitHub Actions run **47487190310** completed successfully on commit `3c358228791d0d1503cd7fc02a5e2567cb641c72`. PostgreSQL 16-backed CI passed Python compilation, Django system checks, migration consistency (`No changes detected`), and all **47 tests** (`Ran 47 tests`, `OK`). Coverage includes tenant isolation, role boundaries, publication visibility, private-field suppression, archived cards, active social links, HTTP/HTTPS URL validation, and theme color validation. This verifies the committed backend and tests, not production security certification.

## Not yet included

- QR generation and downloadable QR assets.
- vCard generation.
- NFC writing workflow (the card's canonical HTTPS URL is the NFC payload).
- Customer-facing visual dashboard and public card frontend.
- Image uploads/storage, analytics, invitations, and platform-wide admin dashboard.
