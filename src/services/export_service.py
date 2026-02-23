import io
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.models import Topic, TopicTrend
from app.utils.formatters import (
    format_heat_value,
    format_note_count,
    format_growth_rate,
    format_datetime_cn,
    format_time_range,
    DataProcessor
)


class ExportService:
    """导出服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def export_topics_to_txt(
        self,
        topic_ids: Optional[List[int]] = None,
        time_range: str = "30d"
    ) -> str:
        """导出话题数据为TXT格式
        
        Args:
            topic_ids: 指定话题ID列表，None表示导出热门前100
            time_range: 时间范围
            
        Returns:
            TXT内容字符串
        """
        # 计算时间范围
        days_map = {"7d": 7, "30d": 30, "90d": 90}
        days = days_map.get(time_range, 30)
        
        # 查询最新日期
        latest_date_result = await self.db.execute(
            select(func.max(TopicTrend.record_date))
        )
        latest_date = latest_date_result.scalar()
        
        if not latest_date:
            return "暂无数据"
        
        # 构建查询
        if topic_ids:
            # 按指定ID查询
            query = (
                select(Topic, TopicTrend)
                .join(TopicTrend, Topic.id == TopicTrend.topic_id)
                .where(Topic.id.in_(topic_ids))
                .where(TopicTrend.record_date == latest_date)
            )
        else:
            # 查询热门前100
            query = (
                select(Topic, TopicTrend)
                .join(TopicTrend, Topic.id == TopicTrend.topic_id)
                .where(TopicTrend.record_date == latest_date)
                .order_by(desc(TopicTrend.heat_value))
                .limit(100)
            )
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # 查询近days天的趋势数据用于计算增长率
        start_date = datetime.now().date() - timedelta(days=days)
        
        # 生成TXT内容
        lines = []
        
        # 标题
        lines.append("小红书热门话题数据导出")
        lines.append("")
        
        # 导出时间
        lines.append(f"导出时间: {format_datetime_cn(datetime.utcnow())}")
        
        # 时间范围
        lines.append(f"时间范围: {format_time_range(time_range)}")
        lines.append("")
        
        # 分隔线
        lines.append("=" * 50)
        lines.append("")
        
        # 表头
        lines.append("排名 | 话题名称 | 分类 | 当前热度 | 笔记数 | 日增长率 | 周增长率")
        lines.append("-" * 65)
        
        # 数据行
        for idx, (topic, trend) in enumerate(rows, 1):
            # 查询趋势数据计算增长率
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
            
            # 格式化数据行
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
        lines.append("数据来源: 小红书平台")
        
        return "\n".join(lines)
    
    async def export_trends_to_csv(
        self,
        topic_id: int,
        days: int = 30
    ) -> str:
        """导出单个话题的趋势数据为CSV
        
        Args:
            topic_id: 话题ID
            days: 天数
            
        Returns:
            CSV内容字符串
        """
        import csv
        
        # 查询话题信息
        topic_result = await self.db.execute(
            select(Topic).where(Topic.id == topic_id)
        )
        topic = topic_result.scalar_one_or_none()
        
        if not topic:
            return ""
        
        # 查询趋势数据
        start_date = datetime.now().date() - timedelta(days=days)
        trend_result = await self.db.execute(
            select(TopicTrend)
            .where(TopicTrend.topic_id == topic_id)
            .where(TopicTrend.record_date >= start_date)
            .order_by(TopicTrend.record_date)
        )
        trends = trend_result.scalars().all()
        
        # 生成CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # 写入话题信息
        writer.writerow(["话题ID", topic.id])
        writer.writerow(["话题名称", topic.topic_name])
        writer.writerow(["话题标签", topic.topic_tag or ""])
        writer.writerow(["分类", topic.category])
        writer.writerow([])
        
        # 写入趋势表头
        writer.writerow(["日期", "热度值", "笔记数量"])
        
        # 写入趋势数据
        for trend in trends:
            writer.writerow([
                trend.record_date.strftime('%Y-%m-%d'),
                trend.heat_value,
                trend.note_count
            ])
        
        return output.getvalue()
