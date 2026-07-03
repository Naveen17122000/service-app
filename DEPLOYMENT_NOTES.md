# Service Portal Deployment Notes

This zip contains the complete deployable application:

- `backend/` - Django REST Framework API, migrations, seed command, media folder placeholder, and `.env.example`.
- `frontend/` - React source, `package-lock.json`, `.env.example`, and production-ready `build/` output.
- `README.md` - full architecture, setup, API, test, and demo credential documentation.
- `AUDIT_REPORT.md` - HTML requirements audit, regenerated files, and verification results.

## Database

The database is represented by Django models and migrations in `backend/*/migrations/`.

For a quick local run without MySQL, set this in `backend/.env`:

```env
DB_ENGINE=sqlite
SQLITE_NAME=db.sqlite3
```

Then run:

```bash
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

For a new MySQL database:

```bash
CREATE DATABASE service_portal_db CHARACTER SET utf8mb4;
```

Then from `backend/`:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_demo_data
```

Update `.env` with your production database credentials and domains before deploying.

## Backend

Deploy `backend/` to a Python host such as Render, Railway, Fly.io, or an equivalent server.

Required environment variables are listed in `backend/.env.example`.

Typical start command:

```bash
python manage.py migrate && gunicorn core.wsgi:application
```

If the host does not include `gunicorn`, add it to `backend/requirements.txt` for that deployment target.

## Frontend

Deploy `frontend/build/` as a static site, or deploy the React source and run:

```bash
npm install
npm run build
```

Set `REACT_APP_API_BASE_URL` to your deployed backend URL, for example:

```bash
REACT_APP_API_BASE_URL=https://your-backend.example.com/api/v1
```

## Verification Already Run

- React production build passed.
- Django system check passed.
- Django migration dry-run found no pending model changes.
- 16 backend tests passed with a temporary SQLite test database.
- MySQL-backed tests require a running MySQL server at the configured host.
