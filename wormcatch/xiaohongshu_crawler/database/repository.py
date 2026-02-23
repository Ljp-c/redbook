"""
模块名称: repository.py
模块描述: 数据仓储层，使用 psycopg2 实现 CRUD 操作
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，使用 psycopg2 实现 CRUD 操作
"""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from xiaohongshu_crawler.database.connection import get_db_connection
from xiaohongshu_crawler.database.models import CrawlLog, CrawlTask, XiaohongshuNote
from xiaohongshu_crawler.utils.exceptions import DatabaseConnectionError
from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)


class BaseRepository:
    """
    基础仓储类

    职责:
        - 提供通用的数据库操作方法
        - 管理数据库连接
        - 处理事务

    Attributes:
        table_name: 表名
        db: 数据库连接实例
    """

    def __init__(self, table_name: str):
        """
        初始化基础仓储

        Args:
            table_name: 表名
        """
        self.table_name = table_name
        self.db = get_db_connection()

    def _execute_query(
        self, query: str, params: Optional[Dict[str, Any]] = None
    ) -> Any:
        """
        执行查询

        Args:
            query: SQL查询语句
            params: 查询参数

        Returns:
            查询结果

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                try:
                    cur.execute(query, params)
                    return cur
                except Exception as e:
                    error_msg = f"Failed to execute query: {e}\nQuery: {query}"
                    logger.error(error_msg)
                    raise DatabaseConnectionError(error_msg)

    def _execute_transaction(self, queries: List[tuple]) -> bool:
        """
        执行事务

        Args:
            queries: 查询列表，每个元素为 (query, params)

        Returns:
            是否执行成功

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        with self.db.get_transaction() as conn:
            try:
                for query, params in queries:
                    with conn.cursor() as cur:
                        cur.execute(query, params)
                conn.commit()
                return True
            except Exception as e:
                error_msg = f"Transaction failed: {e}"
                logger.error(error_msg)
                conn.rollback()
                raise DatabaseConnectionError(error_msg)


