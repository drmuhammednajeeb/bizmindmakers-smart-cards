# Authentication and Tenant API

Status: implemented on `feature/platform-foundation-v1`; validated by GitHub Actions before production use.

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
| GET | `/api/tenants/{tenant_slug}/` | Active tenant member | Workspace summary and caller role |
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

## Authorization rules

- Roles are evaluated server-side from the active Membership record.
- The browser cannot select the tenant for a new card; the URL's tenant membership determines it.
- Card reads and writes always filter by the authorized tenant.
- Missing membership, inactive membership, inactive tenant, or insufficient role are concealed as HTTP 404 for tenant-scoped routes.
- Viewer: read.
- Editor: read and create/update.
- Admin and owner: read, create/update, and delete.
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
- MFA, social login, API tokens, and third-party client auth.
- Shared production cache, WAF, edge rate limiting, audit log, and security monitoring.
- Invitation workflow and membership/role management endpoints.
- Production deployment, TLS termination, secret management, and penetration testing.

Do not describe this foundation as production-ready until those items and the full security review are completed.
