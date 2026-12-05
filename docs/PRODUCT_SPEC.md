# Product Specification — BIZMINDMAKERS SMART CARDS

## Product objective
Build one secure, bilingual, multi-tenant platform through which organizations and individuals can create, publish, and manage digital business cards.

## Roles
- Platform Super Admin: manages platform-wide organizations, accounts, moderation, and audit.
- Tenant Owner: controls one tenant and assigns tenant roles.
- Tenant Admin: manages tenant members, cards, and settings.
- Editor: creates and edits assigned cards.
- Viewer: read-only tenant access.
- Public Visitor: can view published public card fields only.

## Card fields
A card may contain display name, professional title, organization, short biography, profile image, logo, public phone, WhatsApp number, public email, website, social links, address/map link, theme selection, and publication state. Optional fields remain absent when not supplied.

## Public card actions
Save contact (vCard), WhatsApp, Call, Email, open website/social links, open location, share card, and display/download QR. Only configured and explicitly public actions appear.

## Customer dashboard
Secure sign-in and account lifecycle; organization profile and member management according to role; create, edit, preview, publish, unpublish, and disable cards; manage public links and visual theme; download QR and vCard; view basic analytics.

## Platform dashboard
Search and manage tenants; view tenant/card status; suspend/reactivate tenants with audit trail; manage platform users and permissions; review security/audit events. No silent customer impersonation.

## Languages and visual design
Arabic is the default language with full RTL layout. English uses LTR. Visual direction: matte black, royal navy, restrained gold accents, and subtle glass surfaces. Interfaces must remain readable, keyboard-accessible, and responsive.

## Non-functional requirements
Server-side tenant isolation on every tenant-owned endpoint; explicit public-field allow-list; secure defaults, CSRF protection, rate limiting on authentication and public endpoints; automated tests for permissions, cross-tenant access, publication states, and data exposure; portable PostgreSQL schema and documented backup/export process.

## Out of scope for v1
Payments, subscriptions, native mobile applications, marketplace features, paid QR APIs, and unrestricted file uploads.
