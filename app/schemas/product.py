from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProductBase(BaseModel):
    """Base product schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class ProductCreate(ProductBase):
    """Schema for creating a new product."""
    project_id: int


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class ProductResponse(ProductBase):
    """Schema for product response."""
    id: int
    project_id: int
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True
