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
| GET | `/api/tenants/{tenant_slug}/cards/{card_id}/links/` | Active tenant member | List links belonging to this card |
| POST | `/api/tenants/{tenant_slug}/cards/{card_id}/links/` | Editor or higher | Add a validated link to this card |
| GET | `/api/tenants/{tenant_slug}/cards/{card_id}/links/{link_id}/` | Active tenant member | Read a link only if it belongs to this card and tenant |
| PUT/PATCH | `/api/tenants/{tenant_slug}/cards/{card_id}/links/{link_id}/` | Editor or higher | Replace or update a link with destination revalidation |
| DELETE | `/api/tenants/{tenant_slug}/cards/{card_id}/links/{link_id}/` | Editor or higher | Delete a link belonging to this card and tenant |
| GET | `/api/public/cards/{slug}/` | Public, no login | Return the allow-listed profile of a published card in an active tenant |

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


## Card links and public profile API

### Tenant-scoped link management

All link management routes are nested under both the workspace and the card. The server resolves the active workspace membership first, then scopes the card and link queries to that workspace. A link ID from another card or tenant is not sufficient to access the record.

- Viewers and higher can list/read links.
- Editors, admins, and owners can create, update, and delete links.
- Link fields are `kind`, `label`, `url`, `sort_order`, and `is_visible`. The record ID is server-generated.
- Links are not created by sending a nested array in the card payload; use the dedicated link endpoints.
- Updates revalidate the destination against the effective link kind, including when only the kind changes.

### Destination validation

- `whatsapp`: HTTPS only; supported WhatsApp hosts are `wa.me`, `api.whatsapp.com`, and `whatsapp.com`. A `wa.me` number path must contain 7–15 digits.
- `phone`: `tel:` scheme with a valid phone-number character set and 5–15 digits.
- `email`: `mailto:` scheme with a valid email address and no query/fragment.
- `website`, `social`, `location`, and `other`: HTTPS only.
- Executable schemes, HTTP destinations, credentials embedded in URLs, non-public IP addresses, localhost, and common internal host suffixes are rejected.

The API validates the destination format and scheme; it does not guarantee that an external website is trustworthy or available. The frontend should render external links with safe new-tab attributes (for example, `rel="noopener noreferrer"`) when opening a new tab.

### Public profile endpoint

`GET /api/public/cards/{slug}/`

No account is required. The endpoint returns only cards whose status is `published` and whose tenant is active. Draft cards, disabled cards, unknown slugs, and cards belonging to inactive tenants return 404.

The public serializer is a separate allow-list and does not expose tenant IDs, membership data, internal card IDs, publication status, timestamps, or hidden links. Only links with `is_visible=true` are returned, ordered by `sort_order` and then ID. Profile contact fields (phone, email, website, location) are public by design when populated on a published card; do not place private contact information in those fields.

Public response shape:

```json
{
  "slug": "sample-profile",
  "display_name": "Sample Profile",
  "job_title": "Consultant",
  "company": "Example Company",
  "bio": "Public profile text",
  "phone": "+966500000000",
  "email": "hello@example.com",
  "website": "https://example.com",
  "location": "Jeddah",
  "links": [
    {
      "kind": "whatsapp",
      "label": "WhatsApp",
      "url": "https://wa.me/966500000000",
      "sort_order": 1
    }
  ]
}
```

The public endpoint has a scoped DRF throttle of 120 requests/hour per configured throttle identity. Its current cache backend is Django's default cache; configure shared cache infrastructure before multi-worker production use.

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
- Registration throttle: 3 requests/hour per configured DRF throttle identity.\n- Public card throttle: 120 requests/hour per configured DRF throttle identity.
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
