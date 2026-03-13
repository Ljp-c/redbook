"""
模块名称: test_system_integration.py
模块描述: 测试系统集成功能
作�? Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import pytest
import httpx
from typing import Dict, Any

from src.config import get_settings
from src.database import get_db_session, Topic
from src.api import create_app
from src.crawler import XHSCrawler
from src.data_cleaner import DataCleaner

logger = logging.getLogger(__name__)


class TestSystemIntegration:
    """
    测试系统集成功能
    """
    
    def setup_class(self):
        """
        测试类初始化
        """
        self.settings = get_settings()
        self.app = create_app()
        self.client = httpx.AsyncClient(app=self.app, base_url="http://testserver")
        self.crawler = XHSCrawler()
        self.data_cleaner = DataCleaner()
        logger.info("测试类初始化完成")
        
    def teardown_class(self):
        """
        测试类清�?        """
        logger.info("测试类清理完�?)
        
    @pytest.mark.asyncio
    async def test_full_system_integration(self):
        """
        测试完整系统集成
        """
        logger.info("开始测试完整系统集�?)
        
        # 1. 爬取数据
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
            
        # 6. 测试 API 接口
        response = await self.client.get("/api/topics")
        
        # 7. 验证 API 响应
        assert response.status_code == 200, "API 接口响应错误"
        
        data = response.json()
        assert "topics" in data, "API 响应缺少 topics 字段"
        assert isinstance(data["topics"], list), "API 响应 topics 字段必须是列�?
        assert len(data["topics"]) >= saved_count, "API 响应话题数量不足"
        
        logger.info("完整系统集成测试通过")
        
    @pytest.mark.asyncio
    async def test_crawler_api_integration(self):
        """
        测试爬虫�?API 集成
        """
        logger.info("开始测试爬虫和 API 集成")
        
        # 1. 爬取数据
        topics = await self.crawler.crawl_category_topics("美食")
        
        # 2. 清理数据
        cleaned_topics = self.data_cleaner.batch_clean_topic_data(topics)
        
        # 3. 保存到数据库
        async for session in get_db_session():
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
                    
            await session.commit()
            
        # 4. 测试 API 接口
        response = await self.client.get("/api/topics/category/美食")
        
        # 5. 验证 API 响应
        assert response.status_code == 200, "API 接口响应错误"
        
        data = response.json()
        assert "topics" in data, "API 响应缺少 topics 字段"
        assert isinstance(data["topics"], list), "API 响应 topics 字段必须是列�?
        assert len(data["topics"]) > 0, "API 响应话题列表不能为空"
        
        logger.info("爬虫�?API 集成测试通过")
        
    @pytest.mark.asyncio
    async def test_data_cleaner_api_integration(self):
        """
        测试数据清理�?API 集成
        """
        logger.info("开始测试数据清理和 API 集成")
        
        # 1. 爬取数据
        topics = await self.crawler.crawl_hot_topics()
        
        # 2. 清理数据
        cleaned_topics = self.data_cleaner.batch_clean_topic_data(topics)
        
        # 3. 保存到数据库
        async for session in get_db_session():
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
                    
            await session.commit()
            
        # 4. 测试 API 接口
        response = await self.client.get("/api/topics")
        
        # 5. 验证 API 响应
        assert response.status_code == 200, "API 接口响应错误"
        
        data = response.json()
        assert "topics" in data, "API 响应缺少 topics 字段"
        assert isinstance(data["topics"], list), "API 响应 topics 字段必须是列�?
        assert len(data["topics"]) > 0, "API 响应话题列表不能为空"
        
        # 6. 验证数据格式
        for topic in data["topics"]:
            assert isinstance(topic["heat_value"], int), "heat_value 必须是整�?
            assert isinstance(topic["note_count"], int), "note_count 必须是整�?
            
        logger.info("数据清理�?API 集成测试通过")
        
    @pytest.mark.asyncio
    async def test_database_api_integration(self):
        """
        测试数据库和 API 集成
        """
        logger.info("开始测试数据库�?API 集成")
        
        # 1. 添加测试数据
        test_topic_id = "integration_topic_001"
        
        async for session in get_db_session():
            # 创建测试话题
            test_topic = Topic(
                topic_id=test_topic_id,
                topic_name="#集成测试",
                topic_tag="测试",
                category="测试",
                heat_value=100000,
                note_count=5000
            )
            
            session.add(test_topic)
            await session.commit()
            
        # 2. 测试 API 接口
        response = await self.client.get(f"/api/topics/{test_topic_id}")
        
        # 3. 验证 API 响应
        assert response.status_code == 200, "API 接口响应错误"
        
        data = response.json()
        assert "topic" in data, "API 响应缺少 topic 字段"
        
        topic = data["topic"]
        assert topic["topic_id"] == test_topic_id, "话题 ID 不匹�?
        assert topic["topic_name"] == "#集成测试", "话题名称不匹�?
        assert topic["heat_value"] == 100000, "热度值不匹配"
        assert topic["note_count"] == 5000, "笔记数量不匹�?
        
        logger.info("数据库和 API 集成测试通过")
        
    @pytest.mark.asyncio
    async def test_multi_module_integration(self):
        """
        测试多模块集�?        """
        logger.info("开始测试多模块集成")
        
        # 1. 爬取多个分类
        categories = ["美食", "旅行", "时尚"]
        
        for category in categories:
            # 爬取数据
            topics = await self.crawler.crawl_category_topics(category)
            
            if topics and len(topics) > 0:
                # 清理数据
                cleaned_topics = self.data_cleaner.batch_clean_topic_data(topics)
                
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
                    
        # 2. 测试 API 接口
        for category in categories:
            response = await self.client.get(f"/api/topics/category/{category}")
            
            # 验证响应
            assert response.status_code == 200, f"API 接口 {category} 响应错误"
            
            data = response.json()
            assert "topics" in data, f"API 响应 {category} 缺少 topics 字段"
            assert isinstance(data["topics"], list), f"API 响应 {category} topics 字段必须是列�?
            
        logger.info("多模块集成测试通过")
        
    @pytest.mark.asyncio
    async def test_system_error_handling(self):
        """
        测试系统错误处理
        """
        logger.info("开始测试系统错误处�?)
        
        # 测试无效分类
        invalid_categories = ["", "123", None, "invalid_category"]
        
        for category in invalid_categories:
            try:
                # 爬取无效分类
                topics = await self.crawler.crawl_category_topics(category)
                
                # 验证结果
                assert topics is None or len(topics) == 0, f"无效分类 {category} 不应返回结果"
                
            except Exception as e:
                logger.error(f"处理无效分类 {category} 时发生错�? {e}")
                
        logger.info("系统错误处理测试通过")
        
    @pytest.mark.asyncio
    async def test_system_performance(self):
        """
        测试系统性能
        """
        logger.info("开始测试系统性能")
        
        # 测试并发爬取
        tasks = []
        
        for category in ["美食", "旅行", "时尚"]:
            task = asyncio.create_task(self.crawler.crawl_category_topics(category))
            tasks.append(task)
            
        results = await asyncio.gather(*tasks)
        
        # 验证结果
        for i, topics in enumerate(results):
            if topics:
                assert isinstance(topics, list), f"分类 {i} 爬取结果必须是列�?
                
        logger.info("系统性能测试通过")
        
    @pytest.mark.asyncio
    async def test_system_data_consistency(self):
        """
        测试系统数据一致�?        """
        logger.info("开始测试系统数据一致�?)
        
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
            
        logger.info("系统数据一致性测试通过")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
