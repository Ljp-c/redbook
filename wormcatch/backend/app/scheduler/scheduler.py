"""
模块名称: scheduler.py
模块描述: APScheduler 定时调度模块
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

from app.crawler import XHSCrawler
from app.database import get_db_session
from app.scheduler.tasks import (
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
    APScheduler 定时调度器
    
    负责管理定时任务的创建、调度、暂停和恢复
    """
    
    def __init__(self):
        """
        初始化调度器
        """
        self.scheduler = AsyncIOScheduler()
        self.jobs: Dict[str, Any] = {}
        self.crawler: Optional[XHSCrawler] = None
        logger.info("APScheduler 初始化完成")
    
    async def start(self):
        """
        启动调度器
        """
        try:
            # 初始化爬虫
            self.crawler = XHSCrawler()
            
            # 添加默认定时任务
            await self._add_default_jobs()
            
            # 启动调度器
            self.scheduler.start()
            logger.info("APScheduler 调度器已启动")
            
        except Exception as e:
            logger.error(f"启动调度器失败: {str(e)}")
            raise
            
    async def stop(self):
        """
        停止调度器
        """
        try:
            self.scheduler.shutdown()
            logger.info("APScheduler 调度器已停止")
            
        except Exception as e:
            logger.error(f"停止调度器失败: {str(e)}")
            raise
            
    def add_interval_job(
        self,
        func: Callable,
        job_id: str,
        seconds: Optional[int] = None,
        minutes: Optional[int] = None,
        hours: Optional[int] = None,
        days: Optional[int] = None,
        ** kwargs
    ):
        """
        添加间隔任务
        
        Args:
            func: 任务函数
            job_id: 任务ID
            seconds: 间隔秒数
            minutes: 间隔分钟数
            hours: 间隔小时数
            days: 间隔天数
            ** kwargs: 其他参数
        """
        try:
            trigger = IntervalTrigger(
                seconds=seconds,
                minutes=minutes,
                hours=hours,
                days=days
            )
            
            job = self.scheduler.add_job(
                func,
                trigger=trigger,
                id=job_id,
                ** kwargs
            )
            
            self.jobs[job_id] = job
            logger.info(f"已添加间隔任务: {job_id}")
            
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
        ** kwargs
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
            ** kwargs: 其他参数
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
                ** kwargs
            )
            
            self.jobs[job_id] = job
            logger.info(f"已添加 Cron 任务: {job_id}")
            
        except Exception as e:
            logger.error(f"添加 Cron 任务失败: {str(e)}")
            raise
            
    def add_date_job(
        self,
        func: Callable,
        job_id: str,
        run_date: datetime,
        ** kwargs
    ):
        """
        添加一次性任务
        
        Args:
            func: 任务函数
            job_id: 任务ID
            run_date: 运行时间
            ** kwargs: 其他参数
        """
        try:
            trigger = DateTrigger(run_date=run_date)
            
            job = self.scheduler.add_job(
                func,
                trigger=trigger,
                id=job_id,
                ** kwargs
            )
            
            self.jobs[job_id] = job
            logger.info(f"已添加一次性任务: {job_id}")
            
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
            logger.info(f"已删除任务: {job_id}")
            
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
            logger.info(f"已暂停任务: {job_id}")
            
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
            logger.info(f"已恢复任务: {job_id}")
            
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
        添加默认定时任务
        """
        try:
            # 每小时爬取热门话题
            self.add_interval_job(
                crawl_hot_topics_task,
                job_id="crawl_hot_topics",
                hours=1
            )
            
            # 每天爬取所有分类
            self.add_interval_job(
                crawl_all_categories_task,
                job_id="crawl_all_categories",
                days=1
            )
            
            # 每周更新话题趋势
            self.add_interval_job(
                update_topic_trends_task,
                job_id="update_topic_trends",
                weeks=1
            )
            
            # 每月清理旧数据
            self.add_interval_job(
                clean_old_data_task,
                job_id="clean_old_data",
                months=1
            )
            
            # 每天清理缓存
            self.add_interval_job(
                clean_cache_task,
                job_id="clean_cache",
                days=1
            )
            
            logger.info("已添加所有默认定时任务")
            
        except Exception as e:
            logger.error(f"添加默认定时任务失败: {str(e)}")
            raise


# 全局调度器实例
scheduler = Scheduler()


def get_scheduler() -> Scheduler:
    """
    获取全局调度器实例
    
    Returns:
        Scheduler: 全局调度器实例
    """
    return scheduler