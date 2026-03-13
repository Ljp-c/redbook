"""
crawl_log.py: Crawl log model
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    Text,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


class CrawlLog(Base):
    """
    Crawl log model
    
    Attributes:
        id: Log ID
        task_type: Task type (hot_topics/category_topics)
        target: Crawl target
        status: Status (pending/running/success/failed)
        start_time: Start time
        end_time: End time
        error_message: Error message
        retry_count: Retry count
        crawled_count: Crawled count
        created_at: Creation time
    """
    
    __tablename__ = "crawl_logs"
    
    __table_args__ = (
        Index('ix_crawl_log_status', 'status'),
        Index('ix_crawl_log_task_type', 'task_type'),
        Index('ix_crawl_log_created_at', 'created_at'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="Task type: hot_topics/category_topics"
    )
    target: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Crawl target"
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Status: pending/running/success/failed"
    )
    start_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="Start time"
    )
    end_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="End time"
    )
    error_message: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Error message"
    )
    retry_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Retry count"
    )
    crawled_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Crawled count"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="Creation time"
    )
    
    def __repr__(self) -> str:
        return f"<CrawlLog(id={self.id}, task='{self.task_type}', status='{self.status}')>"
