# Platform Foundation — Development Status

Date: 2026-12-05
Branch: `feature/platform-foundation-v1`

## Completed foundation
- Django 5.2, Django REST Framework, PostgreSQL 16 CI service.
- Custom email-based Django user model and committed migrations.
- Tenant, Membership, Invitation, MembershipAuditEvent, Card, and CardLink models.
- Server-side tenant membership lookup and role hierarchy.
- Public-card lookup restricted to published cards in active tenants.
- CSRF bootstrap endpoint and CSRF-protected registration/login.
- Session-based login/logout and current-user endpoint.
- Registration creates the account, tenant workspace, and owner membership atomically.
- Current-user response lists active workspaces and the caller's role.
- Tenant-scoped workspace read API.
- Tenant-scoped card list/create/read/update/delete API.
- Workspace member list endpoint with credential-safe serialization.
- Seven-day, single-use workspace invitations with hashed tokens and authenticated email matching.
- Invitation creation, listing, revocation, and acceptance endpoints.
- Role management with owner/admin boundaries; owner memberships cannot be demoted or deactivated through these endpoints.
- Tenant-scoped audit events for invitation and membership changes.
- Login and registration scoped throttles configured.
- Authentication, tenant API, invitation, and role-management documentation.

## Successful verification
Latest Backend Validation run: [GitHub Actions — Backend Validation](https://github.com/drmuhammednajeeb/bizmindmakers-smart-cards/actions/runs/47568797414)

The workflow completed successfully against a temporary PostgreSQL 16 service:
- `python manage.py makemigrations --check --dry-run`: passed.
- `python manage.py check`: passed with no issues.
- All migrations, including `organizations.0002_invitation_membershipauditevent`, applied successfully.
- `python manage.py test`: **36 tests passed**.

The separate browser-side Node test workflow also passed for the same branch head.

## Important boundaries
- PostgreSQL is a disposable CI service. No persistent or production database has been provisioned.
- Session auth is intended for a same-origin browser application. Third-party clients need a separately designed authentication model.
- Invitation email delivery is not connected. The create-invitation endpoint returns the one-time raw token to the authorized inviter; a delivery provider and frontend invitation-link flow remain to be built.
- Invitation acceptance requires an existing authenticated account whose email matches the invitation. Invite-based account registration is not implemented.
- Ownership transfer and an audit-log read endpoint are not implemented.
- Email verification and password recovery are not implemented.
- DRF throttle storage uses Django's default cache. A shared Redis or equivalent cache is required for reliable global rate limits across multiple workers.
- Production TLS, secure-cookie settings, secret management, deployment, monitoring, and penetration testing remain outstanding.
- The UI is not yet connected to these APIs.
- QR/NFC, vCard, lead capture, analytics, and public profile rendering remain outstanding.

This is a tested development backend foundation, not a production-ready service.

## Next milestones
1. Add email verification, password recovery, and invitation email delivery.
2. Add link CRUD and the public card detail API with explicit field allow-listing.
3. Integrate the Arabic/English frontend and tenant dashboard.
4. Add shared production throttling, deployment hardening, monitoring, and security testing before production.
