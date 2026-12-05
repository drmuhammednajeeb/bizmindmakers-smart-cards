# BIZMINDMAKERS SMART CARDS

A multi-tenant digital business card platform with QR codes, NFC-compatible links, and downloadable vCards.

## Project status
- Repository bootstrap
- Product: multi-tenant platform
- Initial budget: SAR 0; free-tier services only
- Languages: Arabic (default) and English
- Responsive, mobile-first experience
- Brand direction: matte black, royal navy, and gold

## Planned architecture
- Frontend: HTML, CSS, and JavaScript (initial implementation)
- Hosting: Cloudflare Pages
- API: Cloudflare Workers
- Database: Cloudflare D1
- QR: generated in the browser or by a locally bundled library
- NFC: NFC tags store the public HTTPS card URL; phone compatibility varies
- vCard: generated as a downloadable contact file

Free-tier quotas and provider terms must be rechecked before production launch. Zero-budget operation is a target, not a guarantee of unlimited usage or permanent free hosting.

## Core product areas
1. Public digital profile pages
2. Customer dashboard for editing profile data and links
3. Platform administrator dashboard
4. Tenant-scoped authentication and authorization
5. QR code and vCard generation
6. NFC URL compatibility
7. Basic privacy-conscious analytics

## Security principles
- Enforce tenant isolation on the server for every tenant-owned record.
- Never trust tenant IDs, roles, or permissions supplied by the browser.
- Keep secrets and API credentials out of the repository.
- Use HTTPS for all public card URLs.
- Collect only the personal data required to operate a card.
- Add audit logging for sensitive administrative actions.

## Development rules
- Do not commit secrets, access tokens, .env files, customer data, or production exports.
- Keep changes small and verifiable.
- Add tests for authentication, authorization, tenant isolation, and public card behavior.
- Back up local work before destructive or broad changes.

## Initial milestones
- [ ] Repository and architecture baseline
- [ ] Static responsive UI prototype
- [ ] Database schema and migrations
- [ ] Authentication and tenant isolation
- [ ] Card editor and public profile
- [ ] QR and vCard
- [ ] NFC device testing
- [ ] Deployment and security verification

## License
No open-source license has been selected. All rights are reserved unless a license is added explicitly.