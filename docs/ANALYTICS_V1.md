# Card analytics V1

## Event model
- Records only the allow-listed event types: `view` and `click`.
- Source is allow-listed: `qr`, `nfc`, `direct`, `share`, or `unknown`.
- Each event is linked server-side to its card and tenant. Link clicks reference the stored CardLink.
- No raw IP address, user-agent, precise location, cookie fingerprint, or visitor identity is stored.
- Counts are total observed views/clicks, not unique people. Link-preview bots and common crawler/headless user agents are excluded from event counts.
- Public event endpoints use the existing public-card rate limit.

## Attribution
- QR encodes the public card URL with `?src=qr`.
- NFC tags should store the public HTTPS card URL with `?src=nfc` as an NDEF URI.
- Shared links use `?src=share`; visits without a recognised source are counted as direct or unknown.
- Source is carried from the public profile request into its tracked link URLs.

## Click measurement and redirect safety
- Public link clicks go through `/api/public/cards/<slug>/links/<link-id>/click/`.
- Native profile actions (phone, email, website, and WhatsApp) go through `/api/public/cards/<slug>/actions/<action>/click/`; the destination is taken from the published card record, never from a request parameter.
- vCard downloads are counted as the `vcard` action when the `.vcf` asset is requested.
- The dashboard exposes native action counts separately as `clicks_by_action`; these events also contribute to total card clicks.
- The server resolves the link by both public card and visible link ID, records the event, then redirects to the destination already stored on that CardLink.
- The endpoint does not accept a caller-supplied destination URL.
- Hidden links and links on unpublished/disabled cards cannot be used through the public redirect endpoint.

## Tenant dashboard
Authenticated workspace members can read:
`GET /api/tenants/<tenant-slug>/analytics/`

The API returns total views/clicks, views by source, per-card totals, and click totals per visible or previously tracked link. Tenant scope is derived from the authenticated membership, never from a client-supplied tenant ID.

## Operational limitations
- Event retention defaults to 365 days and can be configured with `ANALYTICS_RETENTION_DAYS`. Run `python manage.py prune_card_events` periodically to delete expired records; use `--days N` for an explicit retention window. No scheduler is enabled automatically on the free preview.
- Counts are approximate operational analytics; automated traffic filtering is heuristic.
- QR and NFC attribution works only when the corresponding source-labelled URL is written/encoded. Old tags or printed QR codes using the unlabelled URL will appear as direct traffic.
