from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import logging

from app.config import settings
from app.database import init_db, close_db
from app.api.auth.routes import router as auth_router
from app.api.users import router as users_router
from app.api.projects import router as projects_router
from app.api.products import router as products_router
from app.api.components import router as components_router
from app.api.evidence import router as evidence_router
from app.api.share import router as share_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    logger.info("Starting Evidence Management System...")

    # Create data directory if it doesn't exist
    os.makedirs(settings.EVIDENCE_DIR, exist_ok=True)
    logger.info(f"Evidence directory: {settings.EVIDENCE_DIR}")

    # Initialize database
    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    # Log SSO status
    if settings.SSO_ENABLED:
        logger.info("SSO is enabled")
        if settings.SSO_CLIENT_ID_GOOGLE:
            logger.info("Google SSO configured")
        if settings.SSO_CLIENT_ID_OKTA:
            logger.info("OKTA SSO configured")
    else:
        logger.info("SSO is disabled")

    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("Shutting down Evidence Management System...")
    await close_db()
    logger.info("Database connections closed")


# Create FastAPI application
app = FastAPI(
    title="Evidence Management System",
    description="Secure evidence management with role-based access control",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware - configured from environment
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["*"],
)

# Mount static files
if os.path.exists("app/static"):
    app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="app/templates")

# Include API routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(projects_router)
app.include_router(products_router)
app.include_router(components_router)
app.include_router(evidence_router)
app.include_router(share_router)


# Frontend routes
@app.get("/")
async def root():
    """Redirect to login page."""
    return RedirectResponse(url="/login")


@app.get("/login")
async def login_page(request: Request):
    """Login page."""
    return templates.TemplateResponse(
        "login_bento.html",
        {
            "request": request,
            "sso_enabled": settings.SSO_ENABLED
        }
    )


@app.get("/register")
async def register_page(request: Request):
    """Registration page."""
    return templates.TemplateResponse(
        "register.html",
        {"request": request}
    )


@app.get("/dashboard")
async def dashboard(request: Request):
    """Dashboard page (authentication handled by frontend with JWT)."""
    # Note: Frontend should store JWT and include in API calls
    # This page just renders the template; actual data fetched via API
    return templates.TemplateResponse(
        "dashboard_bento.html",
        {
            "request": request,
            "user": None  # Frontend will fetch user data via API
        }
    )


@app.get("/users")
async def users_page(request: Request):
    """User management page (admin only, enforced by frontend)."""
    return templates.TemplateResponse(
        "users.html",
        {"request": request}
    )


@app.get("/hierarchy")
async def hierarchy_page(request: Request):
    """Full hierarchy tree view page."""
    return templates.TemplateResponse(
        "hierarchy.html",
        {"request": request}
    )


@app.get("/projects")
async def projects_page(request: Request):
    """Projects page."""
    return templates.TemplateResponse(
        "projects.html",
        {"request": request}
    )


@app.get("/products")
async def products_page(request: Request):
    """Products management page."""
    return templates.TemplateResponse(
        "products_page.html",
        {"request": request}
    )


@app.get("/components")
async def components_page(request: Request):
    """Components management page."""
    return templates.TemplateResponse(
        "components_page.html",
        {"request": request}
    )


@app.get("/evidence")
async def evidence_page(request: Request):
    """Evidence management page."""
    return templates.TemplateResponse(
        "evidence.html",
        {"request": request}
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "sso_enabled": settings.SSO_ENABLED
    }


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors."""
    return templates.TemplateResponse(
        "base.html",
        {
            "request": request,
            "error": "Page not found"
        },
        status_code=404
    )


@app.exception_handler(500)
async def server_error_handler(request: Request, exc):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {exc}")
    return templates.TemplateResponse(
        "base.html",
        {
            "request": request,
            "error": "Internal server error"
        },
        status_code=500
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
