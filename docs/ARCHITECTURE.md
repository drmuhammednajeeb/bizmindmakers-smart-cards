# Architecture Baseline — Django / PostgreSQL

## Product shape
One platform serves multiple independent customers (tenants). A tenant may own one or more digital cards. A platform administrator manages tenants and platform-level settings.

## Selected application stack
- Python 3.13+.
- Django 5.2 for backend and administration.
- Django REST Framework for API endpoints.
- PostgreSQL as the relational database.
- HTML, CSS, and JavaScript for the browser experience.
- Docker for reproducible local and deployment environments (planned).
- GitHub Actions for CI and deployment automation (deployment is not yet verified).

This is the current technical direction and replaces the earlier Cloudflare Pages / Workers / D1 proposal. Supabase is not part of this architecture.

## Domain model
- `accounts.User`: custom email-based authentication model. It must be configured before the first migration.
- `organizations.Tenant`: independent customer/workspace.
- `organizations.Membership`: user-to-tenant relationship and tenant role.
- `cards.Card`: public-facing digital identity owned by a tenant.
- `cards.CardLink`: ordered contact and social links belonging to a card.
- Future: themes, analytics_events, audit_logs.

## Tenant isolation
Every tenant-owned record must be scoped through a verified server-side membership. The authenticated user and active membership determine the allowed tenant scope. Client-provided tenant identifiers are selectors only, never proof of access. Querysets and mutations must enforce the scope independently; UI hiding is not authorization.

Membership roles model owner, administrator, editor, and viewer. The initial API enforces viewer read, editor create/update, and administrator/owner delete thresholds on tenant-scoped card routes. Membership records are resolved server-side; insufficient or missing tenant membership is concealed as not found. The role-management and invitation endpoints, broader adversarial tests, and production security review remain outstanding.

## Public card behavior
A public card uses a stable slug. Only cards with status `published` and an active tenant may be returned by public endpoints. Draft, disabled, and inactive-tenant cards must return not-found behavior without leaking profile data. Public serializers must explicitly whitelist fields.

## QR, NFC, and vCard
- QR encodes the canonical public HTTPS card URL.
- NFC tags store that same URL; they do not contain profile data or credentials.
- vCard files are generated from validated fields, with escaping for special characters and line breaks.
- QR and vCard production behavior is not implemented yet.

## Deployment and operations
PostgreSQL backups, migrations, environment variables, HTTPS, logging, shared-cache rate limits, data export, and retention policies must be defined before production. The current browser API uses Django sessions and CSRF protection. DRF login and registration throttles currently use the default local cache and are not globally coordinated across multiple workers. Never commit real secrets. Free-tier limits and provider commercial terms must be checked before selecting a production host.

## Non-goals for the first release
- Paid subscriptions or payment processing.
- Native mobile applications.
- Storing payment credentials.
- Unrestricted public file uploads.
- Third-party analytics trackers by default.
