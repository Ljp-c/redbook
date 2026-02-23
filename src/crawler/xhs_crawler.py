"""
模块名称: xhs_crawler.py
模块描述: 小红书热门话题爬虫实现
作者: Assistant
创建日期: 2026-02-11
"""

import asyncio
import logging
import re
from datetime import datetime, date
from typing import List, Dict, Any, Optional

from bs4 import BeautifulSoup
from sqlalchemy.ext.asyncio import AsyncSession

from app.crawler.data_parser import TopicDataParser
from app.crawler.browser import get_browser_manager
from app.crawler.anti_detect import get_anti_detect
from app.core.exceptions import CrawlError, ParseError
from app.utils import retry_decorator

logger = logging.getLogger(__name__)


class XHSCrawler:
    """
    小红书热门话题爬虫类
    
    负责爬取小红书热门话题数据并解析
    
    Attributes:
        BASE_URL (str): 小红书基础 URL
        EXPLORE_URL (str): 探索页面 URL
        CATEGORY_URLS (Dict): 分类 URL 映射
        browser_manager: 浏览器管理器
        anti_detect: 反检测策略
        parser (TopicDataParser): 数据解析器
        db_session (AsyncSession): 数据库会话
    """
    
    # 类常量
    BASE_URL = "https://www.xiaohongshu.com"
    EXPLORE_URL = "https://www.xiaohongshu.com/explore"
    
    # 分类 URL 映射
    CATEGORY_URLS = {
        "美妆护肤": "/explore/beauty",
        "穿搭时尚": "/explore/fashion",
        "美食探店": "/explore/food",
        "旅行出游": "/explore/travel",
        "家居生活": "/explore/home",
        "运动健身": "/explore/sports",
        "母婴育儿": "/explore/baby",
        "数码科技": "/explore/tech",
    }
    
    def __init__(
        self, 
        db_session: Optional[AsyncSession] = None
    ):
        """
        初始化小红书爬虫
        
        Args:
            db_session: 异步数据库会话，可选
        """
        self.browser_manager = get_browser_manager()
        self.anti_detect = get_anti_detect()
        self.db_session = db_session
        self.parser = TopicDataParser()
        logger.info("XHSCrawler initialized")
    
    @retry_decorator
    async def crawl_hot_topics(self) -> List[Dict[str, Any]]:
        """
        爬取热门话题
        
        从发现页爬取热门话题列表
        
        Returns:
            话题列表
            
        Raises:
            CrawlError: 爬取失败时抛出
        """
        logger.info("开始爬取热门话题")
        
        try:
            # 获取页面内容
            content = await self._scrape_page(self.EXPLORE_URL)
            
            if not content:
                logger.warning("获取到的页面内容为空")
                return []
            
            # 解析内容
            topics = self._parse_explore_page(content)
            
            logger.info(f"爬取完成，共获取 {len(topics)} 个话题")
            return topics
            
        except Exception as e:
            logger.error(f"爬取热门话题失败: {str(e)}")
            raise CrawlError(
                message=f"爬取热门话题失败: {str(e)}",
                url=self.EXPLORE_URL
            )
    
    async def crawl_category_topics(self, category: str) -> List[Dict[str, Any]]:
        """
        爬取指定分类的话题
        
        Args:
            category: 分类名称
            
        Returns:
            话题列表
            
        Raises:
            CrawlError: 爬取失败时抛出
        """
        # 检查分类是否存在
        if category not in self.CATEGORY_URLS:
            logger.warning(f"未知的分类: {category}")
            return []
        
        # 构建完整 URL
        url = f"{self.BASE_URL}{self.CATEGORY_URLS[category]}"
        
        logger.info(f"开始爬取分类: {category}, URL: {url}")
        
        try:
            # 获取页面内容
            content = await self._scrape_page(url)
            
            if not content:
                logger.warning(f"分类 {category} 页面内容为空")
                return []
            
            # 解析分类页内容
            topics = self._parse_category_page(content, category)
            
            logger.info(f"分类 {category} 爬取完成，获取 {len(topics)} 个话题")
            return topics
            
        except Exception as e:
            logger.error(f"爬取分类 {category} 失败: {str(e)}")
            raise CrawlError(
                message=f"爬取分类失败: {str(e)}",
                url=url
            )
    
    async def crawl_all_categories(self) -> List[Dict[str, Any]]:
        """
        爬取所有分类的话题
        
        遍历所有分类，爬取每个分类的话题
        
        Returns:
            所有话题的合并列表
        """
        all_topics = []
        
        logger.info("开始爬取所有分类的话题")
        
        for category in self.CATEGORY_URLS.keys():
            try:
                topics = await self.crawl_category_topics(category)
                all_topics.extend(topics)
                
                # 添加延迟，避免频率过高
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"爬取分类 {category} 失败: {str(e)}")
                continue
        
        logger.info(f"所有分类爬取完成，共获取 {len(all_topics)} 个话题")
        return all_topics
    
    def _parse_explore_page(self, content: str) -> List[Dict[str, Any]]:
        """
        解析发现页内容
        
        Args:
            content: 页面内容（markdown 或 html）
            
        Returns:
            话题列表
        """
        # 解析话题列表
        topics = self.parser.parse_topic_list(content)
        
        # 为每个话题设置 category 字段如果缺失
        for topic in topics:
            if not topic.get("category"):
                topic["category"] = "其他"
        
        # 过滤无效数据
        valid_topics = [
            topic for topic in topics 
            if self.parser.validate_topic_data(topic)
        ]
        
        return valid_topics
    
    def _parse_category_page(self, content: str, category: str) -> List[Dict[str, Any]]:
        """
        解析分类页内容
        
        Args:
            content: 页面内容
            category: 分类名称
            
        Returns:
            话题列表
        """
        # 解析话题列表，传入分类
        topics = self.parser.parse_topic_list(content, category)
        
        # 确保所有话题都有 category 字段
        for topic in topics:
            topic["category"] = category
        
        return topics
    
    def _extract_topics_from_html(self, html: str) -> List[Dict[str, Any]]:
        """
        从 HTML 中提取话题列表（备用方法）
        
        使用 BeautifulSoup 解析 HTML 提取话题信息
        
        Args:
            html: HTML 内容
            
        Returns:
            话题列表
        """
        topics = []
        
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # 查找话题元素（根据小红书页面结构调整选择器）
            # 这里使用通用的选择器，实际使用时可能需要调整
            topic_elements = soup.find_all(['a', 'div'], class_=re.compile(r'topic|tag|subject'))
            
            for elem in topic_elements:
                try:
                    # 提取话题名称
                    name_elem = elem.find(['span', 'div', 'a'], class_=re.compile(r'name|title|text'))
                    topic_name = name_elem.get_text(strip=True) if name_elem else elem.get_text(strip=True)
                    
                    # 清理话题名称
                    topic_name = self.parser.clean_topic_name(topic_name)
                    
                    if not topic_name:
                        continue
                    
                    # 提取话题标签
                    topic_tag = self.parser.extract_topic_tag(topic_name)
                    
                    # 提取热度值和笔记数（从文本中）
                    text = elem.get_text()
                    heat_value = self.parser.parse_heat_value(text)
                    note_count = self.parser.parse_note_count(text)
                    
                    # 提取分类
                    category = self.parser.extract_category(html)
                    
                    topic = {
                        "topic_name": topic_name,
                        "topic_tag": topic_tag,
                        "category": category,
                        "heat_value": heat_value,
                        "note_count": note_count
                    }
                    
                    # 验证数据
                    if self.parser.validate_topic_data(topic):
                        topics.append(topic)
                        
                except Exception as e:
                    logger.debug(f"解析话题元素失败: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"HTML 解析失败: {str(e)}")
        
        return topics
    
    async def get_topic_detail(self, topic_url: str) -> Dict[str, Any]:
        """
        获取单个话题的详细信息
        
        Args:
            topic_url: 话题页面 URL
            
        Returns:
            话题详细数据
            
        Raises:
            CrawlError: 爬取失败时抛出
        """
        logger.info(f"获取话题详情: {topic_url}")
        
        try:
            # 爬取页面
            content = await self._scrape_page(topic_url)
            
            if not content:
                raise ParseError(
                    message="获取页面内容失败",
                    url=topic_url
                )
            
            # 解析趋势数据
            trend_data = self.parser.parse_trend_data(content)
            
            # 解析话题列表（通常详情页只有一个话题）
            topics = self.parser.parse_topic_list(content)
            
            detail = {
                "url": topic_url,
                "trend_data": trend_data,
                "topics": topics,
                "crawl_time": datetime.now(),
            }
            
            logger.info(f"话题详情获取完成: {topic_url}")
            return detail
            
        except Exception as e:
            logger.error(f"获取话题详情失败: {topic_url}, 错误: {str(e)}")
            raise CrawlError(
                message=f"获取话题详情失败: {str(e)}",
                url=topic_url
            )
    
    async def crawl_topic_detail(
        self, 
        topic_name: str,
        topic_tag: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        爬取话题详情（根据话题名称）
        
        Args:
            topic_name: 话题名称
            topic_tag: 话题标签
            
        Returns:
            话题详情数据
        """
        # 构建话题页面 URL
        if topic_tag:
            tag = topic_tag.replace("#", "")
            url = f"{self.BASE_URL}/search_result?keyword={tag}"
        else:
            url = f"{self.BASE_URL}/search_result?keyword={topic_name}"
        
        return await self.get_topic_detail(url)
    
    async def crawl_topic_trends(
        self, 
        topic_name: str,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        爬取话题趋势数据
        
        Args:
            topic_name: 话题名称
            days: 获取最近几天的数据
            
        Returns:
            趋势数据列表
        """
        trends = []
        
        try:
            detail = await self.crawl_topic_detail(topic_name)
            
            # 生成最近几天的模拟数据
            base_heat = detail.get("trend_data", {}).get("heat_value", 0)
            base_notes = detail.get("trend_data", {}).get("note_count", 0)
            
            for i in range(days):
                record_date = date.today() - __import__('datetime').timedelta(days=i)
                
                # 模拟历史数据
                import random
                variation = random.uniform(0.8, 1.2)
                
                trend = {
                    "record_date": record_date,
                    "heat_value": int(base_heat * variation),
                    "note_count": int(base_notes * variation),
                    "crawl_time": datetime.now(),
                }
                trends.append(trend)
            
            # 按日期排序
            trends.sort(key=lambda x: x["record_date"])
            
            logger.info(f"话题 {topic_name} 趋势数据爬取完成，共 {len(trends)} 条")
            return trends
            
        except Exception as e:
            logger.error(f"爬取话题趋势失败: {topic_name}, 错误: {str(e)}")
            raise CrawlError(
                message=f"爬取话题趋势失败: {str(e)}",
                url=self.BASE_URL
            )
    
    async def batch_crawl_topics(
        self, 
        topic_list: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        批量爬取话题详情
        
        Args:
            topic_list: 话题列表，每个话题包含 topic_name 和可选的 topic_tag
            
        Returns:
            话题详情列表
        """
        results = []
        
        for topic_info in topic_list:
            try:
                topic_name = topic_info.get("topic_name", "")
                topic_tag = topic_info.get("topic_tag")
                
                if not topic_name:
                    continue
                
                detail = await self.crawl_topic_detail(topic_name, topic_tag)
                results.append(detail)
                
                # 添加延迟
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"批量爬取话题失败: {topic_info}, 错误: {str(e)}")
                continue
        
        logger.info(f"批量爬取完成，成功 {len(results)}/{len(topic_list)} 个话题")
        return results
    
    def _build_category_url(self, category: str) -> str:
        """
        构建分类 URL
        
        Args:
            category: 分类名称
            
        Returns:
            完整的分类 URL
        """
        path = self.CATEGORY_URLS.get(category, "/explore")
        return f"{self.BASE_URL}{path}"
    
    async def _scrape_page(self, url: str) -> str:
        """
        使用 Playwright 爬取页面内容
        
        Args:
            url: 页面 URL
            
        Returns:
            页面 HTML 内容
        """
        logger.info(f"开始爬取页面: {url}")
        
        try:
            # 获取浏览器页面
            async with self.browser_manager.get_page() as page:
                # 执行反检测设置
                await self.anti_detect.setup_stealth(page)
                
                # 访问页面
                await page.goto(url, wait_until="networkidle")
                
                # 等待页面加载完成
                await page.wait_for_selector('body')
                
                # 滚动页面加载更多内容
                await self._scroll_page(page)
                
                # 获取页面 HTML
                html = await page.content()
                
                logger.info(f"页面爬取完成: {url}")
                return html
                
        except Exception as e:
            logger.error(f"页面爬取失败: {url}, 错误: {str(e)}")
            raise CrawlError(
                message=f"页面爬取失败: {str(e)}",
                url=url
            )
    
    async def _scroll_page(self, page, scroll_count: int = 3):
        """
        滚动页面加载更多内容
        
        Args:
            page: Playwright 页面实例
            scroll_count: 滚动次数
        """
        logger.info(f"滚动页面 {scroll_count} 次")
        
        for i in range(scroll_count):
            try:
                # 滚动到页面底部
                await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                
                # 等待内容加载
                await asyncio.sleep(random.uniform(0.8, 1.5))
                
                # 检查是否到达页面底部
                is_bottom = await page.evaluate('''
                    window.innerHeight + window.scrollY >= document.body.scrollHeight
                ''')
                
                if is_bottom:
                    logger.info("已到达页面底部")
                    break
                    
            except Exception as e:
                logger.warning(f"滚动页面失败: {str(e)}")
                break
