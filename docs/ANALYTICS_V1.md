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
- The server resolves the link by both public card and visible link ID, records the event, then redirects to the destination already stored on that CardLink.
- The endpoint does not accept a caller-supplied destination URL.
- Hidden links and links on unpublished/disabled cards cannot be used through the public redirect endpoint.

## Tenant dashboard
Authenticated workspace members can read:
`GET /api/tenants/<tenant-slug>/analytics/`

The API returns total views/clicks, views by source, per-card totals, and click totals per visible or previously tracked link. Tenant scope is derived from the authenticated membership, never from a client-supplied tenant ID.

## Operational limitations
- Existing event records are retained until the owning tenant/card is deleted. A configurable retention and deletion workflow should be added before high-volume production use.
- Counts are approximate operational analytics; automated traffic filtering is heuristic.
- QR and NFC attribution works only when the corresponding source-labelled URL is written/encoded. Old tags or printed QR codes using the unlabelled URL will appear as direct traffic.