class NoteRepository(BaseRepository):
    """
    小红书笔记仓储类

    职责:
        - 实现笔记的 CRUD 操作
        - 支持批量操作
        - 提供数据查询方法

    Attributes:
        table_name: 表名
    """

    def __init__(self):
        """
        初始化笔记仓储
        """
        super().__init__("xiaohongshu_notes")

    def create(self, note: XiaohongshuNote) -> int:
        """
        创建笔记

        Args:
            note: 笔记实例

        Returns:
            影响的行数

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        INSERT INTO xiaohongshu_notes (
            note_id, title, content, author_name, author_id, 
            cover_image, image_list, video_url, like_count, collect_count, 
            comment_count, share_count, tags, publish_time, note_url, 
            source_page, raw_data, created_at, updated_at, is_deleted
        ) VALUES (
            %(note_id)s, %(title)s, %(content)s, %(author_name)s, %(author_id)s, 
            %(cover_image)s, %(image_list)s, %(video_url)s, %(like_count)s, %(collect_count)s, 
            %(comment_count)s, %(share_count)s, %(tags)s, %(publish_time)s, %(note_url)s, 
            %(source_page)s, %(raw_data)s, %(created_at)s, %(updated_at)s, %(is_deleted)s
        )
        """

        params = {
            "note_id": note.note_id,
            "title": note.title,
            "content": note.content,
            "author_name": note.author_name,
            "author_id": note.author_id,
            "cover_image": note.cover_image,
            "image_list": json.dumps(note.image_list),
            "video_url": note.video_url,
            "like_count": note.like_count,
            "collect_count": note.collect_count,
            "comment_count": note.comment_count,
            "share_count": note.share_count,
            "tags": json.dumps(note.tags),
            "publish_time": note.publish_time,
            "note_url": note.note_url,
            "source_page": note.source_page,
            "raw_data": json.dumps(note.raw_data),
            "created_at": note.created_at,
            "updated_at": note.updated_at,
            "is_deleted": note.is_deleted,
        }

        cur = self._execute_query(query, params)
        return cur.rowcount

    def get_by_id(self, note_id: str) -> Optional[XiaohongshuNote]:
        """
        根据笔记ID获取笔记

        Args:
            note_id: 笔记ID

        Returns:
            笔记实例或 None

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        SELECT * FROM xiaohongshu_notes WHERE note_id = %(note_id)s AND is_deleted = false
        """

        cur = self._execute_query(query, {"note_id": note_id})
        row = cur.fetchone()

        if not row:
            return None

        return self._row_to_note(row)

    def get_all(self, limit: int = 100, offset: int = 0) -> List[XiaohongshuNote]:
        """
        获取所有笔记

        Args:
            limit: 限制数量
            offset: 偏移量

        Returns:
            笔记列表

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        SELECT * FROM xiaohongshu_notes 
        WHERE is_deleted = false 
        ORDER BY created_at DESC 
        LIMIT %(limit)s OFFSET %(offset)s
        """

        cur = self._execute_query(query, {"limit": limit, "offset": offset})
        rows = cur.fetchall()

        return [self._row_to_note(row) for row in rows]

    def update(self, note: XiaohongshuNote) -> bool:
        """
        更新笔记

        Args:
            note: 笔记实例

        Returns:
            是否更新成功

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        UPDATE xiaohongshu_notes SET
            title = %(title)s, 
            content = %(content)s, 
            author_name = %(author_name)s, 
            author_id = %(author_id)s, 
            cover_image = %(cover_image)s, 
            image_list = %(image_list)s, 
            video_url = %(video_url)s, 
            like_count = %(like_count)s, 
            collect_count = %(collect_count)s, 
            comment_count = %(comment_count)s, 
            share_count = %(share_count)s, 
            tags = %(tags)s, 
            publish_time = %(publish_time)s, 
            note_url = %(note_url)s, 
            source_page = %(source_page)s, 
            raw_data = %(raw_data)s, 
            updated_at = %(updated_at)s
        WHERE note_id = %(note_id)s AND is_deleted = false
        """

        params = {
            "title": note.title,
            "content": note.content,
            "author_name": note.author_name,
            "author_id": note.author_id,
            "cover_image": note.cover_image,
            "image_list": json.dumps(note.image_list),
            "video_url": note.video_url,
            "like_count": note.like_count,
            "collect_count": note.collect_count,
            "comment_count": note.comment_count,
            "share_count": note.share_count,
            "tags": json.dumps(note.tags),
            "publish_time": note.publish_time,
            "note_url": note.note_url,
            "source_page": note.source_page,
            "raw_data": json.dumps(note.raw_data),
            "updated_at": note.updated_at,
            "note_id": note.note_id,
        }

        cur = self._execute_query(query, params)
        return cur.rowcount > 0

    def delete(self, note_id: str) -> bool:
        """
        删除笔记（软删除）

        Args:
            note_id: 笔记ID

        Returns:
            是否删除成功

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        UPDATE xiaohongshu_notes SET 
            is_deleted = true, 
            updated_at = %(updated_at)s 
        WHERE note_id = %(note_id)s AND is_deleted = false
        """

        params = {
            "note_id": note_id,
            "updated_at": datetime.now(),
        }

        cur = self._execute_query(query, params)
        return cur.rowcount > 0

    def upsert(self, note: XiaohongshuNote) -> int:
        """
        插入或更新笔记

        Args:
            note: 笔记实例

        Returns:
            影响的行数

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        # 检查是否存在
        existing = self.get_by_id(note.note_id)

        if existing:
            return 1 if self.update(note) else 0
        else:
            return self.create(note)

    def bulk_insert(self, notes: List[XiaohongshuNote]) -> int:
        """
        批量插入笔记

        Args:
            notes: 笔记列表

        Returns:
            插入的数量

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        if not notes:
            return 0

        # 构建批量插入语句
        values = []
        params = {}

        for i, note in enumerate(notes):
            values.append(f"(%(note_id_{i})s, %(title_{i})s, %(content_{i})s, %(author_name_{i})s, %(author_id_{i})s, %(cover_image_{i})s, %(image_list_{i})s, %(video_url_{i})s, %(like_count_{i})s, %(collect_count_{i})s, %(comment_count_{i})s, %(share_count_{i})s, %(tags_{i})s, %(publish_time_{i})s, %(note_url_{i})s, %(source_page_{i})s, %(raw_data_{i})s, %(created_at_{i})s, %(updated_at_{i})s, %(is_deleted_{i})s)")

            # 构建参数
            params.update({
                f"note_id_{i}": note.note_id,
                f"title_{i}": note.title,
                f"content_{i}": note.content,
                f"author_name_{i}": note.author_name,
                f"author_id_{i}": note.author_id,
                f"cover_image_{i}": note.cover_image,
                f"image_list_{i}": json.dumps(note.image_list),
                f"video_url_{i}": note.video_url,
                f"like_count_{i}": note.like_count,
                f"collect_count_{i}": note.collect_count,
                f"comment_count_{i}": note.comment_count,
                f"share_count_{i}": note.share_count,
                f"tags_{i}": json.dumps(note.tags),
                f"publish_time_{i}": note.publish_time,
                f"note_url_{i}": note.note_url,
                f"source_page_{i}": note.source_page,
                f"raw_data_{i}": json.dumps(note.raw_data),
                f"created_at_{i}": note.created_at,
                f"updated_at_{i}": note.updated_at,
                f"is_deleted_{i}": note.is_deleted,
            })

        query = f"""
        INSERT INTO xiaohongshu_notes (
            note_id, title, content, author_name, author_id, 
            cover_image, image_list, video_url, like_count, collect_count, 
            comment_count, share_count, tags, publish_time, note_url, 
            source_page, raw_data, created_at, updated_at, is_deleted
        ) VALUES {', '.join(values)}
        ON CONFLICT (note_id) DO UPDATE SET
            title = EXCLUDED.title,
            content = EXCLUDED.content,
            author_name = EXCLUDED.author_name,
            author_id = EXCLUDED.author_id,
            cover_image = EXCLUDED.cover_image,
            image_list = EXCLUDED.image_list,
            video_url = EXCLUDED.video_url,
            like_count = EXCLUDED.like_count,
            collect_count = EXCLUDED.collect_count,
            comment_count = EXCLUDED.comment_count,
            share_count = EXCLUDED.share_count,
            tags = EXCLUDED.tags,
            publish_time = EXCLUDED.publish_time,
            note_url = EXCLUDED.note_url,
            source_page = EXCLUDED.source_page,
            raw_data = EXCLUDED.raw_data,
            updated_at = EXCLUDED.updated_at
        """

        cur = self._execute_query(query, params)
        return cur.rowcount

    def _row_to_note(self, row) -> XiaohongshuNote:
        """
        将数据库行转换为笔记实例

        Args:
            row: 数据库行

        Returns:
            笔记实例
        """
        # 假设 row 是一个字典或具有索引访问的对象
        if hasattr(row, "_asdict"):
            row = row._asdict()
        elif not isinstance(row, dict):
            # 假设是元组，需要根据列顺序映射
            columns = [
                'id', 'note_id', 'title', 'content', 'author_name', 'author_id',
                'cover_image', 'image_list', 'video_url', 'like_count', 'collect_count',
                'comment_count', 'share_count', 'tags', 'publish_time', 'note_url',
                'source_page', 'raw_data', 'created_at', 'updated_at', 'is_deleted'
            ]
            row = dict(zip(columns, row))

        # 解析 JSON 字段
        if isinstance(row.get('image_list'), str):
            row['image_list'] = json.loads(row['image_list'])
        if isinstance(row.get('tags'), str):
            row['tags'] = json.loads(row['tags'])
        if isinstance(row.get('raw_data'), str):
            row['raw_data'] = json.loads(row['raw_data'])

        return XiaohongshuNote(**row)


