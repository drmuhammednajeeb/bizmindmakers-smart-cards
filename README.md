# BIZMINDMAKERS SMART CARDS

A multi-tenant digital business card platform with QR codes, NFC-compatible links, and downloadable vCards.

## Product baseline
- Arabic-first, with English support.
- Responsive public digital profiles.
- Customer workspace and central platform administration.
- One tenant may own multiple cards.
- QR codes point to canonical public HTTPS card URLs; NFC tags store the same URL.
- vCard export is generated from validated card contact fields.
- Brand direction: matte black, royal navy, and gold.
- Initial operating target: SAR 0. Free-tier limits and commercial terms must be verified; unlimited or permanent free service is not guaranteed.

## Current technical direction
- Backend: Python 3.13+ and Django 5.2.
- API layer: Django REST Framework.
- Database: PostgreSQL.
- Frontend: HTML5, CSS3, and JavaScript; the current card preview remains a static prototype.
- Local development and portable deployment: Docker is planned, not yet configured.
- GitHub Actions: preview deployment workflow exists but its first run failed; no live deployment is claimed.

The Django/PostgreSQL backend foundation is implemented under `backend/`. It includes session authentication, CSRF protection, tenant-scoped card and link management, member management, hashed single-use invitations, membership audit events, and an anonymous public-card API with a strict response allow-list. Link destinations are validated by type; unpublished cards, inactive tenants, and hidden links are excluded from public responses. The current validated baseline passed 46 backend tests against PostgreSQL 16; later validator hardening and documentation changes are undergoing a fresh CI run. The UI, email delivery, QR/vCard production integration, and NFC device testing are not connected yet. This is a development foundation, not a production deployment. This supersedes the earlier Cloudflare Pages/Workers/D1 proposal in the initial architecture draft. No Supabase dependency is used.

## Security principles
- Enforce tenant isolation on the server for every tenant-owned read and write.
- Derive user identity and membership from verified server-side authentication.
- Never trust tenant IDs, roles, or permissions supplied by the browser.
- Unpublished, disabled, or inactive-tenant cards must not expose public profile data.
- Keep secrets, access tokens, customer data, and production exports out of Git.
- Use HTTPS for public card URLs and audit sensitive administrative actions.

## Development rules
- Work on feature branches; do not merge to `main` without explicit approval.
- Keep changes small and verifiable.
- Add tests for authentication, authorization, tenant isolation, and public card behavior.
- Generate the first Django migrations only after reviewing the custom user model and schema.
- Back up local work before destructive or broad changes.

## Milestones
- [x] Repository baseline and product direction
- [x] Static responsive card preview prototype
- [x] Initial Django/PostgreSQL project and domain models
- [x] Generate and review initial database migrations
- [x] Implement session authentication and server-side tenant-scoped card permissions (initial API)\n- [x] Implement workspace invitations, role management, and membership audit events
- [ ] Build customer card editor and central admin workspace
- [x] Build public card API (backend); connect the visual preview
- [ ] Build tenant card-link editor and connect the public visual preview
- [ ] QR and vCard production integration
- [ ] NFC device testing
- [ ] Automated security tests and deployment verification

## License
No open-source license has been selected. All rights are reserved unless a license is added explicitly.
