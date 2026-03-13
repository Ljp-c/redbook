import io
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from src.models import Topic, TopicTrend
from src.utils.formatters import (
    format_heat_value,
    format_note_count,
    format_growth_rate,
    format_datetime_cn,
    format_time_range,
    DataProcessor
)


class ExportService:
    """"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def export_topics_to_txt(
        self,
        topic_ids: Optional[List[int]] = None,
        time_range: str = "30d"
    ) -> str:
        """TXT
        
        Args:
            topic_ids: IDNone?00
            time_range: 
            
        Returns:
            TXT?
        """
        # 
        days_map = {"7d": 7, "30d": 30, "90d": 90}
        days = days_map.get(time_range, 30)
        
        # ?
        latest_date_result = await self.db.execute(
            select(func.max(TopicTrend.record_date))
        )
        latest_date = latest_date_result.scalar()
        
        if not latest_date:
            return ""
        
        # 
        if topic_ids:
            # ID
            query = (
                select(Topic, TopicTrend)
                .join(TopicTrend, Topic.id == TopicTrend.topic_id)
                .where(Topic.id.in_(topic_ids))
                .where(TopicTrend.record_date == latest_date)
            )
        else:
            # ?00
            query = (
                select(Topic, TopicTrend)
                .join(TopicTrend, Topic.id == TopicTrend.topic_id)
                .where(TopicTrend.record_date == latest_date)
                .order_by(desc(TopicTrend.heat_value))
                .limit(100)
            )
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # days?
        start_date = datetime.now().date() - timedelta(days=days)
        
        # TXT
        lines = []
        
        # 
        lines.append("?)
        lines.append("")
        
        # 
        lines.append(f": {format_datetime_cn(datetime.utcnow())}")
        
        # 
        lines.append(f": {format_time_range(time_range)}")
        lines.append("")
        
        # ?
        lines.append("=" * 50)
        lines.append("")
        
        # 
        lines.append(" |  |  |  | ?|  | ")
        lines.append("-" * 65)
        
        # ?
        for idx, (topic, trend) in enumerate(rows, 1):
            # ?
            trend_result = await self.db.execute(
                select(TopicTrend)
                .where(TopicTrend.topic_id == topic.id)
                .where(TopicTrend.record_date >= start_date)
                .order_by(TopicTrend.record_date)
            )
            trend_rows = trend_result.scalars().all()
            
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
            rank = idx
            topic_name = topic.topic_name
            category = topic.category
            heat = format_heat_value(trend.heat_value)
            notes = format_note_count(trend.note_count)
            daily_rate = format_growth_rate(daily_growth)
            weekly_rate = format_growth_rate(weekly_growth)
            
            line = f"#{rank} | {topic_name} | {category} | {heat} | {notes} | {daily_rate} | {weekly_rate}"
            lines.append(line)
        
        lines.append("")
        lines.append("=" * 50)
        lines.append(": ?)
        
        return "\n".join(lines)
    
    async def export_trends_to_csv(
        self,
        topic_id: int,
        days: int = 30
    ) -> str:
        """CSV
        
        Args:
            topic_id: ID
            days: 
            
        Returns:
            CSV?
        """
        import csv
        
        # 
        topic_result = await self.db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = topic_result.scalar_one_or_none()
        
        if not topic:
            return ""
        
        # 
        start_date = datetime.now().date() - timedelta(days=days)
        trend_result = await self.db.execute(
            select(TopicTrend)
            .where(TopicTrend.topic_id == topic_id)
            .where(TopicTrend.record_date >= start_date)
            .order_by(TopicTrend.record_date)
        )
        trends = trend_result.scalars().all()
        
        # CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # 
        writer.writerow(["ID", topic.id])
        writer.writerow(["", topic.topic_name])
        writer.writerow(["", topic.topic_tag or ""])
        writer.writerow(["", topic.category])
        writer.writerow([])
        
        # 
        writer.writerow(["", "?, ""])
        
        # 
        for trend in trends:
            writer.writerow([
                trend.record_date.strftime('%Y-%m-%d'),
                trend.heat_value,
                trend.note_count
            ])
        
        return output.getvalue()
