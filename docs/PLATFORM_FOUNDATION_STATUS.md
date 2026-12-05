# Platform Foundation — Development Status

Date: 2026-12-06
Branch: `feature/platform-foundation-v1`

## Completed foundation
- Django 5.2, Django REST Framework, PostgreSQL 16 CI service.
- Custom email-based Django user model and committed initial migrations.
- Tenant, Membership, Card, and CardLink models.
- Server-side tenant membership lookup and role hierarchy.
- Public-card lookup restricted to published cards in active tenants.
- CSRF bootstrap endpoint and CSRF-protected registration/login.
- Session-based login/logout and current-user endpoint.
- Registration creates the account, tenant workspace, and owner membership atomically.
- Current-user response lists active workspaces and the caller's role.
- Tenant-scoped workspace read API.
- Tenant-scoped card list/create/read/update/delete API with viewer/editor/admin/owner thresholds.
- Card tenant assignment is server-controlled; client-supplied tenant IDs are not accepted as authority.
- Login and registration scoped throttles configured.
- Auth, tenant, and card API documentation added.

## Successful verification
GitHub Actions run: [Backend Validation](https://github.com/drmuhammednajeeb/bizmindmakers-smart-cards/actions/runs/47567999451)

The workflow completed successfully:
- `python manage.py makemigrations --check --dry-run`: no changes detected.
- `python manage.py check`: no issues.
- All project and Django migrations applied to a temporary PostgreSQL 16 database.
- `python manage.py test`: 26 tests passed.

The 26 tests include:
- User registration, duplicate registration rejection, CSRF enforcement, login, invalid credentials, logout, and unauthenticated profile access.
- Workspace membership access, inactive membership denial, and concealment of non-member tenant access.
- Tenant-scoped card listing, editor create/update, admin/owner delete threshold, cross-tenant object concealment, and rejection of client tenant spoofing.

## Important boundaries
- PostgreSQL is a disposable CI service. No persistent or production database has been provisioned.
- Session auth is intended for a same-origin browser application. Third-party clients need a separately designed authentication model.
- Email verification and password recovery are not implemented.
- DRF throttle storage uses Django's default cache. A shared Redis or equivalent cache is required for reliable global rate limits across multiple workers.
- Production TLS, secure-cookie settings, secret management, deployment, audit logging, monitoring, and penetration testing remain outstanding.
- The UI is not yet connected to these APIs.
- QR/NFC, vCard, lead capture, analytics, and public profile rendering remain outstanding.

## Next milestones
1. Implement membership invitation and role-management workflows with audit trails.
2. Add email verification and password-reset delivery.
3. Add link CRUD and public card detail API with explicit field allow-listing.
4. Integrate the Arabic/English frontend and tenant dashboard.
5. Add shared production throttling, deployment hardening, and security testing before production.
