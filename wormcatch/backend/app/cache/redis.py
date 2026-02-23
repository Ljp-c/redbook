"""
模块名称: redis.py
模块描述: Redis 缓存管理模块
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import json
from typing import Any, Dict, Optional, List, Union
from datetime import datetime, timedelta

import redis.asyncio as redis

from app.config import get_settings

logger = logging.getLogger(__name__)


class RedisCache:
    """
    Redis 缓存管理类
    
    提供缓存的增删改查、过期管理、清理等功能
    """
    
    def __init__(self):
        """
        初始化 Redis 缓存
        """
        self.settings = get_settings()
        self.redis_client = redis.from_url(self.settings.REDIS_URL)
        logger.info("Redis 缓存管理器初始化完成")
        
    async def get(self, key: str) -> Optional[Any]:
        """
        获取缓存
        
        Args:
            key: 缓存键
            
        Returns:
            缓存值，如果不存在返回 None
        """
        try:
            value = await self.redis_client.get(key)
            if value is None:
                return None
                
            # 尝试解析 JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
                
        except Exception as e:
            logger.error(f"获取缓存失败: {str(e)}")
            return None
            
    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
        expire_at: Optional[datetime] = None
    ) -> bool:
        """
        设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
            expire: 过期时间（秒）
            expire_at: 过期时间（datetime 对象）
            
        Returns:
            设置成功返回 True，失败返回 False
        """
        try:
            # 序列化值
            if isinstance(value, (dict, list, tuple, set)):
                value = json.dumps(value)
            elif isinstance(value, (int, float, bool)):
                value = str(value)
                
            # 设置过期时间
            if expire_at:
                delta = expire_at - datetime.now()
                expire = int(delta.total_seconds())
                if expire <= 0:
                    logger.warning("过期时间已过，不设置缓存")
                    return False
                    
            if expire:
                await self.redis_client.setex(key, expire, value)
            else:
                await self.redis_client.set(key, value)
                
            logger.debug(f"缓存设置成功: {key}")
            return True
            
        except Exception as e:
            logger.error(f"设置缓存失败: {str(e)}")
            return False
            
    async def delete(self, key: str) -> bool:
        """
        删除缓存
        
        Args:
            key: 缓存键
            
        Returns:
            删除成功返回 True，失败返回 False
        """
        try:
            result = await self.redis_client.delete(key)
            logger.debug(f"缓存删除成功: {key}")
            return result > 0
            
        except Exception as e:
            logger.error(f"删除缓存失败: {str(e)}")
            return False
            
    async def exists(self, key: str) -> bool:
        """
        检查缓存是否存在
        
        Args:
            key: 缓存键
            
        Returns:
            存在返回 True，不存在返回 False
        """
        try:
            result = await self.redis_client.exists(key)
            return result > 0
            
        except Exception as e:
            logger.error(f"检查缓存存在失败: {str(e)}")
            return False
            
    async def keys(self, pattern: str = "*") -> List[str]:
        """
        获取匹配模式的缓存键
        
        Args:
            pattern: 匹配模式
            
        Returns:
            匹配的缓存键列表
        """
        try:
            return await self.redis_client.keys(pattern)
            
        except Exception as e:
            logger.error(f"获取缓存键失败: {str(e)}")
            return []
            
    async def flush(self) -> bool:
        """
        清空所有缓存
        
        Returns:
            清空成功返回 True，失败返回 False
        """
        try:
            await self.redis_client.flushdb()
            logger.info("所有缓存已清空")
            return True
            
        except Exception as e:
            logger.error(f"清空缓存失败: {str(e)}")
            return False
            
    async def delete_pattern(self, pattern: str) -> int:
        """
        删除匹配模式的缓存
        
        Args:
            pattern: 匹配模式
            
        Returns:
            删除的缓存数量
        """
        try:
            keys = await self.redis_client.keys(pattern)
            if not keys:
                return 0
                
            result = await self.redis_client.delete(*keys)
            logger.info(f"删除匹配 {pattern} 的缓存，共删除 {result} 个")
            return result
            
        except Exception as e:
            logger.error(f"删除匹配缓存失败: {str(e)}")
            return 0
            
    async def get_expire(self, key: str) -> Optional[int]:
        """
        获取缓存过期时间
        
        Args:
            key: 缓存键
            
        Returns:
            过期时间（秒），如果不存在或已过期返回 None
        """
        try:
            expire = await self.redis_client.ttl(key)
            if expire == -1:
                return None  # 永不过期
            elif expire == -2:
                return None  # 不存在
            else:
                return expire
                
        except Exception as e:
            logger.error(f"获取缓存过期时间失败: {str(e)}")
            return None
            
    async def set_expire(self, key: str, expire: int) -> bool:
        """
        设置缓存过期时间
        
        Args:
            key: 缓存键
            expire: 过期时间（秒）
            
        Returns:
            设置成功返回 True，失败返回 False
        """
        try:
            result = await self.redis_client.expire(key, expire)
            return result
            
        except Exception as e:
            logger.error(f"设置缓存过期时间失败: {str(e)}")
            return False
            
    async def get_cache_info(self) -> Dict[str, Any]:
        """
        获取缓存信息
        
        Returns:
            缓存信息字典
        """
        try:
            info = await self.redis_client.info()
            return {
                "used_memory": info.get("used_memory_human", "N/A"),
                "used_memory_peak": info.get("used_memory_peak_human", "N/A"),
                "keys_count": info.get("db0", {}).get("keys", 0),
                "expired_keys": info.get("expired_keys", 0),
                "evicted_keys": info.get("evicted_keys", 0)
            }
            
        except Exception as e:
            logger.error(f"获取缓存信息失败: {str(e)}")
            return {}


# 全局 Redis 缓存实例
redis_cache = RedisCache()


def get_redis_cache() -> RedisCache:
    """
    获取全局 Redis 缓存实例
    
    Returns:
        RedisCache: 全局 Redis 缓存实例
    """
    return redis_cache