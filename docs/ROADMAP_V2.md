# BIZMINDMAKERS SMART CARDS — Roadmap V2

Status: approved product roadmap; implementation is staged on `feature/platform-foundation-v1` only.
Budget: SAR 0. Prefer existing Django, PostgreSQL, HTML/CSS/JavaScript, GitHub Actions, and free-tier services. Free-tier quotas, sleep behavior, and retention limits must be treated as constraints, not guarantees.
Main branch: protected by process — no commits, merges, or deployments from this roadmap without explicit approval.

## Delivery principles

- Preserve the current Django/PostgreSQL multi-tenant architecture; do not introduce Supabase or a paid dependency.
- Every tenant-owned query and mutation must be scoped server-side using the authenticated membership. Never trust tenant IDs, roles, or ownership supplied by the browser.
- Add migrations and tests with each feature; do not bundle unrelated schema changes.
- Do not collect raw IP addresses, full user-agent strings, precise location, or other unnecessary visitor identifiers for analytics.
- Lead data is personal data: collect only fields needed, require a clear affirmative consent action, document purpose, provide deletion/export controls, and define retention.
- No customer/production data in preview environments.
- Keep NFC tags URL-based (NDEF URI) so profile changes and unpublishing continue to apply.

## Current baseline observed on the feature branch

- Django card and card-link models exist, with draft/published/disabled states.
- Public card API and QR/vCard asset endpoints exist.
- QR currently encodes the canonical public card URL. NFC documentation instructs writing the public HTTPS URL to a physical tag.
- The home page, workspace page, and public card page are routed in `backend/config/urls.py`.
- Physical NFC read/write testing requires a writable tag and a second NFC-capable phone.
- Confirm current CI and Render deployment status before treating any preview as release-ready.

## Ordered implementation plan

### Phase 0 — Baseline and release safety

1. Confirm feature branch head, `main` head, and latest CI results.
2. Run backend tests, Node tests, Django deployment checks, migrations, and tenant-isolation tests.
3. Verify the root page, workspace route, public card, QR endpoint, and vCard endpoint in preview.
4. Keep Render auto-deploy disabled until the feature branch build is verified; use test-only data.
5. Record a rollback point and deployment evidence.

Exit criteria: green CI on the exact feature-branch commit; root and core routes verified; `main` unchanged.

### Phase 1 — Analytics foundation: visits, clicks, and source attribution

1. Add a tenant/card-scoped event model with a strict event allow-list, timestamp, optional link reference, and source enum (`qr`, `nfc`, `direct`, `share`, `unknown`).
2. Add a privacy-preserving visitor/session deduplication strategy. Store only a short-lived keyed digest if needed; never store raw IP addresses or full user-agent strings.
3. Make QR payloads use a source-labelled public URL (for example, `/c/<slug>/?src=qr`); NFC instructions use `src=nfc`. Both resolve to the same profile.
4. Track page views and link clicks server-side where possible. Use a controlled redirect endpoint for click measurement; validate destination against the saved CardLink and never accept arbitrary redirect URLs.
5. Add tenant-scoped analytics API and dashboard summaries: views, unique/estimated visits, clicks by link, and source breakdown.
6. Add rate limits, bot/noise filtering, retention controls, and tests proving tenant A cannot read tenant B analytics.

Exit criteria: QR and NFC are distinguishable in reports; event data is tenant-isolated; analytics do not expose visitor PII; tests pass.

### Phase 2 — Lead Capture

1. Add a public lead submission flow attached to a published card, with minimal fields (name and one contact method; optional message).
2. Require an unchecked-by-default, affirmative consent checkbox with clear purpose text. Record consent text/version and timestamp.
3. Validate and normalize inputs; add throttling, honeypot or equivalent spam mitigation, and abuse controls.
4. Never expose submitted leads through public card APIs. Notify the card owner only through an explicitly configured, verified channel; do not assume email delivery exists.
5. Add owner-controlled export and deletion, plus a documented retention policy.
6. Test consent enforcement, spam controls, public/private field separation, and tenant isolation.

Exit criteria: no lead is stored without consent; only authorized tenant members can access leads; privacy and deletion tests pass.

### Phase 3 — Mini CRM for leads

1. Build CRM on the Lead records from Phase 2; do not create a second contact store without a demonstrated need.
2. Add statuses: new, contacted, qualified, converted, and archived.
3. Add tenant-private notes, owner/assignee, tags, and follow-up date as optional fields.
4. Add search, filters, pagination, and CSV export with formula-injection protection.
5. Add audit events for sensitive changes and enforce role permissions (viewer read-only; editor/admin/owner according to the permission matrix).
6. Add tests for every role and cross-tenant access.

Exit criteria: lead lifecycle works end-to-end with server-enforced permissions and auditable changes.

### Phase 4 — Professional card templates

1. Define a versioned, allow-listed template registry; templates control presentation only, never authorization or data visibility.
2. Start with three responsive templates: Executive, Minimal, and Creator/Professional.
3. Add safe per-card theme settings (palette, typography scale, layout variant); validate values server-side.
4. Preserve Arabic RTL and English LTR, keyboard accessibility, contrast, and mobile performance.
5. Ensure every template uses the same public data allow-list and supports QR, vCard, NFC URL, and lead capture consistently.
6. Add visual/page tests and regression checks for long Arabic names, missing fields, and small screens.

Exit criteria: owners can switch templates without changing card URL or exposing private fields.

### Phase 5 — Integrated QA and preview release

1. Run full CI on the feature branch and inspect migration plan.
2. Test a complete flow: create tenant/card → publish → QR visit → NFC-labelled visit → click tracking → lead consent/submission → CRM lifecycle → template switch → vCard.
3. Verify unpublishing/disable behavior, rate limits, data deletion, audit logs, and tenant isolation.
4. Deploy only to the free preview after explicit release approval; confirm free resource selection and do not enable paid services.
5. Verify the deployed commit SHA matches the tested feature-branch SHA.
6. Keep `main` untouched until the owner separately authorizes a reviewed pull request and merge.

## Technical notes and decisions

- Source attribution: use explicit query parameters on canonical card URLs, not unreliable browser referrer inference. The QR endpoint should generate `src=qr`; NFC tag instructions should use `src=nfc`.
- Click tracking: route through an internal click endpoint keyed by a CardLink ID, then redirect only to the destination stored on that tenant's CardLink.
- Analytics are estimates. NFC and QR can be distinguished only when each medium carries its own labelled URL.
- Lead Capture and CRM require privacy controls, retention/deletion behavior, throttling, and tenant isolation before launch.
- Templates are deliberately last among the five features because they are primarily presentation-layer work and should consume stable card, analytics, and lead interfaces.
- No implementation, production deployment, merge, or paid resource is authorized merely by approval of this roadmap.
