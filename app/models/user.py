from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    """User model with role-based access control."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Integer, default=4, nullable=False)  # 1=admin, 2=engineer, 3=auditor, 4=guest
    is_approved = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    projects = relationship("Project", back_populates="creator", cascade="all, delete-orphan")
    evidence = relationship("Evidence", back_populates="creator", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"

    @property
    def role_name(self) -> str:
        """Get human-readable role name."""
        role_map = {
            1: "admin",
            2: "engineer",
            3: "auditor",
            4: "guest"
        }
        return role_map.get(self.role, "unknown")

    def is_admin(self) -> bool:
        """Check if user is admin."""
        return self.role == 1

    def is_engineer(self) -> bool:
        """Check if user is engineer or admin."""
        return self.role in [1, 2]

    def is_auditor(self) -> bool:
        """Check if user is auditor or admin."""
        return self.role in [1, 3]
