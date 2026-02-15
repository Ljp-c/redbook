"""
模块名称: topics.py
模块描述: 话题管理 API 路由（统一响应格式）
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.models import Topic, TopicTrend
from app.schemas import (
    HotTopicItem,
    HotTopicsResponseData,
    TopicDetailResponse,
    CategoryItem,
    CategoriesResponseData,
    TopicTrendPoint,
)
from app.utils.response import (
    success_response,
    error_response,
    format_heat_value,
    calculate_growth_rate,
    format_datetime_cn,
)

router = APIRouter()


@router.get("/hot")
async def get_hot_topics(
    search: Optional[str] = Query(None, description="搜索关键词"),
    category: Optional[str] = Query(None, description="分类筛选"),
    time_range: str = Query("30d", description="时间范围: 7d/30d/90d"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(50, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取热门话题列表
    
    支持搜索、分类筛选、分页
    """
    try:
        # 构建查询
        query = select(Topic, TopicTrend).join(
            TopicTrend, Topic.id == TopicTrend.topic_id
        ).where(TopicTrend.record_date == date.today())
        
        # 搜索筛选
        if search:
            query = query.where(
                (Topic.topic_name.ilike(f"%{search}%")) |
                (Topic.topic_tag.ilike(f"%{search}%"))
            )
        
        # 分类筛选
        if category:
            query = query.where(Topic.category == category)
        
        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)
        
        # 按热度排序并分页
        offset = (page - 1) * page_size
        query = query.order_by(TopicTrend.heat_value.desc()).offset(offset).limit(page_size)
        result = await db.execute(query)
        rows = result.all()
        
        # 构建响应数据
        topics = []
        for rank, (topic, trend) in enumerate(rows, start=offset + 1):
            # 计算增长率（模拟数据，实际应从历史数据计算）
            growth_rate = 12.5  # 日增长率
            weekly_growth_rate = 28.3  # 周增长率
            
            # 生成趋势数据（模拟最近7天）
            trend_data = []
            for i in range(7):
                d = date.today() - timedelta(days=6-i)
                # 模拟递减的热度值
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
        return error_response(500, f"获取热门话题失败: {str(e)}")


@router.get("/{topic_id}")
async def get_topic_detail(
    topic_id: int,
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取话题详情
    
    包含话题的基本信息和趋势数据
    """
    try:
        # 查询话题
        result = await db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = result.scalar_one_or_none()
        
        if not topic:
            return error_response(404, "话题不存在")
        
        # 查询今日趋势
        result = await db.execute(
            select(TopicTrend).where(
                (TopicTrend.topic_id == topic_id) &
                (TopicTrend.record_date == date.today())
            )
        )
        trend = result.scalar_one_or_none()
        
        if not trend:
            return error_response(404, "话题趋势数据不存在")
        
        # 生成趋势数据（模拟最近30天）
        trend_data = []
        for i in range(30):
            d = date.today() - timedelta(days=29-i)
            # 模拟趋势数据
            import random
            mock_value = int(trend.heat_value * random.uniform(0.8, 1.0))
            trend_data.append(TopicTrendPoint(date=str(d), value=mock_value))
        
        # 计算增长率（模拟）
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
        return error_response(500, f"获取话题详情失败: {str(e)}")


@router.get("/categories/list")
async def get_categories(
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取分类列表
    
    返回所有分类及其话题数量
    """
    try:
        # 查询各分类的话题数量和总热度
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
        return error_response(500, f"获取分类列表失败: {str(e)}")


@router.get("/{topic_id}/trends")
async def get_topic_trends(
    topic_id: int,
    days: int = Query(30, ge=1, le=365, description="天数"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取话题趋势数据
    
    返回最近 N 天的趋势数据
    """
    try:
        # 检查话题是否存在
        result = await db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = result.scalar_one_or_none()
        
        if not topic:
            return error_response(404, "话题不存在")
        
        # 查询趋势数据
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
        return error_response(500, f"获取话题趋势失败: {str(e)}")
