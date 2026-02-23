"""
模块名称: settings.py
模块描述: 全局配置常量管理模块，负责加载和管理所有环境变量配置
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本
"""

import os
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# 加载 .env 文件
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)


class Environment(str, Enum):
    """运行环境枚举"""

    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


@dataclass(frozen=True)
class Settings:
    """
    全局配置类

    职责:
        - 管理所有应用程序配置项
        - 支持不同环境的配置切换
        - 提供配置项的类型安全访问

    Attributes:
        env (Environment): 当前运行环境
        debug (bool): 是否开启调试模式
        log_level (str): 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        project_root (Path): 项目根目录路径
    """

    # 基础配置
    env: Environment = field(
        default_factory=lambda: Environment(
            os.getenv("APP_ENV", "development").lower()
        )
    )
    debug: bool = field(
        default_factory=lambda: os.getenv("DEBUG", "true").lower() == "true"
    )
    log_level: str = field(
        default_factory=lambda: os.getenv("LOG_LEVEL", "INFO").upper()
    )

    # 项目路径
    project_root: Path = field(default_factory=lambda: Path(__file__).parent.parent)

    # 爬虫配置
    crawl_interval_seconds: int = field(
        default_factory=lambda: int(os.getenv("CRAWL_INTERVAL_SECONDS", "5"))
    )
    max_retry_attempts: int = field(
        default_factory=lambda: int(os.getenv("MAX_RETRY_ATTEMPTS", "3"))
    )
    retry_delay_seconds: int = field(
        default_factory=lambda: int(os.getenv("RETRY_DELAY_SECONDS", "2"))
    )
    request_timeout_seconds: int = field(
        default_factory=lambda: int(os.getenv("REQUEST_TIMEOUT_SECONDS", "30"))
    )

    # 调度器配置
    scheduler_enabled: bool = field(
        default_factory=lambda: os.getenv("SCHEDULER_ENABLED", "false").lower()
        == "true"
    )
    scheduler_interval_minutes: int = field(
        default_factory=lambda: int(os.getenv("SCHEDULER_INTERVAL_MINUTES", "60"))
    )

    def __post_init__(self):
        """配置校验"""
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_log_levels:
            raise ValueError(
                f"Invalid log level: {self.log_level}. "
                f"Must be one of {valid_log_levels}"
            )

    @property
    def is_development(self) -> bool:
        """是否为开发环境"""
        return self.env == Environment.DEVELOPMENT

    @property
    def is_testing(self) -> bool:
        """是否为测试环境"""
        return self.env == Environment.TESTING

    @property
    def is_production(self) -> bool:
        """是否为生产环境"""
        return self.env == Environment.PRODUCTION


# 全局配置实例缓存
_settings_instance: Optional[Settings] = None


def get_settings() -> Settings:
    """
    获取全局配置实例（单例模式）

    Returns:
        Settings: 全局配置实例

    Example:
        >>> settings = get_settings()
        >>> print(settings.log_level)
        'INFO'
    """
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = Settings()
    return _settings_instance


def reload_settings() -> Settings:
    """
    重新加载配置（用于配置热更新）

    Returns:
        Settings: 新的全局配置实例
    """
    global _settings_instance
    _settings_instance = Settings()
    return _settings_instance