class TaskRepository(BaseRepository):
    """
    爬取任务仓储类

    职责:
        - 实现任务的 CRUD 操作
        - 提供任务状态管理
        - 支持任务查询

    Attributes:
        table_name: 表名
    """

    def __init__(self):
        """
        初始化任务仓储
        """
        super().__init__("crawl_tasks")

    def create(self, task: CrawlTask) -> int:
        """
        创建任务

        Args:
            task: 任务实例

        Returns:
            影响的行数

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        INSERT INTO crawl_tasks (
            task_id, target_url, task_type, status, priority, 
            retry_count, max_retries, result_count, error_message, 
            started_at, completed_at, created_at
        ) VALUES (
            %(task_id)s, %(target_url)s, %(task_type)s, %(status)s, %(priority)s, 
            %(retry_count)s, %(max_retries)s, %(result_count)s, %(error_message)s, 
            %(started_at)s, %(completed_at)s, %(created_at)s
        )
        """

        params = {
            "task_id": task.task_id,
            "target_url": task.target_url,
            "task_type": task.task_type,
            "status": task.status,
            "priority": task.priority,
            "retry_count": task.retry_count,
            "max_retries": task.max_retries,
            "result_count": task.result_count,
            "error_message": task.error_message,
            "started_at": task.started_at,
            "completed_at": task.completed_at,
            "created_at": task.created_at,
        }

        cur = self._execute_query(query, params)
        return cur.rowcount

    def get_by_id(self, task_id: UUID) -> Optional[CrawlTask]:
        """
        根据任务ID获取任务

        Args:
            task_id: 任务ID

        Returns:
            任务实例或 None

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        SELECT * FROM crawl_tasks WHERE task_id = %(task_id)s
        """

        cur = self._execute_query(query, {"task_id": task_id})
        row = cur.fetchone()

        if not row:
            return None

        return self._row_to_task(row)

    def update_status(self, task_id: UUID, status: str, error_message: Optional[str] = None) -> bool:
        """
        更新任务状态

        Args:
            task_id: 任务ID
            status: 新状态
            error_message: 错误信息

        Returns:
            是否更新成功

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        UPDATE crawl_tasks SET 
            status = %(status)s, 
            error_message = %(error_message)s
        WHERE task_id = %(task_id)s
        """

        params = {
            "task_id": task_id,
            "status": status,
            "error_message": error_message,
        }

        cur = self._execute_query(query, params)
        return cur.rowcount > 0

    def _row_to_task(self, row) -> CrawlTask:
        """
        将数据库行转换为任务实例

        Args:
            row: 数据库行

        Returns:
            任务实例
        """
        if hasattr(row, "_asdict"):
            row = row._asdict()
        elif not isinstance(row, dict):
            columns = [
                'id', 'task_id', 'target_url', 'task_type', 'status',
                'priority', 'retry_count', 'max_retries', 'result_count',
                'error_message', 'started_at', 'completed_at', 'created_at'
            ]
            row = dict(zip(columns, row))

        return CrawlTask(**row)


