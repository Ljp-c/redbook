"""
模块名称: app.api.v1.endpoints.topics
模块描述: 话题相关 API 端点
作者: Assistant
创建日期: 2026-02-18
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any

from app.database import get_db_session
from app.database.models import Topic
from app.crawler import XHSCrawler

router = APIRouter()

# 获取爬虫实例
crawler = XHSCrawler()

@router.get("/", response_model=Dict[str, Any])
async def get_topics(
    db: AsyncSession = Depends(get_db_session),
    page: int = 1,
    limit: int = 20
):
    """
    获取话题列表
    """
    try:
        # 计算偏移量
        offset = (page - 1) * limit
        
        # 查询数据库
        result = await db.execute(
            "SELECT * FROM topics ORDER BY heat_value DESC LIMIT :limit OFFSET :offset",
            {"limit": limit, "offset": offset}
        )
        
        topics = result.fetchall()
        
        # 转换为字典列表
        topics_list = []
        for topic in topics:
            topics_list.append({
                "topic_id": topic.topic_id,
                "topic_name": topic.topic_name,
                "topic_tag": topic.topic_tag,
                "category": topic.category,
                "heat_value": topic.heat_value,
                "note_count": topic.note_count
            })
        
        # 获取总数量
        count_result = await db.execute("SELECT COUNT(*) FROM topics")
        total = count_result.scalar_one()
        
        return {
            "topics": topics_list,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取话题列表失败: {str(e)}")

@router.get("/{topic_id}", response_model=Dict[str, Any])
async def get_topic_detail(
    topic_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """
    获取话题详情
    """
    try:
        # 查询数据库
        result = await db.execute(
            "SELECT * FROM topics WHERE topic_id = :topic_id",
            {"topic_id": topic_id}
        )
        
        topic = result.fetchone()
        
        if not topic:
            raise HTTPException(status_code=404, detail="话题不存在")
        
        return {
            "topic": {
                "topic_id": topic.topic_id,
                "topic_name": topic.topic_name,
                "topic_tag": topic.topic_tag,
                "category": topic.category,
                "heat_value": topic.heat_value,
                "note_count": topic.note_count
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取话题详情失败: {str(e)}")

@router.get("/category/{category}", response_model=Dict[str, Any])
async def get_topics_by_category(
    category: str,
    db: AsyncSession = Depends(get_db_session),
    page: int = 1,
    limit: int = 20
):
    """
    按分类获取话题
    """
    try:
        # 计算偏移量
        offset = (page - 1) * limit
        
        # 查询数据库
        result = await db.execute(
            "SELECT * FROM topics WHERE category = :category ORDER BY heat_value DESC LIMIT :limit OFFSET :offset",
            {"category": category, "limit": limit, "offset": offset}
        )
        
        topics = result.fetchall()
        
        # 转换为字典列表
        topics_list = []
        for topic in topics:
            topics_list.append({
                "topic_id": topic.topic_id,
                "topic_name": topic.topic_name,
                "topic_tag": topic.topic_tag,
                "category": topic.category,
                "heat_value": topic.heat_value,
                "note_count": topic.note_count
            })
        
        # 获取总数量
        count_result = await db.execute("SELECT COUNT(*) FROM topics WHERE category = :category", {"category": category})
        total = count_result.scalar_one()
        
        return {
            "topics": topics_list,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"按分类获取话题失败: {str(e)}")

@router.get("/tag/{tag}", response_model=Dict[str, Any])
async def get_topics_by_tag(
    tag: str,
    db: AsyncSession = Depends(get_db_session),
    page: int = 1,
    limit: int = 20
):
    """
    按标签获取话题
    """
    try:
        # 计算偏移量
        offset = (page - 1) * limit
        
        # 查询数据库
        result = await db.execute(
            "SELECT * FROM topics WHERE topic_tag = :tag ORDER BY heat_value DESC LIMIT :limit OFFSET :offset",
            {"tag": tag, "limit": limit, "offset": offset}
        )
        
        topics = result.fetchall()
        
        # 转换为字典列表
        topics_list = []
        for topic in topics:
            topics_list.append({
                "topic_id": topic.topic_id,
                "topic_name": topic.topic_name,
                "topic_tag": topic.topic_tag,
                "category": topic.category,
                "heat_value": topic.heat_value,
                "note_count": topic.note_count
            })
        
        # 获取总数量
        count_result = await db.execute("SELECT COUNT(*) FROM topics WHERE topic_tag = :tag", {"tag": tag})
        total = count_result.scalar_one()
        
        return {
            "topics": topics_list,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"按标签获取话题失败: {str(e)}")