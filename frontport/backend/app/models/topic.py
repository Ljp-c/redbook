from datetime import date, datetime
from sqlalchemy import Column, Integer, String, BigInteger, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Topic(Base):
    """话题主表"""
    __tablename__ = "xhs_topics"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    topic_name = Column(String(200), nullable=False, index=True)
    topic_tag = Column(String(100), nullable=True)
    category = Column(String(50), nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())
    
    # 关联关系
    trends = relationship("TopicTrend", back_populates="topic", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Topic(id={self.id}, name={self.topic_name}, category={self.category})>"


class TopicTrend(Base):
    """话题趋势数据表"""
    __tablename__ = "xhs_topic_trend"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    topic_id = Column(Integer, ForeignKey("xhs_topics.id", ondelete="CASCADE"), nullable=False, index=True)
    record_date = Column(Date, nullable=False, index=True)
    heat_value = Column(BigInteger, nullable=False, default=0)
    note_count = Column(BigInteger, nullable=False, default=0)
    crawl_time = Column(DateTime, server_default=func.now())
    
    # 关联关系
    topic = relationship("Topic", back_populates="trends")
    
    def __repr__(self):
        return f"<TopicTrend(topic_id={self.topic_id}, date={self.record_date}, heat={self.heat_value})>"


class Category(Base):
    """分类表"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True)
    display_order = Column(Integer, default=0)
    topic_count = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"
