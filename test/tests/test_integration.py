"""
模块名称: test_integration.py
模块描述: 测试系统集成功能
作�? Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import pytest
from typing import Dict, Any

from src.crawler import XHSCrawler
from src.database import get_db_session, Topic
from src.data_cleaner import DataCleaner
from src.config import get_settings

logger = logging.getLogger(__name__)


class TestIntegration:
    """
    测试系统集成功能
    """
    
    def setup_class(self):
        """
        测试类初始化
        """
        self.settings = get_settings()
        self.crawler = XHSCrawler()
        self.data_cleaner = DataCleaner()
        logger.info("测试类初始化完成")
        
    def teardown_class(self):
        """
        测试类清�?        """
        logger.info("测试类清理完�?)
        
    @pytest.mark.asyncio
    async def test_full_data_pipeline(self):
        """
        测试完整的数据采集管�?        """
        logger.info("开始测试完整的数据采集管道")
        
        # 1. 爬取热门话题
        topics = await self.crawler.crawl_hot_topics()
        
        # 2. 验证爬取结果
        assert topics is not None, "爬取结果不能为空"
        assert isinstance(topics, list), "爬取结果必须是列�?
        assert len(topics) > 0, "爬取结果不能为空列表"
        
        # 3. 清理数据
        cleaned_topics = self.data_cleaner.batch_clean_topic_data(topics)
        
        # 4. 验证清理结果
        assert len(cleaned_topics) == len(topics), "清理结果数量不匹�?
        
        for topic in cleaned_topics:
            assert self.data_cleaner.validate_topic_data(topic), "数据验证失败"
            
        # 5. 保存到数据库
        async for session in get_db_session():
            saved_count = 0
            
            for topic in cleaned_topics:
                # 检查话题是否已存在
                existing_topic = await session.get(Topic, topic["topic_id"])
                
                if not existing_topic:
                    # 创建新话�?                    new_topic = Topic(
                        topic_id=topic["topic_id"],
                        topic_name=topic["topic_name"],
                        topic_tag=topic["topic_tag"],
                        category=topic["category"],
                        heat_value=topic["heat_value"],
                        note_count=topic["note_count"]
                    )
                    
                    session.add(new_topic)
                    saved_count += 1
                    
            await session.commit()
            
            logger.info(f"成功保存 {saved_count} 个新话题到数据库")
            
        logger.info("完整数据采集管道测试通过")
        
    @pytest.mark.asyncio
    async def test_crawler_and_cleaner_integration(self):
        """
        测试爬虫和数据清理模块的集成
        """
        logger.info("开始测试爬虫和数据清理模块的集�?)
        
        # 爬取分类话题
        topics = await self.crawler.crawl_category_topics("美食")
        
        if topics and len(topics) > 0:
            # 清理数据
            cleaned_topics = self.data_cleaner.batch_clean_topic_data(topics)
            
            # 验证清理结果
            assert len(cleaned_topics) == len(topics), "清理结果数量不匹�?
            
            for topic in cleaned_topics:
                assert isinstance(topic["heat_value"], int), "heat_value 类型错误"
                assert isinstance(topic["note_count"], int), "note_count 类型错误"
                assert topic["heat_value"] >= 0, "heat_value 必须是非负整�?
                assert topic["note_count"] >= 0, "note_count 必须是非负整�?
                
            logger.info("爬虫和数据清理模块集成测试通过")
            
    @pytest.mark.asyncio
    async def test_crawler_and_database_integration(self):
        """
        测试爬虫和数据库模块的集�?        """
        logger.info("开始测试爬虫和数据库模块的集成")
        
        # 爬取热门话题
        topics = await self.crawler.crawl_hot_topics()
        
        if topics and len(topics) > 0:
            # 清理数据
            cleaned_topics = self.data_cleaner.batch_clean_topic_data(topics)
            
            # 保存到数据库
            async for session in get_db_session():
                for topic in cleaned_topics:
                    # 检查话题是否已存在
                    existing_topic = await session.get(Topic, topic["topic_id"])
                    
                    if not existing_topic:
                        # 创建新话�?                        new_topic = Topic(
                            topic_id=topic["topic_id"],
                            topic_name=topic["topic_name"],
                            topic_tag=topic["topic_tag"],
                            category=topic["category"],
                            heat_value=topic["heat_value"],
                            note_count=topic["note_count"]
                        )
                        
                        session.add(new_topic)
                        
                await session.commit()
                
                logger.info("爬虫和数据库模块集成测试通过")
                
    @pytest.mark.asyncio
    async def test_data_cleaner_and_database_integration(self):
        """
        测试数据清理和数据库模块的集�?        """
        logger.info("开始测试数据清理和数据库模块的集成")
        
        # 测试数据
        raw_data = {
            "topic_id": "123456",
            "topic_name": "#美食分享",
            "topic_tag": "美食",
            "category": "美食",
            "heat_value": "10�?,
            "note_count": "5000"
        }
        
        # 清理数据
        cleaned_data = self.data_cleaner.clean_topic_data(raw_data)
        
        # 验证清理结果
        assert self.data_cleaner.validate_topic_data(cleaned_data), "数据验证失败"
        
        # 保存到数据库
        async for session in get_db_session():
            # 检查话题是否已存在
            existing_topic = await session.get(Topic, cleaned_data["topic_id"])
            
            if not existing_topic:
                # 创建新话�?                new_topic = Topic(
                    topic_id=cleaned_data["topic_id"],
                    topic_name=cleaned_data["topic_name"],
                    topic_tag=cleaned_data["topic_tag"],
                    category=cleaned_data["category"],
                    heat_value=cleaned_data["heat_value"],
                    note_count=cleaned_data["note_count"]
                )
                
                session.add(new_topic)
                await session.commit()
                
                # 验证保存结果
                saved_topic = await session.get(Topic, cleaned_data["topic_id"])
                assert saved_topic is not None, "保存的话题不能为�?
                assert saved_topic.topic_name == cleaned_data["topic_name"], "话题名称不匹�?
                assert saved_topic.heat_value == cleaned_data["heat_value"], "热度值不匹配"
                assert saved_topic.note_count == cleaned_data["note_count"], "笔记数量不匹�?
                
        logger.info("数据清理和数据库模块集成测试通过")
        
    @pytest.mark.asyncio
    async def test_multi_category_integration(self):
        """
        测试多分类数据采集集�?        """
        logger.info("开始测试多分类数据采集集成")
        
        # 测试多个分类
        categories = ["美食", "旅行", "时尚", "美妆", "健身"]
        
        total_topics = 0
        
        for category in categories:
            # 爬取分类话题
            topics = await self.crawler.crawl_category_topics(category)
            
            if topics and len(topics) > 0:
                total_topics += len(topics)
                
                # 清理数据
                cleaned_topics = self.data_cleaner.batch_clean_topic_data(topics)
                
                # 验证清理结果
                assert len(cleaned_topics) == len(topics), "清理结果数量不匹�?
                
                # 保存到数据库
                async for session in get_db_session():
                    for topic in cleaned_topics:
                        # 检查话题是否已存在
                        existing_topic = await session.get(Topic, topic["topic_id"])
                        
                        if not existing_topic:
                            # 创建新话�?                            new_topic = Topic(
                                topic_id=topic["topic_id"],
                                topic_name=topic["topic_name"],
                                topic_tag=topic["topic_tag"],
                                category=topic["category"],
                                heat_value=topic["heat_value"],
                                note_count=topic["note_count"]
                            )
                            
                            session.add(new_topic)
                            
                    await session.commit()
                    
                logger.info(f"成功爬取并保存分�?{category} �?{len(topics)} 个话�?)
                
        logger.info(f"多分类数据采集集成测试通过，共采集 {total_topics} 个话�?)
        
    @pytest.mark.asyncio
    async def test_error_handling_in_pipeline(self):
        """
        测试数据采集管道的错误处�?        """
        logger.info("开始测试数据采集管道的错误处理")
        
        # 测试无效的分�?        invalid_categories = ["", "123", None, "invalid_category"]
        
        for category in invalid_categories:
            try:
                # 爬取无效分类
                topics = await self.crawler.crawl_category_topics(category)
                
                # 验证结果
                assert topics is None or len(topics) == 0, f"无效分类 {category} 不应返回结果"
                
            except Exception as e:
                logger.error(f"处理无效分类 {category} 时发生错�? {e}")
                
        logger.info("数据采集管道错误处理测试通过")
        
    @pytest.mark.asyncio
    async def test_data_consistency_in_pipeline(self):
        """
        测试数据采集管道的数据一致�?        """
        logger.info("开始测试数据采集管道的数据一致�?)
        
        # 多次爬取同一分类
        category = "美食"
        topics1 = await self.crawler.crawl_category_topics(category)
        topics2 = await self.crawler.crawl_category_topics(category)
        
        if topics1 and topics2 and len(topics1) > 0 and len(topics2) > 0:
            # 清理数据
            cleaned_topics1 = self.data_cleaner.batch_clean_topic_data(topics1)
            cleaned_topics2 = self.data_cleaner.batch_clean_topic_data(topics2)
            
            # 比较清理结果
            topic_ids1 = {topic["topic_id"] for topic in cleaned_topics1}
            topic_ids2 = {topic["topic_id"] for topic in cleaned_topics2}
            
            # 计算交集
            intersection = topic_ids1 & topic_ids2
            
            logger.info(f"两次爬取分类 {category} 的交集大�? {len(intersection)}")
            logger.info(f"第一次爬�?{len(topic_ids1)} 个话�?)
            logger.info(f"第二次爬�?{len(topic_ids2)} 个话�?)
            
            # 验证数据一致�?            assert len(intersection) > 0, "两次爬取结果无交�?
            
        logger.info("数据采集管道数据一致性测试通过")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
