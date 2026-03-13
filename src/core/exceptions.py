"""
模块名称: exceptions.py
模块描述: 自定义异常
作者: Assistant
创建日期: 2026-02-11
"""


class CrawlError(Exception):
    """
    爬虫异常基类
    
    所有爬虫相关异常的父类
    """
    
    def __init__(self, message: str, url: str = None, retry_count: int = 0):
        """
        初始化爬虫异常
        
        Args:
            message: 错误消息
            url: 发生错误的URL
            retry_count: 重试次数
        """
        super().__init__(message)
        self.message = message
        self.url = url
        self.retry_count = retry_count
    
    def __str__(self) -> str:
        """字符串表示"""
        parts = [self.message]
        if self.url:
            parts.append(f"URL: {self.url}")
        if self.retry_count > 0:
            parts.append(f"Retry: {self.retry_count}")
        return " | ".join(parts)


class NetworkError(CrawlError):
    """
    网络异常
    
    网络请求失败时抛出
    """
    
    def __init__(self, message: str = "网络错误", url: str = None, retry_count: int = 0):
        super().__init__(message, url, retry_count)


class ParseError(CrawlError):
    """
    解析异常
    
    解析HTML或数据失败时抛出
    """
    
    def __init__(self, message: str = "解析错误", url: str = None, retry_count: int = 0):
        super().__init__(message, url, retry_count)


class RateLimitError(CrawlError):
    """
    速率限制异常
    
    API请求频率超过限制时抛出
    """
    
    def __init__(self, message: str = "API速率限制", url: str = None, retry_count: int = 0, retry_after: int = None):
        super().__init__(message, url, retry_count)
        self.retry_after = retry_after
    
    def __str__(self) -> str:
        base_msg = super().__str__()
        if self.retry_after:
            return f"{base_msg} | 重试等待: {self.retry_after}秒"
        return base_msg


class DatabaseError(Exception):
    """
    数据库异常
    
    数据库操作失败时抛出
    """
    
    def __init__(self, message: str = "数据库错误"):
        super().__init__(message)
        self.message = message


class ValidationError(Exception):
    """
    验证异常
    
    数据验证失败时抛出
    """
    
    def __init__(self, message: str = "验证错误", field: str = None):
        super().__init__(message)
        self.message = message
        self.field = field
    
    def __str__(self) -> str:
        if self.field:
            return f"{self.message} | 字段: {self.field}"
        return self.message
