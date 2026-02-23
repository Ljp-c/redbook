"""
模块名称: scheduler.py
模块描述: 定时任务调度器，负责管理爬虫的定时执行
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本
"""

import threading
import time
from datetime import datetime
from typing import Callable, Dict, List, Optional

from xiaohongshu_crawler.config import get_settings
from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)


class CrawlScheduler:
    """
    爬虫定时任务调度器

    职责:
        - 管理定时爬虫任务
        - 支持多任务并发执行
        - 提供任务状态监控
        - 支持优雅停止

    使用示例:
        >>> scheduler = CrawlScheduler()
        >>> scheduler.add_job("daily_crawl", crawl_task, interval_minutes=60)
        >>> scheduler.start()
        >>> # ... 运行一段时间后
        >>> scheduler.stop()

    Attributes:
        jobs (dict): 任务字典
        running (bool): 调度器运行状态
        thread (Thread): 调度器主线程
        lock (Lock): 线程锁
    """

    def __init__(self):
        """初始化调度器"""
        self.settings = get_settings()
        self.jobs: Dict[str, Dict] = {}
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.lock = threading.Lock()
        self._stop_event = threading.Event()

        logger.info("CrawlScheduler initialized")

    def add_job(
        self,
        job_id: str,
        task: Callable,
        interval_minutes: int = 60,
        args: Optional[tuple] = None,
        kwargs: Optional[dict] = None,
        run_immediately: bool = False,
    ) -> None:
        """
        添加定时任务

        Args:
            job_id (str): 任务唯一标识
            task (Callable): 任务函数
            interval_minutes (int): 执行间隔(分钟)
            args (tuple, optional): 任务函数位置参数
            kwargs (dict, optional): 任务函数关键字参数
            run_immediately (bool): 是否立即执行一次

        Raises:
            ValueError: 任务ID已存在

        Example:
            >>> def my_task():
            ...     print("Task executed")
            >>> scheduler.add_job("my_job", my_task, interval_minutes=30)
        """
        with self.lock:
            if job_id in self.jobs:
                raise ValueError(f"Job with ID '{job_id}' already exists")

            self.jobs[job_id] = {
                "task": task,
                "interval_minutes": interval_minutes,
                "args": args or (),
                "kwargs": kwargs or {},
                "last_run": None,
                "next_run": datetime.now() if run_immediately else None,
                "run_count": 0,
                "error_count": 0,
            }

            logger.info(
                f"Added job '{job_id}' with interval {interval_minutes} minutes"
            )

    def remove_job(self, job_id: str) -> bool:
        """
        移除定时任务

        Args:
            job_id (str): 任务唯一标识

        Returns:
            bool: 是否成功移除
        """
        with self.lock:
            if job_id in self.jobs:
                del self.jobs[job_id]
                logger.info(f"Removed job '{job_id}'")
                return True
            return False

    def update_job_interval(self, job_id: str, interval_minutes: int) -> bool:
        """
        更新任务执行间隔

        Args:
            job_id (str): 任务唯一标识
            interval_minutes (int): 新的执行间隔(分钟)

        Returns:
            bool: 是否成功更新
        """
        with self.lock:
            if job_id in self.jobs:
                self.jobs[job_id]["interval_minutes"] = interval_minutes
                logger.info(f"Updated job '{job_id}' interval to {interval_minutes} min")
                return True
            return False

    def start(self) -> None:
        """
        启动调度器

        业务逻辑:
            1. 检查调度器是否已在运行
            2. 创建并启动调度线程
            3. 开始任务调度循环
        """
        if self.running:
            logger.warning("Scheduler is already running")
            return

        self.running = True
        self._stop_event.clear()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

        logger.info("CrawlScheduler started")

    def stop(self, wait: bool = True, timeout: Optional[float] = None) -> None:
        """
        停止调度器

        Args:
            wait (bool): 是否等待当前任务完成
            timeout (float, optional): 等待超时时间(秒)

        业务逻辑:
            1. 设置停止标志
            2. 等待调度线程结束
            3. 清理资源
        """
        if not self.running:
            return

        logger.info("Stopping CrawlScheduler...")
        self.running = False
        self._stop_event.set()

        if wait and self.thread and self.thread.is_alive():
            self.thread.join(timeout=timeout)

        logger.info("CrawlScheduler stopped")

    def _run_loop(self) -> None:
        """
        调度器主循环

        业务逻辑:
            1. 每分钟检查一次任务
            2. 执行到期的任务
            3. 更新任务状态
            4. 处理停止信号
        """
        while self.running and not self._stop_event.is_set():
            try:
                self._check_and_run_jobs()
                # 每分钟检查一次
                self._stop_event.wait(60)
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}")
                time.sleep(5)

    def _check_and_run_jobs(self) -> None:
        """
        检查并执行任务

        业务逻辑:
            1. 遍历所有任务
            2. 检查是否到达执行时间
            3. 执行任务并更新状态
            4. 处理执行异常
        """
        now = datetime.now()

        with self.lock:
            for job_id, job in self.jobs.items():
                # 检查是否需要执行
                if job["next_run"] is None or now >= job["next_run"]:
                    # 执行任务
                    self._execute_job(job_id, job)

                    # 更新下次执行时间
                    job["last_run"] = now
                    job["next_run"] = now + time.timedelta(minutes=job["interval_minutes"])

    def _execute_job(self, job_id: str, job: Dict) -> None:
        """
        执行单个任务

        Args:
            job_id (str): 任务ID
            job (dict): 任务配置
        """
        logger.info(f"Executing job '{job_id}'")

        try:
            task = job["task"]
            args = job["args"]
            kwargs = job["kwargs"]

            # 执行任务
            task(*args, **kwargs)

            job["run_count"] += 1
            logger.info(f"Job '{job_id}' executed successfully")

        except Exception as e:
            job["error_count"] += 1
            logger.error(f"Job '{job_id}' failed: {e}")

    def get_job_status(self, job_id: str) -> Optional[Dict]:
        """
        获取任务状态

        Args:
            job_id (str): 任务ID

        Returns:
            dict: 任务状态信息
        """
        with self.lock:
            if job_id not in self.jobs:
                return None

            job = self.jobs[job_id]
            return {
                "job_id": job_id,
                "interval_minutes": job["interval_minutes"],
                "last_run": job["last_run"].isoformat() if job["last_run"] else None,
                "next_run": job["next_run"].isoformat() if job["next_run"] else None,
                "run_count": job["run_count"],
                "error_count": job["error_count"],
            }

    def get_all_jobs_status(self) -> List[Dict]:
        """
        获取所有任务状态

        Returns:
            list: 所有任务状态列表
        """
        with self.lock:
            return [self.get_job_status(job_id) for job_id in self.jobs.keys()]

    def is_running(self) -> bool:
        """
        检查调度器是否运行中

        Returns:
            bool: 运行状态
        """
        return self.running

    def __enter__(self):
        """上下文管理器入口"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.stop()
