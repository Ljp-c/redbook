"""
模块名称: utils/__init__.py
模块描述: 工具模块初始化
作者: Assistant
创建日期: 2026-02-18
"""

from datetime import datetime, timezone
from .retry import retry, retry_decorator, get_retry, RetryContext
from .alert import alert_manager, get_alert_manager, send_task_alert, send_system_alert


def get_current_datetime() -> datetime:
    """
    获取当前时间（带时区）
    """
    return datetime.now(timezone.utc)


__all__ = [
    "retry",
    "retry_decorator",
    "get_retry",
    "RetryContext",
    "alert_manager",
    "get_alert_manager",
    "send_task_alert",
    "send_system_alert",
    "get_current_datetime",
]