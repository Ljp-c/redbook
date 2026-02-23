"""
模块名称: category.py
模块描述: 分类相关的 SQLAlchemy 模型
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
    Index
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.database import Base


class Category(Base):
    """
    分类表
    
    存储话题分类信息
    
    Attributes:
        id: 主键自增
        name: 分类名称，唯一且非空
        display_order: 显示顺序
        topic_count: 该分类话题数
        updated_at: 更新时间
    """
    
    __tablename__ = "categories"
    
    # 表约束
    __table_args__ = (
        Index('ix_category_name', 'name', unique=True),
        Index('ix_category_display_order', 'display_order'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(
        String(50), 
        nullable=False, 
        unique=True,
        comment="分类名称"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, 
        nullable=False, 
        default=0,
        comment="显示顺序"
    )
    topic_count: Mapped[int] = mapped_column(
        Integer, 
        nullable=False, 
        default=0,
        comment="该分类话题数"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=func.now(),
        onupdate=func.now(),
        comment="更新时间"
    )
    
    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}', topics={self.topic_count})>"
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "id": self.id,
            "name": self.name,
            "display_order": self.display_order,
            "topic_count": self.topic_count,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
