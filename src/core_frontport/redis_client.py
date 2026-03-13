import json
import redis.asyncio as redis
from typing import Optional, Any, Callable, Awaitable

from src.config import get_settings

settings = get_settings()


class RedisClient:
    """Redis?""
    
    def __init__(self):
        self._client: Optional[redis.Redis] = None
    
    async def connect(self):
        """Redis"""
        if self._client is None:
            self._client = redis.from_url(
                settings.REDIS_URL,
                password=settings.REDIS_PASSWORD,
                decode_responses=True
            )
    
    async def disconnect(self):
        """"""
        if self._client:
            await self._client.close()
            self._client = None
    
    async def get(self, key: str) -> Optional[str]:
        """?""
        await self.connect()
        return await self._client.get(key)
    
    async def set(self, key: str, value: str, expire: Optional[int] = None):
        """?""
        await self.connect()
        await self._client.set(key, value, ex=expire)
    
    async def get_json(self, key: str) -> Optional[Any]:
        """JSON"""
        data = await self.get(key)
        if data:
            return json.loads(data)
        return None
    
    async def set_json(self, key: str, value: Any, expire: Optional[int] = None):
        """JSON"""
        await self.set(key, json.dumps(value, default=str), expire)
    
    async def delete(self, key: str):
        """?""
        await self.connect()
        await self._client.delete(key)
    
    async def exists(self, key: str) -> bool:
        """"""
        await self.connect()
        return await self._client.exists(key) > 0
    
    async def incr(self, key: str) -> int:
        """"""
        await self.connect()
        return await self._client.incr(key)
    
    async def expire(self, key: str, seconds: int):
        """"""
        await self.connect()
        await self._client.expire(key, seconds)
    
    async def get_or_set(
        self,
        key: str,
        fetch_func: Callable[[], Awaitable[Any]],
        ttl: int = 300
    ) -> Any:
        """?
        
        Args:
            key: ?
            fetch_func: ?
            ttl: ?
            
        Returns:
            ?
        """
        # 
        cached_data = await self.get_json(key)
        if cached_data is not None:
            return cached_data
        
        # 
        data = await fetch_func()
        
        # 
        await self.set_json(key, data, expire=ttl)
        
        return data
    
    async def invalidate_pattern(self, pattern: str):
        """
        
        Args:
            pattern:  "topics:*"
        """
        await self.connect()
        
        # scan_iterkey
        keys_to_delete = []
        async for key in self._client.scan_iter(match=pattern):
            keys_to_delete.append(key)
        
        # 
        if keys_to_delete:
            await self._client.delete(*keys_to_delete)


# Redis?
redis_client = RedisClient()
