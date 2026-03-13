"""
模块名称: config.py
模块描述: 应用配置
作者: Assistant
创建日期: 2026-02-18
"""

import os
from typing import Optional, List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    应用配置类
    """
    # 应用配置
    APP_NAME: str = "小红书热门话题分析平台"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # 数据库配置
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/redbook"
    )
    
    # Redis 配置
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # 爬虫配置
    CRAWL_INTERVAL: int = int(os.getenv("CRAWL_INTERVAL", "3600"))  # 爬取间隔(秒)
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))  # 最大重试次数
    
    # 浏览器配置
    BROWSER_TYPE: str = os.getenv("BROWSER_TYPE", "chromium")
    HEADLESS: bool = os.getenv("HEADLESS", "true").lower() == "true"
    
    # 告警配置 - 邮件
    ALERT_EMAIL_SMTP_SERVER: Optional[str] = os.getenv("ALERT_EMAIL_SMTP_SERVER")
    ALERT_EMAIL_SMTP_PORT: int = int(os.getenv("ALERT_EMAIL_SMTP_PORT", "465"))
    ALERT_EMAIL_SMTP_USERNAME: Optional[str] = os.getenv("ALERT_EMAIL_SMTP_USERNAME")
    ALERT_EMAIL_SMTP_PASSWORD: Optional[str] = os.getenv("ALERT_EMAIL_SMTP_PASSWORD")
    ALERT_EMAIL_SENDER: Optional[str] = os.getenv("ALERT_EMAIL_SENDER")
    ALERT_EMAIL_RECEIVERS: Optional[str] = os.getenv("ALERT_EMAIL_RECEIVERS")
    
    # 告警配置 - 企业微信
    ALERT_WECHAT_WEBHOOK_URL: Optional[str] = os.getenv("ALERT_WECHAT_WEBHOOK_URL")
    
    # 告警配置 - 钉钉
    ALERT_DINGTALK_WEBHOOK_URL: Optional[str] = os.getenv("ALERT_DINGTALK_WEBHOOK_URL")
    
    # API 配置
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # Playwright 配置
    PLAYWRIGHT_BROWSER: str = os.getenv("PLAYWRIGHT_BROWSER", "chromium")
    PLAYWRIGHT_HEADLESS: bool = os.getenv("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
    PLAYWRIGHT_SLOW_MO: int = int(os.getenv("PLAYWRIGHT_SLOW_MO", "0"))
    PLAYWRIGHT_TIMEOUT: int = int(os.getenv("PLAYWRIGHT_TIMEOUT", "30000"))
    PLAYWRIGHT_PROXY_URL: Optional[str] = os.getenv("PLAYWRIGHT_PROXY_URL")
    
    # 安全配置
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here-keep-it-safe")
    
    class Config:
        """
        Pydantic 配置
        """
        env_file = ".env"
        env_file_encoding = "utf-8"


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    获取配置实例
    
    Returns:
        Settings: 配置实例
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


# 全局配置实例
settings = get_settings()
