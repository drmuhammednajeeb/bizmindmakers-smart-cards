# Platform Foundation — Development Status

Date: 2026-12-05
Branch: `feature/platform-foundation-v1`
Base: `preview/visual-card-v1`

## Delivered in this branch
- Added a Django 5.2 / Django REST Framework / PostgreSQL backend scaffold under `backend/`.
- Added a custom email-based Django user model before any initial migration is generated.
- Added Tenant and Membership models, with unique user-per-tenant membership and role values.
- Added Card and CardLink models, including draft/published/disabled states.
- Added a server-side tenant membership gate that conceals unauthorized tenant access with 404 behavior.
- Added a public-card lookup helper that only resolves published cards in active tenants.
- Added focused Django tests for tenant access and public-card visibility.
- Updated the README and architecture document to select Django/PostgreSQL and explicitly supersede the earlier Cloudflare D1 proposal.
- Added an environment-variable template; no secrets or real customer data are included.

## Not completed
- Dependencies have not been installed in a controlled runtime.
- Django system checks and tests have not been executed.
- Initial migrations have not been generated or reviewed.
- No PostgreSQL server or database has been provisioned or modified.
- DRF serializers, API views, URL routes, and role-specific write permissions are not implemented.
- No signup, email verification, password reset, dashboard, QR production flow, or real vCard integration exists yet.
- Docker and production deployment are not configured.

## Verification boundary
GitHub confirmed the files were created on the feature branch. This is repository-level verification only. It is not a successful application build, migration, test run, or deployment.

## Next engineering step
Create and review the initial Django migrations, then run `manage.py check` and the test suite against a disposable PostgreSQL database. Only after those pass should API endpoints and tenant-scoped DRF permissions be added.
