# Platform Foundation — Development Status

Date: 2026-12-06
Branch: `feature/platform-foundation-v1`

## Completed foundation
- Django 5.2, Django REST Framework, PostgreSQL 16 CI service.
- Custom email-based Django user model and committed migrations.
- Tenant, Membership, Invitation, MembershipAuditEvent, Card, and CardLink models.
- Server-side tenant membership lookup and role hierarchy.
- CSRF-protected session authentication, registration, login, logout, and current-user endpoint.
- Atomic account, workspace, and owner-membership registration.
- Tenant-scoped workspace, member, invitation, card, and card-link APIs.
- Seven-day, single-use workspace invitations with hashed tokens and authenticated email matching.
- Role management with owner/admin boundaries and tenant-scoped membership audit events.
- Tenant-scoped card CRUD with tenant ownership derived server-side.
- Card-link CRUD with nested tenant/card scoping and editor-level write permissions.
- Kind-aware link destination validation for WhatsApp, phone, email, website, social, location, and other links.
- Public card detail endpoint with a separate allow-listed serializer.
- Public cards resolve only when published and the owning tenant is active.
- Public response excludes hidden links and internal tenant/card management fields.
- Scoped public-profile request throttle.
- Documentation for authentication, tenant boundaries, invitation lifecycle, link management, and public response contract.

## Successful verification
Latest Backend Validation run: [GitHub Actions — Backend Validation](https://github.com/drmuhammednajeeb/bizmindmakers-smart-cards/actions/runs/47569733016)

At commit `4807c2091f66c7452c391ffd1ef2a8b5c4240ccc`, the workflow completed successfully against a temporary PostgreSQL 16 service:
- `python manage.py makemigrations --check --dry-run`: passed.
- `python manage.py check`: passed with no issues.
- All committed migrations applied successfully.
- `python manage.py test`: **46 tests passed**.
- Browser-side Node tests passed.

The link validator was subsequently tightened to reject non-public IP addresses and common internal hostnames, and tests were expanded for valid phone/email links. Documentation was also updated. Those later commits require a fresh final CI run before this document's current branch head can be considered fully verified.

## API boundaries and security
- Link routes are nested under tenant, card, and link identifiers; every lookup is scoped to the authenticated tenant membership.
- Viewers can read links; editors and above can create, update, and delete links.
- Public profile output uses a dedicated serializer allow-list and returns only visible links for published cards in active tenants.
- Public profile contact fields are intentionally public when populated. Do not store private contact data in a published card.
- Link validation blocks executable schemes, non-HTTPS web destinations, non-public IP addresses, localhost/internal hostnames, and mismatched WhatsApp/phone/email destination formats.
- Validation does not certify the reputation or availability of external websites.
- Public API throttling currently uses Django's default cache; shared Redis or equivalent is needed for reliable multi-worker global throttling.

## Important boundaries
- PostgreSQL is a disposable CI service. No persistent or production database has been provisioned.
- The API is not yet connected to the Arabic/English customer dashboard or public visual card page.
- QR generation, vCard download, NFC device testing, lead capture, and analytics are not implemented.
- Invitation email delivery, email verification, password recovery, ownership transfer, and audit-log read API are not implemented.
- Session authentication is designed for same-origin browser use, not third-party clients.
- Production TLS, secure-cookie configuration, secrets management, shared cache, deployment, monitoring, and penetration testing remain outstanding.

This is a tested development backend foundation, not a production-ready service.

## Next milestones
1. Connect the public card endpoint to the responsive Arabic/English card frontend.
2. Build the tenant card editor and central platform administration dashboard.
3. Add QR generation and vCard export, then validate real NFC tag writing/reading.
4. Implement email verification, password recovery, invitation email delivery, and audit-log review.
5. Complete production infrastructure, observability, and independent security review.
