"""
topic.py: Topic models
"""

from datetime import datetime, date
from typing import Optional, List

from sqlalchemy import (
    Integer, 
    String, 
    BigInteger,
    DateTime, 
    Date, 
    ForeignKey,
    UniqueConstraint,
    Index
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func

from src.database.base import Base


class Topic(Base):
    """
    Topic model
    
    Attributes:
        id: Topic ID
        topic_name: Topic name
        topic_tag: Topic tag
        category: Category
        created_at: Creation time
        trends: Related trend records
    """
    
    __tablename__ = "xhs_topics"
    
    __table_args__ = (
        UniqueConstraint('topic_name', 'topic_tag', name='uq_topic_name_tag'),
        Index('ix_topic_category', 'category'),
        Index('ix_topic_created_at', 'created_at'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_name: Mapped[str] = mapped_column(
        String(200), 
        nullable=False, 
        comment="Topic name"
    )
    topic_tag: Mapped[Optional[str]] = mapped_column(
        String(100), 
        nullable=True, 
        comment="Topic tag"
    )
    category: Mapped[str] = mapped_column(
        String(50), 
        nullable=False, 
        comment="Category"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False, 
        comment="Creation time"
    )
    
    trends: Mapped[List["TopicTrend"]] = relationship(
        "TopicTrend", 
        back_populates="topic",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    def __repr__(self) -> str:
        return f"<Topic(id={self.id}, name='{self.topic_name}', category='{self.category}')>"
    
    def to_dict(self) -> dict:
        """Convert to dict"""
        return {
            "id": self.id,
            "topic_name": self.topic_name,
            "topic_tag": self.topic_tag,
            "category": self.category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class TopicTrend(Base):
    """
    Topic trend model
    
    Attributes:
        id: Trend ID
        topic_id: Related topic ID
        record_date: Record date
        heat_value: Heat value
        note_count: Note count
        crawl_time: Crawl time
        topic: Related topic
    """
    
    __tablename__ = "xhs_topic_trend"
    
    __table_args__ = (
        UniqueConstraint('topic_id', 'record_date', name='uq_topic_date'),
        Index('ix_trend_topic_id', 'topic_id'),
        Index('ix_trend_record_date', 'record_date'),
        Index('ix_trend_heat_value', 'heat_value'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey("xhs_topics.id", ondelete="CASCADE"),
        nullable=False,
        comment="Topic ID"
    )
    record_date: Mapped[date] = mapped_column(
        Date, 
        nullable=False, 
        comment="Record date"
    )
    heat_value: Mapped[int] = mapped_column(
        BigInteger, 
        nullable=False, 
        comment="Heat value"
    )
    note_count: Mapped[int] = mapped_column(
        BigInteger, 
        nullable=False, 
        comment="Note count"
    )
    crawl_time: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False, 
        comment="Crawl time"
    )
    
    topic: Mapped["Topic"] = relationship("Topic", back_populates="trends")
    
    def __repr__(self) -> str:
        return f"<TopicTrend(id={self.id}, topic_id={self.topic_id}, date={self.record_date}, heat={self.heat_value})>"
    
    def to_dict(self) -> dict:
        """Convert to dict"""
        return {
            "id": self.id,
            "topic_id": self.topic_id,
            "record_date": self.record_date.isoformat() if self.record_date else None,
            "heat_value": self.heat_value,
            "note_count": self.note_count,
            "crawl_time": self.crawl_time.isoformat() if self.crawl_time else None,
        }
