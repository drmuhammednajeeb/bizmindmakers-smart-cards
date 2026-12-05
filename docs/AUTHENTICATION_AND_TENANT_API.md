# Authentication and Tenant API

Status: implemented on `feature/platform-foundation-v1`; CI-validated against PostgreSQL 16. This is not a production-readiness declaration.

## Authentication model

The browser API uses Django server-side sessions and Django REST Framework `SessionAuthentication`. The session identifier is held in an HttpOnly cookie. State-changing browser requests must send the CSRF token in `X-CSRFToken`.

This is a same-origin browser-session design. It is not a bearer-token API and should not be exposed to third-party clients without a separately reviewed authentication design.

## CSRF bootstrap

`GET /api/auth/csrf/`

Returns a CSRF cookie. Read the cookie in the browser and send its value in the `X-CSRFToken` header for registration, login, logout, and authenticated unsafe requests. Do not disable CSRF to make a client integration work.

## Endpoints

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/api/auth/csrf/` | Public | Set CSRF cookie |
| POST | `/api/auth/register/` | Public + CSRF + throttle | Create account, workspace, and owner membership in one transaction; starts session |
| POST | `/api/auth/login/` | Public + CSRF + throttle | Authenticate by email and start session |
| POST | `/api/auth/logout/` | Authenticated + CSRF | End current session |
| GET | `/api/auth/me/` | Authenticated | Current user and active workspace memberships |
| POST | `/api/invitations/accept/` | Authenticated invited account | Accept a matching, valid, unused invitation |
| GET | `/api/tenants/{tenant_slug}/` | Active tenant member | Workspace summary and caller role |
| GET | `/api/tenants/{tenant_slug}/members/` | Active tenant member | List workspace members without credential data |
| PATCH | `/api/tenants/{tenant_slug}/members/{membership_id}/` | Admin or owner | Change an eligible non-owner member role |
| DELETE | `/api/tenants/{tenant_slug}/members/{membership_id}/` | Admin or owner | Deactivate an eligible member |
| GET | `/api/tenants/{tenant_slug}/invitations/` | Active tenant member | List pending, unexpired invitations |
| POST | `/api/tenants/{tenant_slug}/invitations/` | Admin or owner | Create a seven-day invitation |
| POST | `/api/tenants/{tenant_slug}/invitations/{id}/revoke/` | Admin or owner | Revoke a pending invitation in this workspace |
| GET | `/api/tenants/{tenant_slug}/cards/` | Viewer or higher | List cards belonging only to that tenant |
| POST | `/api/tenants/{tenant_slug}/cards/` | Editor or higher | Create a card; tenant is assigned server-side |
| GET | `/api/tenants/{tenant_slug}/cards/{id}/` | Active tenant member | Read a card in that tenant |
| PUT/PATCH | `/api/tenants/{tenant_slug}/cards/{id}/` | Editor or higher | Update a card in that tenant |
| DELETE | `/api/tenants/{tenant_slug}/cards/{id}/` | Admin or owner | Delete a card in that tenant |

## Registration payload

```json
{
  "email": "owner@example.com",
  "password": "a-unique-password-of-12-or-more-characters",
  "full_name": "Account Owner",
  "workspace_name": "Example Company"
}
```

Registration validates the password using Django's configured validators. Account, tenant, and owner membership are created atomically. Workspace slugs are generated server-side.

## Invitation lifecycle

1. An owner or admin creates an invitation for an email address and eligible role.
2. The API returns a one-time raw token in the creation response. The token is not stored; only its SHA-256 digest is persisted.
3. The inviter must deliver the token through a trusted channel. Email delivery and frontend invitation-link handling are not connected yet.
4. The invitee must sign in to an existing account whose email matches the invitation, then submit the token to `POST /api/invitations/accept/`.
5. Invitations expire after seven days, are single-use, and can be revoked. Creating a replacement invitation revokes any previous pending invitation for the same email and workspace.

Invitation acceptance does not create a new account. Invite-based registration and email verification are not implemented.

## Authorization rules

- Roles are evaluated server-side from the active Membership record.
- The browser cannot select the tenant for a new card; the URL's tenant membership determines it.
- Card reads and writes always filter by the authorized tenant.
- Missing membership, inactive membership, inactive tenant, or insufficient role are concealed as HTTP 404 for tenant-scoped routes.
- Viewer: read.
- Editor: read and create/update cards.
- Admin: read, create/update, and delete cards; manage editor/viewer members and invitations for editor/viewer roles.
- Owner: all admin capabilities, plus management of admin membership and invitations.
- Admins cannot modify peer administrators. Owner memberships cannot be demoted or deactivated through these APIs. Ownership transfer is not implemented.
- Membership changes and invitation creation, acceptance, and revocation create tenant-scoped audit events. An audit-log read API is not implemented.
- The global Django superuser remains an operational administrator and must be protected separately.

## Current controls and limits

- Login throttle: 5 requests/hour per configured DRF throttle identity.
- Registration throttle: 3 requests/hour per configured DRF throttle identity.
- Throttle storage currently uses Django's default cache configuration. For multi-worker production deployments, configure a shared Redis or equivalent cache before relying on global rate limits.
- Secure and HTTPS-only cookies are controlled by `DJANGO_SECURE_COOKIES=true` after TLS is enabled.
- HTTPS redirect is controlled by `DJANGO_SECURE_SSL_REDIRECT=true` only after the deployment proxy/TLS configuration is correct.
- Session cookie is HttpOnly; CSRF cookie remains readable by the same-origin frontend so it can set the request header.

## Not yet implemented

- Email verification and account activation workflow.
- Password reset / recovery email delivery.
- Invitation email delivery and frontend invitation-link flow.
- Ownership transfer and audit-log read API.
- MFA, social login, API tokens, and third-party client authentication.
- Shared production cache, WAF, edge rate limiting, security monitoring, and penetration testing.
- Production deployment, TLS termination, and production secret management.

Do not describe this foundation as production-ready until those items and the full security review are completed.
