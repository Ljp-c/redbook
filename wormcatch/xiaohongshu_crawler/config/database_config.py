"""
模块名称: database_config.py
模块描述: PostgreSQL 数据库连接配置模块，管理连接池和SSL选项
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，支持连接池和SSL配置
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Optional, Union

from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


@dataclass(frozen=True)
class DatabaseConfig:
    """
    数据库配置类

    职责:
        - 管理 PostgreSQL 数据库连接参数
        - 支持连接池配置
        - 支持 SSL 连接选项
        - 提供连接字符串生成方法

    Attributes:
        host (str): 数据库主机地址
        port (int): 数据库端口
        database (str): 数据库名称
        username (str): 数据库用户名
        password (str): 数据库密码
        pool_size (int): 连接池大小
        max_overflow (int): 连接池最大溢出连接数
        pool_timeout (int): 连接池超时时间(秒)
        pool_recycle (int): 连接回收时间(秒)
        ssl_mode (str): SSL 模式
        ssl_ca (Optional[str]): SSL CA 证书路径
        ssl_cert (Optional[str]): SSL 客户端证书路径
        ssl_key (Optional[str]): SSL 客户端密钥路径
        echo (bool): 是否打印SQL语句(调试用)

    Example:
        >>> config = DatabaseConfig()
        >>> print(config.connection_string)
        'postgresql://user:pass@localhost:5432/dbname'
    """

    # 基础连接参数
    host: str = field(default_factory=lambda: os.getenv("DB_HOST", "localhost"))
    port: int = field(default_factory=lambda: int(os.getenv("DB_PORT", "5432")))
    database: str = field(
        default_factory=lambda: os.getenv("DB_NAME", "xiaohongshu_crawler")
    )
    username: str = field(default_factory=lambda: os.getenv("DB_USER", "postgres"))
    password: str = field(default_factory=lambda: os.getenv("DB_PASSWORD", ""))

    # 连接池配置
    pool_size: int = field(
        default_factory=lambda: int(os.getenv("DB_POOL_SIZE", "10"))
    )
    max_overflow: int = field(
        default_factory=lambda: int(os.getenv("DB_MAX_OVERFLOW", "20"))
    )
    pool_timeout: int = field(
        default_factory=lambda: int(os.getenv("DB_POOL_TIMEOUT", "30"))
    )
    pool_recycle: int = field(
        default_factory=lambda: int(os.getenv("DB_POOL_RECYCLE", "3600"))
    )

    # SSL 配置
    ssl_mode: str = field(
        default_factory=lambda: os.getenv("DB_SSL_MODE", "prefer")
    )
    ssl_ca: Optional[str] = field(
        default_factory=lambda: os.getenv("DB_SSL_CA")
    )
    ssl_cert: Optional[str] = field(
        default_factory=lambda: os.getenv("DB_SSL_CERT")
    )
    ssl_key: Optional[str] = field(
        default_factory=lambda: os.getenv("DB_SSL_KEY")
    )

    # 调试配置
    echo: bool = field(
        default_factory=lambda: os.getenv("DB_ECHO", "false").lower() == "true"
    )

    @property
    def connection_string(self) -> str:
        """
        构建 SQLAlchemy 连接字符串

        Returns:
            str: PostgreSQL 连接字符串
        """
        ssl_params = []
        if self.ssl_mode:
            ssl_params.append(f"sslmode={self.ssl_mode}")
        if self.ssl_ca:
            ssl_params.append(f"sslrootcert={self.ssl_ca}")
        if self.ssl_cert:
            ssl_params.append(f"sslcert={self.ssl_cert}")
        if self.ssl_key:
            ssl_params.append(f"sslkey={self.ssl_key}")

        ssl_part = " " + " ".join(ssl_params) if ssl_params else ""

        return (
            f"postgresql://{self.username}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
            f"{ssl_part}"
        )

    @property
    def async_connection_string(self) -> str:
        """
        构建异步 SQLAlchemy 连接字符串

        Returns:
            str: PostgreSQL 异步连接字符串
        """
        return self.connection_string.replace("postgresql://", "postgresql+asyncpg://")

    @property
    def connection_dict(self) -> Dict[str, Union[str, int, bool]]:
        """
        返回连接参数字典（用于 psycopg2）

        Returns:
            dict: 包含连接参数的字典
        """
        params = {
            "host": self.host,
            "port": self.port,
            "database": self.database,
            "user": self.username,
            "password": self.password,
            "sslmode": self.ssl_mode,
        }

        if self.ssl_ca:
            params["sslrootcert"] = self.ssl_ca
        if self.ssl_cert:
            params["sslcert"] = self.ssl_cert
        if self.ssl_key:
            params["sslkey"] = self.ssl_key

        return params

    @property
    def pool_kwargs(self) -> Dict[str, Union[int, bool]]:
        """
        返回连接池配置字典

        Returns:
            dict: 连接池配置参数
        """
        return {
            "pool_size": self.pool_size,
            "max_overflow": self.max_overflow,
            "pool_timeout": self.pool_timeout,
            "pool_recycle": self.pool_recycle,
            "echo": self.echo,
        }

    def __post_init__(self):
        """
        配置校验

        Raises:
            ValueError: 配置无效时抛出
        """
        if not self.host:
            raise ValueError("Database host cannot be empty")
        if not self.database:
            raise ValueError("Database name cannot be empty")
        if not self.username:
            raise ValueError("Database username cannot be empty")

        # 验证 SSL 模式
        valid_ssl_modes = [
            "disable", "allow", "prefer", "require", "verify-ca", "verify-full"
        ]
        if self.ssl_mode not in valid_ssl_modes:
            raise ValueError(
                f"Invalid SSL mode: {self.ssl_mode}. "
                f"Valid modes: {', '.join(valid_ssl_modes)}"
            )

        # 验证连接池参数
        if self.pool_size < 0:
            raise ValueError("Pool size must be non-negative")
        if self.max_overflow < 0:
            raise ValueError("Max overflow must be non-negative")
        if self.pool_timeout < 0:
            raise ValueError("Pool timeout must be non-negative")
        if self.pool_recycle < 0:
            raise ValueError("Pool recycle must be non-negative")


# 全局配置实例缓存
_db_config_instance: Optional[DatabaseConfig] = None


def get_database_config() -> DatabaseConfig:
    """
    获取数据库配置实例（单例模式）

    Returns:
        DatabaseConfig: 数据库配置实例

    Example:
        >>> config = get_database_config()
        >>> print(config.host)
        'localhost'
    """
    global _db_config_instance
    if _db_config_instance is None:
        _db_config_instance = DatabaseConfig()
    return _db_config_instance


def reload_database_config() -> DatabaseConfig:
    """
    重新加载数据库配置

    Returns:
        DatabaseConfig: 新的数据库配置实例
    """
    global _db_config_instance
    _db_config_instance = DatabaseConfig()
    return _db_config_instance
