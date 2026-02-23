"""
模块名称: crawler/__init__.py
模块描述: 爬虫模块初始化
作者: Assistant
创建日期: 2026-02-11
"""

from app.crawler.data_parser import TopicDataParser
from app.crawler.xhs_crawler import XHSCrawler
from app.crawler.browser import BrowserManager, browser_manager, get_browser_manager
from app.crawler.anti_detect import AntiDetect, anti_detect, get_anti_detect
from app.crawler.data_cleaner import DataCleaner, data_cleaner, get_data_cleaner

__all__ = [
    "TopicDataParser",
    "XHSCrawler",
    "BrowserManager",
    "browser_manager",
    "get_browser_manager",
    "AntiDetect",
    "anti_detect",
    "get_anti_detect",
    "DataCleaner",
    "data_cleaner",
    "get_data_cleaner",
]
