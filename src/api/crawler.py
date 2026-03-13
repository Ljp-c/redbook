"""
: crawler.py
:  API ?
? Assistant
: 2026-02-11
"""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.crawler.mock_crawler import MockCrawler
from src.database import get_db_session
from src.models import Topic, TopicTrend, CrawlLog
from src.schemas import CrawlRequest, CrawlStartResponseData, CrawlStatusResponseData
from src.utils.response import success_response, error_response, format_datetime_cn
from src.utils import generate_task_id, get_current_datetime

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/start")
async def start_crawl(
    request: CrawlRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db_session),
):
    """
    
    
    ?
    """
    settings = get_settings()
    task_id = generate_task_id()
    
    try:
        # 
        crawl_log = CrawlLog(
            task_id=task_id,
            status="running",
            start_time=get_current_datetime(),
        )
        db.add(crawl_log)
        await db.commit()
        
        # ?
        background_tasks.add_task(
            execute_crawl_task,
            task_id,
            request.category,
            db
        )
        
        # 
        data = CrawlStartResponseData(
            task_id=task_id,
            status="running",
            start_time=get_current_datetime().isoformat(),
            estimated_duration="?",
        )
        
        return success_response(
            data=data,
            message="?
        )
        
    except Exception as e:
        logger.error(f": {str(e)}")
        return error_response(500, f": {str(e)}")


async def execute_crawl_task(
    task_id: str,
    category: Optional[str],
    db: AsyncSession
):
    """
    
    """
    settings = get_settings()
    
    try:
        # 
        crawler = MockCrawler()
        
        # 
        if category:
            topics = await crawler.crawl_category_topics(category)
        else:
            topics = await crawler.crawl_hot_topics()
        
        # 
        saved_count = 0
        for topic_data in topics:
            try:
                from sqlalchemy import select
                
                # 
                result = await db.execute(
                    select(Topic).where(
                        (Topic.topic_name == topic_data["topic_name"]) &
                        (Topic.topic_tag == topic_data.get("topic_tag"))
                    )
                )
                existing = result.scalar_one_or_none()
                
                if existing:
                    # 
                    trend = TopicTrend(
                        topic_id=existing.id,
                        record_date=get_current_datetime().date(),
                        heat_value=topic_data.get("heat_value", 0),
                        note_count=topic_data.get("note_count", 0),
                    )
                    db.add(trend)
                else:
                    # ?
                    topic = Topic(
                        topic_name=topic_data["topic_name"],
                        topic_tag=topic_data.get("topic_tag"),
                        category=topic_data.get("category", ""),
                    )
                    db.add(topic)
                    await db.flush()
                    
                    # 
                    trend = TopicTrend(
                        topic_id=topic.id,
                        record_date=get_current_datetime().date(),
                        heat_value=topic_data.get("heat_value", 0),
                        note_count=topic_data.get("note_count", 0),
                    )
                    db.add(trend)
                
                saved_count += 1
                
            except Exception as e:
                logger.error(f": {str(e)}")
                continue
        
        await db.commit()
        
        # 
        result = await db.execute(
            select(CrawlLog).where(CrawlLog.task_id == task_id)
        )
        crawl_log = result.scalar_one_or_none()
        if crawl_log:
            crawl_log.status = "success"
            crawl_log.end_time = get_current_datetime()
            crawl_log.topics_count = saved_count
            await db.commit()
        
        logger.info(f": {task_id},  {saved_count} ?)
        
    except Exception as e:
        logger.error(f": {task_id}, : {str(e)}")
        
        # 
        result = await db.execute(
            select(CrawlLog).where(CrawlLog.task_id == task_id)
        )
        crawl_log = result.scalar_one_or_none()
        if crawl_log:
            crawl_log.status = "failed"
            crawl_log.end_time = get_current_datetime()
            crawl_log.error_message = str(e)
            await db.commit()


@router.get("/status/{task_id}")
async def get_crawl_status(
    task_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    """
    ?
    
    
    """
    try:
        from sqlalchemy import select
        
        result = await db.execute(
            select(CrawlLog).where(CrawlLog.task_id == task_id)
        )
        log = result.scalar_one_or_none()
        
        if not log:
            return error_response(404, "?)
        
        data = CrawlStatusResponseData(
            task_id=log.task_id,
            status=log.status,
            start_time=log.start_time.isoformat() if log.start_time else None,
            end_time=log.end_time.isoformat() if log.end_time else None,
            topics_count=log.topics_count,
            error_message=log.error_message,
        )
        
        return success_response(data=data)
        
    except Exception as e:
        return error_response(500, f"? {str(e)}")
