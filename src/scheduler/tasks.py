"""
模块名称: tasks.py
模块描述: 定时任务定义
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Optional

from app.crawler import XHSCrawler
from app.database import get_db_session, Topic, TopicTrend, CrawlLog
from app.utils import get_current_datetime, retry_decorator, send_task_alert
from app.cache import get_cache_cleaner

logger = logging.getLogger(__name__)


@retry_decorator
async def crawl_hot_topics_task():
    """
    爬取热门话题定时任务
    """
    logger.info("开始执行爬取热门话题定时任务")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 爬取热门话题
        topics = await crawler.crawl_hot_topics()
        logger.info(f"爬取到 {len(topics)} 个热门话题")
        
        # 保存到数据库
        async for session in get_db_session():
            for topic in topics:
                # 检查话题是否已存在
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
            logger.info("热门话题已保存到数据库")
            
    except Exception as e:
        error_msg = f"执行爬取热门话题定时任务失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("crawl_hot_topics_task", error_msg)
        raise


@retry_decorator
async def crawl_category_topics_task(category: str = "美妆护肤"):
    """
    爬取分类话题定时任务
    
    Args:
        category: 分类名称
    """
    logger.info(f"开始执行爬取分类话题定时任务: {category}")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 爬取分类话题
        topics = await crawler.crawl_category_topics(category)
        logger.info(f"爬取到 {len(topics)} 个 {category} 话题")
        
        # 保存到数据库
        async for session in get_db_session():
            for topic in topics:
                # 检查话题是否已存在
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
            logger.info(f"{category} 话题已保存到数据库")
            
    except Exception as e:
        error_msg = f"执行爬取分类话题定时任务失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("crawl_category_topics_task", error_msg)
        raise


@retry_decorator
async def crawl_all_categories_task():
    """
    爬取所有分类话题定时任务
    """
    logger.info("开始执行爬取所有分类话题定时任务")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 爬取所有分类话题
        topics = await crawler.crawl_all_categories()
        logger.info(f"爬取到 {len(topics)} 个话题")
        
        # 保存到数据库
        async for session in get_db_session():
            for topic in topics:
                # 检查话题是否已存在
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
            logger.info("所有分类话题已保存到数据库")
            
    except Exception as e:
        error_msg = f"执行爬取所有分类话题定时任务失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("crawl_all_categories_task", error_msg)
        raise


@retry_decorator
async def update_topic_trends_task():
    """
    更新话题趋势定时任务
    """
    logger.info("开始执行更新话题趋势定时任务")
    
    try:
        # 创建爬虫实例
        crawler = XHSCrawler()
        
        # 获取所有话题
        async for session in get_db_session():
            topics = await session.execute("SELECT * FROM topics")
            for topic in topics:
                # 爬取话题趋势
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
            logger.info("话题趋势数据已更新")
            
    except Exception as e:
        error_msg = f"执行更新话题趋势定时任务失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("update_topic_trends_task", error_msg)
        raise


@retry_decorator
async def clean_old_data_task(days: int = 30):
    """
    清理旧数据定时任务
    
    Args:
        days: 保留天数
    """
    logger.info(f"开始执行清理旧数据定时任务，保留 {days} 天内的数据")
    
    try:
        # 计算过期日期
        from datetime import datetime, timedelta
        expire_date = datetime.now() - timedelta(days=days)
        
        # 清理旧数据
        async for session in get_db_session():
            # 清理旧的爬取日志
            await session.execute(
                "DELETE FROM crawl_logs WHERE created_at < :expire_date",
                {"expire_date": expire_date}
            )
            
            # 清理旧的趋势数据
            await session.execute(
                "DELETE FROM topic_trends WHERE record_date < :expire_date",
                {"expire_date": expire_date}
            )
            
            await session.commit()
            logger.info(f"旧数据清理完成，删除 {days} 天前的数据")
            
    except Exception as e:
        error_msg = f"执行清理旧数据定时任务失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("clean_old_data_task", error_msg)
        raise


@retry_decorator
async def clean_cache_task(strategy: str = "all"):
    """
    清理缓存定时任务
    
    Args:
        strategy: 清理策略
    """
    logger.info(f"开始执行清理缓存定时任务，策略: {strategy}")
    
    try:
        # 获取缓存清理器
        cache_cleaner = get_cache_cleaner()
        
        # 清理缓存
        result = await cache_cleaner.cleanup_cache(strategy)
        
        if result.get("success"):
            logger.info(f"缓存清理完成: {result.get('message')}")
        else:
            logger.error(f"缓存清理失败: {result.get('error')}")
            
    except Exception as e:
        error_msg = f"执行清理缓存定时任务失败: {str(e)}"
        logger.error(error_msg)
        await send_task_alert("clean_cache_task", error_msg)
        raise