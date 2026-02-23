from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import selectinload

from app.models import Topic, TopicTrend, Category
from app.schemas import (
    TopicQueryParams,
    TopicItem,
    TopicListData,
    TrendPoint,
    CategoryItem,
    CategoryListData
)
from app.core import redis_client
from app.core.exceptions import NotFoundError
from app.utils.formatters import (
    format_heat_value,
    format_note_count,
    DataProcessor,
    format_datetime_cn
)


class TopicService:
    """话题服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_hot_topics(self, params: TopicQueryParams) -> TopicListData:
        """获取热门话题列表
        
        Args:
            params: 查询参数
            
        Returns:
            话题列表数据
        """
        # 构建缓存key
        cache_key = f"topics:hot:{params.category}:{params.time_range}:{params.page}"
        
        # 尝试从缓存读取
        cached_data = await redis_client.get_json(cache_key)
        if cached_data:
            return TopicListData(**cached_data)
        
        # 计算时间范围
        days_map = {"7d": 7, "30d": 30, "90d": 90}
        days = days_map.get(params.time_range, 30)
        start_date = datetime.now().date() - timedelta(days=days)
        
        # 查询最新日期
        latest_date_result = await self.db.execute(
            select(func.max(TopicTrend.record_date))
        )
        latest_date = latest_date_result.scalar()
        
        if not latest_date:
            return TopicListData(topics=[], total=0)
        
        # 构建基础查询
        base_query = (
            select(Topic, TopicTrend)
            .join(TopicTrend, Topic.id == TopicTrend.topic_id)
            .where(TopicTrend.record_date == latest_date)
        )
        
        # 搜索条件
        if params.search:
            search_pattern = f"%{params.search}%"
            base_query = base_query.where(
                or_(
                    Topic.topic_name.ilike(search_pattern),
                    Topic.topic_tag.ilike(search_pattern)
                )
            )
        
        # 分类筛选
        if params.category and params.category != "全部分类":
            base_query = base_query.where(Topic.category == params.category)
        
        # 查询总数
        count_query = select(func.count()).select_from(base_query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # 分页查询
        offset = (params.page - 1) * params.page_size
        query = (
            base_query
            .order_by(desc(TopicTrend.heat_value))
            .offset(offset)
            .limit(params.page_size)
        )
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # 处理数据
        topics = []
        for idx, (topic, trend) in enumerate(rows):
            # 查询趋势数据
            trend_result = await self.db.execute(
                select(TopicTrend)
                .where(TopicTrend.topic_id == topic.id)
                .where(TopicTrend.record_date >= start_date)
                .order_by(TopicTrend.record_date)
            )
            trend_rows = trend_result.scalars().all()
            
            # 计算增长率
            trend_data = [
                {
                    "record_date": t.record_date,
                    "heat_value": t.heat_value
                }
                for t in trend_rows
            ]
            
            daily_growth = DataProcessor.calculate_daily_growth(trend_data)
            weekly_growth = DataProcessor.calculate_weekly_growth(trend_data)
            
            # 生成趋势序列
            trend_series = [
                TrendPoint(
                    date=t.record_date.strftime('%Y-%m-%d'),
                    value=t.heat_value
                )
                for t in trend_rows[-30:]  # 最近30天
            ]
            
            topic_item = TopicItem(
                id=topic.id,
                rank=offset + idx + 1,
                topic_name=topic.topic_name,
                topic_tag=topic.topic_tag,
                category=topic.category,
                heat_value=format_heat_value(trend.heat_value),
                heat_value_raw=trend.heat_value,
                note_count=format_note_count(trend.note_count),
                note_count_raw=trend.note_count,
                growth_rate=daily_growth,
                weekly_growth_rate=weekly_growth,
                trend_data=trend_series
            )
            topics.append(topic_item)
        
        response_data = TopicListData(topics=topics, total=total)
        
        # 写入缓存，TTL 5分钟
        await redis_client.set_json(cache_key, response_data.model_dump(), expire=300)
        
        return response_data
    
    async def get_topic_detail(self, topic_id: int) -> Dict[str, Any]:
        """获取单个话题详情
        
        Args:
            topic_id: 话题ID
            
        Returns:
            话题详情数据
            
        Raises:
            NotFoundError: 话题不存在
        """
        # 缓存key
        cache_key = f"topic:detail:{topic_id}"
        
        # 尝试从缓存读取
        cached_data = await redis_client.get_json(cache_key)
        if cached_data:
            return cached_data
        
        # 查询话题基本信息
        topic_result = await self.db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = topic_result.scalar_one_or_none()
        
        if not topic:
            raise NotFoundError("话题不存在")
        
        # 查询最新趋势数据
        latest_trend_result = await self.db.execute(
            select(TopicTrend)
            .where(TopicTrend.topic_id == topic_id)
            .order_by(desc(TopicTrend.record_date))
            .limit(1)
        )
        latest_trend = latest_trend_result.scalar_one_or_none()
        
        # 查询近30天趋势数据
        start_date = datetime.now().date() - timedelta(days=30)
        trends_result = await self.db.execute(
            select(TopicTrend)
            .where(TopicTrend.topic_id == topic_id)
            .where(TopicTrend.record_date >= start_date)
            .order_by(TopicTrend.record_date)
        )
        trends = trends_result.scalars().all()
        
        # 计算增长率
        trend_data = [
            {
                "record_date": t.record_date,
                "heat_value": t.heat_value
            }
            for t in trends
        ]
        
        daily_growth = DataProcessor.calculate_daily_growth(trend_data)
        weekly_growth = DataProcessor.calculate_weekly_growth(trend_data)
        
        # 生成趋势序列
        trend_series = [
            {
                "date": t.record_date.strftime('%Y-%m-%d'),
                "value": t.heat_value
            }
            for t in trends
        ]
        
        # 构建响应数据
        response_data = {
            "id": topic.id,
            "topic_name": topic.topic_name,
            "topic_tag": topic.topic_tag,
            "category": topic.category,
            "created_at": format_datetime_cn(topic.created_at) if topic.created_at else None,
            "current_heat": format_heat_value(latest_trend.heat_value) if latest_trend else "0",
            "current_heat_raw": latest_trend.heat_value if latest_trend else 0,
            "note_count": format_note_count(latest_trend.note_count) if latest_trend else "0",
            "note_count_raw": latest_trend.note_count if latest_trend else 0,
            "daily_growth_rate": daily_growth,
            "weekly_growth_rate": weekly_growth,
            "trend_data": trend_series,
            "updated_at": format_datetime_cn(latest_trend.crawl_time) if latest_trend else None
        }
        
        # 写入缓存，TTL 10分钟
        await redis_client.set_json(cache_key, response_data, expire=600)
        
        return response_data
    
    async def get_categories(self) -> CategoryListData:
        """获取分类列表
        
        Returns:
            分类列表数据
        """
        # 缓存key
        cache_key = "categories:list"
        
        # 尝试从缓存读取
        cached_data = await redis_client.get_json(cache_key)
        if cached_data:
            return CategoryListData(**cached_data)
        
        # 查询最新日期
        latest_date_result = await self.db.execute(
            select(func.max(TopicTrend.record_date))
        )
        latest_date = latest_date_result.scalar()
        
        # 查询分类
        result = await self.db.execute(
            select(Category).order_by(Category.display_order)
        )
        categories = result.scalars().all()
        
        category_items = []
        for cat in categories:
            # 计算该分类的总热度
            total_heat = 0
            if latest_date:
                heat_result = await self.db.execute(
                    select(func.sum(TopicTrend.heat_value))
                    .join(Topic, TopicTrend.topic_id == Topic.id)
                    .where(Topic.category == cat.name)
                    .where(TopicTrend.record_date == latest_date)
                )
                total_heat = heat_result.scalar() or 0
            
            category_items.append(CategoryItem(
                name=cat.name,
                topic_count=cat.topic_count,
                total_heat=format_heat_value(total_heat)
            ))
        
        response_data = CategoryListData(categories=category_items)
        
        # 写入缓存，TTL 1小时
        await redis_client.set_json(cache_key, response_data.model_dump(), expire=3600)
        
        return response_data
