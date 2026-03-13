"""
模块名称: tasks.py
模块描述: 定时任务
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Optional

from src.crawler import XHSCrawler
from src.database import get_db_session, Topic, TopicTrend, CrawlLog
from src.utils import get_current_datetime, retry_decorator, send_task_alert

logger = logging.getLogger(__name__)


@retry_decorator
async def crawl_hot_topics_task():
    """
    爬取热门话题任务
    """
    logger.info("开始爬取热门话题")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 爬取热门话题
        topics = await crawler.crawl_hot_topics()
        logger.info(f"爬取到 {len(topics)} 个热门话题")
        
        # 保存到数据库
        async for session in get_db_session():
            for topic in topics:
                # 检查是否存在
                existing_topic = await session.get(Topic, topic.get("topic_id"))
                if not existing_topic:
                    # 创建新话题
                    new_topic = Topic(
                        topic_name=topic.get("topic_name"),
                        topic_tag=topic.get("topic_tag"),
                        category=topic.get("category"),
                        heat_value=topic.get("heat_value"),
                        note_count=topic.get("note_count"),
                        created_at=get_current_datetime(),
                        updated_at=get_current_datetime()
                    )
                    session.add(new_topic)
                    
            await session.commit()
            logger.info("热门话题保存完成")
            
    except Exception as e:
        error_msg = f"爬取热门话题失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("crawl_hot_topics_task", error_msg)
        raise


@retry_decorator
async def crawl_category_topics_task(category: str = ""):
    """
    爬取分类话题任务
    
    Args:
        category: 分类名
    """
    logger.info(f"开始爬取分类: {category}")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 爬取分类话题
        topics = await crawler.crawl_category_topics(category)
        logger.info(f"爬取到 {len(topics)} 个 {category} 分类话题")
        
        # 保存到数据库
        async for session in get_db_session():
            for topic in topics:
                # 检查是否存在
                existing_topic = await session.get(Topic, topic.get("topic_id"))
                if not existing_topic:
                    # 创建新话题
                    new_topic = Topic(
                        topic_name=topic.get("topic_name"),
                        topic_tag=topic.get("topic_tag"),
                        category=topic.get("category"),
                        heat_value=topic.get("heat_value"),
                        note_count=topic.get("note_count"),
                        created_at=get_current_datetime(),
                        updated_at=get_current_datetime()
                    )
                    session.add(new_topic)
                    
            await session.commit()
            logger.info(f"{category} 分类话题保存完成")
            
    except Exception as e:
        error_msg = f"爬取分类话题失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("crawl_category_topics_task", error_msg)
        raise


@retry_decorator
async def crawl_all_categories_task():
    """
    爬取全部分类话题任务
    """
    logger.info("开始爬取全部分类")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 爬取全部分类
        topics = await crawler.crawl_all_categories()
        logger.info(f"爬取到 {len(topics)} 个话题")
        
        # 保存到数据库
        async for session in get_db_session():
            for topic in topics:
                # 检查是否存在
                existing_topic = await session.get(Topic, topic.get("topic_id"))
                if not existing_topic:
                    # 创建新话题
                    new_topic = Topic(
                        topic_name=topic.get("topic_name"),
                        topic_tag=topic.get("topic_tag"),
                        category=topic.get("category"),
                        heat_value=topic.get("heat_value"),
                        note_count=topic.get("note_count"),
                        created_at=get_current_datetime(),
                        updated_at=get_current_datetime()
                    )
                    session.add(new_topic)
                    
            await session.commit()
            logger.info("全部分类话题保存完成")
            
    except Exception as e:
        error_msg = f"爬取全部分类失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("crawl_all_categories_task", error_msg)
        raise


@retry_decorator
async def update_topic_trends_task():
    """
    更新话题趋势任务
    """
    logger.info("开始更新话题趋势")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 获取所有话题并更新趋势
        async for session in get_db_session():
            topics = await session.execute("SELECT * FROM topics")
            for topic in topics:
                # 获取趋势数据
                trends = await crawler.crawl_topic_trends(topic.topic_name)
                
                # 保存趋势数据
                for trend in trends:
                    new_trend = TopicTrend(
                        topic_id=topic.id,
                        record_date=trend.get("record_date"),
                        heat_value=trend.get("heat_value"),
                        note_count=trend.get("note_count"),
                        created_at=get_current_datetime()
                    )
                    session.add(new_trend)
                    
            await session.commit()
            logger.info("话题趋势更新完成")
            
    except Exception as e:
        error_msg = f"更新话题趋势失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("update_topic_trends_task", error_msg)
        raise


@retry_decorator
async def clean_old_data_task(days: int = 30):
    """
    清理旧数据任务
    
    Args:
        days: 保留天数
    """
    logger.info(f"开始清理 {days} 天前的数据")
    
    try:
        # 计算过期日期
        from datetime import datetime, timedelta
        expire_date = datetime.now() - timedelta(days=days)
        
        # 删除旧数据
        async for session in get_db_session():
            # 删除旧日志
            await session.execute(
                "DELETE FROM crawl_logs WHERE created_at < :expire_date",
                {"expire_date": expire_date}
            )
            
            # 删除旧趋势数据
            await session.execute(
                "DELETE FROM topic_trends WHERE record_date < :expire_date",
                {"expire_date": expire_date}
            )
            
            await session.commit()
            logger.info(f"清理 {days} 天前的数据完成")
            
    except Exception as e:
        error_msg = f"清理旧数据失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("clean_old_data_task", error_msg)
        raise


@retry_decorator
async def clean_cache_task(strategy: str = "all"):
    """
    清理缓存任务
    
    Args:
        strategy: 清理策略
    """
    logger.info(f"开始清理缓存: {strategy}")
    
    try:
        # 获取缓存清理器
        from src.cache import get_cache_cleaner
        cache_cleaner = get_cache_cleaner()
        
        # 执行清理
        result = await cache_cleaner.cleanup_cache(strategy)
        
        if result.get("success"):
            logger.info(f"缓存清理完成: {result.get('message')}")
        else:
            logger.error(f"缓存清理失败: {result.get('error')}")
            
    except Exception as e:
        error_msg = f"清理缓存失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("clean_cache_task", error_msg)
        raise
