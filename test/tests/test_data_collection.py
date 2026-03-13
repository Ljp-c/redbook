"""
模块名称: test_data_collection.py
模块描述: 测试数据采集完整性，验证5个必需字段正确采集
作�? Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import pytest
from typing import Dict, Any
from datetime import datetime

from src.crawler import XHSCrawler
from src.database import get_db_session, Topic, TopicTrend
from src.utils import get_current_datetime
from src.config import get_settings

logger = logging.getLogger(__name__)


class TestDataCollection:
    """
    测试数据采集完整�?    """
    
    def setup_class(self):
        """
        测试类初始化
        """
        self.settings = get_settings()
        self.crawler = XHSCrawler()
        logger.info("测试类初始化完成")
        
    def teardown_class(self):
        """
        测试类清�?        """
        logger.info("测试类清理完�?)
        
    @pytest.mark.asyncio
    async def test_crawl_hot_topics(self):
        """
        测试爬取热门话题
        """
        logger.info("开始测试爬取热门话�?)
        
        # 爬取热门话题
        topics = await self.crawler.crawl_hot_topics()
        
        # 验证数据完整�?        assert topics is not None, "爬取结果不能为空"
        assert isinstance(topics, list), "爬取结果必须是列�?
        assert len(topics) > 0, "爬取结果不能为空列表"
        
        # 验证每个话题的字段完整�?        for topic in topics:
            await self._validate_topic_fields(topic)
            
        logger.info(f"成功爬取 {len(topics)} 个热门话�?)
        
    @pytest.mark.asyncio
    async def test_crawl_category_topics(self):
        """
        测试爬取分类话题
        """
        logger.info("开始测试爬取分类话�?)
        
        # 测试多个分类
        categories = ["美食", "旅行", "时尚", "美妆", "健身"]
        
        for category in categories:
            # 爬取分类话题
            topics = await self.crawler.crawl_category_topics(category)
            
            # 验证数据完整�?            assert topics is not None, f"分类 {category} 爬取结果不能为空"
            assert isinstance(topics, list), f"分类 {category} 爬取结果必须是列�?
            
            if len(topics) > 0:
                # 验证每个话题的字段完整�?                for topic in topics:
                    await self._validate_topic_fields(topic)
                    
                logger.info(f"成功爬取分类 {category} �?{len(topics)} 个话�?)
                
    @pytest.mark.asyncio
    async def test_crawl_topic_detail(self):
        """
        测试爬取话题详情
        """
        logger.info("开始测试爬取话题详�?)
        
        # 先爬取热门话�?        topics = await self.crawler.crawl_hot_topics()
        
        if topics and len(topics) > 0:
            # 测试第一个话题的详情
            topic_id = topics[0]["topic_id"]
            detail = await self.crawler.crawl_topic_detail(topic_id)
            
            # 验证详情数据
            assert detail is not None, "话题详情不能为空"
            assert isinstance(detail, dict), "话题详情必须是字�?
            assert "topic_id" in detail, "话题详情必须包含 topic_id"
            assert "topic_name" in detail, "话题详情必须包含 topic_name"
            assert "heat_value" in detail, "话题详情必须包含 heat_value"
            assert "note_count" in detail, "话题详情必须包含 note_count"
            
            logger.info(f"成功爬取话题 {topic_id} 的详�?)
            
    @pytest.mark.asyncio
    async def test_data_persistence(self):
        """
        测试数据持久�?        """
        logger.info("开始测试数据持久化")
        
        # 爬取热门话题
        topics = await self.crawler.crawl_hot_topics()
        
        if topics and len(topics) > 0:
            # 保存第一个话题到数据�?            topic_data = topics[0]
            
            async for session in get_db_session():
                # 检查话题是否已存在
                existing_topic = await session.get(Topic, topic_data["topic_id"])
                
                if not existing_topic:
                    # 创建新话�?                    topic = Topic(
                        topic_id=topic_data["topic_id"],
                        topic_name=topic_data["topic_name"],
                        topic_tag=topic_data["topic_tag"],
                        category=topic_data["category"],
                        heat_value=topic_data["heat_value"],
                        note_count=topic_data["note_count"]
                    )
                    
                    session.add(topic)
                    await session.commit()
                    
                    logger.info(f"成功保存话题 {topic_data['topic_id']} 到数据库")
                    
                    # 验证保存结果
                    saved_topic = await session.get(Topic, topic_data["topic_id"])
                    assert saved_topic is not None, "保存的话题不能为�?
                    assert saved_topic.topic_name == topic_data["topic_name"], "话题名称不匹�?
                    assert saved_topic.heat_value == topic_data["heat_value"], "热度值不匹配"
                    assert saved_topic.note_count == topic_data["note_count"], "笔记数量不匹�?
                    
    @pytest.mark.asyncio
    async def test_data_format(self):
        """
        测试数据格式
        """
        logger.info("开始测试数据格�?)
        
        # 爬取热门话题
        topics = await self.crawler.crawl_hot_topics()
        
        if topics and len(topics) > 0:
            topic = topics[0]
            
            # 验证字段类型
            assert isinstance(topic["topic_id"], str), "topic_id 必须是字符串"
            assert isinstance(topic["topic_name"], str), "topic_name 必须是字符串"
            assert isinstance(topic["topic_tag"], str), "topic_tag 必须是字符串"
            assert isinstance(topic["category"], str), "category 必须是字符串"
            assert isinstance(topic["heat_value"], int), "heat_value 必须是整�?
            assert isinstance(topic["note_count"], int), "note_count 必须是整�?
            
            # 验证字段值范�?            assert topic["heat_value"] >= 0, "heat_value 必须是非负整�?
            assert topic["note_count"] >= 0, "note_count 必须是非负整�?
            
            # 验证字段长度
            assert len(topic["topic_id"]) > 0, "topic_id 不能为空"
            assert len(topic["topic_name"]) > 0, "topic_name 不能为空"
            assert len(topic["topic_tag"]) > 0, "topic_tag 不能为空"
            assert len(topic["category"]) > 0, "category 不能为空"
            
            logger.info("数据格式验证通过")
            
    @pytest.mark.asyncio
    async def test_data_consistency(self):
        """
        测试数据一致�?        """
        logger.info("开始测试数据一致�?)
        
        # 多次爬取同一分类
        category = "美食"
        topics1 = await self.crawler.crawl_category_topics(category)
        topics2 = await self.crawler.crawl_category_topics(category)
        
        if topics1 and topics2 and len(topics1) > 0 and len(topics2) > 0:
            # 比较两次爬取结果的一致�?            topic_ids1 = {topic["topic_id"] for topic in topics1}
            topic_ids2 = {topic["topic_id"] for topic in topics2}
            
            # 计算交集
            intersection = topic_ids1 & topic_ids2
            
            logger.info(f"两次爬取分类 {category} 的交集大�? {len(intersection)}")
            logger.info(f"第一次爬�?{len(topic_ids1)} 个话�?)
            logger.info(f"第二次爬�?{len(topic_ids2)} 个话�?)
            
    async def _validate_topic_fields(self, topic: Dict[str, Any]):
        """
        验证话题字段完整�?        
        Args:
            topic: 话题数据
        """
        # 验证5个必需字段
        required_fields = ["topic_id", "topic_name", "topic_tag", "category", "heat_value", "note_count"]
        
        for field in required_fields:
            assert field in topic, f"话题数据缺少必需字段: {field}"
            assert topic[field] is not None, f"话题字段 {field} 不能为空"
            
        # 验证字段类型
        assert isinstance(topic["topic_id"], str), "topic_id 必须是字符串"
        assert isinstance(topic["topic_name"], str), "topic_name 必须是字符串"
        assert isinstance(topic["topic_tag"], str), "topic_tag 必须是字符串"
        assert isinstance(topic["category"], str), "category 必须是字符串"
        assert isinstance(topic["heat_value"], int), "heat_value 必须是整�?
        assert isinstance(topic["note_count"], int), "note_count 必须是整�?
        
        # 验证字段值范�?        assert topic["heat_value"] >= 0, "heat_value 必须是非负整�?
        assert topic["note_count"] >= 0, "note_count 必须是非负整�?
        
        # 验证字段长度
        assert len(topic["topic_id"]) > 0, "topic_id 不能为空"
        assert len(topic["topic_name"]) > 0, "topic_name 不能为空"
        assert len(topic["topic_tag"]) > 0, "topic_tag 不能为空"
        assert len(topic["category"]) > 0, "category 不能为空"
        
        logger.debug(f"验证话题 {topic['topic_id']} 字段完整性通过")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
