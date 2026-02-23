"""
模块名称: exceptions.py
模块描述: 自定义异常类模块，定义爬虫系统的专用异常
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，定义完整的异常体系
"""

from typing import Any, Dict, Optional


class CrawlerBaseException(Exception):
    """
    爬虫系统异常基类

    所有爬虫相关异常的基类

    Attributes:
        message (str): 错误信息
        details (dict): 详细错误信息
    """

    def __init__(
        self,
        message: str = "Crawler base error occurred",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            return f"{self.message} - Details: {self.details}"
        return self.message

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "details": self.details,
        }


class ConfigurationError(CrawlerBaseException):
    """
    配置错误异常

    当配置无效或缺失时抛出

    Attributes:
        config_key (str): 配置项名称
        config_file (str): 配置文件路径
    """

    def __init__(
        self,
        message: str = "Invalid configuration",
        config_key: Optional[str] = None,
        config_file: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.config_key = config_key
        self.config_file = config_file

    def __str__(self) -> str:
        parts = [self.message]
        if self.config_key:
            parts.append(f"Key: {self.config_key}")
        if self.config_file:
            parts.append(f"File: {self.config_file}")
        return " ".join(parts)


class CrawlerConnectionError(CrawlerBaseException):
    """
    爬虫连接错误异常

    当无法连接到 Firecrawl 服务或目标网站时抛出

    Attributes:
        url (str): 尝试连接的URL
    """

    def __init__(
        self,
        message: str = "Failed to establish connection",
        url: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.url = url

    def __str__(self) -> str:
        base_msg = super().__str__()
        if self.url:
            return f"{base_msg} (URL: {self.url})"
        return base_msg


class CrawlerTimeoutError(CrawlerBaseException):
    """
    爬取超时异常

    当请求超时或页面加载超时时抛出

    Attributes:
        timeout_seconds (float): 超时时间(秒)
        url (str): 请求的URL
    """

    def __init__(
        self,
        message: str = "Request timed out",
        timeout_seconds: Optional[float] = None,
        url: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.timeout_seconds = timeout_seconds
        self.url = url

    def __str__(self) -> str:
        parts = [self.message]
        if self.timeout_seconds:
            parts.append(f"after {self.timeout_seconds}s")
        if self.url:
            parts.append(f"(URL: {self.url})")
        return " ".join(parts)


class CrawlerRateLimitError(CrawlerBaseException):
    """
    频率限制错误异常

    当请求频率超过限制时抛出

    Attributes:
        retry_after (int): 建议重试等待时间(秒)
    """

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.retry_after = retry_after

    def __str__(self) -> str:
        parts = [self.message]
        if self.retry_after:
            parts.append(f"Retry after: {self.retry_after}s")
        return " ".join(parts)


class ParserError(CrawlerBaseException):
    """
    解析错误异常

    当无法解析页面内容或提取数据时抛出

    Attributes:
        content_type (str): 内容类型
        parse_target (str): 解析目标描述
    """

    def __init__(
        self,
        message: str = "Failed to parse content",
        content_type: Optional[str] = None,
        parse_target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.content_type = content_type
        self.parse_target = parse_target

    def __str__(self) -> str:
        parts = [self.message]
        if self.content_type:
            parts.append(f"(Content-Type: {self.content_type})")
        if self.parse_target:
            parts.append(f"Target: {self.parse_target}")
        return " ".join(parts)


class DatabaseConnectionError(CrawlerBaseException):
    """
    数据库连接错误异常

    当无法连接到数据库时抛出

    Attributes:
        connection_string (str): 数据库连接字符串
        operation (str): 操作类型
    """

    def __init__(
        self,
        message: str = "Failed to connect to database",
        connection_string: Optional[str] = None,
        operation: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.connection_string = connection_string
        self.operation = operation

    def __str__(self) -> str:
        parts = [self.message]
        if self.operation:
            parts.append(f"Operation: {self.operation}")
        if self.connection_string:
            # 隐藏密码等敏感信息
            import re
            sanitized = re.sub(r'password=.*?@', 'password=***@', self.connection_string)
            parts.append(f"(Connection: {sanitized})")
        return " ".join(parts)


class DataValidationError(CrawlerBaseException):
    """
    数据校验错误异常

    当输入数据校验失败时抛出

    Attributes:
        field (str): 校验失败的字段
        value: 校验失败的值
    """

    def __init__(
        self,
        message: str = "Validation failed",
        field: Optional[str] = None,
        value: Any = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.field = field
        self.value = value

    def __str__(self) -> str:
        parts = [self.message]
        if self.field:
            parts.append(f"Field: {self.field}")
        if self.value is not None:
            parts.append(f"Value: {self.value}")
        return " ".join(parts)


# 异常映射，用于根据错误类型创建对应的异常
EXCEPTION_MAP = {
    "config": ConfigurationError,
    "connection": CrawlerConnectionError,
    "timeout": CrawlerTimeoutError,
    "rate_limit": CrawlerRateLimitError,
    "parse": ParserError,
    "database": DatabaseConnectionError,
    "validation": DataValidationError,
}


def create_exception(
    error_type: str,
    message: str = "",
    **kwargs,
) -> CrawlerBaseException:
    """
    根据类型创建对应的异常

    Args:
        error_type: 错误类型
        message: 错误信息
        **kwargs: 额外参数

    Returns:
        对应的异常实例

    Example:
        >>> raise create_exception("connection", "Failed to connect", url="http://example.com")
    """
    exception_class = EXCEPTION_MAP.get(error_type, CrawlerBaseException)
    return exception_class(message=message, **kwargs)


# 便捷函数
def raise_config_error(message: str, **kwargs) -> None:
    """
    抛出配置错误异常

    Args:
        message: 错误信息
        **kwargs: 额外参数
    """
    raise ConfigurationError(message, **kwargs)


def raise_connection_error(message: str, **kwargs) -> None:
    """
    抛出连接错误异常

    Args:
        message: 错误信息
        **kwargs: 额外参数
    """
    raise CrawlerConnectionError(message, **kwargs)


def raise_timeout_error(message: str, **kwargs) -> None:
    """
    抛出超时错误异常

    Args:
        message: 错误信息
        **kwargs: 额外参数
    """
    raise CrawlerTimeoutError(message, **kwargs)


def raise_rate_limit_error(message: str, **kwargs) -> None:
    """
    抛出频率限制错误异常

    Args:
        message: 错误信息
        **kwargs: 额外参数
    """
    raise CrawlerRateLimitError(message, **kwargs)


def raise_parser_error(message: str, **kwargs) -> None:
    """
    抛出解析错误异常

    Args:
        message: 错误信息
        **kwargs: 额外参数
    """
    raise ParserError(message, **kwargs)


def raise_database_error(message: str, **kwargs) -> None:
    """
    抛出数据库错误异常

    Args:
        message: 错误信息
        **kwargs: 额外参数
    """
    raise DatabaseConnectionError(message, **kwargs)


def raise_validation_error(message: str, **kwargs) -> None:
    """
    抛出数据校验错误异常

    Args:
        message: 错误信息
        **kwargs: 额外参数
    """
    raise DataValidationError(message, **kwargs)
