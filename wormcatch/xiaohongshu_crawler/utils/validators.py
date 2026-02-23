"""
模块名称: validators.py
模块描述: 数据校验工具模块，提供各类数据校验功能
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本
"""

import re
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)

# URL 正则表达式模式
URL_PATTERN = re.compile(
    r"^https?://"  # http:// 或 https://
    r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"  # 域名
    r"localhost|"  # localhost
    r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"  # IP地址
    r"(?::\d+)?"  # 可选端口
    r"(?:/?|[/?]\S+)$",
    re.IGNORECASE,
)

# 小红书笔记ID模式
XIAOHONGSHU_NOTE_ID_PATTERN = re.compile(r"^[a-zA-Z0-9]{24}$")

# 小红书URL模式
XIAOHONGSHU_URL_PATTERN = re.compile(
    r"^https?://(www\.)?xiaohongshu\.com/.*",
    re.IGNORECASE,
)


def validate_url(url: str, allowed_schemes: Optional[List[str]] = None) -> bool:
    """
    校验 URL 格式是否有效

    Args:
        url: 要校验的 URL 字符串
        allowed_schemes: 允许的协议列表，默认 ["http", "https"]

    Returns:
        URL 是否有效

    Example:
        >>> validate_url("https://www.xiaohongshu.com/explore")
        True
        >>> validate_url("invalid-url")
        False
    """
    if not url or not isinstance(url, str):
        return False

    url = url.strip()

    if not url:
        return False

    # 检查基本格式
    if not URL_PATTERN.match(url):
        return False

    # 检查协议
    if allowed_schemes is None:
        allowed_schemes = ["http", "https"]

    try:
        parsed = urlparse(url)
        if parsed.scheme not in allowed_schemes:
            return False

        # 检查是否有网络位置
        if not parsed.netloc:
            return False

        return True

    except Exception as e:
        logger.debug(f"URL validation error: {e}")
        return False


def validate_xiaohongshu_url(url: str) -> bool:
    """
    校验是否为有效的小红书 URL

    Args:
        url: 要校验的 URL

    Returns:
        是否为有效的小红书 URL

    Example:
        >>> validate_xiaohongshu_url("https://www.xiaohongshu.com/explore")
        True
        >>> validate_xiaohongshu_url("https://www.example.com")
        False
    """
    if not validate_url(url):
        return False

    return bool(XIAOHONGSHU_URL_PATTERN.match(url))


def validate_note_id(note_id: str) -> bool:
    """
    校验小红书笔记ID格式

    Args:
        note_id: 笔记ID

    Returns:
        ID 格式是否有效

    Example:
        >>> validate_note_id("6485a7b3e5d6f8a2b1c3d4e5")
        True
        >>> validate_note_id("invalid-id")
        False
    """
    if not note_id or not isinstance(note_id, str):
        return False

    return bool(XIAOHONGSHU_NOTE_ID_PATTERN.match(note_id))


def validate_note_data(note_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    校验笔记数据完整性

    Args:
        note_data: 笔记数据字典

    Returns:
        (是否有效, 错误信息列表)

    Example:
        >>> data = {"note_id": "abc123", "title": "Test"}
        >>> validate_note_data(data)
        (True, [])
    """
    errors = []

    if not isinstance(note_data, dict):
        return False, ["Note data must be a dictionary"]

    # 检查必需字段
    required_fields = ["note_id"]
    for field in required_fields:
        if field not in note_data or not note_data[field]:
            errors.append(f"Missing required field: {field}")

    # 校验 note_id
    if "note_id" in note_data and note_data["note_id"]:
        if not validate_note_id(note_data["note_id"]):
            errors.append("Invalid note_id format")

    # 校验 URL
    if "url" in note_data and note_data["url"]:
        if not validate_url(note_data["url"]):
            errors.append("Invalid URL format")

    # 校验数值字段
    numeric_fields = ["likes", "collects", "comments"]
    for field in numeric_fields:
        if field in note_data and note_data[field] is not None:
            try:
                value = int(note_data[field])
                if value < 0:
                    errors.append(f"{field} must be non-negative")
            except (ValueError, TypeError):
                errors.append(f"{field} must be a valid integer")

    return len(errors) == 0, errors


def validate_task_data(task_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    校验任务数据完整性

    Args:
        task_data: 任务数据字典

    Returns:
        (是否有效, 错误信息列表)
    """
    errors = []

    if not isinstance(task_data, dict):
        return False, ["Task data must be a dictionary"]

    # 检查必需字段
    required_fields = ["task_id", "url"]
    for field in required_fields:
        if field not in task_data or not task_data[field]:
            errors.append(f"Missing required field: {field}")

    # 校验 URL
    if "url" in task_data and task_data["url"]:
        if not validate_url(task_data["url"]):
            errors.append("Invalid URL format")

    return len(errors) == 0, errors


def sanitize_string(value: Any, max_length: Optional[int] = None) -> str:
    """
    清理和标准化字符串

    Args:
        value: 输入值
        max_length: 最大长度限制

    Returns:
        清理后的字符串

    Example:
        >>> sanitize_string("  Hello World  ", max_length=10)
        'Hello Worl'
    """
    if value is None:
        return ""

    result = str(value).strip()

    # 移除控制字符
    result = "".join(char for char in result if ord(char) >= 32 or char == "\n")

    # 限制长度
    if max_length and len(result) > max_length:
        result = result[:max_length]

    return result


def sanitize_html(text: str) -> str:
    """
    清理 HTML 标签

    Args:
        text: 包含HTML的文本

    Returns:
        清理后的纯文本

    Example:
        >>> sanitize_html("<p>Hello</p>")
        'Hello'
    """
    if not text:
        return ""

    # 移除 script 和 style 标签及其内容
    text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)

    # 移除其他 HTML 标签
    text = re.sub(r"<[^>]+>", "", text)

    # 解码 HTML 实体
    import html

    text = html.unescape(text)

    return text.strip()


def validate_file_path(path: str, must_exist: bool = False) -> Tuple[bool, str]:
    """
    校验文件路径

    Args:
        path: 文件路径
        must_exist: 是否要求文件必须存在

    Returns:
        (是否有效, 错误信息)
    """
    from pathlib import Path

    try:
        p = Path(path)

        if must_exist and not p.exists():
            return False, f"File does not exist: {path}"

        if p.exists() and not p.is_file():
            return False, f"Path is not a file: {path}"

        return True, ""

    except Exception as e:
        return False, f"Invalid file path: {e}"


def validate_json_data(data: Any) -> Tuple[bool, str]:
    """
    校验数据是否可以序列化为 JSON

    Args:
        data: 要校验的数据

    Returns:
        (是否有效, 错误信息)
    """
    import json

    try:
        json.dumps(data)
        return True, ""
    except (TypeError, ValueError) as e:
        return False, f"Invalid JSON data: {e}"
