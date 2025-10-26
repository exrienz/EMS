from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import os

from app.database import get_db
from app.models.evidence import Evidence
from app.models.component import Component
from app.models.product import Product
from app.models.project import Project
from app.config import settings

router = APIRouter(tags=["share"])

templates = Jinja2Templates(directory="app/templates")


@router.get("/share/{share_token}", response_class=HTMLResponse)
async def view_shared_evidence_page(
    request: Request,
    share_token: str
):
    """
    Public HTML page to view shared evidence.
    NO AUTHENTICATION REQUIRED - anyone with the link can view.
    """
    return templates.TemplateResponse("share.html", {"request": request})


@router.get("/api/share/{share_token}")
async def get_shared_evidence(
    share_token: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Public API endpoint to get shared evidence data as JSON.
    NO AUTHENTICATION REQUIRED.
    """

    # Find evidence by share token
    result = await db.execute(select(Evidence).where(Evidence.share_token == share_token))
    evidence = result.scalar_one_or_none()

    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found or link expired"
        )

    # Get component details
    component_result = await db.execute(select(Component).where(Component.id == evidence.component_id))
    component = component_result.scalar_one_or_none()

    # Get product details
    product = None
    product_name = "Unknown Product"
    if component:
        product_result = await db.execute(select(Product).where(Product.id == component.product_id))
        product = product_result.scalar_one_or_none()
        if product:
            product_name = product.name

    # Get project details
    project = None
    project_name = "Unknown Project"
    if product:
        project_result = await db.execute(select(Project).where(Project.id == product.project_id))
        project = project_result.scalar_one_or_none()
        if project:
            project_name = project.name

    # Build response
    return {
        "id": evidence.id,
        "title": evidence.title,
        "description": evidence.description,
        "evidence_date": evidence.evidence_date.isoformat(),
        "created_at": evidence.created_at.isoformat(),
        "files": evidence.files,
        "project_name": project_name,
        "product_name": product_name,
        "component_name": component.name if component else "Unknown Component",
        "component_host": component.host_ip if component else None
    }


@router.get("/share/{share_token}/download/{file_index}")
async def download_shared_file(
    share_token: str,
    file_index: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Public endpoint to download evidence files via share link.
    NO AUTHENTICATION REQUIRED.
    """

    # Find evidence by share token
    result = await db.execute(select(Evidence).where(Evidence.share_token == share_token))
    evidence = result.scalar_one_or_none()

    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )

    # Check file index
    if file_index < 0 or file_index >= len(evidence.files):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    file_info = evidence.files[file_index]
    file_path = os.path.join(settings.EVIDENCE_DIR, file_info["path"].split("/")[-1])

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on server"
        )

    return FileResponse(
        path=file_path,
        filename=file_info["original_name"],
        media_type="application/octet-stream"
    )
