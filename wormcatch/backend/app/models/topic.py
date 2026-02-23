"""
模块名称: topic.py
模块描述: 话题相关的 SQLAlchemy 模型
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import datetime, date
from typing import Optional, List

from sqlalchemy import (
    Column, 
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

from app.database import Base


class Topic(Base):
    """
    话题主表
    
    存储小红书热门话题的基本信息
    
    Attributes:
        id: 主键自增
        topic_name: 话题名称
        topic_tag: 话题标签
        category: 分类
        created_at: 创建时间
        trends: 关联的趋势数据列表
    """
    
    __tablename__ = "xhs_topics"
    
    # 表约束
    __table_args__ = (
        UniqueConstraint('topic_name', 'topic_tag', name='uq_topic_name_tag'),
        Index('ix_topic_category', 'category'),
        Index('ix_topic_created_at', 'created_at'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_name: Mapped[str] = mapped_column(
        String(200), 
        nullable=False, 
        comment="话题名称"
    )
    topic_tag: Mapped[Optional[str]] = mapped_column(
        String(100), 
        nullable=True, 
        comment="话题标签如#早C晚A护肤法"
    )
    category: Mapped[str] = mapped_column(
        String(50), 
        nullable=False, 
        comment="分类如美妆护肤、穿搭时尚等"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False, 
        comment="创建时间"
    )
    
    # 关联关系
    trends: Mapped[List["TopicTrend"]] = relationship(
        "TopicTrend", 
        back_populates="topic",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    def __repr__(self) -> str:
        return f"<Topic(id={self.id}, name='{self.topic_name}', category='{self.category}')>"
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "id": self.id,
            "topic_name": self.topic_name,
            "topic_tag": self.topic_tag,
            "category": self.category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class TopicTrend(Base):
    """
    话题趋势数据表
    
    存储话题的历史趋势数据
    
    Attributes:
        id: 主键自增
        topic_id: 外键关联话题表
        record_date: 记录日期
        heat_value: 热度值
        note_count: 笔记数量
        crawl_time: 爬取时间
        topic: 关联的话题对象
    """
    
    __tablename__ = "xhs_topic_trend"
    
    # 表约束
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
        comment="关联话题ID"
    )
    record_date: Mapped[date] = mapped_column(
        Date, 
        nullable=False, 
        comment="记录日期"
    )
    heat_value: Mapped[int] = mapped_column(
        BigInteger, 
        nullable=False, 
        comment="热度值原始数值"
    )
    note_count: Mapped[int] = mapped_column(
        BigInteger, 
        nullable=False, 
        comment="笔记数量"
    )
    crawl_time: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False, 
        comment="爬取时间"
    )
    
    # 关联关系
    topic: Mapped["Topic"] = relationship("Topic", back_populates="trends")
    
    def __repr__(self) -> str:
        return f"<TopicTrend(id={self.id}, topic_id={self.topic_id}, date={self.record_date}, heat={self.heat_value})>"
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "id": self.id,
            "topic_id": self.topic_id,
            "record_date": self.record_date.isoformat() if self.record_date else None,
            "heat_value": self.heat_value,
            "note_count": self.note_count,
            "crawl_time": self.crawl_time.isoformat() if self.crawl_time else None,
        }
