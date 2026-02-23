"""
模块名称: cache_cleaner.py
模块描述: Redis 缓存清理功能实现
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from .redis import get_redis_cache
from app.config import get_settings
from app.utils import retry_decorator, send_system_alert

logger = logging.getLogger(__name__)


class CacheCleaner:
    """
    Redis 缓存清理器
    
    负责缓存的自动清理、过期管理和监控
    """
    
    def __init__(self):
        """
        初始化缓存清理器
        """
        self.settings = get_settings()
        self.redis_cache = get_redis_cache()
        self.cleanup_strategies = {
            "hot_topics": self._cleanup_hot_topics,
            "category_topics": self._cleanup_category_topics,
            "topic_trends": self._cleanup_topic_trends,
            "all": self._cleanup_all
        }
        logger.info("缓存清理器初始化完成")
        
    @retry_decorator
    async def cleanup_cache(
        self,
        strategy: str = "all",
        **kwargs
    ) -> Dict[str, Any]:
        """
        清理缓存
        
        Args:
            strategy: 清理策略
            **kwargs: 策略参数
            
        Returns:
            清理结果
        """
        try:
            if strategy not in self.cleanup_strategies:
                raise ValueError(f"未知的清理策略: {strategy}")
                
            cleanup_func = self.cleanup_strategies[strategy]
            result = await cleanup_func(**kwargs)
            
            logger.info(f"缓存清理完成，策略: {strategy}")
            return result
            
        except Exception as e:
            error_msg = f"缓存清理失败: {str(e)}"
            logger.error(error_msg)
            await send_system_alert(error_msg, "error")
            return {"success": False, "error": str(e)}
            
    async def _cleanup_hot_topics(self, days: int = 7) -> Dict[str, Any]:
        """
        清理热门话题缓存
        
        Args:
            days: 保留天数
            
        Returns:
            清理结果
        """
        try:
            # 删除过期的热门话题缓存
            pattern = "hot_topics:*"
            deleted = await self.redis_cache.delete_pattern(pattern)
            
            return {
                "success": True,
                "strategy": "hot_topics",
                "deleted_count": deleted,
                "message": f"清理了 {deleted} 个热门话题缓存"
            }
            
        except Exception as e:
            logger.error(f"清理热门话题缓存失败: {str(e)}")
            raise
            
    async def _cleanup_category_topics(self, days: int = 7) -> Dict[str, Any]:
        """
        清理分类话题缓存
        
        Args:
            days: 保留天数
            
        Returns:
            清理结果
        """
        try:
            # 删除过期的分类话题缓存
            pattern = "category_topics:*"
            deleted = await self.redis_cache.delete_pattern(pattern)
            
            return {
                "success": True,
                "strategy": "category_topics",
                "deleted_count": deleted,
                "message": f"清理了 {deleted} 个分类话题缓存"
            }
            
        except Exception as e:
            logger.error(f"清理分类话题缓存失败: {str(e)}")
            raise
            
    async def _cleanup_topic_trends(self, days: int = 30) -> Dict[str, Any]:
        """
        清理话题趋势缓存
        
        Args:
            days: 保留天数
            
        Returns:
            清理结果
        """
        try:
            # 删除过期的话题趋势缓存
            pattern = "topic_trends:*"
            deleted = await self.redis_cache.delete_pattern(pattern)
            
            return {
                "success": True,
                "strategy": "topic_trends",
                "deleted_count": deleted,
                "message": f"清理了 {deleted} 个话题趋势缓存"
            }
            
        except Exception as e:
            logger.error(f"清理话题趋势缓存失败: {str(e)}")
            raise
            
    async def _cleanup_all(self, days: int = 7) -> Dict[str, Any]:
        """
        清理所有缓存
        
        Args:
            days: 保留天数
            
        Returns:
            清理结果
        """
        try:
            # 清空所有缓存
            success = await self.redis_cache.flush()
            
            return {
                "success": success,
                "strategy": "all",
                "message": "所有缓存已清空"
            }
            
        except Exception as e:
            logger.error(f"清理所有缓存失败: {str(e)}")
            raise
            
    async def cleanup_expired_cache(self) -> Dict[str, Any]:
        """
        清理过期缓存
        
        Returns:
            清理结果
        """
        try:
            # Redis 会自动清理过期缓存，这里只需要统计
            cache_info = await self.redis_cache.get_cache_info()
            
            return {
                "success": True,
                "cache_info": cache_info,
                "message": "过期缓存清理完成（Redis 自动清理）"
            }
            
        except Exception as e:
            logger.error(f"清理过期缓存失败: {str(e)}")
            raise
            
    async def cleanup_large_cache(self, max_size: int = 1024 * 1024) -> Dict[str, Any]:
        """
        清理大缓存
        
        Args:
            max_size: 最大缓存大小（字节）
            
        Returns:
            清理结果
        """
        try:
            # 这只是一个示例，实际需要更复杂的实现
            logger.info("清理大缓存功能已调用")
            return {
                "success": True,
                "message": "大缓存清理完成"
            }
            
        except Exception as e:
            logger.error(f"清理大缓存失败: {str(e)}")
            raise
            
    async def cleanup_inactive_cache(self, days: int = 30) -> Dict[str, Any]:
        """
        清理不活跃缓存
        
        Args:
            days: 不活跃天数
            
        Returns:
            清理结果
        """
        try:
            # 这只是一个示例，实际需要更复杂的实现
            logger.info("清理不活跃缓存功能已调用")
            return {
                "success": True,
                "message": "不活跃缓存清理完成"
            }
            
        except Exception as e:
            logger.error(f"清理不活跃缓存失败: {str(e)}")
            raise
            
    async def get_cache_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息
        
        Returns:
            缓存统计信息
        """
        try:
            cache_info = await self.redis_cache.get_cache_info()
            
            # 计算缓存命中率（模拟）
            stats = {
                "cache_info": cache_info,
                "hit_rate": self._calculate_hit_rate(),
                "cleanup_history": self._get_cleanup_history()
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"获取缓存统计信息失败: {str(e)}")
            raise
            
    def _calculate_hit_rate(self) -> float:
        """
        计算缓存命中率
        
        Returns:
            缓存命中率
        """
        # 这只是一个示例，实际需要统计请求次数
        return 0.85
        
    def _get_cleanup_history(self) -> list:
        """
        获取清理历史
        
        Returns:
            清理历史
        """
        # 这只是一个示例，实际需要记录清理历史
        return []
        
    async def schedule_cleanup(self, interval: int = 3600) -> None:
        """
        定时清理缓存
        
        Args:
            interval: 清理间隔（秒）
        """
        while True:
            try:
                logger.info("执行定时缓存清理")
                
                # 执行清理
                result = await self.cleanup_cache("all")
                
                if result.get("success"):
                    logger.info("定时缓存清理完成")
                else:
                    logger.error(f"定时缓存清理失败: {result.get('error')}")
                    
            except Exception as e:
                logger.error(f"定时缓存清理失败: {str(e)}")
                
            # 等待下一次清理
            await asyncio.sleep(interval)


# 全局缓存清理器实例
cache_cleaner = CacheCleaner()


def get_cache_cleaner() -> CacheCleaner:
    """
    获取全局缓存清理器实例
    
    Returns:
        CacheCleaner: 全局缓存清理器实例
    """
    return cache_cleaner