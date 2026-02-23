"""
模块名称: exceptions.py
模块描述: 自定义异常类，用于爬虫模块的错误处理
作者: Assistant
创建日期: 2026-02-11
"""


class CrawlError(Exception):
    """
    爬虫基础异常类
    
    所有爬虫相关异常的基类
    
    Attributes:
        message (str): 错误信息
        url (str): 发生错误的URL
        retry_count (int): 当前重试次数
    """
    
    def __init__(self, message: str, url: str = None, retry_count: int = 0):
        """
        初始化爬虫异常
        
        Args:
            message: 错误信息
            url: 发生错误的URL
            retry_count: 当前重试次数
        """
        super().__init__(message)
        self.message = message
        self.url = url
        self.retry_count = retry_count
    
    def __str__(self) -> str:
        """返回格式化的错误信息"""
        parts = [self.message]
        if self.url:
            parts.append(f"URL: {self.url}")
        if self.retry_count > 0:
            parts.append(f"Retry: {self.retry_count}")
        return " | ".join(parts)


class NetworkError(CrawlError):
    """
    网络连接错误异常
    
    用于网络连接失败的情况，如超时、连接被拒绝等
    """
    
    def __init__(self, message: str = "网络连接失败", url: str = None, retry_count: int = 0):
        """
        初始化网络错误异常
        
        Args:
            message: 错误信息，默认为"网络连接失败"
            url: 发生错误的URL
            retry_count: 当前重试次数
        """
        super().__init__(message, url, retry_count)


class ParseError(CrawlError):
    """
    数据解析错误异常
    
    用于数据解析失败的情况，如HTML结构变化、数据格式不符等
    """
    
    def __init__(self, message: str = "数据解析失败", url: str = None, retry_count: int = 0):
        """
        初始化解析错误异常
        
        Args:
            message: 错误信息，默认为"数据解析失败"
            url: 发生错误的URL
            retry_count: 当前重试次数
        """
        super().__init__(message, url, retry_count)


class RateLimitError(CrawlError):
    """
    API调用频率超限异常
    
    用于API调用频率超过限制的情况
    """
    
    def __init__(self, message: str = "API调用频率超限", url: str = None, retry_count: int = 0, retry_after: int = None):
        """
        初始化频率限制异常
        
        Args:
            message: 错误信息，默认为"API调用频率超限"
            url: 发生错误的URL
            retry_count: 当前重试次数
            retry_after: 建议等待时间（秒）
        """
        super().__init__(message, url, retry_count)
        self.retry_after = retry_after
    
    def __str__(self) -> str:
        """返回格式化的错误信息"""
        base_msg = super().__str__()
        if self.retry_after:
            return f"{base_msg} | 建议等待: {self.retry_after}秒"
        return base_msg


class DatabaseError(Exception):
    """
    数据库操作异常
    
    用于数据库操作失败的情况
    """
    
    def __init__(self, message: str = "数据库操作失败"):
        """
        初始化数据库异常
        
        Args:
            message: 错误信息，默认为"数据库操作失败"
        """
        super().__init__(message)
        self.message = message


class ValidationError(Exception):
    """
    数据验证异常
    
    用于数据验证失败的情况
    """
    
    def __init__(self, message: str = "数据验证失败", field: str = None):
        """
        初始化验证异常
        
        Args:
            message: 错误信息，默认为"数据验证失败"
            field: 验证失败的字段名
        """
        super().__init__(message)
        self.message = message
        self.field = field
    
    def __str__(self) -> str:
        """返回格式化的错误信息"""
        if self.field:
            return f"{self.message} | 字段: {self.field}"
        return self.message
