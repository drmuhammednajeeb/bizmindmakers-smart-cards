# Platform Foundation — Development Status

Date: 2026-12-05
Branch: `feature/platform-foundation-v1`
Base: `preview/visual-card-v1`

## Delivered in this branch
- Added a Django 5.2 / Django REST Framework / PostgreSQL backend scaffold under `backend/`.
- Added a custom email-based Django user model before the first migration is committed.
- Added Tenant and Membership models, with unique user-per-tenant membership and role values.
- Added Card and CardLink models, including draft/published/disabled states.
- Added a server-side tenant membership gate that conceals unauthorized tenant access with 404 behavior.
- Added a public-card lookup helper that only resolves published cards in active tenants.
- Added focused Django tests for tenant access and public-card visibility.
- Added PostgreSQL-backed GitHub Actions workflow for backend checks and tests.
- Added CI-only test credentials; no production secrets or customer data are included.

## CI findings
- Python 3.13.18, Django 5.2.20, DRF 3.16.1, and psycopg 3.3.9 installed successfully in GitHub Actions.
- Django system checks passed with no issues.
- The first backend CI run failed at database schema creation because the custom user model has no committed initial migrations yet; Django attempted to create its many-to-many tables before the built-in auth tables.
- The workflow was corrected to generate initial model migrations in the temporary CI workspace before applying them. This correction is committed, but a successful run of the corrected workflow has not yet been verified.
- No backend test suite has yet been confirmed green.

## Not completed
- Reviewed and committed initial Django migrations.
- Successful end-to-end PostgreSQL CI run.
- DRF serializers, API views, URL routes, and role-specific write permissions.
- Signup, email verification, password reset, and session hardening.
- Authenticated card creation/editing and persistent dashboard integration.
- Public card frontend rendering from the API.
- QR generation, NFC device testing, lead capture, and analytics ingestion.
- Docker and production deployment configuration.
- Rate limiting, monitoring, data export/retention, and full security testing.

## Verification boundary
GitHub confirms repository files and commits. The Django system check passed in CI. Database migration and backend tests are not yet verified as successful. No production database has been provisioned or modified, and no production deployment is claimed.

## Next engineering milestones
1. Verify the corrected PostgreSQL CI workflow and fix any remaining failures.
2. Review and commit the generated initial Django migrations.
3. Implement and test DRF authentication and tenant-scoped permissions.
4. Add validated card CRUD endpoints and connect the editor to persistent storage.
5. Build public-card API rendering, QR generation, and vCard export.
6. Perform privacy, security, accessibility, and mobile-device tests before production.
