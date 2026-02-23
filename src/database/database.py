"""
模块名称: database.py
模块描述: 数据库连接和会话管理
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database.models import Base

logger = logging.getLogger(__name__)


class Database:
    """
    数据库连接管理
    """
    
    def __init__(self):
        """
        初始化数据库连接
        """
        self.settings = get_settings()
        self.engine = None
        self.session_factory = None
        logger.info("数据库管理器初始化完成")
        
    async def init(self):
        """
        初始化数据库连接
        """
        try:
            # 创建异步引擎
            self.engine = create_async_engine(
                self.settings.DATABASE_URL,
                echo=self.settings.DEBUG,
                pool_pre_ping=True,
                pool_recycle=300
            )
            
            # 创建会话工厂
            self.session_factory = sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # 检查连接
            async with self.engine.begin() as conn:
                # 不自动创建表，保持与原有表结构兼容
                logger.info("数据库连接初始化完成")
                
        except Exception as e:
            logger.error(f"数据库初始化失败: {str(e)}")
            raise
            
    async def close(self):
        """
        关闭数据库连接
        """
        try:
            if self.engine:
                await self.engine.dispose()
                logger.info("数据库连接已关闭")
                
        except Exception as e:
            logger.error(f"关闭数据库连接失败: {str(e)}")
            raise
            
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        获取数据库会话
        
        Returns:
            AsyncSession: 数据库会话
        """
        if not self.session_factory:
            raise RuntimeError("数据库连接未初始化")
            
        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception as e:
                await session.rollback()
                raise
            finally:
                await session.close()
                
    async def check_table_compatibility(self) -> dict:
        """
        检查表结构兼容性
        
        Returns:
            兼容性检查结果
        """
        try:
            async with self.engine.begin() as conn:
                # 检查表是否存在
                tables = ["topics", "topic_trends", "crawl_logs", "users"]
                results = {}
                
                for table in tables:
                    # 检查表是否存在
                    result = await conn.execute(
                        f"SELECT 1 FROM information_schema.tables WHERE table_name = '{table}'"
                    )
                    exists = result.scalar() is not None
                    
                    if exists:
                        # 检查字段
                        columns = await self._get_table_columns(conn, table)
                        results[table] = {
                            "exists": True,
                            "columns": columns
                        }
                    else:
                        results[table] = {
                            "exists": False,
                            "columns": []
                        }
                        
                return results
                
        except Exception as e:
            logger.error(f"检查表结构兼容性失败: {str(e)}")
            raise
            
    async def _get_table_columns(self, conn, table: str) -> list:
        """
        获取表字段信息
        
        Args:
            conn: 数据库连接
            table: 表名
            
        Returns:
            字段列表
        """
        try:
            result = await conn.execute(
                f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table}'"
            )
            columns = []
            
            for row in result:
                columns.append({
                    "column_name": row[0],
                    "data_type": row[1]
                })
                
            return columns
            
        except Exception as e:
            logger.error(f"获取表字段信息失败: {str(e)}")
            raise
            
    async def migrate_data(self, source_table: str, target_table: str) -> dict:
        """
        数据迁移
        
        Args:
            source_table: 源表
            target_table: 目标表
            
        Returns:
            迁移结果
        """
        try:
            async with self.engine.begin() as conn:
                # 检查表是否存在
                source_exists = await conn.execute(
                    f"SELECT 1 FROM information_schema.tables WHERE table_name = '{source_table}'"
                )
                target_exists = await conn.execute(
                    f"SELECT 1 FROM information_schema.tables WHERE table_name = '{target_table}'"
                )
                
                if not source_exists.scalar():
                    return {"success": False, "error": f"源表 {source_table} 不存在"}
                    
                if not target_exists.scalar():
                    return {"success": False, "error": f"目标表 {target_table} 不存在"}
                    
                # 执行数据迁移
                result = await conn.execute(
                    f"INSERT INTO {target_table} SELECT * FROM {source_table} ON CONFLICT DO NOTHING"
                )
                
                return {
                    "success": True,
                    "rows_affected": result.rowcount
                }
                
        except Exception as e:
            logger.error(f"数据迁移失败: {str(e)}")
            raise
            
    async def verify_data_integrity(self) -> dict:
        """
        验证数据完整性
        
        Returns:
            验证结果
        """
        try:
            async with self.engine.begin() as conn:
                results = {}
                
                # 验证 topics 表
                result = await conn.execute("SELECT COUNT(*) FROM topics")
                topic_count = result.scalar()
                results["topics"] = {
                    "count": topic_count,
                    "valid": topic_count > 0
                }
                
                # 验证 topic_trends 表
                result = await conn.execute("SELECT COUNT(*) FROM topic_trends")
                trend_count = result.scalar()
                results["topic_trends"] = {
                    "count": trend_count,
                    "valid": trend_count > 0
                }
                
                # 验证 crawl_logs 表
                result = await conn.execute("SELECT COUNT(*) FROM crawl_logs")
                log_count = result.scalar()
                results["crawl_logs"] = {
                    "count": log_count,
                    "valid": log_count > 0
                }
                
                return results
                
        except Exception as e:
            logger.error(f"验证数据完整性失败: {str(e)}")
            raise


# 全局数据库实例
database = Database()


async def init_db():
    """
    初始化数据库
    """
    await database.init()


async def close_db():
    """
    关闭数据库
    """
    await database.close()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话
    
    Returns:
        AsyncSession: 数据库会话
    """
    async for session in database.get_session():
        yield session


async def check_db_compatibility() -> dict:
    """
    检查数据库兼容性
    
    Returns:
        兼容性检查结果
    """
    return await database.check_table_compatibility()


async def verify_db_data() -> dict:
    """
    验证数据库数据
    
    Returns:
        验证结果
    """
    return await database.verify_data_integrity()