"""
模块名称: firecrawl_config.py
模块描述: Firecrawl API 配置模块，管理爬虫服务连接参数
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本
"""

import os
from dataclasses import dataclass, field
from typing import List, Optional

from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


@dataclass(frozen=True)
class FirecrawlConfig:
    """
    Firecrawl API 配置类

    职责:
        - 管理 Firecrawl API 连接参数
        - 配置爬取选项默认值
        - 管理目标爬取URL列表

    Attributes:
        api_key (str): Firecrawl API 密钥
        api_url (str): Firecrawl API 服务地址
        default_formats (List[str]): 默认返回格式
        default_wait_for (int): 默认页面加载等待时间(毫秒)
        default_timeout (int): 默认请求超时时间(毫秒)
        target_urls (List[str]): 目标爬取URL列表

    Example:
        >>> config = FirecrawlConfig()
        >>> print(config.api_url)
        'http://localhost:3002'
    """

    # API 连接配置
    api_key: str = field(
        default_factory=lambda: os.getenv(
            "FIRECRAWL_API_KEY", "fc-local-dev-key-123456"
        )
    )
    api_url: str = field(
        default_factory=lambda: os.getenv(
            "FIRECRAWL_API_URL", "http://localhost:3002"
        )
    )

    # 默认爬取选项
    default_formats: List[str] = field(
        default_factory=lambda: os.getenv(
            "FIRECRAWL_DEFAULT_FORMATS", "markdown,html,links"
        ).split(",")
    )
    default_wait_for: int = field(
        default_factory=lambda: int(os.getenv("FIRECRAWL_DEFAULT_WAIT_FOR", "2000"))
    )
    default_timeout: int = field(
        default_factory=lambda: int(os.getenv("FIRECRAWL_DEFAULT_TIMEOUT", "30000"))
    )

    # 爬取行为配置
    max_pages_per_crawl: int = field(
        default_factory=lambda: int(os.getenv("FIRECRAWL_MAX_PAGES", "10"))
    )
    crawl_depth: int = field(
        default_factory=lambda: int(os.getenv("FIRECRAWL_CRAWL_DEPTH", "2"))
    )
    respect_robots_txt: bool = field(
        default_factory=lambda: os.getenv("FIRECRAWL_RESPECT_ROBOTS", "true").lower()
        == "true"
    )

    # 目标URL配置
    target_urls: List[str] = field(
        default_factory=lambda: os.getenv(
            "FIRECRAWL_TARGET_URLS",
            "https://www.xiaohongshu.com/explore",
        ).split(",")
    )

    @property
    def base_headers(self) -> dict:
        """
        获取 API 请求基础 Headers

        Returns:
            dict: 包含认证信息的 Headers
        """
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    @property
    def scrape_endpoint(self) -> str:
        """
        获取单页面爬取端点

        Returns:
            str: 完整端点URL
        """
        return f"{self.api_url}/v1/scrape"

    @property
    def crawl_endpoint(self) -> str:
        """
        获取批量爬取端点

        Returns:
            str: 完整端点URL
        """
        return f"{self.api_url}/v1/crawl"

    def get_default_scrape_options(self) -> dict:
        """
        获取默认爬取选项

        Returns:
            dict: 默认选项字典
        """
        return {
            "formats": self.default_formats,
            "waitFor": self.default_wait_for,
            "timeout": self.default_timeout,
        }

    def __post_init__(self):
        """配置校验"""
        if not self.api_key:
            raise ValueError("Firecrawl API key cannot be empty")
        if not self.api_url:
            raise ValueError("Firecrawl API URL cannot be empty")


# 全局配置实例缓存
_firecrawl_config_instance: Optional[FirecrawlConfig] = None


def get_firecrawl_config() -> FirecrawlConfig:
    """
    获取 Firecrawl 配置实例（单例模式）

    Returns:
        FirecrawlConfig: Firecrawl 配置实例
    """
    global _firecrawl_config_instance
    if _firecrawl_config_instance is None:
        _firecrawl_config_instance = FirecrawlConfig()
    return _firecrawl_config_instance
