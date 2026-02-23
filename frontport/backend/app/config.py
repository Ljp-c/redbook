from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用配置
    APP_NAME: str = "小红书热门话题分析平台"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = False
    
    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/xhs_analytics"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: str | None = None
    
    # JWT配置
    JWT_SECRET_KEY: str = "your-secret-key-here-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24
    
    # 限流配置
    RATE_LIMIT_GLOBAL: int = 100      # 全局限流：每IP每分钟100次
    RATE_LIMIT_LOGIN: int = 10        # 登录限流：每IP每分钟10次
    RATE_LIMIT_EXPORT: int = 5        # 导出限流：每用户每分钟5次
    RATE_LIMIT_CRAWL: int = 3         # 爬虫限流：每用户每小时3次
    RATE_LIMIT_WINDOW: int = 60       # 默认窗口大小（秒）
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # 忽略额外的环境变量


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
