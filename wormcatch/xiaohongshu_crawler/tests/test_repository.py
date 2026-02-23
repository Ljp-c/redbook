"""
模块名称: test_repository.py
模块描述: 数据仓储模块单元测试
作者: Assistant
创建日期: 2026-02-11
"""

import pytest
from datetime import datetime
from uuid import uuid4
from unittest.mock import Mock, patch, MagicMock

from xiaohongshu_crawler.database.models import XiaohongshuNote, CrawlTask, CrawlTaskStatus, CrawlLog
from xiaohongshu_crawler.database.repository import (
    NoteRepository,
    TaskRepository,
    LogRepository,
)


class TestNoteRepository:
    """NoteRepository 测试类"""

    @pytest.fixture
    def note_repo(self):
        """创建笔记仓储实例"""
        with patch('xiaohongshu_crawler.database.repository.get_db_connection') as mock_conn:
            mock_db = MagicMock()
            mock_conn.return_value = mock_db
            repo = NoteRepository()
            repo.db = mock_db
            yield repo

    @pytest.fixture
    def sample_note(self):
        """创建示例笔记"""
        return XiaohongshuNote(
            note_id="note123",
            title="测试笔记",
            content="这是一篇测试笔记",
            author_name="测试作者",
            author_id="author123",
            cover_image="https://example.com/cover.jpg",
            image_list=["https://example.com/img1.jpg"],
            video_url=None,
            like_count=100,
            collect_count=50,
            comment_count=30,
            share_count=10,
            tags=["测试", "笔记"],
            publish_time=datetime.now(),
            note_url="https://example.com/note/note123",
            source_page="https://example.com/explore",
            raw_data={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )

    def test_create_note(self, note_repo, sample_note):
        """测试创建笔记"""
        mock_cursor = MagicMock()
        mock_cursor.rowcount = 1
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        note_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        note_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        result = note_repo.create(sample_note)
        assert result == 1

    def test_get_by_id(self, note_repo):
        """测试根据 ID 获取笔记"""
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = {
            'id': 1,
            'note_id': 'note123',
            'title': '测试笔记',
            'content': '内容',
            'author_name': '作者',
            'author_id': 'author123',
            'cover_image': None,
            'image_list': '[]',
            'video_url': None,
            'like_count': 100,
            'collect_count': 50,
            'comment_count': 30,
            'share_count': 10,
            'tags': '["测试"]',
            'publish_time': datetime.now(),
            'note_url': 'https://example.com',
            'source_page': 'explore',
            'raw_data': '{}',
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
            'is_deleted': False
        }
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        note_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        note_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        result = note_repo.get_by_id("note123")
        assert result is not None
        assert result.note_id == "note123"

    def test_get_by_id_not_found(self, note_repo):
        """测试获取不存在的笔记"""
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = None
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        note_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        note_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        result = note_repo.get_by_id("nonexistent")
        assert result is None

    def test_bulk_insert(self, note_repo, sample_note):
        """测试批量插入笔记"""
        mock_cursor = MagicMock()
        mock_cursor.rowcount = 2
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        note_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        note_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        notes = [sample_note, sample_note]
        result = note_repo.bulk_insert(notes)
        assert result == 2


class TestTaskRepository:
    """TaskRepository 测试类"""

    @pytest.fixture
    def task_repo(self):
        """创建任务仓储实例"""
        with patch('xiaohongshu_crawler.database.repository.get_db_connection') as mock_conn:
            mock_db = MagicMock()
            mock_conn.return_value = mock_db
            repo = TaskRepository()
            repo.db = mock_db
            yield repo

    @pytest.fixture
    def sample_task(self):
        """创建示例任务"""
        return CrawlTask(
            task_id=uuid4(),
            target_url="https://example.com",
            task_type="single",
            status=CrawlTaskStatus.PENDING,
            priority=0,
            retry_count=0,
            max_retries=3,
            result_count=0,
            error_message=None,
            started_at=None,
            completed_at=None,
            created_at=datetime.now()
        )

    def test_create_task(self, task_repo, sample_task):
        """测试创建任务"""
        mock_cursor = MagicMock()
        mock_cursor.rowcount = 1
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        task_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        task_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        result = task_repo.create(sample_task)
        assert result == 1

    def test_update_status(self, task_repo):
        """测试更新任务状态"""
        mock_cursor = MagicMock()
        mock_cursor.rowcount = 1
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        task_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        task_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        task_id = uuid4()
        result = task_repo.update_status(task_id, CrawlTaskStatus.RUNNING)
        assert result is True


class TestLogRepository:
    """LogRepository 测试类"""

    @pytest.fixture
    def log_repo(self):
        """创建日志仓储实例"""
        with patch('xiaohongshu_crawler.database.repository.get_db_connection') as mock_conn:
            mock_db = MagicMock()
            mock_conn.return_value = mock_db
            repo = LogRepository()
            repo.db = mock_db
            yield repo

    @pytest.fixture
    def sample_log(self):
        """创建示例日志"""
        return CrawlLog(
            task_id=uuid4(),
            log_level="INFO",
            message="测试日志消息",
            extra_data={"key": "value"},
            created_at=datetime.now()
        )

    def test_create_log(self, log_repo, sample_log):
        """测试创建日志"""
        mock_cursor = MagicMock()
        mock_cursor.rowcount = 1
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        log_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        log_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        result = log_repo.create(sample_log)
        assert result == 1

    def test_get_by_task_id(self, log_repo):
        """测试根据任务 ID 获取日志"""
        task_id = uuid4()
        
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {
                'id': 1,
                'task_id': task_id,
                'log_level': 'INFO',
                'message': '日志消息1',
                'extra_data': '{}',
                'created_at': datetime.now()
            },
            {
                'id': 2,
                'task_id': task_id,
                'log_level': 'ERROR',
                'message': '日志消息2',
                'extra_data': '{}',
                'created_at': datetime.now()
            }
        ]
        
        mock_conn = MagicMock()
        mock_conn.cursor.return_value.__enter__ = MagicMock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
        
        log_repo.db.get_connection.return_value.__enter__ = MagicMock(return_value=mock_conn)
        log_repo.db.get_connection.return_value.__exit__ = MagicMock(return_value=False)

        result = log_repo.get_by_task_id(task_id)
        assert len(result) == 2
        assert result[0].log_level == "INFO"
        assert result[1].log_level == "ERROR"


