from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Evidence(Base):
    """Evidence model for storing uploaded files and metadata."""

    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    evidence_date = Column(Date, nullable=False)  # Date of the evidence
    files = Column(JSONB, nullable=False, default=list)  # [{path: "...", original_name: "..."}]
    share_token = Column(String(64), unique=True, nullable=True, index=True)  # For shareable URLs
    component_id = Column(Integer, ForeignKey("components.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    component = relationship("Component", back_populates="evidence")
    project = relationship("Project", back_populates="evidence")
    creator = relationship("User", back_populates="evidence")

    def __repr__(self):
        return f"<Evidence(id={self.id}, title={self.title}, project_id={self.project_id})>"
