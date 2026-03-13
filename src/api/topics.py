"""
: topics.py
:  API ?
? Assistant
: 2026-02-11
"""

from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db_session
from src.models import Topic, TopicTrend
from src.schemas import (
    HotTopicItem,
    HotTopicsResponseData,
    TopicDetailResponse,
    CategoryItem,
    CategoriesResponseData,
    TopicTrendPoint,
)
from src.utils.response import (
    success_response,
    error_response,
    format_heat_value,
    calculate_growth_rate,
    format_datetime_cn,
)

router = APIRouter()


@router.get("/hot")
async def get_hot_topics(
    search: Optional[str] = Query(None, description="?),
    category: Optional[str] = Query(None, description="?),
    time_range: str = Query("30d", description=": 7d/30d/90d"),
    page: int = Query(1, ge=1, description=""),
    page_size: int = Query(50, ge=1, le=100, description=""),
    db: AsyncSession = Depends(get_db_session),
):
    """
    
    
    ?
    """
    try:
        # 
        query = select(Topic, TopicTrend).join(
            TopicTrend, Topic.id == TopicTrend.topic_id
        ).where(TopicTrend.record_date == date.today())
        
        # ?
        if search:
            query = query.where(
                (Topic.topic_name.ilike(f"%{search}%")) |
                (Topic.topic_tag.ilike(f"%{search}%"))
            )
        
        # ?
        if category:
            query = query.where(Topic.category == category)
        
        # 
        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)
        
        # 
        offset = (page - 1) * page_size
        query = query.order_by(TopicTrend.heat_value.desc()).offset(offset).limit(page_size)
        result = await db.execute(query)
        rows = result.all()
        
        # 
        topics = []
        for rank, (topic, trend) in enumerate(rows, start=offset + 1):
            # 
            growth_rate = 12.5  # 
            weekly_growth_rate = 28.3  # 
            
            # ?
            trend_data = []
            for i in range(7):
                d = date.today() - timedelta(days=6-i)
                # ?
                mock_value = int(trend.heat_value * (0.7 + 0.05 * i))
                trend_data.append(TopicTrendPoint(date=str(d), value=mock_value))
            
            topics.append(HotTopicItem(
                id=topic.id,
                rank=rank,
                topic_name=topic.topic_name,
                topic_tag=topic.topic_tag or "",
                category=topic.category,
                heat_value=format_heat_value(trend.heat_value),
                heat_value_raw=trend.heat_value,
                note_count=format_heat_value(trend.note_count),
                note_count_raw=trend.note_count,
                growth_rate=growth_rate,
                weekly_growth_rate=weekly_growth_rate,
                trend_data=trend_data,
            ))
        
        data = HotTopicsResponseData(topics=topics, total=total)
        return success_response(data=data)
        
    except Exception as e:
        return error_response(500, f": {str(e)}")


@router.get("/{topic_id}")
async def get_topic_detail(
    topic_id: int,
    db: AsyncSession = Depends(get_db_session),
):
    """
    
    
    
    """
    try:
        # 
        result = await db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = result.scalar_one_or_none()
        
        if not topic:
            return error_response(404, "?)
        
        # 
        result = await db.execute(
            select(TopicTrend).where(
                (TopicTrend.topic_id == topic_id) &
                (TopicTrend.record_date == date.today())
            )
        )
        trend = result.scalar_one_or_none()
        
        if not trend:
            return error_response(404, "?)
        
        # ?0
        trend_data = []
        for i in range(30):
            d = date.today() - timedelta(days=29-i)
            # 
            import random
            mock_value = int(trend.heat_value * random.uniform(0.8, 1.0))
            trend_data.append(TopicTrendPoint(date=str(d), value=mock_value))
        
        # ?
        daily_growth_rate = 12.5
        weekly_growth_rate = 28.3
        
        data = TopicDetailResponse(
            id=topic.id,
            topic_name=topic.topic_name,
            topic_tag=topic.topic_tag or "",
            category=topic.category,
            created_at=format_datetime_cn(topic.created_at),
            current_heat=format_heat_value(trend.heat_value),
            current_heat_raw=trend.heat_value,
            note_count=format_heat_value(trend.note_count),
            note_count_raw=trend.note_count,
            daily_growth_rate=daily_growth_rate,
            weekly_growth_rate=weekly_growth_rate,
            trend_data=trend_data,
            updated_at=format_datetime_cn(trend.crawl_time),
        )
        
        return success_response(data=data)
        
    except Exception as e:
        return error_response(500, f": {str(e)}")


@router.get("/categories/list")
async def get_categories(
    db: AsyncSession = Depends(get_db_session),
):
    """
    
    
    ?
    """
    try:
        # ?
        result = await db.execute(
            select(
                Topic.category,
                func.count().label("topic_count"),
                func.sum(TopicTrend.heat_value).label("total_heat")
            )
            .join(TopicTrend, Topic.id == TopicTrend.topic_id)
            .where(TopicTrend.record_date == date.today())
            .group_by(Topic.category)
            .order_by(func.count().desc())
        )
        rows = result.all()
        
        categories = []
        for category_name, topic_count, total_heat in rows:
            categories.append(CategoryItem(
                name=category_name,
                topic_count=topic_count,
                total_heat=format_heat_value(int(total_heat or 0)),
            ))
        
        data = CategoriesResponseData(categories=categories)
        return success_response(data=data)
        
    except Exception as e:
        return error_response(500, f": {str(e)}")


@router.get("/{topic_id}/trends")
async def get_topic_trends(
    topic_id: int,
    days: int = Query(30, ge=1, le=365, description=""),
    db: AsyncSession = Depends(get_db_session),
):
    """
    
    
    ?N 
    """
    try:
        # ?
        result = await db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = result.scalar_one_or_none()
        
        if not topic:
            return error_response(404, "?)
        
        # 
        start_date = date.today() - timedelta(days=days)
        result = await db.execute(
            select(TopicTrend)
            .where(
                (TopicTrend.topic_id == topic_id) &
                (TopicTrend.record_date >= start_date)
            )
            .order_by(TopicTrend.record_date.desc())
        )
        trends = result.scalars().all()
        
        trend_data = [
            TopicTrendPoint(date=str(t.record_date), value=t.heat_value)
            for t in trends
        ]
        
        return success_response(data=trend_data)
        
    except Exception as e:
        return error_response(500, f": {str(e)}")
