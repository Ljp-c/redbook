"""
: utils/__init__.py
: ?? Assistant
: 2026-02-18
"""

from datetime import datetime, timezone
from .retry import retry, retry_decorator, get_retry, RetryContext
from .alert import alert_manager, get_alert_manager, send_task_alert, send_system_alert


def get_current_datetime() -> datetime:
    """
    ?    """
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
