from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr


class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v


class UserUpdate(BaseModel):
    """Schema for updating a user (admin only)."""
    role: Optional[int] = Field(None, ge=1, le=4, description="1=admin, 2=engineer, 3=auditor, 4=guest")
    is_approved: Optional[bool] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    role: int
    is_approved: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

    @property
    def role_name(self) -> str:
        """Get human-readable role name."""
        role_map = {1: "admin", 2: "engineer", 3: "auditor", 4: "guest"}
        return role_map.get(self.role, "unknown")
