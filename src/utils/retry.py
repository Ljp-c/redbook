"""
模块名称: retry.py
模块描述: 重试装饰器
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import functools
from typing import Callable, Any, Optional, Tuple, Type
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class RetryException(Exception):
    """
    重试异常
    """
    pass


class Retry:
    """
    重试装饰器类
    """
    
    def __init__(
        self,
        max_retries: int = 3,
        retry_delay: float = 2.0,
        exponential_backoff: bool = True,
        retry_on: Optional[Tuple[Type[Exception], ...]] = None,
        max_delay: Optional[float] = None
    ):
        """
        初始化重试配置
        
        Args:
            max_retries: 最大重试次数
            retry_delay: 重试延迟时间(秒)
            exponential_backoff: 是否使用指数退避
            retry_on: 需要重试的异常类型
            max_delay: 最大延迟时间
        """
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.exponential_backoff = exponential_backoff
        self.retry_on = retry_on or (Exception,)
        self.max_delay = max_delay
        
    def __call__(self, func: Callable) -> Callable:
        """
        装饰器入口
        """
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            """异步函数包装器"""
            return await self._retry(func, *args, **kwargs)
            
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            """同步函数包装器"""
            return self._sync_retry(func, *args, **kwargs)
            
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
            
    async def _retry(self, func: Callable, *args, **kwargs) -> Any:
        """
        异步重试逻辑
        """
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return await func(*args, **kwargs)
            except self.retry_on as e:
                last_exception = e
                
                if attempt >= self.max_retries:
                    logger.error(f"重试{self.max_retries}次后仍然失败: {str(e)}")
                    raise RetryException(f"重试 {self.max_retries} 次后失败: {str(e)}") from e
                    
                # 计算延迟
                delay = self._calculate_delay(attempt)
                
                logger.warning(f"第{attempt + 1}次重试,等待{delay:.2f}秒: {str(e)}")
                
                # 等待
                await asyncio.sleep(delay)
                
        return None
        
    def _sync_retry(self, func: Callable, *args, **kwargs) -> Any:
        """
        同步重试逻辑
        """
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except self.retry_on as e:
                last_exception = e
                
                if attempt >= self.max_retries:
                    logger.error(f"重试{self.max_retries}次后仍然失败: {str(e)}")
                    raise RetryException(f"重试 {self.max_retries} 次后失败: {str(e)}") from e
                    
                # 计算延迟
                delay = self._calculate_delay(attempt)
                
                logger.warning(f"第{attempt + 1}次重试,等待{delay:.2f}秒: {str(e)}")
                
                # 等待
                import time
                time.sleep(delay)
                
        return None
        
    def _calculate_delay(self, attempt: int) -> float:
        """
        计算重试延迟时间
        
        Args:
            attempt: 当前重试次数
            
        Returns:
            延迟时间(秒)
        """
        if not self.exponential_backoff:
            return self.retry_delay
            
        # 指数退避
        delay = self.retry_delay * (2 ** attempt)
        
        # 限制最大延迟
        if self.max_delay and delay > self.max_delay:
            delay = self.max_delay
            
        return delay


# 全局重试实例
retry = Retry()


def get_retry() -> Retry:
    """
    获取重试实例
    
    Returns:
        Retry: 重试实例
    """
    return retry


# 常用重试装饰器
retry_decorator = Retry(
    max_retries=3,
    retry_delay=2.0,
    exponential_backoff=True,
    max_delay=30.0
)


# 重试上下文管理器
class RetryContext:
    """
    重试上下文管理器
    """
    
    def __init__(
        self,
        max_retries: int = 3,
        retry_delay: float = 2.0,
        exponential_backoff: bool = True
    ):
        """
        初始化重试上下文
        
        Args:
            max_retries: 最大重试次数
            retry_delay: 重试延迟时间
            exponential_backoff: 是否使用指数退避
        """
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.exponential_backoff = exponential_backoff
        self.attempt = 0
        
    async def __aenter__(self):
        """进入上下文"""
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """退出上下文"""
        if exc_type is not None and issubclass(exc_type, Exception):
            self.attempt += 1
            
            if self.attempt < self.max_retries:
                # 计算延迟
                delay = self.retry_delay * (2 ** self.attempt) if self.exponential_backoff else self.retry_delay
                
                logger.warning(f"第{self.attempt}次重试,等待{delay:.2f}秒后重试")
                await asyncio.sleep(delay)
                
                # 返回 True 表示忽略异常继续重试
                return True
                
        return False
