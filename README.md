# Service Request & Project Management Portal

A full-stack, role-based service request and project management system built with
**Django REST Framework** (backend, Tier 2 + Tier 3 via MySQL) and **React.js**
(frontend, Tier 1), secured with **JWT authentication**.

This single document is the complete implementation guide: architecture, database
design, API reference, step-by-step setup, and the reasoning behind every major
decision. Everything described here is already implemented in the `backend/` and
`frontend/` folders.

---

## Visual Reference

Use these reference images to understand the application structure before running
or deploying the project.

### System Architecture

![Service Portal system architecture](docs/reference-images/system-architecture.svg)

The frontend React application communicates with the Django REST API using JWT
authentication. The backend can run locally with SQLite or be configured for
MySQL in deployment environments.

### Role-Based Workflow

![Service Portal role-based workflow](docs/reference-images/role-flow.svg)

The application has separate workflows for clients, admins, and developers.
Each role sees only the actions allowed by backend RBAC rules.

### Service Request Lifecycle

![Service request lifecycle](docs/reference-images/request-lifecycle.svg)

Service requests move through validated status transitions from `open` to
`closed`. Resolution notes are required before a request can be marked
`resolved`.

---

## 1. Architecture Overview

```
┌─────────────────────┐      JWT (Bearer)      ┌──────────────────────────┐      ORM       ┌─────────────┐
│   React.js (Tier 1)  │ ───────────────────▶  │  Django REST API (Tier 2) │ ─────────────▶ │ MySQL (T3)  │
│  - Admin Dashboard   │ ◀───────────────────  │  - 6 apps, RBAC, signals  │ ◀───────────── │  6 tables   │
│  - Developer Tasks   │     JSON over HTTPS    │  - state machine          │                │             │
│  - Client Portal     │                        │  - notification engine    │                │             │
└─────────────────────┘                         └──────────────────────────┘                └─────────────┘
```

### Backend apps (one per domain - Single Responsibility Principle)

| App                | Responsibility                                              |
|--------------------|--------------------------------------------------------------|
| `users`            | Custom User model, registration, JWT login, RBAC permission classes |
| `projects`         | Project CRUD, scoped per role                                |
| `service_requests` | Core domain: ServiceRequest model, state machine, viewset, custom signals |
| `attachments`      | File upload/listing per request                              |
| `notifications`    | Listens to signals, creates Notification rows                |
| `activity_logs`    | Listens to signals, writes an immutable audit trail          |

`service_requests` defines three custom Django signals
(`request_created`, `request_status_changed`, `request_assigned`) and **never**
imports `notifications` or `activity_logs`. Those two apps connect their own
receivers in `AppConfig.ready()` - this is the Observer pattern, and it keeps the
three apps fully decoupled.

---

## 2. Database Schema (3NF, 6 tables)

| # | Table          | Key columns                                                                 |
|---|-----------------|------------------------------------------------------------------------------|
| 1 | `users_user`         | id, username, email (unique), password, role (admin/developer/client), phone, company_name, created_at |
| 2 | `projects_project`   | id, name, description, client_id → User, status, start_date, end_date, created_at, updated_at |
| 3 | `service_requests_servicerequest` | id, title, description, priority, status, client_id → User, assigned_to_id → User (nullable), project_id → Project (nullable), resolution_notes, due_date, created_at, updated_at |
| 4 | `attachments_attachment` | id, service_request_id → ServiceRequest, file, original_filename, file_size, uploaded_by_id → User, uploaded_at |
| 5 | `notifications_notification` | id, user_id → User, service_request_id → ServiceRequest (nullable), message, is_read, created_at |
| 6 | `activity_logs_activitylog` | id, service_request_id → ServiceRequest, user_id → User (nullable), action, timestamp |

All foreign keys used in filters (`client`, `assigned_to`, `user`, `service_request`,
`status`, `priority`) are indexed. `status` and `priority` are restricted via
`TextChoices`, enforced at both the serializer and database level.

### Status state machine (`ServiceRequest.ALLOWED_TRANSITIONS`)

```
open ──▶ assigned ──▶ in_progress ──▶ resolved ──▶ closed
  │                        ▲                │
  └────────────────────────┘                └──▶ in_progress (re-open)
            (direct assign+start)
```

Enforced in `ServiceRequestSerializer.validate()` - illegal transitions return
`400 Bad Request`. Marking a request `resolved` requires non-empty
`resolution_notes`.

---

## 3. Role-Based Access Control (RBAC)

| Action                                   | Admin | Developer (assigned) | Client (owner) |
|-------------------------------------------|:---:|:---:|:---:|
| Register / Login                          | -   | ✅ | ✅ |
| Create service request                    | ❌  | ❌ | ✅ |
| View own requests                         | all | assigned only | own only |
| Update status / resolution notes          | ✅  | ✅ | ❌ |
| Assign developer                          | ✅  | ❌ | ❌ |
| Delete request                            | ✅  | ❌ | ❌ |
| Create / edit projects                    | ✅  | ❌ | ❌ (read own) |
| View admin analytics (`/requests/stats/`) | ✅  | ❌ | ❌ |
| Upload / view attachments                 | ✅  | assigned only | own only |
| View activity log                         | ✅  | assigned only | own only |

RBAC is enforced server-side via `users/permissions.py`
(`IsAdmin`, `IsDeveloper`, `IsClient`, `IsAdminOrReadOnly`) and
`service_requests/permissions.py` (`ServiceRequestObjectPermission`) - hiding a
button in the UI is never the only protection.