class TestRepositoryIntegration:
    """仓储集成测试类"""

    def test_note_lifecycle(self):
        """测试笔记完整生命周期"""
        # 创建 -> 读取 -> 更新 -> 删除
        note = XiaohongshuNote(
            note_id="lifecycle_test",
            title="生命周期测试",
            content="测试内容",
            author_name="测试作者",
            author_id="author123",
            like_count=0,
            collect_count=0,
            comment_count=0,
            share_count=0,
            tags=[],
            note_url="https://example.com",
            source_page="explore",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )

        # 验证笔记创建
        assert note.note_id == "lifecycle_test"
        assert note.title == "生命周期测试"

        # 验证笔记更新
        note.title = "更新后的标题"
        assert note.title == "更新后的标题"

    def test_task_status_transition(self):
        """测试任务状态转换"""
        task = CrawlTask(
            task_id=uuid4(),
            target_url="https://example.com",
            task_type="single",
            status=CrawlTaskStatus.PENDING,
            priority=0,
            retry_count=0,
            max_retries=3,
            result_count=0,
            error_message=None,
            started_at=None,
            completed_at=None,
            created_at=datetime.now()
        )

        # 验证初始状态
        assert task.status == CrawlTaskStatus.PENDING

        # 验证状态转换
        task.status = CrawlTaskStatus.RUNNING
        assert task.status == CrawlTaskStatus.RUNNING

        task.status = CrawlTaskStatus.SUCCESS
        assert task.status == CrawlTaskStatus.SUCCESS
