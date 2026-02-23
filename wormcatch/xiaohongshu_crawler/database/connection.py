"""
模块名称: connection.py
模块描述: 数据库连接池管理模块，使用 psycopg2.pool 实现连接池
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，使用 psycopg2.pool 实现连接池
"""

import time
from contextlib import contextmanager
from typing import Dict, Generator, Optional, Any

import psycopg2
from psycopg2 import pool
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT, connection

from xiaohongshu_crawler.config import get_database_config
from xiaohongshu_crawler.utils.exceptions import DatabaseConnectionError
from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)


class DatabaseConnection:
    """
    数据库连接管理类

    职责:
        - 使用 psycopg2.pool 实现连接池
        - 提供连接获取/释放上下文管理器
        - 实现连接健康检查
        - 支持事务管理
        - 优雅关闭连接池

    使用示例:
        >>> db = DatabaseConnection()
        >>> with db.get_connection() as conn:
        ...     with conn.cursor() as cur:
        ...         cur.execute("SELECT 1")
        ...         result = cur.fetchone()

    Attributes:
        config: 数据库配置
        connection_pool: 连接池实例
        pool_size: 连接池大小
        max_overflow: 最大溢出连接数
    """

    _instance: Optional["DatabaseConnection"] = None

    def __new__(cls):
        """
        单例模式

        Returns:
            DatabaseConnection: 单例实例
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """
        初始化数据库连接池

        Raises:
            DatabaseConnectionError: 初始化失败时抛出
        """
        if self._initialized:
            return

        self.config = get_database_config()
        self.connection_pool: Optional[pool.ThreadedConnectionPool] = None
        self._initialized = False

        try:
            self._setup_connection_pool()
            self._initialized = True
            logger.info(f"DatabaseConnection initialized: {self.config.host}:{self.config.port}")
        except Exception as e:
            error_msg = f"Failed to initialize database connection: {e}"
            logger.error(error_msg)
            raise DatabaseConnectionError(error_msg)

    def _setup_connection_pool(self) -> None:
        """
        设置连接池

        Raises:
            DatabaseConnectionError: 设置失败时抛出
        """
        try:
            # 创建线程安全的连接池
            self.connection_pool = pool.ThreadedConnectionPool(
                minconn=1,
                maxconn=self.config.pool_size + self.config.max_overflow,
                **self.config.connection_dict
            )

            logger.info(
                f"Connection pool created: min=1, max={self.config.pool_size + self.config.max_overflow}"
            )

        except Exception as e:
            error_msg = f"Failed to create connection pool: {e}"
            logger.error(error_msg)
            raise DatabaseConnectionError(error_msg)

    @contextmanager
    def get_connection(self, autocommit: bool = False) -> Generator[connection, None, None]:
        """
        获取数据库连接（上下文管理器）

        Args:
            autocommit: 是否自动提交

        Yields:
            psycopg2.connection: 数据库连接对象

        Raises:
            DatabaseConnectionError: 获取连接失败时抛出

        Example:
            >>> with db.get_connection() as conn:
            ...     with conn.cursor() as cur:
            ...         cur.execute("SELECT 1")
        """
        if not self.connection_pool:
            raise DatabaseConnectionError("Connection pool not initialized")

        conn = None
        try:
            # 从连接池获取连接
            conn = self.connection_pool.getconn()
            if not conn:
                raise DatabaseConnectionError("Failed to get connection from pool")

            # 设置自动提交
            if autocommit:
                conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

            # 检查连接是否有效
            if not self._is_connection_valid(conn):
                # 连接无效，重新获取
                self.connection_pool.putconn(conn)
                conn = self.connection_pool.getconn()

            logger.debug("Database connection acquired")
            yield conn

        except Exception as e:
            error_msg = f"Database connection error: {e}"
            logger.error(error_msg)
            raise DatabaseConnectionError(error_msg)
        finally:
            if conn:
                try:
                    self.connection_pool.putconn(conn)
                    logger.debug("Database connection returned to pool")
                except Exception as e:
                    logger.warning(f"Failed to return connection to pool: {e}")

    @contextmanager
    def get_transaction(self) -> Generator[connection, None, None]:
        """
        获取事务连接（上下文管理器）

        Yields:
            psycopg2.connection: 数据库连接对象

        Raises:
            DatabaseConnectionError: 获取连接失败时抛出

        Example:
            >>> with db.get_transaction() as conn:
            ...     try:
            ...         with conn.cursor() as cur:
            ...             cur.execute("INSERT INTO table VALUES (%s)", (value,))
            ...         conn.commit()
            ...     except Exception:
            ...         conn.rollback()
            ...         raise
        """
        with self.get_connection(autocommit=False) as conn:
            try:
                yield conn
            except Exception as e:
                if conn:
                    conn.rollback()
                raise

    def health_check(self) -> Dict[str, Any]:
        """
        健康检查

        Returns:
            健康检查结果

        Raises:
            DatabaseConnectionError: 检查失败时抛出
        """
        start_time = time.time()
        success = False
        error = None

        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    result = cur.fetchone()
                    success = result == (1,)
        except Exception as e:
            error = str(e)
            logger.error(f"Health check failed: {e}")

        duration = time.time() - start_time

        return {
            "status": "healthy" if success else "unhealthy",
            "success": success,
            "error": error,
            "duration_ms": round(duration * 1000, 2),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def get_pool_status(self) -> Dict[str, Any]:
        """
        获取连接池状态

        Returns:
            连接池状态信息
        """
        if not self.connection_pool:
            return {"status": "not_initialized"}

        # 注意：psycopg2 的 ThreadedConnectionPool 没有直接暴露连接数信息
        # 这里使用占位符，实际项目中可以扩展
        return {
            "status": "active",
            "config": {
                "pool_size": self.config.pool_size,
                "max_overflow": self.config.max_overflow,
                "host": self.config.host,
                "database": self.config.database,
            },
        }

    def close(self) -> None:
        """
        关闭连接池

        优雅关闭所有连接
        """
        if self.connection_pool:
            try:
                self.connection_pool.closeall()
                logger.info("Connection pool closed")
            except Exception as e:
                logger.warning(f"Error closing connection pool: {e}")
            finally:
                self.connection_pool = None

    def _is_connection_valid(self, conn: connection) -> bool:
        """
        检查连接是否有效

        Args:
            conn: 数据库连接

        Returns:
            连接是否有效
        """
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        except Exception as e:
            logger.debug(f"Connection validation failed: {e}")
            return False

    def reset_pool(self) -> None:
        """
        重置连接池

        关闭现有连接池并重新创建
        """
        logger.info("Resetting database connection pool")
        self.close()
        self._setup_connection_pool()
        logger.info("Connection pool reset successfully")

    def __enter__(self):
        """
        上下文管理器入口

        Returns:
            self: 数据库连接实例
        """
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        上下文管理器出口

        Args:
            exc_type: 异常类型
            exc_val: 异常值
            exc_tb: 异常追踪
        """
        self.close()


# 全局数据库连接实例
_db_instance: Optional[DatabaseConnection] = None


def get_db_connection() -> DatabaseConnection:
    """
    获取数据库连接实例（单例模式）

    Returns:
        DatabaseConnection: 数据库连接实例

    Example:
        >>> db = get_db_connection()
        >>> with db.get_connection() as conn:
        ...     pass
    """
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseConnection()
    return _db_instance


def init_database() -> bool:
    """
    初始化数据库

    执行数据库初始化脚本

    Returns:
        是否初始化成功
    """
    logger.info("Initializing database...")

    try:
        db = get_db_connection()
        # 这里可以执行初始化脚本
        # 例如创建必要的表结构
        logger.info("Database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        return False


def shutdown_database() -> None:
    """
    关闭数据库连接

    优雅关闭数据库连接池
    """
    global _db_instance
    if _db_instance:
        _db_instance.close()
        _db_instance = None
        logger.info("Database shutdown completed")
