"""
模块名称: stats.py
模块描述: 数据统计 API 路由
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.models import Topic, TopicTrend, Category
from app.schemas import StatsResponseData as StatsResponse

router = APIRouter()


@router.get("/overview", response_model=StatsResponse)
async def get_stats_overview(
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取统计概览
    
    返回平台整体统计数据
    """
    # 话题总数
    result = await db.execute(select(func.count()).select_from(Topic))
    total_topics = result.scalar()
    
    # 分类总数
    result = await db.execute(select(func.count()).select_from(Category))
    total_categories = result.scalar()
    
    # 今日新增话题
    today = date.today()
    result = await db.execute(
        select(func.count()).select_from(Topic).where(
            func.date(Topic.created_at) == today
        )
    )
    today_new_topics = result.scalar()
    
    # 热门话题数（热度 > 100万）
    result = await db.execute(
        select(func.count()).select_from(TopicTrend).where(
            TopicTrend.heat_value > 1000000
        )
    )
    hot_topics_count = result.scalar()
    
    return StatsResponse(
        data={
            "total_topics": total_topics,
            "total_categories": total_categories,
            "today_new_topics": today_new_topics,
            "hot_topics_count": hot_topics_count,
        }
    )


@router.get("/trends", response_model=StatsResponse)
async def get_trend_stats(
    days: int = Query(7, ge=1, le=30, description="天数"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取趋势统计
    
    返回最近 N 天的趋势统计数据
    """
    start_date = date.today() - timedelta(days=days)
    
    # 平均热度
    result = await db.execute(
        select(func.avg(TopicTrend.heat_value)).where(
            TopicTrend.record_date >= start_date
        )
    )
    avg_heat_value = result.scalar() or 0
    
    # 最高热度
    result = await db.execute(
        select(func.max(TopicTrend.heat_value)).where(
            TopicTrend.record_date >= start_date
        )
    )
    max_heat_value = result.scalar() or 0
    
    # 总笔记数
    result = await db.execute(
        select(func.sum(TopicTrend.note_count)).where(
            TopicTrend.record_date >= start_date
        )
    )
    total_notes = result.scalar() or 0
    
    return StatsResponse(
        data={
            "avg_heat_value": round(float(avg_heat_value), 2),
            "max_heat_value": max_heat_value,
            "total_notes": total_notes,
            "days": days,
        }
    )


@router.get("/categories", response_model=StatsResponse)
async def get_category_stats(
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取分类统计
    
    返回各分类的话题数量分布
    """
    result = await db.execute(
        select(
            Topic.category,
            func.count().label("topic_count")
        )
        .group_by(Topic.category)
        .order_by(func.count().desc())
    )
    stats = result.all()
    
    return StatsResponse(
        data={
            "categories": [
                {
                    "name": category,
                    "topic_count": count,
                }
                for category, count in stats
            ]
        }
    )


@router.get("/hot-topics", response_model=StatsResponse)
async def get_hot_topics(
    limit: int = Query(10, ge=1, le=50, description="数量限制"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取热门话题排行
    
    返回热度最高的话题列表
    """
    result = await db.execute(
        select(
            Topic.id,
            Topic.topic_name,
            Topic.topic_tag,
            Topic.category,
            TopicTrend.heat_value,
            TopicTrend.note_count,
        )
        .join(TopicTrend, Topic.id == TopicTrend.topic_id)
        .where(TopicTrend.record_date == date.today())
        .order_by(TopicTrend.heat_value.desc())
        .limit(limit)
    )
    topics = result.all()
    
    return StatsResponse(
        data={
            "topics": [
                {
                    "id": topic_id,
                    "topic_name": name,
                    "topic_tag": tag,
                    "category": category,
                    "heat_value": heat,
                    "note_count": notes,
                }
                for topic_id, name, tag, category, heat, notes in topics
            ]
        }
    )


@router.get("/growth", response_model=StatsResponse)
async def get_growth_stats(
    days: int = Query(7, ge=1, le=30, description="天数"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取增长趋势
    
    返回最近 N 天的话题增长趋势
    """
    start_date = date.today() - timedelta(days=days)
    
    result = await db.execute(
        select(
            func.date(Topic.created_at).label("date"),
            func.count().label("count")
        )
        .where(func.date(Topic.created_at) >= start_date)
        .group_by(func.date(Topic.created_at))
        .order_by(func.date(Topic.created_at))
    )
    growth_data = result.all()
    
    return StatsResponse(
        data={
            "growth": [
                {
                    "date": str(d),
                    "new_topics": count,
                }
                for d, count in growth_data
            ]
        }
    )
