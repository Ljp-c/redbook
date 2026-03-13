"""
数据库初始化脚本 - 创建所有表
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from src.database.base import Base
from src.config import settings

# 导入所有模型以确保它们被注册
from src.models.user import User
from src.models.topic import Topic
from src.models.category import Category
from src.models.crawl_log import CrawlLog

async def init_database():
    """初始化数据库，创建所有表"""
    print("正在初始化数据库...")
    print(f"数据库URL: {settings.DATABASE_URL}")
    
    # 创建引擎
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=True
    )
    
    async with engine.begin() as conn:
        print("删除旧表...")
        await conn.run_sync(Base.metadata.drop_all)
        
        print("创建新表...")
        await conn.run_sync(Base.metadata.create_all)
    
    await engine.dispose()
    print("数据库初始化完成!")

if __name__ == "__main__":
    asyncio.run(init_database())
