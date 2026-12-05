# BIZMINDMAKERS SMART CARDS — Backend Foundation

This directory contains the initial Django + Django REST Framework backend foundation using PostgreSQL.

## Current scope
- Custom email-based user model, defined before the first migration.
- Tenant and membership models with a unique membership constraint.
- Digital card and ordered contact-link models.
- Arabic default locale and Riyadh timezone.
- PostgreSQL configuration through environment variables.

## Local setup
1. Create and activate a Python virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set local values. Load those variables into the shell before running Django.
4. Create the PostgreSQL database and user matching the environment variables.
5. Run `python manage.py check`.
6. Generate initial migrations only after reviewing the models: `python manage.py makemigrations accounts organizations cards`.
7. Apply migrations: `python manage.py migrate`.
8. Create an administrator: `python manage.py createsuperuser`.

## Important security boundary
These models do not by themselves implement tenant isolation. Every future API queryset and mutation must scope records through memberships derived from the authenticated server-side user. Never accept a tenant ID or role from the browser as proof of access.

## Not implemented yet
- API serializers, views, routes, and tenant-scoped permissions.
- Signup, email verification, password reset, and session hardening.
- Admin UI beyond Django's built-in admin.
- Migrations, automated tests, Docker, deployment, QR generation, and vCard integration.
- Public-card endpoint and cache/privacy policy.

No production deployment or database migration has been run from this repository change.
