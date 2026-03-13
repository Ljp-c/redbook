"""
模块名称: utils.py
模块描述: 数据库工具函数
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from src.database import get_db_session, Topic, TopicTrend, CrawlLog
from src.utils import get_current_datetime, retry_decorator

logger = logging.getLogger(__name__)


@retry_decorator
async def save_topic(data: Dict[str, Any]) -> Optional[Topic]:
    """
    保存话题
    
    Args:
        data: 话题数据
        
    Returns:
        话题对象
    """
    try:
        async for session in get_db_session():
            # 检查是否存在
            existing_topic = await session.get(Topic, data.get("topic_id"))
            
            if existing_topic:
                # 更新
                existing_topic.topic_name = data.get("topic_name")
                existing_topic.topic_tag = data.get("topic_tag")
                existing_topic.category = data.get("category")
                existing_topic.heat_value = data.get("heat_value")
                existing_topic.note_count = data.get("note_count")
                existing_topic.updated_at = get_current_datetime()
                
                await session.commit()
                return existing_topic
            else:
                # 创建新话题
                topic = Topic(
                    topic_id=data.get("topic_id"),
                    topic_name=data.get("topic_name"),
                    topic_tag=data.get("topic_tag"),
                    category=data.get("category"),
                    heat_value=data.get("heat_value"),
                    note_count=data.get("note_count")
                )
                
                session.add(topic)
                await session.commit()
                return topic
                
    except Exception as e:
        logger.error(f"保存话题失败: {str(e)}")
        return None


@retry_decorator
async def save_topic_trend(data: Dict[str, Any]) -> Optional[TopicTrend]:
    """
    保存话题趋势
    
    Args:
        data: 趋势数据
        
    Returns:
        趋势对象
    """
    try:
        async for session in get_db_session():
            # 创建趋势记录
            trend = TopicTrend(
                topic_id=data.get("topic_id"),
                record_date=data.get("record_date"),
                heat_value=data.get("heat_value"),
                note_count=data.get("note_count")
            )
            
            session.add(trend)
            await session.commit()
            return trend
            
    except Exception as e:
        logger.error(f"保存话题趋势失败: {str(e)}")
        return None


@retry_decorator
async def save_crawl_log(data: Dict[str, Any]) -> Optional[CrawlLog]:
    """
    保存爬取日志
    
    Args:
        data: 日志数据
        
    Returns:
        日志对象
    """
    try:
        async for session in get_db_session():
            # 创建日志记录
            log = CrawlLog(
                task_name=data.get("task_name"),
                task_id=data.get("task_id"),
                status=data.get("status"),
                error_message=data.get("error_message")
            )
            
            session.add(log)
            await session.commit()
            return log
            
    except Exception as e:
        logger.error(f"保存爬取日志失败: {str(e)}")
        return None


@retry_decorator
async def get_topic_by_id(topic_id: str) -> Optional[Topic]:
    """
    根据 ID 获取话题
    
    Args:
        topic_id: 话题 ID
        
    Returns:
        话题对象
    """
    try:
        async for session in get_db_session():
            return await session.get(Topic, topic_id)
            
    except Exception as e:
        logger.error(f"获取话题失败: {str(e)}")
        return None


@retry_decorator
async def get_all_topics() -> list:
    """
    获取所有话题
    
    Returns:
        话题列表
    """
    try:
        async for session in get_db_session():
            result = await session.execute("SELECT * FROM topics")
            return result.fetchall()
            
    except Exception as e:
        logger.error(f"获取所有话题失败: {str(e)}")
        return []


@retry_decorator
async def get_topics_by_category(category: str) -> list:
    """
    按分类获取话题
    
    Args:
        category: 分类名
        
    Returns:
        话题列表
    """
    try:
        async for session in get_db_session():
            result = await session.execute(
                "SELECT * FROM topics WHERE category = :category",
                {"category": category}
            )
            return result.fetchall()
            
    except Exception as e:
        logger.error(f"按分类获取话题失败: {str(e)}")
        return []


@retry_decorator
async def get_topic_trends(topic_id: str, days: int = 7) -> list:
    """
    获取话题趋势
    
    Args:
        topic_id: 话题 ID
        days: 天数
        
    Returns:
        趋势列表
    """
    try:
        async for session in get_db_session():
            result = await session.execute(
                "SELECT * FROM topic_trends WHERE topic_id = :topic_id AND record_date >= :start_date",
                {
                    "topic_id": topic_id,
                    "start_date": get_current_datetime() - timedelta(days=days)
                }
            )
            return result.fetchall()
            
    except Exception as e:
        logger.error(f"获取话题趋势失败: {str(e)}")
        return []


@retry_decorator
async def get_crawl_logs(task_name: Optional[str] = None, limit: int = 100) -> list:
    """
    获取爬取日志
    
    Args:
        task_name: 任务名
        limit: 限制数量
        
    Returns:
        日志列表
    """
    try:
        async for session in get_db_session():
            if task_name:
                result = await session.execute(
                    "SELECT * FROM crawl_logs WHERE task_name = :task_name ORDER BY created_at DESC LIMIT :limit",
                    {"task_name": task_name, "limit": limit}
                )
            else:
                result = await session.execute(
                    "SELECT * FROM crawl_logs ORDER BY created_at DESC LIMIT :limit",
                    {"limit": limit}
                )
            return result.fetchall()
                
    except Exception as e:
        logger.error(f"获取爬取日志失败: {str(e)}")
        return []


@retry_decorator
async def delete_topic(topic_id: str) -> bool:
    """
    删除话题
    
    Args:
        topic_id: 话题 ID
        
    Returns:
        是否成功
    """
    try:
        async for session in get_db_session():
            topic = await session.get(Topic, topic_id)
            
            if topic:
                await session.delete(topic)
                await session.commit()
                return True
            else:
                return False
                
    except Exception as e:
        logger.error(f"删除话题失败: {str(e)}")
        return False


@retry_decorator
async def delete_topic_trends(topic_id: str) -> bool:
    """
    删除话题趋势
    
    Args:
        topic_id: 话题 ID
        
    Returns:
        是否成功
    """
    try:
        async for session in get_db_session():
            trends = await session.execute(
                "SELECT * FROM topic_trends WHERE topic_id = :topic_id",
                {"topic_id": topic_id}
            )
            
            for trend in trends:
                await session.delete(trend)
                
            await session.commit()
            return True
            
    except Exception as e:
        logger.error(f"删除话题趋势失败: {str(e)}")
        return False


@retry_decorator
async def delete_old_logs(days: int = 30) -> int:
    """
    删除旧日志
    
    Args:
        days: 保留天数
        
    Returns:
        删除数量
    """
    try:
        async for session in get_db_session():
            result = await session.execute(
                "DELETE FROM crawl_logs WHERE created_at < :start_date",
                {
                    "start_date": get_current_datetime() - timedelta(days=days)
                }
            )
            
            await session.commit()
            return result.rowcount
            
    except Exception as e:
        logger.error(f"删除旧日志失败: {str(e)}")
        return 0


@retry_decorator
async def get_database_stats() -> Dict[str, Any]:
    """
    获取数据库统计
    
    Returns:
        统计数据
    """
    try:
        async for session in get_db_session():
            # 话题数
            topic_count = await session.execute("SELECT COUNT(*) FROM topics")
            
            # 趋势数
            trend_count = await session.execute("SELECT COUNT(*) FROM topic_trends")
            
            # 日志数
            log_count = await session.execute("SELECT COUNT(*) FROM crawl_logs")
            
            # 用户数
            user_count = await session.execute("SELECT COUNT(*) FROM users")
            
            return {
                "topic_count": topic_count.scalar(),
                "trend_count": trend_count.scalar(),
                "log_count": log_count.scalar(),
                "user_count": user_count.scalar()
            }
            
    except Exception as e:
        logger.error(f"获取数据库统计失败: {str(e)}")
        return {}


@retry_decorator
async def check_database_health() -> Dict[str, Any]:
    """
    检查数据库健康状态
    
    Returns:
        健康状态
    """
    try:
        async for session in get_db_session():
            # 执行简单查询
            await session.execute("SELECT 1")
            
            # 获取统计
            stats = await get_database_stats()
            
            return {
                "status": "healthy",
                "stats": stats,
                "timestamp": get_current_datetime().isoformat()
            }
            
    except Exception as e:
        logger.error(f"检查数据库健康状态失败: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": get_current_datetime().isoformat()
        }
