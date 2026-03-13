"""
category.py: Category model
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Integer, 
    String, 
    DateTime,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from src.database.base import Base


class Category(Base):
    """
    Category model
    
    Attributes:
        id: Category ID
        name: Category name
        display_order: Display order
        topic_count: Topic count
        updated_at: Update time
    """
    
    __tablename__ = "categories"
    
    __table_args__ = (
        Index('ix_category_name', 'name', unique=True),
        Index('ix_category_display_order', 'display_order'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(
        String(50), 
        nullable=False, 
        unique=True,
        comment="Category name"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, 
        nullable=False, 
        default=0,
        comment="Display order"
    )
    topic_count: Mapped[int] = mapped_column(
        Integer, 
        nullable=False, 
        default=0,
        comment="Topic count"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=func.now(),
        onupdate=func.now(),
        comment="Update time"
    )
    
    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}', topics={self.topic_count})>"
    
    def to_dict(self) -> dict:
        """Convert to dict"""
        return {
            "id": self.id,
            "name": self.name,
            "display_order": self.display_order,
            "topic_count": self.topic_count,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
