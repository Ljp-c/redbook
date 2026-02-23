import json
import redis.asyncio as redis
from typing import Optional, Any, Callable, Awaitable

from app.config import get_settings

settings = get_settings()


class RedisClient:
    """Redis客户端封装"""
    
    def __init__(self):
        self._client: Optional[redis.Redis] = None
    
    async def connect(self):
        """连接Redis"""
        if self._client is None:
            self._client = redis.from_url(
                settings.REDIS_URL,
                password=settings.REDIS_PASSWORD,
                decode_responses=True
            )
    
    async def disconnect(self):
        """断开连接"""
        if self._client:
            await self._client.close()
            self._client = None
    
    async def get(self, key: str) -> Optional[str]:
        """获取字符串值"""
        await self.connect()
        return await self._client.get(key)
    
    async def set(self, key: str, value: str, expire: Optional[int] = None):
        """设置字符串值"""
        await self.connect()
        await self._client.set(key, value, ex=expire)
    
    async def get_json(self, key: str) -> Optional[Any]:
        """获取JSON数据"""
        data = await self.get(key)
        if data:
            return json.loads(data)
        return None
    
    async def set_json(self, key: str, value: Any, expire: Optional[int] = None):
        """设置JSON数据"""
        await self.set(key, json.dumps(value, default=str), expire)
    
    async def delete(self, key: str):
        """删除键"""
        await self.connect()
        await self._client.delete(key)
    
    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        await self.connect()
        return await self._client.exists(key) > 0
    
    async def incr(self, key: str) -> int:
        """原子递增"""
        await self.connect()
        return await self._client.incr(key)
    
    async def expire(self, key: str, seconds: int):
        """设置过期时间"""
        await self.connect()
        await self._client.expire(key, seconds)
    
    async def get_or_set(
        self,
        key: str,
        fetch_func: Callable[[], Awaitable[Any]],
        ttl: int = 300
    ) -> Any:
        """获取或设置缓存
        
        Args:
            key: 缓存键
            fetch_func: 获取数据的异步函数
            ttl: 过期时间（秒）
            
        Returns:
            缓存数据或新获取的数据
        """
        # 尝试获取缓存
        cached_data = await self.get_json(key)
        if cached_data is not None:
            return cached_data
        
        # 缓存不存在，获取数据
        data = await fetch_func()
        
        # 写入缓存
        await self.set_json(key, data, expire=ttl)
        
        return data
    
    async def invalidate_pattern(self, pattern: str):
        """批量删除匹配模式的键
        
        Args:
            pattern: 匹配模式，如 "topics:*"
        """
        await self.connect()
        
        # 使用scan_iter遍历匹配的key
        keys_to_delete = []
        async for key in self._client.scan_iter(match=pattern):
            keys_to_delete.append(key)
        
        # 批量删除
        if keys_to_delete:
            await self._client.delete(*keys_to_delete)


# 全局Redis客户端实例
redis_client = RedisClient()
