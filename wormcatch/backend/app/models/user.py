"""
模块名称: user.py
模块描述: 用户模型
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column, 
    Integer, 
    String, 
    DateTime,
    Boolean,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    """
    用户表
    
    存储用户信息
    
    Attributes:
        id: 主键自增
        username: 用户名，唯一
        email: 邮箱，唯一
        hashed_password: 加密后的密码
        is_active: 是否激活
        is_admin: 是否管理员
        created_at: 创建时间
        updated_at: 更新时间
    """
    
    __tablename__ = "users"
    
    # 表约束
    __table_args__ = (
        Index('ix_user_username', 'username', unique=True),
        Index('ix_user_email', 'email', unique=True),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(
        String(50), 
        nullable=False, 
        unique=True,
        comment="用户名"
    )
    email: Mapped[str] = mapped_column(
        String(100), 
        nullable=False, 
        unique=True,
        comment="邮箱"
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255), 
        nullable=False,
        comment="加密后的密码"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, 
        nullable=False, 
        default=True,
        comment="是否激活"
    )
    is_admin: Mapped[bool] = mapped_column(
        Boolean, 
        nullable=False, 
        default=False,
        comment="是否管理员"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=func.now(),
        comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=func.now(),
        onupdate=func.now(),
        comment="更新时间"
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"
