import time
from typing import Optional
from fastapi import Request, Depends

from src.core.redis_client import redis_client
from src.core.exceptions import RateLimitError
from src.config import get_settings

settings = get_settings()


class RateLimiter:
    """Redis ZSET"""
    
    def __init__(
        self,
        redis_client,
        key_prefix: str = "rate_limit",
        limit: int = 100,
        window: int = 60
    ):
        """
        
        
        Args:
            redis_client: Redis?
            key_prefix: 
            limit: 
            window: ?
        """
        self.redis = redis_client
        self.key_prefix = key_prefix
        self.limit = limit
        self.window = window
    
    async def check(self, identifier: str) -> bool:
        """?
        
        Args:
            identifier: IDIP?
            
        Returns:
            TrueFalse
        """
        await self.redis.connect()
        
        key = f"{self.key_prefix}:{identifier}"
        now = time.time()
        window_start = now - self.window
        
        # pipeline
        pipe = self.redis._client.pipeline()
        
        # 
        pipe.zremrangebyscore(key, 0, window_start)
        
        # 
        pipe.zadd(key, {str(now): now})
        
        # 
        pipe.zcard(key)
        
        # key?1
        pipe.expire(key, self.window + 1)
        
        results = await pipe.execute()
        current_count = results[2]  # zcard?
        
        return current_count <= self.limit
    
    async def get_remaining(self, identifier: str) -> int:
        """
        
        Args:
            identifier: ?
            
        Returns:
            
        """
        await self.redis.connect()
        
        key = f"{self.key_prefix}:{identifier}"
        now = time.time()
        window_start = now - self.window
        
        # 
        await self.redis._client.zremrangebyscore(key, 0, window_start)
        
        # 
        current_count = await self.redis._client.zcard(key)
        
        return max(0, self.limit - current_count)


# ?
class RateLimitConfig:
    """"""
    GLOBAL = {"key_prefix": "global", "limit": 100, "window": 60}
    LOGIN = {"key_prefix": "login", "limit": 10, "window": 60}
    EXPORT = {"key_prefix": "export", "limit": 5, "window": 60}
    CRAWL = {"key_prefix": "crawl", "limit": 3, "window": 3600}


def create_rate_limiter(config_name: str = "GLOBAL") -> RateLimiter:
    """?
    
    Args:
        config_name: ?GLOBAL/LOGIN/EXPORT/CRAWL
        
    Returns:
        RateLimiter
    """
    config = getattr(RateLimitConfig, config_name, RateLimitConfig.GLOBAL)
    return RateLimiter(redis_client, **config)


def check_rate_limit(
    limiter: RateLimiter,
    get_identifier: callable = None
):
    """?
    
    Args:
        limiter: ?
        get_identifier: requestuser
        
    Returns:
        
    """
    async def dependency(
        request: Request,
        user = None
    ):
        # ?
        if get_identifier:
            identifier = await get_identifier(request, user)
        elif user:
            identifier = str(user.id)
        else:
            identifier = request.client.host if request.client else "unknown"
        
        # ?
        allowed = await limiter.check(identifier)
        if not allowed:
            raise RateLimitError()
        
        return True
    
    return dependency


# ?
async def rate_limit_by_ip(
    request: Request,
    config_name: str = "GLOBAL"
):
    """IP?""
    limiter = create_rate_limiter(config_name)
    identifier = request.client.host if request.client else "unknown"
    
    allowed = await limiter.check(identifier)
    if not allowed:
        raise RateLimitError()
    
    return True


async def rate_limit_by_user(
    user,
    config_name: str = "EXPORT"
):
    """ID?""
    limiter = create_rate_limiter(config_name)
    identifier = str(user.id)
    
    allowed = await limiter.check(identifier)
    if not allowed:
        raise RateLimitError()
    
    return True