class LogRepository(BaseRepository):
    """
    爬取日志仓储类

    职责:
        - 实现日志的 CRUD 操作
        - 提供日志查询方法

    Attributes:
        table_name: 表名
    """

    def __init__(self):
        """
        初始化日志仓储
        """
        super().__init__("crawl_logs")

    def create(self, log: CrawlLog) -> int:
        """
        创建日志

        Args:
            log: 日志实例

        Returns:
            影响的行数

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        INSERT INTO crawl_logs (
            task_id, log_level, message, extra_data, created_at
        ) VALUES (
            %(task_id)s, %(log_level)s, %(message)s, %(extra_data)s, %(created_at)s
        )
        """

        params = {
            "task_id": log.task_id,
            "log_level": log.log_level,
            "message": log.message,
            "extra_data": json.dumps(log.extra_data),
            "created_at": log.created_at,
        }

        cur = self._execute_query(query, params)
        return cur.rowcount

    def get_by_task_id(self, task_id: UUID, limit: int = 100) -> List[CrawlLog]:
        """
        根据任务ID获取日志

        Args:
            task_id: 任务ID
            limit: 限制数量

        Returns:
            日志列表

        Raises:
            DatabaseConnectionError: 执行失败时抛出
        """
        query = """
        SELECT * FROM crawl_logs 
        WHERE task_id = %(task_id)s 
        ORDER BY created_at DESC 
        LIMIT %(limit)s
        """

        cur = self._execute_query(query, {"task_id": task_id, "limit": limit})
        rows = cur.fetchall()

        return [self._row_to_log(row) for row in rows]

    def _row_to_log(self, row) -> CrawlLog:
        """
        将数据库行转换为日志实例

        Args:
            row: 数据库行

        Returns:
            日志实例
        """
        if hasattr(row, "_asdict"):
            row = row._asdict()
        elif not isinstance(row, dict):
            columns = ['id', 'task_id', 'log_level', 'message', 'extra_data', 'created_at']
            row = dict(zip(columns, row))

        if isinstance(row.get('extra_data'), str):
            row['extra_data'] = json.loads(row['extra_data'])

        return CrawlLog(**row)


# 全局仓储实例
_note_repo: Optional[NoteRepository] = None
_task_repo: Optional[TaskRepository] = None
_log_repo: Optional[LogRepository] = None


def get_note_repository() -> NoteRepository:
    """
    获取笔记仓储实例

    Returns:
        笔记仓储实例
    """
    global _note_repo
    if _note_repo is None:
        _note_repo = NoteRepository()
    return _note_repo


def get_task_repository() -> TaskRepository:
    """
    获取任务仓储实例

    Returns:
        任务仓储实例
    """
    global _task_repo
    if _task_repo is None:
        _task_repo = TaskRepository()
    return _task_repo


def get_log_repository() -> LogRepository:
    """
    获取日志仓储实例

    Returns:
        日志仓储实例
    """
    global _log_repo
    if _log_repo is None:
        _log_repo = LogRepository()
    return _log_repo
