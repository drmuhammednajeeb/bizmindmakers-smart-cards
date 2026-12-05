# Backend

The backend is being rebuilt with Django, Django REST Framework, and PostgreSQL.

## Requirements
- Python 3.12 or newer
- PostgreSQL 15 or newer
- Dependencies listed in `requirements.txt`

## Local setup
1. Create and activate a virtual environment.
2. Install `requirements.txt`.
3. Create a PostgreSQL database and a least-privilege database user.
4. Copy `.env.example` to `.env` and set local-only values.
5. Run `python manage.py check`.
6. Run `python manage.py migrate`.
7. Run `python manage.py test`.

Do not use production credentials locally or commit `.env`. PostgreSQL production hosting has not been provisioned.
