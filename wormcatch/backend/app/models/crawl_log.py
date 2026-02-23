"""
模块名称: crawl_log.py
模块描述: 爬虫任务日志相关的 SQLAlchemy 模型
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column, 
    Integer, 
    String, 
    Text, 
    DateTime,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.database import Base


class CrawlLog(Base):
    """
    爬虫任务日志表
    
    存储爬虫任务的执行日志
    
    Attributes:
        id: 主键自增
        task_id: 任务ID，唯一
        status: 任务状态
        start_time: 开始时间
        end_time: 结束时间
        error_message: 错误信息
        retry_count: 重试次数
        topics_count: 本次爬取话题数
        created_at: 创建时间
    """
    
    __tablename__ = "crawl_logs"
    
    # 表约束
    __table_args__ = (
        Index('ix_crawl_log_task_id', 'task_id', unique=True),
        Index('ix_crawl_log_status', 'status'),
        Index('ix_crawl_log_created_at', 'created_at'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[str] = mapped_column(
        String(100), 
        nullable=False, 
        unique=True,
        comment="任务ID"
    )
    status: Mapped[str] = mapped_column(
        String(20), 
        nullable=False,
        comment="状态: pending/running/success/failed"
    )
    start_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime, 
        nullable=True,
        comment="开始时间"
    )
    end_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime, 
        nullable=True,
        comment="结束时间"
    )
    error_message: Mapped[Optional[str]] = mapped_column(
        Text, 
        nullable=True,
        comment="错误信息"
    )
    retry_count: Mapped[int] = mapped_column(
        Integer, 
        nullable=False, 
        default=0,
        comment="重试次数"
    )
    topics_count: Mapped[int] = mapped_column(
        Integer, 
        nullable=False, 
        default=0,
        comment="本次爬取话题数"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=func.now(),
        comment="创建时间"
    )
    
    def __repr__(self) -> str:
        return f"<CrawlLog(id={self.id}, task_id='{self.task_id}', status='{self.status}')>"
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "id": self.id,
            "task_id": self.task_id,
            "status": self.status,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "error_message": self.error_message,
            "retry_count": self.retry_count,
            "topics_count": self.topics_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
    
    @property
    def duration_seconds(self) -> Optional[int]:
        """计算任务执行时长（秒）"""
        if self.start_time and self.end_time:
            return int((self.end_time - self.start_time).total_seconds())
        return None
