"""
模块名称: logger.py
模块描述: 日志工具模块，支持结构化日志和日志轮转
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，支持JSON格式和日志轮转
"""

import json
import logging
import logging.handlers
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Any

from xiaohongshu_crawler.config import get_settings

# 日志级别映射
LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}

# 全局日志配置状态
_logging_configured = False


class JSONFormatter(logging.Formatter):
    """
    JSON格式的日志格式化器

    将日志记录转换为JSON格式，包含所有必要的字段
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        格式化日志记录为JSON字符串

        Args:
            record: 日志记录

        Returns:
            JSON格式的日志字符串
        """
        # 构建日志字典
        log_dict: Dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "message": record.getMessage(),
        }

        # 添加异常信息
        if record.exc_info:
            log_dict["exception"] = self.formatException(record.exc_info)

        # 添加额外的上下文信息
        if hasattr(record, "extra"):
            log_dict["extra"] = record.extra

        return json.dumps(log_dict, ensure_ascii=False)


class ColoredFormatter(logging.Formatter):
    """
    带颜色的日志格式化器

    为不同日志级别添加 ANSI 颜色代码
    """

    # ANSI 颜色代码
    COLORS = {
        "DEBUG": "\033[36m",  # 青色
        "INFO": "\033[32m",  # 绿色
        "WARNING": "\033[33m",  # 黄色
        "ERROR": "\033[31m",  # 红色
        "CRITICAL": "\033[35m",  # 紫色
        "RESET": "\033[0m",  # 重置
    }

    def format(self, record: logging.LogRecord) -> str:
        """
        格式化日志记录

        Args:
            record: 日志记录

        Returns:
            格式化后的字符串
        """
        # 保存原始级别名称
        original_levelname = record.levelname

        # 添加颜色
        color = self.COLORS.get(record.levelname, self.COLORS["RESET"])
        record.levelname = f"{color}{record.levelname}{self.COLORS['RESET']}"

        # 格式化
        result = super().format(record)

        # 恢复原始级别名称
        record.levelname = original_levelname

        return result


def setup_logging(
    log_level: Optional[str] = None,
    log_file: Optional[str] = None,
    enable_console: bool = True,
    enable_json: bool = False,
    enable_rotation: bool = True,
) -> logging.Logger:
    """
    配置日志系统

    Args:
        log_level: 日志级别，默认从配置读取
        log_file: 日志文件路径
        enable_console: 是否启用控制台输出
        enable_json: 是否使用JSON格式
        enable_rotation: 是否启用日志轮转

    Returns:
        配置好的根日志记录器

    Example:
        >>> setup_logging(log_level="DEBUG", log_file="app.log", enable_json=True)
    """
    global _logging_configured

    if _logging_configured:
        return logging.getLogger()

    # 获取配置
    settings = get_settings()
    level = LOG_LEVELS.get(log_level or settings.log_level, logging.INFO)

    # 创建根记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # 清除现有处理器
    root_logger.handlers.clear()

    # 控制台处理器
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)

        if enable_json:
            console_formatter = JSONFormatter()
        else:
            console_formatter = ColoredFormatter(
                "%(asctime)s - %(levelname)s - [%(module)s:%(funcName)s:%(lineno)d] - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )

        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)

    # 文件处理器
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        if enable_rotation:
            # 使用RotatingFileHandler进行日志轮转（按大小）
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,  # 10MB
                backupCount=5,  # 保留5个备份
                encoding="utf-8"
            )
        else:
            # 普通文件处理器
            file_handler = logging.FileHandler(log_file, encoding="utf-8")

        file_handler.setLevel(level)

        if enable_json:
            file_formatter = JSONFormatter()
        else:
            file_formatter = logging.Formatter(
                "%(asctime)s - %(levelname)s - [%(module)s:%(funcName)s:%(lineno)d] - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )

        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)

    _logging_configured = True
    root_logger.info(f"Logging configured with level: {logging.getLevelName(level)}")
    root_logger.info(f"JSON format enabled: {enable_json}")
    root_logger.info(f"Log rotation enabled: {enable_rotation}")

    return root_logger


def get_logger(name: str) -> logging.Logger:
    """
    获取命名日志记录器

    Args:
        name: 日志记录器名称，通常使用 __name__

    Returns:
        配置好的日志记录器

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("This is an info message")
    """
    global _logging_configured

    if not _logging_configured:
        # 默认配置
        setup_logging()

    return logging.getLogger(name)


def get_structured_logger(name: str) -> logging.Logger:
    """
    获取结构化日志记录器（JSON格式）

    Args:
        name: 日志记录器名称

    Returns:
        使用JSON格式的日志记录器
    """
    global _logging_configured

    if not _logging_configured:
        # 配置为JSON格式
        setup_logging(enable_json=True)

    return logging.getLogger(name)


def log_with_extra(
    logger: logging.Logger,
    level: int,
    message: str,
    extra: Optional[Dict[str, Any]] = None
) -> None:
    """
    记录带有额外上下文信息的日志

    Args:
        logger: 日志记录器
        level: 日志级别
        message: 日志消息
        extra: 额外的上下文信息
    """
    if extra:
        # 创建一个带有extra属性的日志记录
        record = logger.makeRecord(
            logger.name,
            level,
            "",
            0,
            message,
            (),
            None,
            None,
            None
        )
        record.extra = extra
        logger.handle(record)
    else:
        logger.log(level, message)


# 便捷函数
def debug(logger: logging.Logger, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
    """
    记录DEBUG级别的日志

    Args:
        logger: 日志记录器
        message: 日志消息
        extra: 额外的上下文信息
    """
    log_with_extra(logger, logging.DEBUG, message, extra)


def info(logger: logging.Logger, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
    """
    记录INFO级别的日志

    Args:
        logger: 日志记录器
        message: 日志消息
        extra: 额外的上下文信息
    """
    log_with_extra(logger, logging.INFO, message, extra)


def warning(logger: logging.Logger, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
    """
    记录WARNING级别的日志

    Args:
        logger: 日志记录器
        message: 日志消息
        extra: 额外的上下文信息
    """
    log_with_extra(logger, logging.WARNING, message, extra)


def error(logger: logging.Logger, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
    """
    记录ERROR级别的日志

    Args:
        logger: 日志记录器
        message: 日志消息
        extra: 额外的上下文信息
    """
    log_with_extra(logger, logging.ERROR, message, extra)


def critical(logger: logging.Logger, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
    """
    记录CRITICAL级别的日志

    Args:
        logger: 日志记录器
        message: 日志消息
        extra: 额外的上下文信息
    """
    log_with_extra(logger, logging.CRITICAL, message, extra)
