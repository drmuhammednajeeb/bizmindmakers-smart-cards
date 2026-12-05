# BIZMINDMAKERS SMART CARDS — Backend Foundation

This directory contains the initial Django + Django REST Framework backend foundation using PostgreSQL.

## Current scope
- Custom email-based user model, defined before the first migration.
- Tenant and membership models with a unique membership constraint.
- Digital card and ordered contact-link models.
- Arabic default locale and Riyadh timezone.
- PostgreSQL configuration through environment variables.
- Focused tests for public-card visibility and tenant membership access.

## Local setup
1. Create and activate a Python virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set local values. Load those variables into the shell before running Django.
4. Create the PostgreSQL database and user matching the environment variables.
5. Generate and review the initial migrations: `python manage.py makemigrations accounts organizations cards`.
6. Run `python manage.py check`.
7. Apply migrations: `python manage.py migrate`.
8. Run tests: `python manage.py test`.
9. Create an administrator: `python manage.py createsuperuser`.

## Continuous integration
The `Backend Validation` workflow provisions a disposable PostgreSQL 16 service, installs the backend dependencies, generates the initial model migrations in the CI workspace, runs Django system checks, applies migrations, and executes the backend tests. CI-generated migrations are currently ephemeral; the reviewed migration files must be committed before a deployable release. The separate `Tests` workflow runs the browser-side Node test suite.

## Important security boundary
These models do not by themselves implement tenant isolation. Every future API queryset and mutation must scope records through memberships derived from the authenticated server-side user. Never accept a tenant ID or role from the browser as proof of access.

## Not implemented yet
- Reviewed and committed database migrations.
- API serializers, views, routes, and tenant-scoped permissions.
- Signup, email verification, password reset, and session hardening.
- Admin UI beyond Django's built-in admin.
- Docker, deployment, QR generation, and vCard integration.
- Public-card endpoint and cache/privacy policy.

No production deployment or customer database migration has been run from this repository change.
