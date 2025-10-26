# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **Evidence Management System (EMS)** built with FastAPI and PostgreSQL. It's a role-based system for engineers to upload project evidence, auditors to review it, and admins to manage users. The entire application runs in Docker with a focus on security and JWT-based authentication.

## Technology Stack

- **Backend**: FastAPI (async) with SQLAlchemy 2.0 (async ORM)
- **Database**: PostgreSQL 15 (via asyncpg) - initialized by app code, not preloaded
- **Auth**: fastapi-users + python-social-auth (JWT + OpenID Connect for Google/OKTA)
- **Validation**: Pydantic v2
- **Security**: passlib (bcrypt), cryptography (JWT), tenacity (DB retry logic)
- **Deployment**: Docker + gunicorn + uvicorn (ASGI worker)

## Development Commands

### Running the Application
```bash
# Build and start the Docker container
docker compose up --build

# Access the application at http://localhost:8000
```

### Database Operations
- Database tables are auto-created on startup via `database.py` using `Base.metadata.create_all()`
- No seed data is preloaded - first registered user becomes admin
- PostgreSQL runs in a separate container (configured in docker-compose.yml)
- Database connection string: `postgresql+asyncpg://user:pass@host:5432/ems` (from .env)

### Testing
```bash
# Run tests (once implemented)
pytest

# Run with coverage
pytest --cov=app
```

## Architecture & Critical Design Patterns

### Role-Based Access Control (RBAC)
Four user roles with strict enforcement:
- **Admin (role=1)**: Full user management, can approve users and assign roles
- **Engineer (role=2)**: Create projects, upload evidence for their own projects only
- **Auditor (role=3)**: Read-only access to all projects and evidence
- **Guest (role=4)**: Default role for new registrations, must be approved by admin

RBAC is enforced via async dependencies:
- `get_current_admin` - admin-only endpoints
- `get_current_engineer` - engineer/admin access
- Engineer endpoints filter by `project.created_by = current_user.id`

### JWT Authentication Flow
1. `POST /api/auth/login` returns:
   - `access_token` (15 min lifetime)
   - `refresh_token` (HttpOnly cookie for security)
2. Refresh token rotation prevents token theft reuse
3. SSO via Google/OKTA (only if `SSO_ENABLED=true` in .env)

### Evidence File Storage
**Critical Security Pattern**:
- Files stored in `/app/data/evidence/` (Docker volume mount)
- Filename format: `{evidence_id}_{uuid4()}.ext` (e.g., `123_a1b2c3d4.png`)
- Evidence model uses JSONB field: `[{path: "evidence/123_uuid.png", orig: "report.pdf"}]`
- **No direct file URLs**: Access only via JWT-protected endpoint `GET /evidence/{id}/download/{file_index}`
- Frontend references are routes like `/evidence/123`, not file paths
- File validation: PDF/images only, max 20MB per file, max 5 files per upload

### Database Schema Relationships
```
users (id, email, hashed_password, role, is_approved)
  └──< projects (id, name, created_by FK, created_at)
  └──< evidence (id, title, description, files JSONB, component_id, created_by FK)
```

### Application Startup Flow
Defined in `app/main.py`:
1. Load environment config from `.env` (via `config.py`)
2. Create `/app/data` directory if missing
3. Initialize PostgreSQL connection (async engine)
4. Auto-create tables if database is empty
5. Configure SSO providers (conditional on `SSO_ENABLED`)

## Project Structure

```
ems/
├── app/
│   ├── main.py               # FastAPI app + startup events
│   ├── config.py             # Environment variable loading
│   ├── database.py           # Async engine, session maker, table initializer
│   ├── models/               # SQLAlchemy models (User, Project, Evidence)
│   ├── api/                  # REST endpoints
│   │   ├── auth/             # Login, SSO, registration
│   │   ├── users.py          # Admin-only user CRUD
│   │   ├── projects.py       # Project CRUD (role-filtered)
│   │   └── evidence.py       # File upload/download with JWT protection
│   ├── core/
│   │   ├── security.py       # JWT helpers, RBAC dependencies
│   │   └── sso.py            # SSO provider configuration
│   ├── static/               # Frontend JS/CSS assets
│   └── templates/            # Jinja2 templates (server-side rendered)
├── data/                     # Volume mount (DB + evidence files, gitignored)
├── .env.example              # Template for environment variables
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Important Implementation Rules

### User Registration & Approval
- `POST /api/auth/register` creates user with `role=4` (guest), `is_approved=false`
- **Exception**: First registered user is auto-approved as admin (role=1)
- Admin must approve users via `PATCH /api/users/{id}` to set `is_approved=true`

### Evidence Upload Constraints
- Engineers can only upload evidence for projects they created
- Validation rules (in Pydantic schemas):
  - File types: PDF, PNG, JPG, JPEG only
  - Max file size: 20MB per file
  - Max files per upload: 5
- Filenames are obfuscated using UUID4 to prevent path traversal attacks

### Frontend Role-Based UI
Server-side rendered via Jinja2 templates with conditional elements:
- Admin: Shows "User Management" tab
- Engineer: Shows "Create Project" button + evidence upload form
- Auditor: Read-only project list with evidence links
- Guest: "Request Access" button only

### Security Constraints
- **No preloaded data**: Database starts empty (no seed files)
- **No public evidence URLs**: All file access goes through JWT-protected endpoints
- **SSO token validation**: Server-side validation, not client-side only
- **Secrets management**: Never commit real secrets; use `.env.example` as template

## Environment Variables

Required in `.env`:
- `DATABASE_URL` - PostgreSQL async connection string
- `SECRET_KEY` - JWT signing key
- `SSO_ENABLED` - Enable/disable SSO (true/false)
- `SSO_CLIENT_ID_GOOGLE` - Google OAuth client ID (if SSO enabled)
- `SSO_CLIENT_SECRET_GOOGLE` - Google OAuth secret
- `SSO_CLIENT_ID_OKTA` - OKTA client ID (if SSO enabled)
- `SSO_CLIENT_SECRET_OKTA` - OKTA secret

## Deployment Notes

- Single application container + separate PostgreSQL container (not counted as "extra" per blueprint)
- Volume mount `./data:/app/data` for persistent storage
- First deployment: `docker compose up --build` → register first admin user
- Evidence files persist across container restarts via volume
