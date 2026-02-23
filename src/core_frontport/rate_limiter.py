import time
from typing import Optional
from fastapi import Request, Depends

from app.core.redis_client import redis_client
from app.core.exceptions import RateLimitError
from app.config import get_settings

settings = get_settings()


class RateLimiter:
    """基于Redis ZSET的滑动窗口限流器"""
    
    def __init__(
        self,
        redis_client,
        key_prefix: str = "rate_limit",
        limit: int = 100,
        window: int = 60
    ):
        """
        初始化限流器
        
        Args:
            redis_client: Redis客户端
            key_prefix: 键前缀
            limit: 窗口内最大请求数
            window: 窗口大小（秒）
        """
        self.redis = redis_client
        self.key_prefix = key_prefix
        self.limit = limit
        self.window = window
    
    async def check(self, identifier: str) -> bool:
        """检查是否允许请求
        
        Args:
            identifier: 标识符（如用户ID或IP地址）
            
        Returns:
            True表示允许，False表示限流
        """
        await self.redis.connect()
        
        key = f"{self.key_prefix}:{identifier}"
        now = time.time()
        window_start = now - self.window
        
        # 使用pipeline批量操作
        pipe = self.redis._client.pipeline()
        
        # 删除窗口外的记录
        pipe.zremrangebyscore(key, 0, window_start)
        
        # 添加当前请求记录
        pipe.zadd(key, {str(now): now})
        
        # 统计窗口内请求数
        pipe.zcard(key)
        
        # 设置key过期时间（窗口大小+1秒缓冲）
        pipe.expire(key, self.window + 1)
        
        results = await pipe.execute()
        current_count = results[2]  # zcard的结果
        
        return current_count <= self.limit
    
    async def get_remaining(self, identifier: str) -> int:
        """获取剩余请求次数
        
        Args:
            identifier: 标识符
            
        Returns:
            剩余请求次数
        """
        await self.redis.connect()
        
        key = f"{self.key_prefix}:{identifier}"
        now = time.time()
        window_start = now - self.window
        
        # 删除窗口外的记录
        await self.redis._client.zremrangebyscore(key, 0, window_start)
        
        # 统计窗口内请求数
        current_count = await self.redis._client.zcard(key)
        
        return max(0, self.limit - current_count)


# 预定义的限流器配置
class RateLimitConfig:
    """限流配置"""
    GLOBAL = {"key_prefix": "global", "limit": 100, "window": 60}
    LOGIN = {"key_prefix": "login", "limit": 10, "window": 60}
    EXPORT = {"key_prefix": "export", "limit": 5, "window": 60}
    CRAWL = {"key_prefix": "crawl", "limit": 3, "window": 3600}


def create_rate_limiter(config_name: str = "GLOBAL") -> RateLimiter:
    """创建限流器
    
    Args:
        config_name: 配置名称，可选 GLOBAL/LOGIN/EXPORT/CRAWL
        
    Returns:
        RateLimiter实例
    """
    config = getattr(RateLimitConfig, config_name, RateLimitConfig.GLOBAL)
    return RateLimiter(redis_client, **config)


def check_rate_limit(
    limiter: RateLimiter,
    get_identifier: callable = None
):
    """限流检查依赖工厂
    
    Args:
        limiter: 限流器实例
        get_identifier: 获取标识符的函数，接收request和user参数
        
    Returns:
        依赖函数
    """
    async def dependency(
        request: Request,
        user = None
    ):
        # 获取标识符
        if get_identifier:
            identifier = await get_identifier(request, user)
        elif user:
            identifier = str(user.id)
        else:
            identifier = request.client.host if request.client else "unknown"
        
        # 检查限流
        allowed = await limiter.check(identifier)
        if not allowed:
            raise RateLimitError()
        
        return True
    
    return dependency


# 便捷的限流依赖
async def rate_limit_by_ip(
    request: Request,
    config_name: str = "GLOBAL"
):
    """基于IP的限流"""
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
    """基于用户ID的限流"""
    limiter = create_rate_limiter(config_name)
    identifier = str(user.id)
    
    allowed = await limiter.check(identifier)
    if not allowed:
        raise RateLimitError()
    
    return True
