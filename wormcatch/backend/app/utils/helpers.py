"""
模块名称: helpers.py
模块描述: 辅助工具函数
作者: Assistant
创建日期: 2026-02-11
"""

import logging
import re
from datetime import datetime, date
from typing import Optional, Dict, Any
from uuid import uuid4

from app.crawler.data_parser import TopicDataParser

logger = logging.getLogger(__name__)


def generate_task_id() -> str:
    """
    生成任务ID
    
    Returns:
        格式为 crawl_{timestamp} 的任务ID字符串
    """
    return f"crawl_{int(datetime.now().timestamp())}"


def sanitize_string(text: str, max_length: int = 200) -> str:
    """
    清理字符串
    
    去除特殊字符，限制长度
    
    Args:
        text: 原始字符串
        max_length: 最大长度
        
    Returns:
        清理后的字符串
    """
    if not text:
        return ""
    
    # 去除首尾空白
    text = text.strip()
    
    # 去除控制字符
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    # 限制长度
    if len(text) > max_length:
        text = text[:max_length]
    
    return text


def format_number(num: int) -> str:
    """
    格式化数字
    
    将大数字格式化为易读格式（如 1.2万）
    
    Args:
        num: 原始数字
        
    Returns:
        格式化后的字符串
    """
    if num >= 100000000:
        return f"{num / 100000000:.1f}亿"
    elif num >= 10000:
        return f"{num / 10000:.1f}万"
    elif num >= 1000:
        return f"{num / 1000:.1f}K"
    else:
        return str(num)


def format_heat_value(value: int) -> str:
    """
    格式化热度值
    
    Args:
        value: 热度值整数
        
    Returns:
        格式化后的字符串
        
    Examples:
        >>> format_heat_value(2800000)
        '2.8M'
        >>> format_heat_value(156800)
        '156.8K'
        >>> format_heat_value(800)
        '800'
    """
    if value >= 1000000:
        return f"{value / 1000000:.1f}M"
    elif value >= 1000:
        return f"{value / 1000:.1f}K"
    else:
        return str(value)


def format_note_count(value: int) -> str:
    """
    格式化笔记数量
    
    逻辑与 format_heat_value 相同
    
    Args:
        value: 笔记数量整数
        
    Returns:
        格式化后的字符串
    """
    return format_heat_value(value)


def parse_heat_text(text: str) -> int:
    """
    解析热度文本
    
    便捷的全局函数，调用 TopicDataParser.parse_heat_value
    
    Args:
        text: 包含热度值的文本
        
    Returns:
        解析后的整数值
    """
    return TopicDataParser.parse_heat_value(text)


def get_current_date() -> date:
    """
    获取当前日期
    
    Returns:
        当前日期 date 对象
    """
    return date.today()


def get_current_datetime() -> datetime:
    """
    获取当前时间
    
    Returns:
        当前时间 datetime 对象
    """
    return datetime.now()


def parse_date(date_str: str) -> Optional[date]:
    """
    解析日期字符串
    
    支持多种日期格式
    
    Args:
        date_str: 日期字符串
        
    Returns:
        date 对象，解析失败返回 None
    """
    if not date_str:
        return None
    
    formats = [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y年%m月%d日",
        "%m/%d/%Y",
        "%d-%m-%Y",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    
    return None


def format_datetime(dt: Optional[datetime]) -> str:
    """
    格式化日期时间
    
    Args:
        dt: datetime 对象
        
    Returns:
        格式化后的字符串
    """
    if not dt:
        return ""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    截断文本
    
    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀
        
    Returns:
        截断后的文本
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def merge_dicts(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    合并字典
    
    将 override 合并到 base，override 优先级更高
    
    Args:
        base: 基础字典
        override: 覆盖字典
        
    Returns:
        合并后的字典
    """
    result = base.copy()
    result.update(override)
    return result


def calculate_growth_rate(current: int, previous: int) -> float:
    """
    计算增长率
    
    Args:
        current: 当前值
        previous: 前值
        
    Returns:
        增长率（百分比）
    """
    if previous == 0:
        return 0.0
    
    return ((current - previous) / previous) * 100


def is_valid_url(url: str) -> bool:
    """
    验证 URL 是否有效
    
    Args:
        url: URL 字符串
        
    Returns:
        是否有效
    """
    if not url:
        return False
    
    pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    
    return bool(pattern.match(url))


def extract_domain(url: str) -> str:
    """
    从 URL 中提取域名
    
    Args:
        url: URL 字符串
        
    Returns:
        域名
    """
    if not url:
        return ""
    
    match = re.search(r'https?://([^/]+)', url)
    if match:
        return match.group(1)
    return ""


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    format_string: Optional[str] = None
) -> None:
    """
    设置日志
    
    Args:
        level: 日志级别
        log_file: 日志文件路径
        format_string: 日志格式
    """
    if format_string is None:
        format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    handlers = [logging.StreamHandler()]
    
    if log_file:
        from logging.handlers import RotatingFileHandler
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        handlers.append(file_handler)
    
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=format_string,
        handlers=handlers
    )


class Timer:
    """
    计时器上下文管理器
    
    用于测量代码执行时间
    
    Example:
        with Timer("操作名称"):
            # 需要计时的代码
            pass
    """
    
    def __init__(self, name: str = "Operation", logger: Optional[logging.Logger] = None):
        """
        初始化计时器
        
        Args:
            name: 操作名称
            logger: 日志记录器
        """
        self.name = name
        self.logger = logger or logging.getLogger(__name__)
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
    
    def __enter__(self):
        """进入上下文"""
        self.start_time = datetime.now()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文"""
        self.end_time = datetime.now()
        duration = (self.end_time - self.start_time).total_seconds()
        self.logger.info(f"{self.name} 耗时: {duration:.3f}秒")
    
    @property
    def duration(self) -> float:
        """获取执行时长"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0
