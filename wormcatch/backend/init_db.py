"""
数据库初始化脚本 - 兼容SQLite
"""

import asyncio
import sqlite3
from pathlib import Path


async def init_sqlite_database():
    """初始化SQLite数据库"""
    
    db_path = Path("app/database.db")
    
    if db_path.exists():
        print(f"数据库已存在: {db_path}")
        print("删除并重新创建数据库...")
        db_path.unlink()
        print("已删除旧数据库")
    
    print("正在创建数据库...")
    
    # 创建数据库目录
    db_path.parent.mkdir(exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("创建用户表...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            hashed_password TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    print("创建话题表...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS xhs_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_name TEXT NOT NULL,
            topic_tag TEXT,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(topic_name, topic_tag)
        )
    ''')
    
    print("创建话题趋势表...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS topic_trends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id INTEGER NOT NULL,
            record_date DATE NOT NULL,
            heat_value INTEGER DEFAULT 0,
            note_count INTEGER DEFAULT 0,
            crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (topic_id) REFERENCES xhs_topics(id)
        )
    ''')
    
    print("创建分类表...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            display_order INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    print("创建爬虫日志表...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS crawl_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT NOT NULL UNIQUE,
            status TEXT DEFAULT 'pending',
            start_time TIMESTAMP,
            end_time TIMESTAMP,
            topics_count INTEGER DEFAULT 0,
            error_message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    print("创建索引...")
    cursor.execute('CREATE INDEX IF NOT EXISTS ix_topic_category ON xhs_topics(category)')
    cursor.execute('CREATE INDEX IF NOT EXISTS ix_topic_created_at ON xhs_topics(created_at)')
    cursor.execute('CREATE INDEX IF NOT EXISTS ix_trend_topic_id ON topic_trends(topic_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS ix_trend_record_date ON topic_trends(record_date)')
    
    conn.commit()
    conn.close()
    
    print(f"数据库初始化完成: {db_path}")
    print("✅ 所有表创建成功！")


if __name__ == "__main__":
    asyncio.run(init_sqlite_database())
