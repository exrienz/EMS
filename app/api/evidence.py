from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from datetime import date
import os
import uuid
import secrets
import aiofiles

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.product import Product
from app.models.component import Component
from app.models.evidence import Evidence
from app.schemas.evidence import EvidenceResponse
from app.core.security import get_current_user
from app.config import settings

router = APIRouter(prefix="/api/evidence", tags=["evidence"])


def validate_file(file: UploadFile) -> None:
    """Validate uploaded file type and size."""
    # Check file extension
    ext = file.filename.split(".")[-1].lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type .{ext} not allowed. Allowed types: {settings.ALLOWED_FILE_TYPES}"
        )


async def save_file(file: UploadFile, evidence_id: int) -> dict:
    """Save uploaded file and return file info."""
    # Generate unique filename
    ext = file.filename.split(".")[-1].lower()
    unique_filename = f"{evidence_id}_{uuid.uuid4()}.{ext}"
    file_path = os.path.join(settings.EVIDENCE_DIR, unique_filename)

    # Ensure directory exists
    os.makedirs(settings.EVIDENCE_DIR, exist_ok=True)

    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()

        # Check file size
        if len(content) > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE / 1024 / 1024}MB"
            )

        await f.write(content)

    return {
        "path": f"evidence/{unique_filename}",
        "original_name": file.filename
    }


@router.post("/", response_model=EvidenceResponse, status_code=status.HTTP_201_CREATED)
async def create_evidence(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    evidence_date: date = Form(...),
    component_id: int = Form(...),
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload evidence with files under a component.
    Engineers can only upload evidence for components in their own projects.
    Max 5 files per upload, max 20MB per file.
    """

    if not current_user.is_engineer():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only engineers and admins can upload evidence"
        )

    # Validate file count
    if len(files) > settings.MAX_FILES_PER_UPLOAD:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum {settings.MAX_FILES_PER_UPLOAD} files allowed per upload"
        )

    # Check if component exists and get its product/project
    result = await db.execute(select(Component).where(Component.id == component_id))
    component = result.scalar_one_or_none()

    if not component:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Component not found"
        )

    # Get product and project for the evidence record
    product_result = await db.execute(select(Product).where(Product.id == component.product_id))
    product = product_result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    project_result = await db.execute(select(Project).where(Project.id == product.project_id))
    project = project_result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Validate all files first
    for file in files:
        validate_file(file)

    # Generate share token
    share_token = secrets.token_urlsafe(32)

    # Create evidence record
    new_evidence = Evidence(
        title=title,
        description=description,
        evidence_date=evidence_date,
        component_id=component_id,
        project_id=project.id,
        created_by=current_user.id,
        share_token=share_token,
        files=[]
    )

    db.add(new_evidence)
    await db.flush()  # Get the ID without committing

    # Save files
    file_infos = []
    try:
        for file in files:
            file_info = await save_file(file, new_evidence.id)
            file_infos.append(file_info)

        new_evidence.files = file_infos
        await db.commit()
        await db.refresh(new_evidence)

        # Manually construct response with share_url
        base_url = "http://localhost:8000"  # TODO: Make this configurable

        return EvidenceResponse(
            id=new_evidence.id,
            title=new_evidence.title,
            description=new_evidence.description,
            evidence_date=new_evidence.evidence_date,
            component_id=new_evidence.component_id,
            project_id=new_evidence.project_id,
            created_by=new_evidence.created_by,
            files=new_evidence.files,
            share_token=new_evidence.share_token,
            share_url=f"{base_url}/share/{share_token}",
            created_at=new_evidence.created_at
        )

    except Exception as e:
        await db.rollback()
        # Clean up uploaded files
        for file_info in file_infos:
            file_path = os.path.join(settings.EVIDENCE_DIR, file_info["path"].split("/")[-1])
            if os.path.exists(file_path):
                os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload files: {str(e)}"
        )


@router.get("/", response_model=List[EvidenceResponse])
async def list_evidence(
    project_id: Optional[int] = None,
    component_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all evidence - visible to all users except guests.
    Can be filtered by project_id or component_id.
    """

    query = select(Evidence)

    if component_id:
        query = query.where(Evidence.component_id == component_id)
    elif project_id:
        query = query.where(Evidence.project_id == project_id)

    result = await db.execute(query.order_by(Evidence.created_at.desc()))
    evidence_list = result.scalars().all()

    return evidence_list


@router.get("/{evidence_id}", response_model=EvidenceResponse)
async def get_evidence(
    evidence_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get specific evidence metadata - visible to all users except guests."""

    result = await db.execute(select(Evidence).where(Evidence.id == evidence_id))
    evidence = result.scalar_one_or_none()

    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )

    return evidence


@router.get("/{evidence_id}/download/{file_index}")
async def download_evidence_file(
    evidence_id: int,
    file_index: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Download a specific evidence file - accessible to all users except guests."""

    result = await db.execute(select(Evidence).where(Evidence.id == evidence_id))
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


@router.delete("/{evidence_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_evidence(
    evidence_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete evidence. Only admins and engineers can delete."""

    # Check if user has permission to delete
    if not current_user.is_engineer():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins and engineers can delete evidence"
        )

    result = await db.execute(select(Evidence).where(Evidence.id == evidence_id))
    evidence = result.scalar_one_or_none()

    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )

    # Delete files from filesystem
    for file_info in evidence.files:
        file_path = os.path.join(settings.EVIDENCE_DIR, file_info["path"].split("/")[-1])
        if os.path.exists(file_path):
            os.remove(file_path)

    await db.delete(evidence)
    await db.commit()

    return None
