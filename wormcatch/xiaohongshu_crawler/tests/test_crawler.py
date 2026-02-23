"""
模块名称: test_crawler.py
模块描述: 爬虫模块单元测试
作者: Assistant
创建日期: 2026-02-11
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from xiaohongshu_crawler.core.crawler import FirecrawlCrawler
from xiaohongshu_crawler.utils.exceptions import CrawlerConnectionError, CrawlerTimeoutError


class TestFirecrawlCrawler:
    """FirecrawlCrawler 测试类"""

    @pytest.fixture
    def crawler(self):
        """创建爬虫实例"""
        with patch('xiaohongshu_crawler.core.crawler.FirecrawlApp') as mock_app:
            mock_app_instance = MagicMock()
            mock_app.return_value = mock_app_instance
            crawler = FirecrawlCrawler()
            crawler.app = mock_app_instance
            yield crawler

    def test_init(self, crawler):
        """测试初始化"""
        assert crawler is not None
        assert crawler.app is not None

    def test_scrape_url_success(self, crawler):
        """测试成功爬取 URL"""
        # 模拟成功响应
        expected_result = {
            "markdown": "# Test Content",
            "html": "<h1>Test Content</h1>",
            "metadata": {"title": "Test Page"}
        }
        crawler.app.scrape_url.return_value = expected_result

        result = crawler.scrape_url("https://example.com")

        assert result == expected_result
        crawler.app.scrape_url.assert_called_once_with(
            "https://example.com",
            params={"formats": ["markdown", "html"]}
        )

    def test_scrape_url_failure(self, crawler):
        """测试爬取失败"""
        crawler.app.scrape_url.side_effect = Exception("Connection failed")

        result = crawler.scrape_url("https://example.com")

        assert result is None

    def test_crawl_url_success(self, crawler):
        """测试成功多页面爬取"""
        expected_result = {
            "pages": [
                {"markdown": "Page 1", "url": "https://example.com/1"},
                {"markdown": "Page 2", "url": "https://example.com/2"}
            ]
        }
        crawler.app.crawl_url.return_value = expected_result

        result = crawler.crawl_url("https://example.com")

        assert result == expected_result
        crawler.app.crawl_url.assert_called_once()

    def test_map_url_success(self, crawler):
        """测试成功获取站点地图"""
        expected_result = {
            "links": [
                "https://example.com/page1",
                "https://example.com/page2"
            ]
        }
        crawler.app.map_url.return_value = expected_result

        result = crawler.map_url("https://example.com")

        assert result == expected_result
        crawler.app.map_url.assert_called_once_with("https://example.com")

    def test_close(self, crawler):
        """测试关闭爬虫"""
        # 关闭方法不应该抛出异常
        crawler.close()


class TestCrawlerExceptions:
    """爬虫异常测试类"""

    def test_crawler_connection_error(self):
        """测试连接错误异常"""
        error = CrawlerConnectionError(
            message="Failed to connect",
            url="https://example.com"
        )
        assert "Failed to connect" in str(error)
        assert "https://example.com" in str(error)

    def test_crawler_timeout_error(self):
        """测试超时错误异常"""
        error = CrawlerTimeoutError(
            message="Request timed out",
            timeout_seconds=30,
            url="https://example.com"
        )
        assert "Request timed out" in str(error)
        assert "30s" in str(error)
