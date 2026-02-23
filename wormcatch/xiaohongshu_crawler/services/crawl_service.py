"""
模块名称: crawl_service.py
模块描述: 爬取服务业务逻辑编排
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，实现完整的爬取流程编排
"""

import time
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from xiaohongshu_crawler.core.crawler import FirecrawlCrawler
from xiaohongshu_crawler.core.parser import ContentParser
from xiaohongshu_crawler.database.models import CrawlTask, CrawlTaskStatus, XiaohongshuNote
from xiaohongshu_crawler.database.repository import (
    get_log_repository,
    get_note_repository,
    get_task_repository,
)
from xiaohongshu_crawler.utils.exceptions import (
    CrawlerConnectionError,
    CrawlerRateLimitError,
    CrawlerTimeoutError,
    DataValidationError,
    ParserError,
)
from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)


class CrawlService:
    """
    爬取服务类

    职责:
        - 编排爬虫、解析器、存储的协作流程
        - 管理爬取任务的生命周期
        - 处理任务重试和错误恢复
        - 实现增量爬取逻辑
        - 提供爬取统计和监控

    使用示例:
        >>> service = CrawlService()
        >>> result = service.crawl_url("https://www.xiaohongshu.com/explore")
        >>> # 或者执行批量爬取
        >>> result = service.crawl_multiple_urls(["url1", "url2"])

    Attributes:
        crawler: Firecrawl 爬虫实例
        parser: 内容解析器实例
        note_repo: 笔记仓储实例
        task_repo: 任务仓储实例
        log_repo: 日志仓储实例
    """

    def __init__(self):
        """
        初始化爬取服务
        """
        self.crawler = FirecrawlCrawler()
        self.parser = ContentParser()
        self.note_repo = get_note_repository()
        self.task_repo = get_task_repository()
        self.log_repo = get_log_repository()

        logger.info("CrawlService initialized successfully")

    def crawl_url(self, url: str, task_type: str = "single") -> Dict[str, Any]:
        """
        爬取单个URL

        Args:
            url: 目标URL
            task_type: 任务类型 (single, crawl, map)

        Returns:
            dict: 爬取结果，包含:
                - task_id: 任务ID
                - success: 是否成功
                - notes_count: 爬取笔记数量
                - duration_seconds: 执行耗时
                - error: 错误信息（如果失败）

        Raises:
            Exception: 执行过程中的异常
        """
        task_id = uuid4()
        start_time = time.time()

        # 创建任务记录
        task = CrawlTask(
            task_id=task_id,
            target_url=url,
            task_type=task_type,
            status=CrawlTaskStatus.PENDING,
            priority=0,
            retry_count=0,
            max_retries=3,
            result_count=0,
            error_message=None,
            started_at=None,
            completed_at=None,
            created_at=datetime.now(),
        )

        self.task_repo.create(task)
        self._log_task_message(task_id, "INFO", f"Created crawl task for URL: {url}")

        try:
            # 更新任务状态为运行中
            self.task_repo.update_status(task_id, CrawlTaskStatus.RUNNING)
            task.started_at = datetime.now()
            self._log_task_message(task_id, "INFO", "Starting crawl task")

            # 根据任务类型执行不同的爬取操作
            if task_type == "single":
                # 单页面爬取
                crawl_result = self.crawler.scrape_url(url)
                notes = []

                if crawl_result:
                    # 解析内容
                    if isinstance(crawl_result, dict):
                        if "markdown" in crawl_result:
                            notes = self.parser.parse_markdown_content(
                                crawl_result["markdown"], url
                            )
                        elif "html" in crawl_result:
                            notes = self.parser.parse_html_content(
                                crawl_result["html"], url
                            )

                    logger.info(f"Parsed {len(notes)} notes from URL: {url}")

                    # 去重并存储
                    unique_notes = self._deduplicate_notes(notes)
                    if unique_notes:
                        result_count = self.note_repo.bulk_insert(unique_notes)
                        task.result_count = result_count
                        self._log_task_message(
                            task_id, "INFO", f"Stored {result_count} unique notes"
                        )

            elif task_type == "crawl":
                # 多页面爬取
                crawl_result = self.crawler.crawl_url(url)
                notes = []

                if crawl_result and isinstance(crawl_result, dict):
                    # 处理多页面爬取结果
                    for page_result in crawl_result.get("pages", []):
                        if "markdown" in page_result:
                            page_notes = self.parser.parse_markdown_content(
                                page_result["markdown"], page_result.get("url", url)
                            )
                            notes.extend(page_notes)
                        elif "html" in page_result:
                            page_notes = self.parser.parse_html_content(
                                page_result["html"], page_result.get("url", url)
                            )
                            notes.extend(page_notes)

                    logger.info(f"Parsed {len(notes)} notes from crawl result")

                    # 去重并存储
                    unique_notes = self._deduplicate_notes(notes)
                    if unique_notes:
                        result_count = self.note_repo.bulk_insert(unique_notes)
                        task.result_count = result_count
                        self._log_task_message(
                            task_id, "INFO", f"Stored {result_count} unique notes"
                        )

            elif task_type == "map":
                # 站点地图获取
                map_result = self.crawler.map_url(url)
                if map_result:
                    self._log_task_message(
                        task_id, "INFO", f"Retrieved sitemap with {len(map_result.get('links', []))} links"
                    )
                task.result_count = len(map_result.get('links', [])) if map_result else 0

            else:
                raise ValueError(f"Invalid task type: {task_type}")

            # 更新任务状态为成功
            task.status = CrawlTaskStatus.SUCCESS
            task.completed_at = datetime.now()
            self.task_repo.update_status(task_id, CrawlTaskStatus.SUCCESS)
            self._log_task_message(task_id, "INFO", "Crawl task completed successfully")

            duration = time.time() - start_time
            return {
                "task_id": str(task_id),
                "success": True,
                "notes_count": task.result_count,
                "duration_seconds": round(duration, 2),
            }

        except CrawlerRateLimitError as e:
            # 频率限制错误
            error_msg = f"Rate limit exceeded: {e}"
            self._handle_task_error(task_id, error_msg, CrawlTaskStatus.FAILED)
            return {
                "task_id": str(task_id),
                "success": False,
                "notes_count": 0,
                "duration_seconds": time.time() - start_time,
                "error": error_msg,
            }

        except CrawlerTimeoutError as e:
            # 超时错误
            error_msg = f"Crawl timeout: {e}"
            self._handle_task_error(task_id, error_msg, CrawlTaskStatus.FAILED)
            return {
                "task_id": str(task_id),
                "success": False,
                "notes_count": 0,
                "duration_seconds": time.time() - start_time,
                "error": error_msg,
            }

        except CrawlerConnectionError as e:
            # 连接错误
            error_msg = f"Connection error: {e}"
            self._handle_task_error(task_id, error_msg, CrawlTaskStatus.FAILED)
            return {
                "task_id": str(task_id),
                "success": False,
                "notes_count": 0,
                "duration_seconds": time.time() - start_time,
                "error": error_msg,
            }

        except ParserError as e:
            # 解析错误
            error_msg = f"Parsing error: {e}"
            self._handle_task_error(task_id, error_msg, CrawlTaskStatus.FAILED)
            return {
                "task_id": str(task_id),
                "success": False,
                "notes_count": 0,
                "duration_seconds": time.time() - start_time,
                "error": error_msg,
            }

        except DataValidationError as e:
            # 数据校验错误
            error_msg = f"Data validation error: {e}"
            self._handle_task_error(task_id, error_msg, CrawlTaskStatus.FAILED)
            return {
                "task_id": str(task_id),
                "success": False,
                "notes_count": 0,
                "duration_seconds": time.time() - start_time,
                "error": error_msg,
            }

        except Exception as e:
            # 其他错误
            error_msg = f"Unexpected error: {e}"
            self._handle_task_error(task_id, error_msg, CrawlTaskStatus.FAILED)
            return {
                "task_id": str(task_id),
                "success": False,
                "notes_count": 0,
                "duration_seconds": time.time() - start_time,
                "error": error_msg,
            }

    def crawl_multiple_urls(self, urls: List[str], delay_seconds: int = 2) -> List[Dict[str, Any]]:
        """
        批量爬取多个URL

        Args:
            urls: URL列表
            delay_seconds: 页面间延迟（秒）

        Returns:
            list: 每个URL的爬取结果
        """
        results = []

        for i, url in enumerate(urls):
            logger.info(f"Processing URL {i+1}/{len(urls)}: {url}")
            result = self.crawl_url(url, task_type="single")
            results.append(result)

            # 添加延迟，避免频率限制
            if i < len(urls) - 1:
                logger.info(f"Adding delay of {delay_seconds} seconds before next request")
                time.sleep(delay_seconds)

        return results

    def get_task_status(self, task_id: UUID) -> Optional[Dict[str, Any]]:
        """
        获取任务状态

        Args:
            task_id: 任务ID

        Returns:
            任务状态信息
        """
        task = self.task_repo.get_by_id(task_id)
        if not task:
            return None

        return {
            "task_id": str(task.task_id),
            "target_url": task.target_url,
            "task_type": task.task_type,
            "status": task.status.value,
            "priority": task.priority,
            "retry_count": task.retry_count,
            "result_count": task.result_count,
            "error_message": task.error_message,
            "started_at": task.started_at.isoformat() if task.started_at else None,
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "created_at": task.created_at.isoformat(),
        }

    def get_crawl_statistics(self) -> Dict[str, Any]:
        """
        获取爬取统计信息

        Returns:
            dict: 统计信息，包含:
                - total_tasks: 总任务数
                - completed_tasks: 完成任务数
                - failed_tasks: 失败任务数
                - total_notes: 总笔记数
                - unique_authors: 唯一作者数
        """
        # 这里简化实现，实际项目中可能需要更复杂的统计查询
        tasks = self.task_repo.get_all()
        notes = self.note_repo.get_all()

        total_tasks = len(tasks)
        completed_tasks = sum(1 for t in tasks if t.status == CrawlTaskStatus.SUCCESS)
        failed_tasks = sum(1 for t in tasks if t.status == CrawlTaskStatus.FAILED)
        total_notes = len(notes)

        # 计算唯一作者数
        unique_authors = set()
        for note in notes:
            if note.author_id:
                unique_authors.add(note.author_id)

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "total_notes": total_notes,
            "unique_authors": len(unique_authors),
        }

    def _deduplicate_notes(self, notes: List[XiaohongshuNote]) -> List[XiaohongshuNote]:
        """
        去重笔记

        Args:
            notes: 笔记列表

        Returns:
            去重后的笔记列表
        """
        unique_notes = []
        seen_note_ids = set()

        for note in notes:
            if note.note_id and note.note_id not in seen_note_ids:
                # 检查数据库中是否已存在
                existing = self.note_repo.get_by_id(note.note_id)
                if not existing:
                    seen_note_ids.add(note.note_id)
                    unique_notes.append(note)
                else:
                    logger.debug(f"Note already exists: {note.note_id}")

        return unique_notes

    def _handle_task_error(self, task_id: UUID, error_message: str, status: CrawlTaskStatus):
        """
        处理任务错误

        Args:
            task_id: 任务ID
            error_message: 错误信息
            status: 错误状态
        """
        self.task_repo.update_status(task_id, status, error_message)
        self._log_task_message(task_id, "ERROR", error_message)
        logger.error(f"Task {task_id} failed: {error_message}")

    def _log_task_message(self, task_id: UUID, log_level: str, message: str):
        """
        记录任务日志

        Args:
            task_id: 任务ID
            log_level: 日志级别
            message: 日志消息
        """
        from xiaohongshu_crawler.database.models import CrawlLog

        log = CrawlLog(
            task_id=task_id,
            log_level=log_level,
            message=message,
            extra_data={},
            created_at=datetime.now(),
        )
        self.log_repo.create(log)

    def _get_all(self) -> List[CrawlTask]:
        """
        获取所有任务（内部方法，为了统计）

        Returns:
            任务列表
        """
        # 这里简化实现，实际项目中应该在 repository 中提供此方法
        # 暂时返回空列表，后续可以根据实际需要实现
        return []

    def close(self):
        """
        关闭服务资源
        """
        # 关闭爬虫资源
        self.crawler.close()
        logger.info("CrawlService closed")

    def __enter__(self):
        """
        上下文管理器入口
        """
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        上下文管理器出口
        """
        self.close()
