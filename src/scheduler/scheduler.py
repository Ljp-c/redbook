"""
模块名称: scheduler.py
模块描述: APScheduler 调度器封装
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Any, Callable, Dict, Optional
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger

from src.crawler import XHSCrawler
from src.database import get_db_session
from src.scheduler.tasks import (
    crawl_hot_topics_task,
    crawl_category_topics_task,
    crawl_all_categories_task,
    update_topic_trends_task,
    clean_old_data_task,
    clean_cache_task
)

logger = logging.getLogger(__name__)


class Scheduler:
    """
    APScheduler 调度器封装
    
    提供定时任务管理功能
    """
    
    def __init__(self):
        """
        初始化调度器
        """
        self.scheduler = AsyncIOScheduler()
        self.jobs: Dict[str, Any] = {}
        self.crawler: Optional[XHSCrawler] = None
        logger.info("APScheduler 调度器初始化")
    
    async def start(self):
        """
        启动调度器
        """
        try:
            # 初始化爬虫
            self.crawler = XHSCrawler()
            
            # 添加默认任务
            await self._add_default_jobs()
            
            # 启动调度器
            self.scheduler.start()
            logger.info("APScheduler 调度器启动成功")
            
        except Exception as e:
            logger.error(f"启动调度器失败: {str(e)}")
            raise
            
    async def shutdown(self):
        """
        关闭调度器
        """
        try:
            self.scheduler.shutdown()
            logger.info("APScheduler 调度器关闭成功")
            
        except Exception as e:
            logger.error(f"关闭调度器失败: {str(e)}")
            raise
            
    def add_interval_job(
        self,
        func: Callable,
        job_id: str,
        seconds: Optional[int] = None,
        minutes: Optional[int] = None,
        hours: Optional[int] = None,
        days: Optional[int] = None,
        weeks: Optional[int] = None,
        **kwargs
    ):
        """
        添加间隔任务
        
        Args:
            func: 任务函数
            job_id: 任务ID
            seconds: 秒
            minutes: 分钟
            hours: 小时
            days: 天
            weeks: 周
            **kwargs: 其他参数
        """
        try:
            # 构建参数，过滤 None 值
            trigger_args = {}
            if seconds is not None:
                trigger_args['seconds'] = seconds
            if minutes is not None:
                trigger_args['minutes'] = minutes
            if hours is not None:
                trigger_args['hours'] = hours
            if days is not None:
                trigger_args['days'] = days
            if weeks is not None:
                trigger_args['weeks'] = weeks
            
            trigger = IntervalTrigger(**trigger_args)
            
            job = self.scheduler.add_job(
                func,
                trigger=trigger,
                id=job_id,
                **kwargs
            )
            
            self.jobs[job_id] = job
            logger.info(f"添加间隔任务: {job_id}")
            
        except Exception as e:
            logger.error(f"添加间隔任务失败: {str(e)}")
            raise
            
    def add_cron_job(
        self,
        func: Callable,
        job_id: str,
        year: Optional[int] = None,
        month: Optional[int] = None,
        day: Optional[int] = None,
        week: Optional[int] = None,
        day_of_week: Optional[int] = None,
        hour: Optional[int] = None,
        minute: Optional[int] = None,
        second: Optional[int] = None,
        **kwargs
    ):
        """
        添加 Cron 任务
        
        Args:
            func: 任务函数
            job_id: 任务ID
            year: 年
            month: 月
            day: 日
            week: 周
            day_of_week: 星期几
            hour: 小时
            minute: 分钟
            second: 秒
            **kwargs: 其他参数
        """
        try:
            trigger = CronTrigger(
                year=year,
                month=month,
                day=day,
                week=week,
                day_of_week=day_of_week,
                hour=hour,
                minute=minute,
                second=second
            )
            
            job = self.scheduler.add_job(
                func,
                trigger=trigger,
                id=job_id,
                **kwargs
            )
            
            self.jobs[job_id] = job
            logger.info(f"添加Cron任务: {job_id}")
            
        except Exception as e:
            logger.error(f"添加Cron任务失败: {str(e)}")
            raise
            
    def add_date_job(
        self,
        func: Callable,
        job_id: str,
        run_date: datetime,
        **kwargs
    ):
        """
        添加一次性任务
        
        Args:
            func: 任务函数
            job_id: 任务ID
            run_date: 运行时间
            **kwargs: 其他参数
        """
        try:
            trigger = DateTrigger(run_date=run_date)
            
            job = self.scheduler.add_job(
                func,
                trigger=trigger,
                id=job_id,
                **kwargs
            )
            
            self.jobs[job_id] = job
            logger.info(f"添加一次性任务: {job_id}")
            
        except Exception as e:
            logger.error(f"添加一次性任务失败: {str(e)}")
            raise
            
    def remove_job(self, job_id: str):
        """
        删除任务
        
        Args:
            job_id: 任务ID
        """
        try:
            self.scheduler.remove_job(job_id)
            del self.jobs[job_id]
            logger.info(f"删除任务: {job_id}")
            
        except Exception as e:
            logger.error(f"删除任务失败: {str(e)}")
            raise
            
    def pause_job(self, job_id: str):
        """
        暂停任务
        
        Args:
            job_id: 任务ID
        """
        try:
            self.scheduler.pause_job(job_id)
            logger.info(f"暂停任务: {job_id}")
            
        except Exception as e:
            logger.error(f"暂停任务失败: {str(e)}")
            raise
            
    def resume_job(self, job_id: str):
        """
        恢复任务
        
        Args:
            job_id: 任务ID
        """
        try:
            self.scheduler.resume_job(job_id)
            logger.info(f"恢复任务: {job_id}")
            
        except Exception as e:
            logger.error(f"恢复任务失败: {str(e)}")
            raise
            
    def list_jobs(self) -> list:
        """
        列出所有任务
        
        Returns:
            任务列表
        """
        try:
            jobs = self.scheduler.get_jobs()
            return [{
                "id": job.id,
                "name": job.name,
                "next_run_time": job.next_run_time,
                "trigger": str(job.trigger)
            } for job in jobs]
            
        except Exception as e:
            logger.error(f"列出任务失败: {str(e)}")
            raise
            
    async def _add_default_jobs(self):
        """
        添加默认任务
        """
        try:
            # 热门话题爬取任务
            self.add_interval_job(
                crawl_hot_topics_task,
                job_id="crawl_hot_topics",
                hours=1
            )
            
            # 全部分类爬取任务
            self.add_interval_job(
                crawl_all_categories_task,
                job_id="crawl_all_categories",
                days=1
            )
            
            # 趋势更新任务
            self.add_interval_job(
                update_topic_trends_task,
                job_id="update_topic_trends",
                weeks=1
            )
            
            # 数据清理任务
            self.add_interval_job(
                clean_old_data_task,
                job_id="clean_old_data",
                days=30
            )
            
            # 缓存清理任务
            self.add_interval_job(
                clean_cache_task,
                job_id="clean_cache",
                days=1
            )
            
            logger.info("默认任务添加完成")
            
        except Exception as e:
            logger.error(f"添加默认任务失败: {str(e)}")
            raise


# 全局调度器实例
scheduler = Scheduler()


def get_scheduler() -> Scheduler:
    """
    获取调度器
    
    Returns:
        Scheduler: 调度器实例
    """
    return scheduler
