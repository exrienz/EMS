from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Component(Base):
    """Component model - belongs to Product, contains Evidence."""

    __tablename__ = "components"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    host_ip = Column(String(100), nullable=True)  # e.g., host/ip address
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    product = relationship("Product", back_populates="components")
    creator = relationship("User", foreign_keys=[created_by])
    evidence = relationship("Evidence", back_populates="component", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Component(id={self.id}, name={self.name}, product_id={self.product_id})>"
