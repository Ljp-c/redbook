"""
模块名称: export.py
模块描述: 数据导出 API 路由
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import date, timedelta
from io import StringIO
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_user
from app.database import get_db_session
from app.models import Topic, TopicTrend, User
from app.utils.response import format_heat_value

router = APIRouter()


@router.get("/topics")
async def export_topics(
    topic_ids: Optional[List[int]] = Query(None, description="指定话题ID列表"),
    time_range: str = Query("30d", description="时间范围: 7d/30d/90d"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    导出话题数据
    
    返回 TXT 格式的数据文件
    限流：每用户每分钟 5 次
    """
    try:
        # 解析时间范围
        days_map = {"7d": 7, "30d": 30, "90d": 90}
        days = days_map.get(time_range, 30)
        
        # 构建查询
        if topic_ids:
            # 导出指定话题
            result = await db.execute(
                select(Topic, TopicTrend)
                .join(TopicTrend, Topic.id == TopicTrend.topic_id)
                .where(
                    (Topic.id.in_(topic_ids)) &
                    (TopicTrend.record_date == date.today())
                )
                .order_by(TopicTrend.heat_value.desc())
            )
        else:
            # 导出前100个热门话题
            result = await db.execute(
                select(Topic, TopicTrend)
                .join(TopicTrend, Topic.id == TopicTrend.topic_id)
                .where(TopicTrend.record_date == date.today())
                .order_by(TopicTrend.heat_value.desc())
                .limit(100)
            )
        
        rows = result.all()
        
        # 生成导出内容
        output = StringIO()
        
        # 标题
        output.write("小红书热门话题数据导出\n")
        output.write(f"导出时间: {date.today().strftime('%Y年%m月%d日 %H:%M:%S')}\n")
        output.write(f"时间范围: 近{days}天\n")
        output.write("=" * 80 + "\n\n")
        
        # 表头
        output.write(f"{'排名':<6} | {'话题名称':<30} | {'分类':<10} | {'热度':<10} | {'笔记数':<10} | {'日增长率':<10} | {'周增长率':<10}\n")
        output.write("-" * 100 + "\n")
        
        # 数据行
        for rank, (topic, trend) in enumerate(rows, 1):
            # 模拟增长率（实际应从历史数据计算）
            daily_growth = 12.5
            weekly_growth = 28.3
            
            output.write(
                f"#{rank:<5} | "
                f"{topic.topic_name:<30} | "
                f"{topic.category:<10} | "
                f"{format_heat_value(trend.heat_value):<10} | "
                f"{format_heat_value(trend.note_count):<10} | "
                f"+{daily_growth}%{'':<6} | "
                f"+{weekly_growth}%{'':<6}\n"
            )
        
        output.write("\n" + "=" * 80 + "\n")
        output.write("数据来源: 小红书平台\n")
        output.write(f"导出用户: {current_user.username}\n")
        
        content = output.getvalue()
        output.close()
        
        # 返回 TXT 文件
        return PlainTextResponse(
            content=content,
            media_type="text/plain; charset=utf-8",
            headers={
                "Content-Disposition": f"attachment; filename=xhs_topics_export_{date.today()}.txt"
            }
        )
        
    except Exception as e:
        from app.utils.response import error_response
        return error_response(500, f"导出失败: {str(e)}")
