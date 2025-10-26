from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date


class FileInfo(BaseModel):
    """Schema for file information."""
    path: str
    original_name: str


class EvidenceBase(BaseModel):
    """Base evidence schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    evidence_date: date = Field(..., description="Date of the evidence")


class EvidenceCreate(EvidenceBase):
    """Schema for creating evidence."""
    component_id: int
    project_id: int


class EvidenceResponse(EvidenceBase):
    """Schema for evidence response."""
    id: int
    component_id: int
    project_id: int
    created_by: int
    files: List[FileInfo]
    share_token: Optional[str] = None
    share_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
