"""
模块名称: storage_service.py
模块描述: 存储服务，负责数据持久化和文件存储
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本
"""

import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from xiaohongshu_crawler.config import get_settings
from xiaohongshu_crawler.database.repository import CrawlTaskRepository, NoteRepository
from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)


class StorageService:
    """
    存储服务类

    职责:
        - 管理数据持久化到数据库
        - 支持数据导出到文件
        - 管理文件存储路径
        - 提供数据备份功能

    使用示例:
        >>> service = StorageService()
        >>> service.export_to_json(notes, "output.json")
        >>> service.export_to_csv(notes, "output.csv")

    Attributes:
        settings: 应用配置
        note_repo: 笔记仓储
        task_repo: 任务仓储
        storage_path: 文件存储路径
    """

    def __init__(self, storage_path: Optional[str] = None):
        """
        初始化存储服务

        Args:
            storage_path: 文件存储路径，默认使用项目目录下的 data 文件夹
        """
        self.settings = get_settings()
        self.note_repo = NoteRepository()
        self.task_repo = CrawlTaskRepository()

        # 设置存储路径
        if storage_path:
            self.storage_path = Path(storage_path)
        else:
            self.storage_path = self.settings.project_root / "data"

        # 确保存储目录存在
        self.storage_path.mkdir(parents=True, exist_ok=True)

        logger.info(f"StorageService initialized with path: {self.storage_path}")

    def save_note(self, note_data: Dict[str, Any]) -> bool:
        """
        保存单个笔记到数据库

        Args:
            note_data: 笔记数据

        Returns:
            是否保存成功
        """
        try:
            # 检查是否已存在
            existing = self.note_repo.get_by_note_id(note_data.get("note_id"))
            if existing:
                logger.debug(f"Note {note_data.get('note_id')} already exists, skipping")
                return False

            self.note_repo.create(note_data)
            return True
        except Exception as e:
            logger.error(f"Failed to save note: {e}")
            return False

    def save_notes(self, notes_data: List[Dict[str, Any]]) -> int:
        """
        批量保存笔记到数据库

        Args:
            notes_data: 笔记数据列表

        Returns:
            成功保存的数量
        """
        try:
            return self.note_repo.bulk_create(notes_data)
        except Exception as e:
            logger.error(f"Failed to save notes: {e}")
            return 0

    def export_to_json(
        self,
        data: List[Dict[str, Any]],
        filename: Optional[str] = None,
        pretty: bool = True,
    ) -> str:
        """
        导出数据到 JSON 文件

        Args:
            data: 要导出的数据
            filename: 文件名，默认自动生成
            pretty: 是否格式化输出

        Returns:
            导出文件的完整路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"export_{timestamp}.json"

        filepath = self.storage_path / filename

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                if pretty:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                else:
                    json.dump(data, f, ensure_ascii=False)

            logger.info(f"Exported {len(data)} records to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to export to JSON: {e}")
            raise

    def export_to_csv(
        self,
        data: List[Dict[str, Any]],
        filename: Optional[str] = None,
        fieldnames: Optional[List[str]] = None,
    ) -> str:
        """
        导出数据到 CSV 文件

        Args:
            data: 要导出的数据
            filename: 文件名，默认自动生成
            fieldnames: CSV 列名，默认从数据中推断

        Returns:
            导出文件的完整路径
        """
        if not data:
            raise ValueError("No data to export")

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"export_{timestamp}.csv"

        filepath = self.storage_path / filename

        # 推断列名
        if fieldnames is None:
            fieldnames = list(data[0].keys())

        try:
            with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
                writer.writeheader()

                for row in data:
                    # 处理复杂类型
                    processed_row = {}
                    for key in fieldnames:
                        value = row.get(key, "")
                        if isinstance(value, (list, dict)):
                            processed_row[key] = json.dumps(value, ensure_ascii=False)
                        else:
                            processed_row[key] = value
                    writer.writerow(processed_row)

            logger.info(f"Exported {len(data)} records to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to export to CSV: {e}")
            raise

    def export_notes_by_query(
        self,
        query_type: str = "all",
        limit: int = 1000,
        format_type: str = "json",
    ) -> str:
        """
        根据查询条件导出笔记

        Args:
            query_type: 查询类型 (all, recent, top_engaged)
            limit: 导出数量限制
            format_type: 导出格式 (json, csv)

        Returns:
            导出文件路径
        """
        # 获取数据
        if query_type == "recent":
            notes = self.note_repo.get_recent_notes(limit=limit)
        elif query_type == "top_engaged":
            notes = self.note_repo.get_top_engaged(limit=limit)
        else:  # all
            notes = self.note_repo.get_all(limit=limit)

        data = [note.to_dict() for note in notes]

        # 导出
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if format_type == "csv":
            filename = f"notes_{query_type}_{timestamp}.csv"
            return self.export_to_csv(data, filename)
        else:
            filename = f"notes_{query_type}_{timestamp}.json"
            return self.export_to_json(data, filename)

    def load_from_json(self, filepath: str) -> List[Dict[str, Any]]:
        """
        从 JSON 文件加载数据

        Args:
            filepath: 文件路径

        Returns:
            加载的数据
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.info(f"Loaded {len(data)} records from {filepath}")
            return data
        except Exception as e:
            logger.error(f"Failed to load from JSON: {e}")
            raise

    def backup_database(self, backup_name: Optional[str] = None) -> str:
        """
        备份数据库数据到文件

        Args:
            backup_name: 备份文件名

        Returns:
            备份文件路径
        """
        if backup_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{timestamp}.json"

        # 获取所有数据
        notes = self.note_repo.get_all(limit=100000)
        tasks = self.task_repo.get_all(limit=100000)

        backup_data = {
            "backup_time": datetime.now().isoformat(),
            "notes_count": len(notes),
            "tasks_count": len(tasks),
            "notes": [note.to_dict() for note in notes],
            "tasks": [task.to_dict() for task in tasks],
        }

        filepath = self.storage_path / backup_name

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(backup_data, f, ensure_ascii=False, indent=2)

        logger.info(f"Database backed up to {filepath}")
        return str(filepath)

    def restore_from_backup(self, filepath: str) -> Dict[str, int]:
        """
        从备份文件恢复数据

        Args:
            filepath: 备份文件路径

        Returns:
            恢复统计信息
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                backup_data = json.load(f)

            notes_restored = 0
            tasks_restored = 0

            # 恢复笔记
            if "notes" in backup_data:
                for note_data in backup_data["notes"]:
                    # 移除ID，让数据库重新生成
                    note_data.pop("id", None)
                    if self.save_note(note_data):
                        notes_restored += 1

            logger.info(f"Restored {notes_restored} notes, {tasks_restored} tasks")

            return {
                "notes_restored": notes_restored,
                "tasks_restored": tasks_restored,
            }

        except Exception as e:
            logger.error(f"Failed to restore from backup: {e}")
            raise

    def get_storage_info(self) -> Dict[str, Any]:
        """
        获取存储信息

        Returns:
            存储统计信息
        """
        # 统计文件
        files = list(self.storage_path.iterdir())
        file_count = len(files)
        total_size = sum(f.stat().st_size for f in files if f.is_file())

        # 数据库统计
        note_stats = self.note_repo.get_statistics()
        task_stats = self.task_repo.get_statistics()

        return {
            "storage_path": str(self.storage_path),
            "file_count": file_count,
            "total_size_bytes": total_size,
            "database": {
                "notes": note_stats,
                "tasks": task_stats,
            },
        }

    def cleanup_old_files(self, days: int = 30) -> int:
        """
        清理旧文件

        Args:
            days: 保留天数

        Returns:
            删除的文件数量
        """
        cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)
        deleted_count = 0

        for file_path in self.storage_path.iterdir():
            if file_path.is_file():
                file_mtime = file_path.stat().st_mtime
                if file_mtime < cutoff_time:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                    except Exception as e:
                        logger.warning(f"Failed to delete {file_path}: {e}")

        logger.info(f"Cleaned up {deleted_count} old files")
        return deleted_count
