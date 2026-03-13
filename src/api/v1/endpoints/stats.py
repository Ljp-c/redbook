"""
模块名称: src.api.v1.endpoints.stats
模块描述: 统计数据 API 端点
作者: Assistant
创建日期: 2026-02-18
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any

from src.database import get_db_session

router = APIRouter()

@router.get("/", response_model=Dict[str, Any])
async def get_stats(
    db: AsyncSession = Depends(get_db_session)
):
    """
    获取统计数据
    """
    try:
        # 获取总话题数
        topics_count_result = await db.execute("SELECT COUNT(*) FROM topics")
        total_topics = topics_count_result.scalar_one()
        
        # 获取分类数
        categories_count_result = await db.execute("SELECT COUNT(DISTINCT category) FROM topics")
        total_categories = categories_count_result.scalar_one()
        
        # 获取标签数
        tags_count_result = await db.execute("SELECT COUNT(DISTINCT topic_tag) FROM topics")
        total_tags = tags_count_result.scalar_one()
        
        # 获取总热度
        heat_result = await db.execute("SELECT SUM(heat_value) FROM topics")
        total_heat = heat_result.scalar_one() or 0
        
        # 获取总笔记数
        notes_result = await db.execute("SELECT SUM(note_count) FROM topics")
        total_notes = notes_result.scalar_one() or 0
        
        return {
            "total_topics": total_topics,
            "total_categories": total_categories,
            "total_tags": total_tags,
            "total_heat": total_heat,
            "total_notes": total_notes
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计数据失败: {str(e)}")
