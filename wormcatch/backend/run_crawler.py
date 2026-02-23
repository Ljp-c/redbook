"""
模块名称: run_crawler.py
模块描述: 爬虫运行示例脚本
作者: Assistant
创建日期: 2026-02-11
"""

import asyncio
import logging
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

from app.config import get_settings
from app.crawler import FirecrawlClient, XHSCrawler
from app.utils import setup_logging


async def main():
    """
    主函数 - 运行爬虫示例
    """
    # 设置日志
    setup_logging(level="INFO")
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 60)
    logger.info("小红书热门话题爬虫启动")
    logger.info("=" * 60)
    
    # 获取配置
    settings = get_settings()
    
    # 检查 API Key
    if not settings.FIRECRAWL_API_KEY or settings.FIRECRAWL_API_KEY == "your-firecrawl-api-key-here":
        logger.error("错误: 请设置 FIRECRAWL_API_KEY 环境变量")
        logger.error("1. 复制 .env.example 为 .env")
        logger.error("2. 在 .env 文件中设置你的 Firecrawl API Key")
        logger.error("获取 API Key: https://firecrawl.dev")
        return
    
    try:
        # 创建 Firecrawl 客户端
        logger.info("初始化 Firecrawl 客户端...")
        client = FirecrawlClient(api_key=settings.FIRECRAWL_API_KEY)
        
        # 创建小红书爬虫
        logger.info("初始化小红书爬虫...")
        crawler = XHSCrawler(client)
        
        # 示例 1: 爬取热门话题（发现页）
        logger.info("\n" + "=" * 60)
        logger.info("示例 1: 爬取热门话题")
        logger.info("=" * 60)
        
        topics = await crawler.crawl_hot_topics()
        logger.info(f"成功获取 {len(topics)} 个热门话题")
        
        # 显示前 5 个话题
        for i, topic in enumerate(topics[:5], 1):
            logger.info(f"\n话题 {i}:")
            logger.info(f"  名称: {topic.get('topic_name')}")
            logger.info(f"  标签: {topic.get('topic_tag')}")
            logger.info(f"  分类: {topic.get('category')}")
            logger.info(f"  热度: {topic.get('heat_value', 0)}")
            logger.info(f"  笔记数: {topic.get('note_count', 0)}")
        
        # 示例 2: 爬取指定分类
        logger.info("\n" + "=" * 60)
        logger.info("示例 2: 爬取美妆护肤分类")
        logger.info("=" * 60)
        
        beauty_topics = await crawler.crawl_category_topics("美妆护肤")
        logger.info(f"成功获取 {len(beauty_topics)} 个美妆话题")
        
        # 示例 3: 爬取话题详情
        if topics:
            logger.info("\n" + "=" * 60)
            logger.info("示例 3: 爬取话题详情")
            logger.info("=" * 60)
            
            first_topic = topics[0]
            topic_name = first_topic.get('topic_name')
            topic_tag = first_topic.get('topic_tag')
            
            logger.info(f"爬取话题: {topic_name}")
            detail = await crawler.crawl_topic_detail(topic_name, topic_tag)
            
            logger.info(f"话题详情:")
            logger.info(f"  热度值: {detail.get('heat_value', 0)}")
            logger.info(f"  笔记数: {detail.get('note_count', 0)}")
            logger.info(f"  趋势方向: {detail.get('trend_direction', 'stable')}")
        
        logger.info("\n" + "=" * 60)
        logger.info("爬虫运行完成")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"爬虫运行失败: {str(e)}")
        raise


if __name__ == "__main__":
    # 运行异步主函数
    asyncio.run(main())
