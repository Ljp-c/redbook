"""
模块名称: migrations.py
模块描述: 数据库迁移工具
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Dict, Any

from src.database import database
from src.utils import retry_decorator

logger = logging.getLogger(__name__)


class DatabaseMigrator:
    """
    数据库迁移器
    
    处理数据库版本升级和数据迁移
    """
    
    def __init__(self):
        """
        初始化迁移器
        """
        self.migrations = {
            "v1_to_v2": self._migrate_v1_to_v2,
            "v2_to_v3": self._migrate_v2_to_v3
        }
        logger.info("数据库迁移器初始化")
        
    @retry_decorator
    async def migrate(self, from_version: str, to_version: str) -> Dict[str, Any]:
        """
        执行迁移
        
        Args:
            from_version: 源版本
            to_version: 目标版本
            
        Returns:
            迁移结果
        """
        try:
            migration_key = f"{from_version}_to_{to_version}"
            
            if migration_key not in self.migrations:
                raise ValueError(f"不支持从 {from_version} 迁移到 {to_version}")
                
            migration_func = self.migrations[migration_key]
            result = await migration_func()
            
            logger.info(f"成功从 {from_version} 迁移到 {to_version}")
            return result
            
        except Exception as e:
            error_msg = f"迁移失败: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "error": str(e)}
            
    async def _migrate_v1_to_v2(self) -> Dict[str, Any]:
        """
        从版本1迁移到版本2
        
        Returns:
            迁移结果
        """
        try:
            async with database.engine.begin() as conn:
                # 检查 topics 表是否存在
                result = await conn.execute(
                    "SELECT 1 FROM information_schema.tables WHERE table_name = 'topics'"
                )
                
                if not result.scalar():
                    return {"success": False, "error": "topics 表不存在"}
                    
                # 添加 category 列
                await conn.execute(
                    "ALTER TABLE topics ADD COLUMN IF NOT EXISTS category VARCHAR(64) DEFAULT ''"
                )
                
                # 更新空值
                await conn.execute(
                    "UPDATE topics SET category = '' WHERE category IS NULL"
                )
                
                return {
                    "success": True,
                    "message": "从版本1迁移到版本2完成",
                    "changes": ["添加 category 列"]
                }
                
        except Exception as e:
            logger.error(f"从版本1迁移到版本2失败: {str(e)}")
            raise
            
    async def _migrate_v2_to_v3(self) -> Dict[str, Any]:
        """
        从版本2迁移到版本3
        
        Returns:
            迁移结果
        """
        try:
            async with database.engine.begin() as conn:
                # 检查 topic_trends 表是否存在
                result = await conn.execute(
                    "SELECT 1 FROM information_schema.tables WHERE table_name = 'topic_trends'"
                )
                
                if not result.scalar():
                    return {"success": False, "error": "topic_trends 表不存在"}
                    
                # 添加 note_count 列
                await conn.execute(
                    "ALTER TABLE topic_trends ADD COLUMN IF NOT EXISTS note_count INTEGER DEFAULT 0"
                )
                
                # 更新空值
                await conn.execute(
                    "UPDATE topic_trends SET note_count = 0 WHERE note_count IS NULL"
                )
                
                return {
                    "success": True,
                    "message": "从版本2迁移到版本3完成",
                    "changes": ["添加 note_count 列"]
                }
                
        except Exception as e:
            logger.error(f"从版本2迁移到版本3失败: {str(e)}")
            raise
            
    async def create_missing_tables(self) -> Dict[str, Any]:
        """
        创建缺失的表
        
        Returns:
            创建结果
        """
        try:
            async with database.engine.begin() as conn:
                # 创建 topics 表
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS topics (
                        id SERIAL PRIMARY KEY,
                        topic_id VARCHAR(64) UNIQUE NOT NULL,
                        topic_name VARCHAR(255) NOT NULL,
                        topic_tag VARCHAR(64) NOT NULL,
                        category VARCHAR(64) NOT NULL,
                        heat_value INTEGER NOT NULL,
                        note_count INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # 创建 topic_trends 表
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS topic_trends (
                        id SERIAL PRIMARY KEY,
                        topic_id INTEGER NOT NULL,
                        record_date TIMESTAMP NOT NULL,
                        heat_value INTEGER NOT NULL,
                        note_count INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # 创建 crawl_logs 表
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS crawl_logs (
                        id SERIAL PRIMARY KEY,
                        task_name VARCHAR(255) NOT NULL,
                        task_id VARCHAR(64) NOT NULL,
                        status VARCHAR(32) NOT NULL,
                        error_message TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                return {
                    "success": True,
                    "message": "表创建完成"
                }
                
        except Exception as e:
            logger.error(f"创建表失败: {str(e)}")
            raise
            
    async def verify_migration(self) -> Dict[str, Any]:
        """
        验证迁移
        
        Returns:
            验证结果
        """
        try:
            # 检查兼容性
            compatibility = await database.check_table_compatibility()
            
            # 检查数据完整性
            data_integrity = await database.verify_data_integrity()
            
            return {
                "success": True,
                "compatibility": compatibility,
                "data_integrity": data_integrity
            }
            
        except Exception as e:
            logger.error(f"验证迁移失败: {str(e)}")
            raise


# 全局迁移器实例
database_migrator = DatabaseMigrator()


async def run_migration(from_version: str, to_version: str) -> Dict[str, Any]:
    """
    执行迁移
    
    Args:
        from_version: 源版本
        to_version: 目标版本
        
    Returns:
        迁移结果
    """
    return await database_migrator.migrate(from_version, to_version)


async def create_missing_tables() -> Dict[str, Any]:
    """
    创建缺失的表
    
    Returns:
        创建结果
    """
    return await database_migrator.create_missing_tables()


async def verify_migration() -> Dict[str, Any]:
    """
    验证迁移
    
    Returns:
        验证结果
    """
    return await database_migrator.verify_migration()