---

## 4. API Reference (versioned under `/api/v1/`)

### Authentication
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/auth/register/` | Public | Register as `client` or `developer` (admin self-registration blocked) |
| POST | `/auth/login/` | Public | Returns `access` + `refresh` JWT with custom claims (`role`, `name`, `email`) + user object |
| POST | `/auth/token/refresh/` | Public (valid refresh token) | Returns a new access token |
| GET/PUT/PATCH | `/auth/profile/` | Authenticated | View/update own profile |
| GET | `/users/developers/` | Admin | List developers (assignment dropdown) |
| GET | `/users/clients/` | Admin | List clients (project-creation dropdown) |

### Projects
| Method | Endpoint | Access |
|---|---|---|
| GET | `/projects/` | Role-scoped list |
| POST | `/projects/` | Admin |
| GET/PUT/PATCH/DELETE | `/projects/{id}/` | Admin write, role-scoped read |

### Service Requests (core domain)
| Method | Endpoint | Access |
|---|---|---|
| GET | `/requests/` | Role-scoped list (filter by `status`, `priority`, `assigned_to`, `project`, `client`; search `title`/`description`; order by `created_at`, `priority`, `status`) |
| POST | `/requests/` | Client only |
| GET | `/requests/{id}/` | Owner / assignee / admin |
| PATCH | `/requests/{id}/` | Owner-restricted (client: none after submit; developer: `status`+`resolution_notes`; admin: all) |
| DELETE | `/requests/{id}/` | Admin only |
| POST | `/requests/{id}/assign/` | Admin only - body `{"assigned_to": <user_id>}` |
| GET | `/requests/stats/` | Admin only - aggregated counts by status/priority/developer |

### Attachments & Activity (nested under a request)
| Method | Endpoint | Access |
|---|---|---|
| GET/POST | `/requests/{id}/attachments/` | Owner / assignee / admin (5 MB max file size) |
| GET | `/requests/{id}/activity/` | Owner / assignee / admin (read-only, immutable) |

### Notifications
| Method | Endpoint | Access |
|---|---|---|
| GET | `/notifications/` | Own notifications |
| PATCH | `/notifications/{id}/read/` | Mark one as read |
| POST | `/notifications/read-all/` | Mark all as read |

All error responses follow:
```json
{ "success": false, "message": "Human-readable summary", "errors": { "field": ["..."] } }
```

---

## 5. Notification & Audit Engine (Observer pattern)

| Signal | Fired when | `notifications` receiver | `activity_logs` receiver |
|---|---|---|---|
| `request_created` | Client submits a new request | Notifies every admin | Logs "Request created by ..." |
| `request_assigned` | Admin assigns/reassigns a developer | Notifies the developer | Logs "Assigned to ... by ..." |
| `request_status_changed` | Status field changes via update or assign | Notifies the client when status becomes `in_progress`, `resolved`, or `closed` | Logs "Status changed from X to Y by ..." |

---

## 6. Step-by-Step Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- MySQL 8+ (running locally or remotely)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env: set DB_NAME, DB_USER, DB_PASSWORD, SECRET_KEY, FRONTEND_URL

# Create the MySQL database (one-time):
#   mysql -u root -p -e "CREATE DATABASE service_portal_db CHARACTER SET utf8mb4;"

python manage.py migrate
python manage.py createsuperuser   # optional - or use seed_demo_data below
python manage.py seed_demo_data    # creates demo users/projects/requests
python manage.py runserver
```
Backend runs at `http://127.0.0.1:8000/`. Admin site: `/admin/`.

### Frontend
```bash
cd frontend
cp .env.example .env   # REACT_APP_API_BASE_URL=http://127.0.0.1:8000/api/v1
npm install
npm start
```
Frontend runs at `http://localhost:3000/`.

### Demo credentials (after `seed_demo_data`)
| Role | Email | Password |
|---|---|---|
| Admin | admin@portal.com | Admin@1234 |
| Client | client1@portal.com | Client@1234 |
| Client | client2@portal.com | Client@1234 |
| Developer | dev1@portal.com | Dev@1234 |
| Developer | dev2@portal.com | Dev@1234 |

---

## 7. Running Tests

```bash
cd backend
python manage.py test
```
16 tests cover: registration validation, JWT login/claims, RBAC scoping
(client/developer/admin visibility), the status state-machine (valid/invalid
transitions, required resolution notes), assignment side effects, and the
admin stats aggregation endpoint.

---

## 8. Performance Notes

- `select_related("client", "assigned_to", "project")` on every
  `ServiceRequest` queryset collapses N+1 queries into a single JOIN.
- `/requests/stats/` does all aggregation in SQL via `annotate(Count(...))` -
  no client-side number crunching.
- Pagination (`PageNumberPagination`, 20/page) on every list endpoint.
- Database indexes on every FK and on `(status, priority)`.

---

## 9. Production Considerations / Future Work

- Move file storage (`attachments`) from local disk to S3 / Cloudflare R2.
- Add WebSocket (Django Channels - `asgi.py` is already wired) for live
  notification push instead of 30s polling.
- Add rate limiting (`django-ratelimit`) on `/auth/login/` and `/auth/register/`.
- Add a comments/messages table for client↔developer threaded discussion per
  request (would be Table 7, following the same pattern as `attachments`).
- CI pipeline running `python manage.py test` and `npm run build` on every PR.
- Switch `CORS_ALLOWED_ORIGINS` and `ALLOWED_HOSTS` to the real production
  domain(s) before deployment; never use `*`.
