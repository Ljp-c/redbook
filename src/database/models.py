"""
模块名称: models.py
模块描述: 数据库模型定义
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Optional, List, Dict
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.declarative import declarative_base

from app.utils import get_current_datetime

logger = logging.getLogger(__name__)


Base = declarative_base()


class Topic(Base):
    """
    话题模型
    """
    __tablename__ = "topics"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(String(64), unique=True, index=True, nullable=False)
    topic_name = Column(String(255), nullable=False)
    topic_tag = Column(String(64), nullable=False)
    category = Column(String(64), nullable=False)
    heat_value = Column(Integer, nullable=False)
    note_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=get_current_datetime)
    updated_at = Column(DateTime, default=get_current_datetime, onupdate=get_current_datetime)
    
    def to_dict(self) -> Dict:
        """
        转换为字典
        
        Returns:
            模型字典
        """
        return {
            "id": self.id,
            "topic_id": self.topic_id,
            "topic_name": self.topic_name,
            "topic_tag": self.topic_tag,
            "category": self.category,
            "heat_value": self.heat_value,
            "note_count": self.note_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
        
    @classmethod
    async def from_dict(cls, session: AsyncSession, data: Dict) -> "Topic":
        """
        从字典创建模型
        
        Args:
            session: 数据库会话
            data: 模型字典
            
        Returns:
            Topic: 模型实例
        """
        # 检查话题是否已存在
        existing_topic = await session.get(cls, data.get("topic_id"))
        if existing_topic:
            return existing_topic
            
        # 创建新话题
        topic = cls(
            topic_id=data.get("topic_id"),
            topic_name=data.get("topic_name"),
            topic_tag=data.get("topic_tag"),
            category=data.get("category"),
            heat_value=data.get("heat_value"),
            note_count=data.get("note_count")
        )
        
        session.add(topic)
        return topic


class TopicTrend(Base):
    """
    话题趋势模型
    """
    __tablename__ = "topic_trends"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, nullable=False)
    record_date = Column(DateTime, nullable=False)
    heat_value = Column(Integer, nullable=False)
    note_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=get_current_datetime)
    
    def to_dict(self) -> Dict:
        """
        转换为字典
        
        Returns:
            模型字典
        """
        return {
            "id": self.id,
            "topic_id": self.topic_id,
            "record_date": self.record_date.isoformat() if self.record_date else None,
            "heat_value": self.heat_value,
            "note_count": self.note_count,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
        
    @classmethod
    async def from_dict(cls, session: AsyncSession, data: Dict) -> "TopicTrend":
        """
        从字典创建模型
        
        Args:
            session: 数据库会话
            data: 模型字典
            
        Returns:
            TopicTrend: 模型实例
        """
        trend = cls(
            topic_id=data.get("topic_id"),
            record_date=data.get("record_date"),
            heat_value=data.get("heat_value"),
            note_count=data.get("note_count")
        )
        
        session.add(trend)
        return trend


class CrawlLog(Base):
    """
    爬取日志模型
    """
    __tablename__ = "crawl_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String(255), nullable=False)
    task_id = Column(String(64), nullable=False)
    status = Column(String(32), nullable=False)
    error_message = Column(Text)
    created_at = Column(DateTime, default=get_current_datetime)
    
    def to_dict(self) -> Dict:
        """
        转换为字典
        
        Returns:
            模型字典
        """
        return {
            "id": self.id,
            "task_name": self.task_name,
            "task_id": self.task_id,
            "status": self.status,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
        
    @classmethod
    async def from_dict(cls, session: AsyncSession, data: Dict) -> "CrawlLog":
        """
        从字典创建模型
        
        Args:
            session: 数据库会话
            data: 模型字典
            
        Returns:
            CrawlLog: 模型实例
        """
        log = cls(
            task_name=data.get("task_name"),
            task_id=data.get("task_id"),
            status=data.get("status"),
            error_message=data.get("error_message")
        )
        
        session.add(log)
        return log


class User(Base):
    """
    用户模型
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=get_current_datetime)
    updated_at = Column(DateTime, default=get_current_datetime, onupdate=get_current_datetime)
    
    def to_dict(self) -> Dict:
        """
        转换为字典
        
        Returns:
            模型字典
        """
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


# 确保与原有表结构兼容
__all__ = ["Topic", "TopicTrend", "CrawlLog", "User"]