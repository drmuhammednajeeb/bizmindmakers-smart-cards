# Architecture — Clean Rebuild

## 1. Product topology
A single application serves multiple independent customer organizations (tenants). Each tenant can have multiple users, memberships, and digital cards. Platform operators have a separate platform-level permission scope.

## 2. Application components
- Django project: configuration, routing, security middleware, admin integration.
- Accounts app: custom user identity, email-based login, account lifecycle.
- Organizations app: tenant records, memberships, role checks, tenant-scoped access helpers.
- Cards app: cards, public profile fields, links, themes, publication state.
- Analytics app: privacy-conscious aggregate events.
- Audit app: security-relevant administrative activity.
- API layer: DRF serializers, views, URL namespaces, permissions, throttling.
- Frontend: accessible responsive web interface consuming the API.

## 3. Database and tenancy
PostgreSQL is the relational source of truth. Every tenant-owned record must have a non-null tenant foreign key and database constraints where applicable. Querysets must be tenant-scoped on the server. A browser-supplied tenant identifier may select among memberships but never grants access.

Membership roles for the first release:
- OWNER: full tenant control, including ownership-sensitive operations.
- ADMIN: manage users, cards, and tenant settings.
- EDITOR: create and edit cards.
- VIEWER: read tenant dashboard data.

Platform administration is distinct from tenant membership. Platform staff privileges must be explicit and audited.

## 4. Public card contract
Public access is limited to cards with published status and active tenant status. Public serializers use an explicit allow-list; internal IDs, private contact fields, draft data, and tenant administration data are never serialized. Public slugs must be unique and unguessable enough to resist enumeration. Disabled or unpublished cards return not-found behavior.

## 5. Authentication and authorization
Use Django's secure password hashing and server-managed sessions initially. Apply CSRF protection to browser session endpoints. Email verification and password reset must use expiring, single-use tokens. Authorization is enforced in API permissions and queryset filtering, not merely in the UI.

## 6. QR, NFC, and vCard
- QR encodes the canonical public HTTPS URL and is generated without a paid external API.
- NFC tags store that same URL; no proprietary NFC backend is required.
- vCard is generated server-side from validated public contact fields with correct escaping and UTF-8 handling.
- No QR/NFC claim is considered tested until scanned on real devices.

## 7. Privacy and analytics
Collect only minimal events needed for card analytics. Avoid storing full IP addresses or unnecessary device fingerprints. Define retention and deletion behavior before production.

## 8. Delivery and portability
GitHub is the source of truth. CI must provision PostgreSQL, install pinned dependencies, run Django system checks, verify migrations, and execute tests. Deployment to Vercel is intentionally deferred until the application, database strategy, environment variables, and production checks are complete.

## 9. Free-tier constraint
Zero SAR is the initial budget constraint, not a promise of unlimited or permanent free infrastructure. Recheck provider quotas, data-region, backups, commercial terms, and sleep/usage limits before launch.
