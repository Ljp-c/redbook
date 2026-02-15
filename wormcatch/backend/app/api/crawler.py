"""
模块名称: crawler.py
模块描述: 爬虫任务 API 路由（统一响应格式）
作者: Assistant
创建日期: 2026-02-11
"""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.crawler import FirecrawlClient, XHSCrawler
from app.database import get_db_session
from app.models import Topic, TopicTrend, CrawlLog
from app.schemas import CrawlRequest, CrawlStartResponseData, CrawlStatusResponseData
from app.utils.response import success_response, error_response, format_datetime_cn
from app.utils import generate_task_id, get_current_datetime

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/start")
async def start_crawl(
    request: CrawlRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db_session),
):
    """
    手动触发爬取
    
    启动爬虫任务，异步执行
    """
    settings = get_settings()
    task_id = generate_task_id()
    
    try:
        # 创建爬取日志
        crawl_log = CrawlLog(
            task_id=task_id,
            status="running",
            start_time=get_current_datetime(),
        )
        db.add(crawl_log)
        await db.commit()
        
        # 在后台执行爬取任务
        background_tasks.add_task(
            execute_crawl_task,
            task_id,
            request.category,
            db
        )
        
        # 立即返回响应
        data = CrawlStartResponseData(
            task_id=task_id,
            status="running",
            start_time=get_current_datetime().isoformat(),
            estimated_duration="约2分钟",
        )
        
        return success_response(
            data=data,
            message="爬取任务已启动"
        )
        
    except Exception as e:
        logger.error(f"启动爬取任务失败: {str(e)}")
        return error_response(500, f"启动爬取任务失败: {str(e)}")


async def execute_crawl_task(
    task_id: str,
    category: Optional[str],
    db: AsyncSession
):
    """
    执行爬取任务（后台任务）
    """
    settings = get_settings()
    
    try:
        # 创建爬虫
        client = FirecrawlClient(api_key=settings.FIRECRAWL_API_KEY)
        crawler = XHSCrawler(client, db_session=db)
        
        # 执行爬取
        if category:
            topics = await crawler.crawl_category_topics(category)
        else:
            topics = await crawler.crawl_hot_topics()
        
        # 保存到数据库
        saved_count = 0
        for topic_data in topics:
            try:
                from sqlalchemy import select
                
                # 检查话题是否已存在
                result = await db.execute(
                    select(Topic).where(
                        (Topic.topic_name == topic_data["topic_name"]) &
                        (Topic.topic_tag == topic_data.get("topic_tag"))
                    )
                )
                existing = result.scalar_one_or_none()
                
                if existing:
                    # 更新趋势数据
                    trend = TopicTrend(
                        topic_id=existing.id,
                        record_date=get_current_datetime().date(),
                        heat_value=topic_data.get("heat_value", 0),
                        note_count=topic_data.get("note_count", 0),
                    )
                    db.add(trend)
                else:
                    # 创建新话题
                    topic = Topic(
                        topic_name=topic_data["topic_name"],
                        topic_tag=topic_data.get("topic_tag"),
                        category=topic_data.get("category", "其他"),
                    )
                    db.add(topic)
                    await db.flush()
                    
                    # 创建趋势数据
                    trend = TopicTrend(
                        topic_id=topic.id,
                        record_date=get_current_datetime().date(),
                        heat_value=topic_data.get("heat_value", 0),
                        note_count=topic_data.get("note_count", 0),
                    )
                    db.add(trend)
                
                saved_count += 1
                
            except Exception as e:
                logger.error(f"保存话题失败: {str(e)}")
                continue
        
        await db.commit()
        
        # 更新爬取日志
        result = await db.execute(
            select(CrawlLog).where(CrawlLog.task_id == task_id)
        )
        crawl_log = result.scalar_one_or_none()
        if crawl_log:
            crawl_log.status = "success"
            crawl_log.end_time = get_current_datetime()
            crawl_log.topics_count = saved_count
            await db.commit()
        
        logger.info(f"爬取任务完成: {task_id}, 保存 {saved_count} 个话题")
        
    except Exception as e:
        logger.error(f"爬取任务失败: {task_id}, 错误: {str(e)}")
        
        # 更新爬取日志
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
    查询爬取状态
    
    查询任务的执行状态和结果
    """
    try:
        from sqlalchemy import select
        
        result = await db.execute(
            select(CrawlLog).where(CrawlLog.task_id == task_id)
        )
        log = result.scalar_one_or_none()
        
        if not log:
            return error_response(404, "任务不存在")
        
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
        return error_response(500, f"查询任务状态失败: {str(e)}")
