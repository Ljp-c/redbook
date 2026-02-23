"""
模块名称: mock_crawler.py
模块描述: 模拟爬虫 - 生成测试数据
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import random
from datetime import datetime, date
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class MockCrawler:
    """
    模拟爬虫类 - 生成测试数据
    
    不需要真实的Firecrawl API，直接生成模拟数据
    """
    
    # 模拟话题数据
    MOCK_TOPICS = [
        {"topic_name": "早C晚A", "topic_tag": "#早C晚A护肤法", "category": "美妆护肤"},
        {"topic_name": "2026春季穿搭", "topic_tag": "#春季穿搭", "category": "穿搭时尚"},
        {"topic_name": "居家收纳技巧", "topic_tag": "#收纳小技巧", "category": "家居生活"},
        {"topic_name": "一周减脂餐", "topic_tag": "#减脂餐打卡", "category": "美食探店"},
        {"topic_name": "周末自驾游", "topic_tag": "#自驾游攻略", "category": "旅行出游"},
        {"topic_name": "瑜伽入门", "topic_tag": "#瑜伽打卡", "category": "运动健身"},
        {"topic_name": "婴儿辅食", "topic_tag": "#辅食分享", "category": "母婴育儿"},
        {"topic_name": "AI工具推荐", "topic_tag": "#AI工具", "category": "数码科技"},
        {"topic_name": "极简主义生活", "topic_tag": "#极简生活", "category": "家居生活"},
        {"topic_name": "平价美妆", "topic_tag": "#平价好物", "category": "美妆护肤"},
        {"topic_name": "职场穿搭", "topic_tag": "#职场穿搭", "category": "穿搭时尚"},
        {"topic_name": "健康轻食", "topic_tag": "#轻食主义", "category": "美食探店"},
        {"topic_name": "亲子游推荐", "topic_tag": "#亲子游", "category": "旅行出游"},
        {"topic_name": "室内健身", "topic_tag": "#居家健身", "category": "运动健身"},
        {"topic_name": "科学育儿", "topic_tag": "#科学育儿", "category": "母婴育儿"},
        {"topic_name": "手机摄影", "topic_tag": "#手机摄影", "category": "数码科技"},
        {"topic_name": "护肤品测评", "topic_tag": "#护肤测评", "category": "美妆护肤"},
        {"topic_name": "平价穿搭", "topic_tag": "#学生党穿搭", "category": "穿搭时尚"},
        {"topic_name": "自制美食", "topic_tag": "#美食教程", "category": "美食探店"},
        {"topic_name": "周边游攻略", "topic_tag": "#周边游", "category": "旅行出游"},
    ]
    
    def __init__(self):
        """初始化模拟爬虫"""
        logger.info("MockCrawler initialized")
    
    async def crawl_hot_topics(self) -> List[Dict[str, Any]]:
        """
        模拟爬取热门话题
        
        Returns:
            话题列表
        """
        logger.info("开始模拟爬取热门话题")
        
        await asyncio.sleep(2)
        
        topics = []
        for idx, topic in enumerate(self.MOCK_TOPICS):
            heat_value = random.randint(10000, 5000000)
            note_count = random.randint(100, 100000)
            
            topics.append({
                "topic_name": topic["topic_name"],
                "topic_tag": topic["topic_tag"],
                "category": topic["category"],
                "heat_value": heat_value,
                "note_count": note_count,
            })
        
        logger.info(f"模拟爬取完成，共获取 {len(topics)} 个话题")
        return topics
    
    async def crawl_category_topics(self, category: str) -> List[Dict[str, Any]]:
        """
        模拟爬取指定分类的话题
        
        Args:
            category: 分类名称
            
        Returns:
            话题列表
        """
        logger.info(f"开始模拟爬取分类: {category}")
        
        await asyncio.sleep(1.5)
        
        filtered_topics = [t for t in self.MOCK_TOPICS if t["category"] == category]
        
        topics = []
        for idx, topic in enumerate(filtered_topics):
            heat_value = random.randint(10000, 3000000)
            note_count = random.randint(100, 50000)
            
            topics.append({
                "topic_name": topic["topic_name"],
                "topic_tag": topic["topic_tag"],
                "category": topic["category"],
                "heat_value": heat_value,
                "note_count": note_count,
            })
        
        logger.info(f"分类 {category} 模拟爬取完成，获取 {len(topics)} 个话题")
        return topics
    
    async def crawl_all_categories(self) -> List[Dict[str, Any]]:
        """
        模拟爬取所有分类的话题
        
        Returns:
            所有话题的合并列表
        """
        logger.info("开始模拟爬取所有分类的话题")
        
        all_topics = []
        
        for topic in self.MOCK_TOPICS:
            heat_value = random.randint(10000, 5000000)
            note_count = random.randint(100, 100000)
            
            all_topics.append({
                "topic_name": topic["topic_name"],
                "topic_tag": topic["topic_tag"],
                "category": topic["category"],
                "heat_value": heat_value,
                "note_count": note_count,
            })
        
        logger.info(f"所有分类模拟爬取完成，共获取 {len(all_topics)} 个话题")
        return all_topics
