# Evidence Management System (EMS) - Qwen Code Context

## Project Overview

This is an Evidence Management System (EMS), a secure, role-based evidence management application built with FastAPI and PostgreSQL. The system provides secure storage and management of evidence files with comprehensive role-based access control (RBAC), JWT-based authentication, and optional SSO support (Google OAuth, OKTA).

### Key Features:
- Role-Based Access Control (Admin, Engineer, Auditor, Guest)
- JWT-based authentication with refresh tokens
- Optional SSO support (Google OAuth, OKTA)
- Secure file upload/download with UUID-based storage
- File validation (type, size limits)
- HttpOnly cookies for refresh tokens
- Role-based permissions for evidence and project management

### Architecture:
- **Backend**: FastAPI web framework with async PostgreSQL database
- **Database**: SQLAlchemy ORM with PostgreSQL and asyncpg driver
- **Authentication**: JWT tokens with Python-JOSE, bcrypt password hashing
- **Frontend**: Jinja2 templates with basic HTML pages
- **Containerization**: Docker and Docker Compose for deployment

## Project Structure

```
ems/
├── app/                    # Main application code
│   ├── api/                # API endpoints
│   │   ├── auth/           # Authentication endpoints
│   │   ├── users.py        # User management (admin)
│   │   ├── projects.py     # Project CRUD
│   │   └── evidence.py     # Evidence upload/download
│   ├── core/               # Core functionality
│   │   ├── security.py     # JWT & RBAC
│   │   └── sso.py          # SSO providers
│   ├── models/             # SQLAlchemy models
│   ├── schemas/            # Pydantic schemas
│   ├── templates/          # Jinja2 templates
│   ├── config.py           # Configuration
│   ├── database.py         # Database setup
│   └── main.py             # FastAPI application
├── data/                   # Persistent data (gitignored)
├── .env                    # Environment variables (gitignored)
├── .env.example            # Environment template
├── docker-compose.yml      # Docker services
├── Dockerfile              # Application container
└── requirements.txt        # Python dependencies
```

## Technologies and Dependencies

- **FastAPI** - Web framework
- **SQLAlchemy 2.0** - ORM with async support
- **PostgreSQL** - Database with asyncpg driver
- **Python-JOSE** - JWT token handling
- **Passlib/bcrypt** - Password hashing
- **Pydantic** - Data validation
- **Jinja2** - Template engine
- **Alembic** - Database migrations (planned)
- **httpx** - HTTP client for SSO

## Authentication and Authorization

### JWT-Based Authentication
- Access tokens expire after 15 minutes
- Refresh tokens stored in HttpOnly cookies, expire after 7 days
- Role-based middleware with `get_current_user`, `get_current_admin`, `get_current_engineer`, `get_current_auditor`

### SSO Support
- Google OAuth 2.0 integration
- OKTA SSO integration
- Configurable via environment variables
- First user auto-approved as admin, subsequent users require approval

### User Roles
| Role | ID | Permissions |
|------|----|-------------|
| Admin | 1 | Full access, user management |
| Engineer | 2 | Create projects, upload evidence (own projects only) |
| Auditor | 3 | Read-only access to all projects and evidence |
| Guest | 4 | No access (pending approval) |

## Building and Running

### Docker Deployment (Recommended)
```bash
# Build and start containers
docker compose up --build

# Access the application at http://localhost:8000
```

### Development without Docker
```bash
# Install Python 3.11+
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up PostgreSQL and update DATABASE_URL in .env

# Run the application
python -m app.main
# Or with auto-reload: uvicorn app.main:app --reload
```

### Configuration
- Copy `.env.example` to `.env` and set `SECRET_KEY`
- Enable SSO by setting `SSO_ENABLED=true` and provider-specific environment variables

## Development Conventions

### Security Practices
- All file downloads are JWT-protected
- Evidence files use UUID-based names to prevent path traversal
- Refresh tokens stored in HttpOnly cookies
- Strong password hashing with bcrypt
- Input validation at all endpoints

### Code Structure
- API routes separated by domain (auth, users, projects, evidence)
- ORM models in `app/models/`
- Pydantic schemas in `app/schemas/`
- Business logic in `app/core/`
- Configuration centralized in `app/config.py`

### Testing
```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov httpx

# Run tests
pytest
pytest --cov=app  # With coverage
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login with email/password
- `GET /api/auth/me` - Get current user info
- `POST /api/auth/logout` - Logout
- `GET /api/auth/google` - Google OAuth (if enabled)
- `GET /api/auth/okta` - OKTA OAuth (if enabled)

### Users (Admin Only)
- `GET /api/users` - List users (filter by approval/role)
- `GET /api/users/{id}` - Get user details
- `PATCH /api/users/{id}` - Update user role/approval
- `DELETE /api/users/{id}` - Delete user

### Projects
- `POST /api/projects` - Create project (engineer/admin)
- `GET /api/projects` - List projects (role-filtered)
- `GET /api/projects/{id}` - Get project details
- `PATCH /api/projects/{id}` - Update project
- `DELETE /api/projects/{id}` - Delete project

### Evidence
- `POST /api/evidence` - Upload evidence with files
- `GET /api/evidence` - List evidence (role-filtered)
- `GET /api/evidence/{id}` - Get evidence metadata
- `GET /api/evidence/{id}/download/{file_index}` - Download file (JWT-protected)
- `DELETE /api/evidence/{id}` - Delete evidence

## Configuration Options

### Environment Variables
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing key (required)
- `SSO_ENABLED` - Enable/disable SSO
- `MAX_FILE_SIZE` - Max file size in bytes (default: 20MB)
- `MAX_FILES_PER_UPLOAD` - Max files per upload (default: 5)
- `ALLOWED_FILE_TYPES` - Allowed file extensions (default: pdf,png,jpg,jpeg)

### SSO Setup
To enable Google OAuth, configure:
- `SSO_CLIENT_ID_GOOGLE`
- `SSO_CLIENT_SECRET_GOOGLE`
- `SSO_REDIRECT_URI_GOOGLE`

To enable OKTA SSO, configure:
- `SSO_CLIENT_ID_OKTA`
- `SSO_CLIENT_SECRET_OKTA`
- `SSO_OKTA_DOMAIN`
- `SSO_REDIRECT_URI_OKTA`

## Security Notes
- Never commit the `.env` file
- Always use a strong, random `SECRET_KEY`
- Evidence files are stored with UUID-based names to prevent path traversal
- All file downloads are JWT-protected
- Refresh tokens use HttpOnly cookies
- First user is auto-approved as admin; approve subsequent users carefully