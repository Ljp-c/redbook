"""
模块名称: crawler.py
模块描述: Firecrawl 爬虫核心模块，使用官方 FirecrawlApp 客户端进行网页内容抓取
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，使用官方 FirecrawlApp 客户端
"""

import time
from typing import Any, Dict, List, Optional, Tuple

from firecrawl import FirecrawlApp

from xiaohongshu_crawler.config import get_firecrawl_config
from xiaohongshu_crawler.utils.decorators import retry, rate_limit
from xiaohongshu_crawler.utils.exceptions import (
    CrawlerConnectionError,
    CrawlerError,
    CrawlerRateLimitError,
    CrawlerTimeoutError,
)
from xiaohongshu_crawler.utils.logger import get_logger
from xiaohongshu_crawler.utils.validators import validate_url

logger = get_logger(__name__)


class FirecrawlCrawler:
    """
    Firecrawl 爬虫核心类

    职责:
        - 初始化 Firecrawl 客户端连接
        - 封装 scrape_url 方法 (单页面爬取)
        - 封装 crawl_url 方法 (多页面爬取)
        - 封装 map_url 方法 (站点地图获取)
        - 实现请求重试机制 (指数退避)
        - 实现请求频率限制
        - 完整的错误处理和日志记录

    使用示例:
        >>> crawler = FirecrawlCrawler()
        >>> result = crawler.scrape_url("https://www.xiaohongshu.com/explore")

    Attributes:
        config: Firecrawl 配置实例
        client: FirecrawlApp 客户端实例
        request_count: 请求计数器
        last_request_time: 上次请求时间
    """

    def __init__(self):
        """
        初始化 Firecrawl 爬虫

        Raises:
            ConfigurationError: 配置无效时抛出
        """
        self.config = get_firecrawl_config()
        self.client = None
        self.request_count = 0
        self.last_request_time = 0

        self._initialize_client()
        logger.info(f"FirecrawlCrawler initialized with API: {self.config.api_url}")

    def _initialize_client(self) -> None:
        """
        初始化 FirecrawlApp 客户端

        Raises:
            ConfigurationError: 配置无效时抛出
        """
        try:
            if not self.config.api_key:
                raise ValueError("Firecrawl API key is required")
            if not self.config.api_url:
                raise ValueError("Firecrawl API URL is required")

            self.client = FirecrawlApp(
                api_key=self.config.api_key,
                api_url=self.config.api_url
            )

            logger.info("FirecrawlApp client initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize FirecrawlApp client: {e}")
            raise

    @retry(max_attempts=3, delay_seconds=2, backoff_factor=2)
    @rate_limit(max_calls=5, period=60)  # 60秒内最多5次请求
    def scrape_url(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        单页面爬取

        Args:
            url (str): 目标页面URL
            params (dict, optional): 爬取参数，包含:
                - formats: 返回格式列表
                - waitFor: 等待时间(毫秒)
                - timeout: 超时时间(毫秒)
                - mobile: 是否使用移动设备
                - includeTags: 包含的标签
                - excludeTags: 排除的标签
                - onlyMainContent: 是否只获取主内容

        Returns:
            dict: 爬取结果，包含:
                - success (bool): 是否成功
                - url (str): 原始URL
                - data: 爬取的数据
                - crawled_at (str): 爬取时间

        Raises:
            CrawlerError: 爬取失败时抛出
            CrawlerTimeoutError: 爬取超时
            CrawlerConnectionError: 连接失败

        Example:
            >>> result = crawler.scrape_url(
            ...     "https://www.xiaohongshu.com/explore",
            ...     {
            ...         'formats': ['markdown', 'html', 'links'],
            ...         'waitFor': 5000,
            ...         'timeout': 30000
            ...     }
            ... )
        """
        # 1. URL 校验
        if not validate_url(url):
            raise CrawlerError(f"Invalid URL format: {url}")

        # 2. 合并默认参数
        default_params = {
            'formats': ['markdown', 'html', 'links', 'screenshot'],
            'waitFor': 5000,
            'timeout': 30000,
            'mobile': False,
            'includeTags': ['article', 'div', 'section'],
            'excludeTags': ['nav', 'footer', 'header'],
            'onlyMainContent': True
        }

        if params:
            default_params.update(params)

        logger.info(f"Scraping URL: {url}")
        logger.debug(f"Scrape params: {default_params}")

        try:
            start_time = time.time()
            self.request_count += 1
            self.last_request_time = start_time

            # 3. 调用 Firecrawl API
            result = self.client.scrape_url(
                url=url,
                params=default_params
            )

            duration = time.time() - start_time
            logger.info(f"Scraped {url} in {duration:.2f}s")

            # 4. 标准化返回格式
            return {
                "success": True,
                "url": url,
                "data": result,
                "crawled_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "duration_seconds": round(duration, 2)
            }

        except Exception as e:
            error_msg = f"Failed to scrape {url}: {e}"
            logger.error(error_msg)

            if "timeout" in str(e).lower():
                raise CrawlerTimeoutError(error_msg)
            elif "connection" in str(e).lower():
                raise CrawlerConnectionError(error_msg)
            elif "rate limit" in str(e).lower():
                raise CrawlerRateLimitError(error_msg)
            else:
                raise CrawlerError(error_msg)

    @retry(max_attempts=3, delay_seconds=5, backoff_factor=2)
    @rate_limit(max_calls=3, period=60)  # 批量爬取限制更严格
    def crawl_url(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        poll_interval: int = 5
    ) -> Dict[str, Any]:
        """
        批量爬取 (站点抓取)

        Args:
            url (str): 起始URL
            params (dict, optional): 爬取参数，包含:
                - limit: 最大页面数
                - scrapeOptions: 单页面爬取参数
                - maxDepth: 最大深度
                - includePatterns: 包含的URL模式
                - excludePatterns: 排除的URL模式
            poll_interval (int): 轮询间隔(秒)

        Returns:
            dict: 爬取结果，包含:
                - success (bool): 是否成功
                - url (str): 起始URL
                - data: 爬取的数据
                - crawled_at (str): 爬取时间

        Raises:
            CrawlerError: 爬取失败时抛出

        Example:
            >>> result = crawler.crawl_url(
            ...     "https://www.xiaohongshu.com/explore",
            ...     {
            ...         'limit': 100,
            ...         'scrapeOptions': {
            ...             'formats': ['markdown', 'html']
            ...         }
            ...     }
            ... )
        """
        # 1. URL 校验
        if not validate_url(url):
            raise CrawlerError(f"Invalid URL format: {url}")

        # 2. 合并默认参数
        default_params = {
            'limit': 10,
            'scrapeOptions': {
                'formats': ['markdown', 'html', 'links'],
                'waitFor': 2000,
                'timeout': 30000
            },
            'maxDepth': 2
        }

        if params:
            default_params.update(params)

        logger.info(f"Starting crawl from: {url}")
        logger.info(f"Crawl params: limit={default_params.get('limit')}, maxDepth={default_params.get('maxDepth')}")

        try:
            start_time = time.time()
            self.request_count += 1
            self.last_request_time = start_time

            # 3. 调用 Firecrawl API
            result = self.client.crawl_url(
                url=url,
                params=default_params,
                poll_interval=poll_interval
            )

            duration = time.time() - start_time
            pages_crawled = len(result.get('data', {}).get('pages', []))
            logger.info(f"Crawl completed in {duration:.2f}s, {pages_crawled} pages crawled")

            # 4. 标准化返回格式
            return {
                "success": True,
                "url": url,
                "data": result,
                "pages_crawled": pages_crawled,
                "crawled_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "duration_seconds": round(duration, 2)
            }

        except Exception as e:
            error_msg = f"Failed to crawl {url}: {e}"
            logger.error(error_msg)
            raise CrawlerError(error_msg)

    @retry(max_attempts=3, delay_seconds=2, backoff_factor=2)
    @rate_limit(max_calls=10, period=60)
    def map_url(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        获取站点地图

        Args:
            url (str): 目标站点URL
            params (dict, optional): 地图获取参数

        Returns:
            dict: 站点地图结果

        Raises:
            CrawlerError: 获取失败时抛出

        Example:
            >>> result = crawler.map_url("https://www.xiaohongshu.com")
        """
        # 1. URL 校验
        if not validate_url(url):
            raise CrawlerError(f"Invalid URL format: {url}")

        logger.info(f"Mapping site: {url}")

        try:
            start_time = time.time()
            self.request_count += 1
            self.last_request_time = start_time

            # 2. 调用 Firecrawl API (如果支持)
            # 注意: 这里需要根据 Firecrawl API 的实际方法名调整
            # 假设 API 方法为 map_url
            result = self.client.map_url(
                url=url,
                params=params or {}
            )

            duration = time.time() - start_time
            logger.info(f"Site mapping completed in {duration:.2f}s")

            return {
                "success": True,
                "url": url,
                "data": result,
                "mapped_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "duration_seconds": round(duration, 2)
            }

        except Exception as e:
            error_msg = f"Failed to map site {url}: {e}"
            logger.error(error_msg)
            raise CrawlerError(error_msg)

    def health_check(self) -> Dict[str, Any]:
        """
        检查 Firecrawl 服务健康状态

        Returns:
            dict: 健康检查结果
        """
        try:
            # 尝试一个简单的请求
            test_url = "https://example.com"
            result = self.scrape_url(
                test_url,
                {
                    'formats': ['html'],
                    'timeout': 10000,
                    'onlyMainContent': True
                }
            )

            return {
                "status": "healthy",
                "api_url": self.config.api_url,
                "request_count": self.request_count,
                "last_request": self.last_request_time,
                "test_result": "success" if result.get("success") else "failed"
            }

        except Exception as e:
            return {
                "status": "unhealthy",
                "api_url": self.config.api_url,
                "error": str(e)
            }

    def get_stats(self) -> Dict[str, Any]:
        """
        获取爬虫统计信息

        Returns:
            dict: 统计信息
        """
        return {
            "request_count": self.request_count,
            "api_url": self.config.api_url,
            "last_request_time": self.last_request_time,
            "config": {
                "max_pages_per_crawl": self.config.max_pages_per_crawl,
                "crawl_depth": self.config.crawl_depth
            }
        }

    def reset_stats(self) -> None:
        """
        重置统计信息
        """
        self.request_count = 0
        self.last_request_time = 0
        logger.info("Crawler stats reset")

    def __enter__(self):
        """
        上下文管理器入口

        Returns:
            self: 爬虫实例
        """
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        上下文管理器出口

        Args:
            exc_type: 异常类型
            exc_val: 异常值
            exc_tb: 异常追踪
        """
        logger.info("FirecrawlCrawler context exited")


# 全局爬虫实例缓存
_crawler_instance: Optional[FirecrawlCrawler] = None


def get_crawler() -> FirecrawlCrawler:
    """
    获取爬虫实例 (单例模式)

    Returns:
        FirecrawlCrawler: 爬虫实例

    Example:
        >>> crawler = get_crawler()
        >>> result = crawler.scrape_url("https://www.xiaohongshu.com/explore")
    """
    global _crawler_instance
    if _crawler_instance is None:
        _crawler_instance = FirecrawlCrawler()
    return _crawler_instance


def create_crawler() -> FirecrawlCrawler:
    """
    创建新的爬虫实例

    Returns:
        FirecrawlCrawler: 新的爬虫实例
    """
    return FirecrawlCrawler()
