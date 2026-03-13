"""
模块名称: conftest.py
模块描述: pytest 配置文件
作�? Assistant
创建日期: 2026-02-18
"""

import pytest
import asyncio
import logging
from typing import AsyncGenerator

from src.database import init_db, get_db_session, create_tables
from src.config import get_settings

logger = logging.getLogger(__name__)


@pytest.fixture(scope="session")
def event_loop():
    """
    创建事件循环
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
    
@pytest.fixture(scope="session")
async def test_db():
    """
    初始化测试数据库
    """
    logger.info("初始化测试数据库")
    
    # 初始化数据库
    await init_db()
    
    # 创建�?    await create_tables()
    
    yield
    
    logger.info("测试数据库清理完�?)
    
@pytest.fixture(scope="function")
async def db_session(test_db):
    """
    获取数据库会�?    """
    async for session in get_db_session():
        yield session
        
@pytest.fixture(scope="session")
def settings():
    """
    获取配置
    """
    return get_settings()
    
@pytest.fixture(scope="session")
def crawler():
    """
    创建爬虫实例
    """
    from src.crawler import XHSCrawler
    return XHSCrawler()
