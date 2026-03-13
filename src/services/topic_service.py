from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import selectinload

from src.models import Topic, TopicTrend, Category
from src.schemas import (
    TopicQueryParams,
    TopicItem,
    TopicListData,
    TrendPoint,
    CategoryItem,
    CategoryListData
)
from src.core import redis_client
from src.core.exceptions import NotFoundError
from src.utils.formatters import (
    format_heat_value,
    format_note_count,
    DataProcessor,
    format_datetime_cn
)


class TopicService:
    """"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_hot_topics(self, params: TopicQueryParams) -> TopicListData:
        """
        
        Args:
            params: 
            
        Returns:
            
        """
        # key
        cache_key = f"topics:hot:{params.category}:{params.time_range}:{params.page}"
        
        # ?
        cached_data = await redis_client.get_json(cache_key)
        if cached_data:
            return TopicListData(**cached_data)
        
        # 
        days_map = {"7d": 7, "30d": 30, "90d": 90}
        days = days_map.get(params.time_range, 30)
        start_date = datetime.now().date() - timedelta(days=days)
        
        # ?
        latest_date_result = await self.db.execute(
            select(func.max(TopicTrend.record_date))
        )
        latest_date = latest_date_result.scalar()
        
        if not latest_date:
            return TopicListData(topics=[], total=0)
        
        # 
        base_query = (
            select(Topic, TopicTrend)
            .join(TopicTrend, Topic.id == TopicTrend.topic_id)
            .where(TopicTrend.record_date == latest_date)
        )
        
        # 
        if params.search:
            search_pattern = f"%{params.search}%"
            base_query = base_query.where(
                or_(
                    Topic.topic_name.ilike(search_pattern),
                    Topic.topic_tag.ilike(search_pattern)
                )
            )
        
        # ?
        if params.category and params.category != "":
            base_query = base_query.where(Topic.category == params.category)
        
        # 
        count_query = select(func.count()).select_from(base_query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # 
        offset = (params.page - 1) * params.page_size
        query = (
            base_query
            .order_by(desc(TopicTrend.heat_value))
            .offset(offset)
            .limit(params.page_size)
        )
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # 
        topics = []
        for idx, (topic, trend) in enumerate(rows):
            # 
            trend_result = await self.db.execute(
                select(TopicTrend)
                .where(TopicTrend.topic_id == topic.id)
                .where(TopicTrend.record_date >= start_date)
                .order_by(TopicTrend.record_date)
            )
            trend_rows = trend_result.scalars().all()
            
            # ?
            trend_data = [
                {
                    "record_date": t.record_date,
                    "heat_value": t.heat_value
                }
                for t in trend_rows
            ]
            
            daily_growth = DataProcessor.calculate_daily_growth(trend_data)
            weekly_growth = DataProcessor.calculate_weekly_growth(trend_data)
            
            # 
            trend_series = [
                TrendPoint(
                    date=t.record_date.strftime('%Y-%m-%d'),
                    value=t.heat_value
                )
                for t in trend_rows[-30:]  # ?0?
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
        
        # TTL 5
        await redis_client.set_json(cache_key, response_data.model_dump(), expire=300)
        
        return response_data
    
    async def get_topic_detail(self, topic_id: int) -> Dict[str, Any]:
        """
        
        Args:
            topic_id: ID
            
        Returns:
            
            
        Raises:
            NotFoundError: ?
        """
        # key
        cache_key = f"topic:detail:{topic_id}"
        
        # ?
        cached_data = await redis_client.get_json(cache_key)
        if cached_data:
            return cached_data
        
        # 
        topic_result = await self.db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = topic_result.scalar_one_or_none()
        
        if not topic:
            raise NotFoundError("?)
        
        # ?
        latest_trend_result = await self.db.execute(
            select(TopicTrend)
            .where(TopicTrend.topic_id == topic_id)
            .order_by(desc(TopicTrend.record_date))
            .limit(1)
        )
        latest_trend = latest_trend_result.scalar_one_or_none()
        
        # ?0?
        start_date = datetime.now().date() - timedelta(days=30)
        trends_result = await self.db.execute(
            select(TopicTrend)
            .where(TopicTrend.topic_id == topic_id)
            .where(TopicTrend.record_date >= start_date)
            .order_by(TopicTrend.record_date)
        )
        trends = trends_result.scalars().all()
        
        # ?
        trend_data = [
            {
                "record_date": t.record_date,
                "heat_value": t.heat_value
            }
            for t in trends
        ]
        
        daily_growth = DataProcessor.calculate_daily_growth(trend_data)
        weekly_growth = DataProcessor.calculate_weekly_growth(trend_data)
        
        # 
        trend_series = [
            {
                "date": t.record_date.strftime('%Y-%m-%d'),
                "value": t.heat_value
            }
            for t in trends
        ]
        
        # 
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
        
        # TTL 10
        await redis_client.set_json(cache_key, response_data, expire=600)
        
        return response_data
    
    async def get_categories(self) -> CategoryListData:
        """
        
        Returns:
            
        """
        # key
        cache_key = "categories:list"
        
        # ?
        cached_data = await redis_client.get_json(cache_key)
        if cached_data:
            return CategoryListData(**cached_data)
        
        # ?
        latest_date_result = await self.db.execute(
            select(func.max(TopicTrend.record_date))
        )
        latest_date = latest_date_result.scalar()
        
        # 
        result = await self.db.execute(
            select(Category).order_by(Category.display_order)
        )
        categories = result.scalars().all()
        
        category_items = []
        for cat in categories:
            # ?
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
        
        # TTL 1
        await redis_client.set_json(cache_key, response_data.model_dump(), expire=3600)
        
        return response_data
