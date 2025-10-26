# Evidence Management System (EMS)

A secure, role-based evidence management system built with FastAPI and PostgreSQL.

## Features

- **Role-Based Access Control (RBAC)**
  - Admin: Full system access, user management
  - Engineer: Create projects and upload evidence
  - Auditor: Read-only access to all projects and evidence
  - Guest: Pending approval status

- **Authentication**
  - JWT-based authentication with refresh tokens
  - Optional SSO support (Google OAuth, OKTA)
  - Secure password hashing with bcrypt

- **Evidence Management**
  - Upload multiple files per evidence (PDF, images)
  - File validation (type, size limits)
  - UUID-based file storage for security
  - JWT-protected file downloads

- **Security Features**
  - No direct file URLs
  - HttpOnly cookies for refresh tokens
  - RBAC enforcement at endpoint level
  - File access control

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git (optional)

### Installation

1. Clone or navigate to the repository:
```bash
cd ems
```

2. Create a `.env` file from the example:
```bash
cp .env.example .env
```

3. Edit `.env` and set a strong `SECRET_KEY`:
```bash
# Generate a secure secret key
openssl rand -hex 32

# Or use Python
python -c "import secrets; print(secrets.token_hex(32))"
```

4. Update the `.env` file with your secret key:
```
SECRET_KEY=your-generated-secret-key-here
```

### Running the Application

1. Build and start the containers:
```bash
docker compose up --build
```

2. Access the application at `http://localhost:8000`

3. Register the first user (will be auto-approved as admin)

### Stopping the Application

```bash
docker compose down
```

To remove all data (database and evidence files):
```bash
docker compose down -v
rm -rf data/
```

## API Documentation

Once running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project Structure

```
ems/
├── app/
│   ├── api/              # API endpoints
│   │   ├── auth/         # Authentication endpoints
│   │   ├── users.py      # User management (admin)
│   │   ├── projects.py   # Project CRUD
│   │   └── evidence.py   # Evidence upload/download
│   ├── core/             # Core functionality
│   │   ├── security.py   # JWT & RBAC
│   │   └── sso.py        # SSO providers
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── templates/        # Jinja2 templates
│   ├── config.py         # Configuration
│   ├── database.py       # Database setup
│   └── main.py           # FastAPI application
├── data/                 # Persistent data (gitignored)
├── .env                  # Environment variables (gitignored)
├── .env.example          # Environment template
├── docker-compose.yml    # Docker services
├── Dockerfile            # Application container
└── requirements.txt      # Python dependencies
```

## User Roles

| Role | ID | Permissions |
|------|-------|-------------|
| Admin | 1 | Full access, user management |
| Engineer | 2 | Create projects, upload evidence (own projects only) |
| Auditor | 3 | Read-only access to all projects and evidence |
| Guest | 4 | No access (pending approval) |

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

## Configuration

### Environment Variables

See `.env.example` for all available configuration options.

Key settings:
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing key (CHANGE THIS!)
- `SSO_ENABLED` - Enable/disable SSO
- `MAX_FILE_SIZE` - Max file size in bytes (default: 20MB)
- `MAX_FILES_PER_UPLOAD` - Max files per upload (default: 5)
- `ALLOWED_FILE_TYPES` - Allowed file extensions (default: pdf,png,jpg,jpeg)

### SSO Setup

To enable SSO, set `SSO_ENABLED=true` and configure the provider:

**Google OAuth:**
1. Create OAuth credentials at [Google Cloud Console](https://console.cloud.google.com)
2. Set `SSO_CLIENT_ID_GOOGLE` and `SSO_CLIENT_SECRET_GOOGLE`
3. Add `http://localhost:8000/api/auth/google/callback` as redirect URI

**OKTA:**
1. Configure OAuth app in OKTA admin panel
2. Set `SSO_CLIENT_ID_OKTA`, `SSO_CLIENT_SECRET_OKTA`, and `SSO_OKTA_DOMAIN`
3. Add `http://localhost:8000/api/auth/okta/callback` as redirect URI

## Development

### Running without Docker

1. Install Python 3.11+
2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up PostgreSQL and update `DATABASE_URL` in `.env`

5. Run the application:
```bash
python -m app.main
# Or with auto-reload:
uvicorn app.main:app --reload
```

### Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov httpx

# Run tests (once implemented)
pytest

# With coverage
pytest --cov=app
```

## Production Deployment

For production deployment, see:
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Complete deployment guide
- **[SECURITY.md](SECURITY.md)** - Security best practices and checklist
- **[SSO_SETUP_GUIDE.md](SSO_SETUP_GUIDE.md)** - SSO configuration guide

### Quick Production Checklist

Before deploying to production:
- [ ] Change `SECRET_KEY` to a new random value
- [ ] Set `ENVIRONMENT=production`
- [ ] Set `DEBUG=false`
- [ ] Update `DATABASE_URL` with production database
- [ ] Configure `CORS_ORIGINS` with your domain
- [ ] Setup HTTPS/SSL certificate
- [ ] Update SSO redirect URIs (if using SSO)
- [ ] Configure automated backups
- [ ] Review [SECURITY.md](SECURITY.md) checklist

## Documentation

- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment guide
- **[SECURITY.md](SECURITY.md)** - Security features and best practices
- **[SSO_SETUP_GUIDE.md](SSO_SETUP_GUIDE.md)** - Google & OKTA SSO setup
- **[CLAUDE.md](CLAUDE.md)** - Development guidelines for AI assistants

## Security Notes

- Never commit the `.env` file (already in .gitignore)
- Always use a strong, random `SECRET_KEY`
- Evidence files are stored with UUID-based names to prevent path traversal
- All file downloads are JWT-protected
- Refresh tokens use HttpOnly cookies
- CORS is restricted to configured origins
- Cookies are secure in production (HTTPS only)
- First user is auto-approved as admin; approve subsequent users carefully

## Support

For issues or questions:
- **Documentation**: See docs listed above
- **GitHub Issues**: [Create an issue](https://github.com/yourcompany/ems/issues)
- **Security**: See [SECURITY.md](SECURITY.md) for reporting vulnerabilities

## License

Proprietary - Internal Use Only
