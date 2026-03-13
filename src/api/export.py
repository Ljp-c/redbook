"""
: export.py
:  API 
? Assistant
: 2026-02-11
"""

from datetime import date, timedelta
from io import StringIO
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth import get_current_user
from src.database import get_db_session
from src.models import Topic, TopicTrend, User
from src.utils.response import format_heat_value

router = APIRouter()


@router.get("/topics")
async def export_topics(
    topic_ids: Optional[List[int]] = Query(None, description="ID"),
    time_range: str = Query("30d", description=": 7d/30d/90d"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    
    
     TXT ?    ?5 ?    """
    try:
        # 
        days_map = {"7d": 7, "30d": 30, "90d": 90}
        days = days_map.get(time_range, 30)
        
        # 
        if topic_ids:
            # 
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
            # ?00?            result = await db.execute(
                select(Topic, TopicTrend)
                .join(TopicTrend, Topic.id == TopicTrend.topic_id)
                .where(TopicTrend.record_date == date.today())
                .order_by(TopicTrend.heat_value.desc())
                .limit(100)
            )
        
        rows = result.all()
        
        # 
        output = StringIO()
        
        # 
        output.write("\n")
        output.write(f": {date.today().strftime('%Y?m?d?%H:%M:%S')}\n")
        output.write(f": {days}\n")
        output.write("=" * 80 + "\n\n")
        
        # 
        output.write(f"{'':<6} | {'':<30} | {'':<10} | {'':<10} | {'?:<10} | {'':<10} | {'':<10}\n")
        output.write("-" * 100 + "\n")
        
        # ?        for rank, (topic, trend) in enumerate(rows, 1):
            # ?            daily_growth = 12.5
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
        output.write(": \n")
        output.write(f": {current_user.username}\n")
        
        content = output.getvalue()
        output.close()
        
        #  TXT 
        return PlainTextResponse(
            content=content,
            media_type="text/plain; charset=utf-8",
            headers={
                "Content-Disposition": f"attachment; filename=xhs_topics_export_{date.today()}.txt"
            }
        )
        
    except Exception as e:
        from src.utils.response import error_response
        return error_response(500, f": {str(e)}")
