# Architecture Baseline

## Product shape
One platform serves multiple independent customers (tenants). A tenant may own one or more digital cards. A platform administrator manages tenants and platform-level settings.

## Initial service layout
- Cloudflare Pages: static frontend delivery.
- Cloudflare Workers: API and server-side authorization.
- Cloudflare D1: relational application data.
- Browser-side QR generation: avoids a paid QR API dependency.
- vCard download: generated from validated profile fields.
- NFC tags: contain only the canonical public HTTPS card URL.

## Data ownership model
Every tenant-owned entity must carry a tenant identifier. The API must derive the authenticated user and allowed tenant scope from a verified session, then enforce that scope in every read and write. Client-provided tenant identifiers are selectors only and never proof of access.

Initial entities:
- tenants
- users
- memberships
- cards
- card_links
- themes
- analytics_events
- audit_logs

Authentication/session implementation and schema constraints must be designed together before enabling customer sign-up.

## Public card behavior
A public card uses a stable, non-guessable slug or identifier. Public endpoints return only fields explicitly marked public. Disabled, deleted, or unpublished cards must not expose profile data.

## Free-tier constraints
Before deployment, validate current quotas, limits, commercial-use terms, data-retention behavior, and backup/export options for every selected provider. The project must remain portable and must not assume a free tier is unlimited or permanent.

## Non-goals for the first release
- Paid subscriptions or payment processing
- Native mobile applications
- Storing payment credentials
- Unrestricted public file uploads
- Third-party analytics trackers by default