"""
模块名称: database/__init__.py
模块描述: 数据库模块初始化
作者: Assistant
创建日期: 2026-02-18
"""

from src.database.base import Base
from src.models import Topic, TopicTrend, CrawlLog, User
from .database import (
    Database,
    database,
    init_db,
    close_db,
    get_db_session,
    check_db_compatibility,
    verify_db_data
)
from .migrations import (
    DatabaseMigrator,
    database_migrator,
    run_migration,
    create_missing_tables,
    verify_migration
)
from .utils import (
    save_topic,
    save_topic_trend,
    save_crawl_log,
    get_topic_by_id,
    get_all_topics,
    get_topics_by_category,
    get_topic_trends,
    get_crawl_logs,
    delete_topic,
    delete_topic_trends,
    delete_old_logs,
    get_database_stats,
    check_database_health
)

__all__ = [
    "Base",
    "Topic",
    "TopicTrend",
    "CrawlLog",
    "User",
    "Database",
    "database",
    "init_db",
    "close_db",
    "get_db_session",
    "check_db_compatibility",
    "verify_db_data",
    "DatabaseMigrator",
    "database_migrator",
    "run_migration",
    "create_missing_tables",
    "verify_migration",
    "save_topic",
    "save_topic_trend",
    "save_crawl_log",
    "get_topic_by_id",
    "get_all_topics",
    "get_topics_by_category",
    "get_topic_trends",
    "get_crawl_logs",
    "delete_topic",
    "delete_topic_trends",
    "delete_old_logs",
    "get_database_stats",
    "check_database_health"
]
