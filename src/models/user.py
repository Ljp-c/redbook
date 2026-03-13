"""
user.py: User model
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Integer, 
    String, 
    DateTime,
    Boolean,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from src.database.base import Base


class User(Base):
    """
    User model
    
    Attributes:
        id: User ID
        username: Username
        email: Email
        hashed_password: Hashed password
        is_active: Is active
        is_admin: Is admin
        created_at: Creation time
        updated_at: Update time
    """
    
    __tablename__ = "users"
    
    __table_args__ = (
        Index('ix_user_username', 'username', unique=True),
        Index('ix_user_email', 'email', unique=True),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(
        String(50), 
        nullable=False, 
        unique=True,
        comment="Username"
    )
    email: Mapped[str] = mapped_column(
        String(100), 
        nullable=False, 
        unique=True,
        comment="Email"
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255), 
        nullable=False,
        comment="Hashed password"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, 
        nullable=False, 
        default=True,
        comment="Is active"
    )
    is_admin: Mapped[bool] = mapped_column(
        Boolean, 
        nullable=False, 
        default=False,
        comment="Is admin"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=func.now(),
        comment="Creation time"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=func.now(),
        onupdate=func.now(),
        comment="Update time"
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"
