"""
模块名称: database.py
模块描述: 数据库连接和会话管理
作者: Assistant
创建日期: 2026-02-11
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    AsyncEngine,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.orm import declarative_base

from app.config import get_settings

# 创建基类
Base = declarative_base()

# 全局引擎和会话工厂
_engine: AsyncEngine = None
_session_maker: async_sessionmaker = None


async def init_db() -> None:
    """
    初始化数据库
    
    创建异步引擎和会话工厂
    """
    global _engine, _session_maker
    
    settings = get_settings()
    
    # 创建异步引擎
    _engine = create_async_engine(
        settings.database_url,
        echo=settings.ENVIRONMENT == "development",
        pool_size=20,
        max_overflow=10,
        pool_timeout=30,
        pool_recycle=1800,
        pool_pre_ping=True,
    )
    
    # 创建会话工厂
    _session_maker = async_sessionmaker(
        bind=_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )


async def close_db() -> None:
    """
    关闭数据库连接
    
    释放所有连接池资源
    """
    global _engine
    
    if _engine:
        await _engine.dispose()
        _engine = None


async def create_tables() -> None:
    """
    创建所有表
    
    根据模型定义创建数据库表
    """
    global _engine
    
    if not _engine:
        await init_db()
    
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_tables() -> None:
    """
    删除所有表
    
    谨慎使用，会删除所有数据
    """
    global _engine
    
    if not _engine:
        await init_db()
    
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话
    
    用于依赖注入，在 FastAPI 中使用
    
    Yields:
        AsyncSession: 异步数据库会话
    """
    global _session_maker
    
    if not _session_maker:
        await init_db()
    
    async with _session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_session() -> AsyncSession:
    """
    直接获取数据库会话
    
    Returns:
        AsyncSession: 异步数据库会话
    """
    global _session_maker
    
    if not _session_maker:
        await init_db()
    
    return _session_maker()
