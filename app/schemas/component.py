from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ComponentBase(BaseModel):
    """Base component schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    host_ip: Optional[str] = Field(None, max_length=100, description="Host/IP address")


class ComponentCreate(ComponentBase):
    """Schema for creating a new component."""
    product_id: int


class ComponentUpdate(BaseModel):
    """Schema for updating a component."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    host_ip: Optional[str] = Field(None, max_length=100)


class ComponentResponse(ComponentBase):
    """Schema for component response."""
    id: int
    product_id: int
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True
