"""
模块名称: test_api_compatibility.py
模块描述: 测试 API 服务兼容性，验证零修改可�?作�? Assistant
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

logger = logging.getLogger(__name__)


class TestAPICompatibility:
    """
    测试 API 服务兼容�?    """
    
    def setup_class(self):
        """
        测试类初始化
        """
        self.settings = get_settings()
        self.app = create_app()
        self.client = httpx.AsyncClient(app=self.app, base_url="http://testserver")
        logger.info("测试类初始化完成")
        
    def teardown_class(self):
        """
        测试类清�?        """
        logger.info("测试类清理完�?)
        
    @pytest.mark.asyncio
    async def test_api_health_check(self):
        """
        测试 API 健康检�?        """
        logger.info("开始测�?API 健康检�?)
        
        response = await self.client.get("/health")
        
        # 验证响应
        assert response.status_code == 200, "健康检查接口响应错�?
        assert response.json() == {"status": "healthy"}, "健康检查接口响应内容错�?
        
        logger.info("API 健康检查测试通过")
        
    @pytest.mark.asyncio
    async def test_api_get_topics(self):
        """
        测试获取话题列表接口
        """
        logger.info("开始测试获取话题列表接�?)
        
        # 先添加测试数�?        async for session in get_db_session():
            # 创建测试话题
            test_topic = Topic(
                topic_id="test_topic_001",
                topic_name="#测试话题",
                topic_tag="测试",
                category="测试",
                heat_value=100000,
                note_count=5000
            )
            
            session.add(test_topic)
            await session.commit()
            
        # 测试接口
        response = await self.client.get("/api/topics")
        
        # 验证响应
        assert response.status_code == 200, "获取话题列表接口响应错误"
        
        data = response.json()
        assert "topics" in data, "响应缺少 topics 字段"
        assert isinstance(data["topics"], list), "topics 字段必须是列�?
        assert len(data["topics"]) > 0, "话题列表不能为空"
        
        # 验证话题字段
        topic = data["topics"][0]
        assert "topic_id" in topic, "话题缺少 topic_id 字段"
        assert "topic_name" in topic, "话题缺少 topic_name 字段"
        assert "topic_tag" in topic, "话题缺少 topic_tag 字段"
        assert "category" in topic, "话题缺少 category 字段"
        assert "heat_value" in topic, "话题缺少 heat_value 字段"
        assert "note_count" in topic, "话题缺少 note_count 字段"
        
        logger.info("获取话题列表接口测试通过")
        
    @pytest.mark.asyncio
    async def test_api_get_topic_detail(self):
        """
        测试获取话题详情接口
        """
        logger.info("开始测试获取话题详情接�?)
        
        # 先添加测试数�?        test_topic_id = "test_topic_002"
        
        async for session in get_db_session():
            # 创建测试话题
            test_topic = Topic(
                topic_id=test_topic_id,
                topic_name="#测试话题2",
                topic_tag="测试",
                category="测试",
                heat_value=200000,
                note_count=10000
            )
            
            session.add(test_topic)
            await session.commit()
            
        # 测试接口
        response = await self.client.get(f"/api/topics/{test_topic_id}")
        
        # 验证响应
        assert response.status_code == 200, "获取话题详情接口响应错误"
        
        data = response.json()
        assert "topic" in data, "响应缺少 topic 字段"
        
        topic = data["topic"]
        assert topic["topic_id"] == test_topic_id, "话题 ID 不匹�?
        assert topic["topic_name"] == "#测试话题2", "话题名称不匹�?
        assert topic["heat_value"] == 200000, "热度值不匹配"
        assert topic["note_count"] == 10000, "笔记数量不匹�?
        
        logger.info("获取话题详情接口测试通过")
        
    @pytest.mark.asyncio
    async def test_api_get_topics_by_category(self):
        """
        测试按分类获取话题接�?        """
        logger.info("开始测试按分类获取话题接口")
        
        # 先添加测试数�?        async for session in get_db_session():
            # 创建多个分类的测试话�?            categories = ["美食", "旅行", "时尚"]
            
            for i, category in enumerate(categories):
                test_topic = Topic(
                    topic_id=f"test_topic_{i+1}",
                    topic_name=f"#{category}测试",
                    topic_tag=category,
                    category=category,
                    heat_value=100000 + i * 50000,
                    note_count=5000 + i * 2000
                )
                
                session.add(test_topic)
                
            await session.commit()
            
        # 测试接口
        for category in ["美食", "旅行", "时尚"]:
            response = await self.client.get(f"/api/topics/category/{category}")
            
            # 验证响应
            assert response.status_code == 200, f"按分�?{category} 获取话题接口响应错误"
            
            data = response.json()
            assert "topics" in data, "响应缺少 topics 字段"
            assert isinstance(data["topics"], list), "topics 字段必须是列�?
            assert len(data["topics"]) > 0, f"分类 {category} 话题列表不能为空"
            
            # 验证分类匹配
            for topic in data["topics"]:
                assert topic["category"] == category, f"话题分类不匹�? {topic['category']} != {category}"
                
        logger.info("按分类获取话题接口测试通过")
        
    @pytest.mark.asyncio
    async def test_api_get_topics_by_tag(self):
        """
        测试按标签获取话题接�?        """
        logger.info("开始测试按标签获取话题接口")
        
        # 先添加测试数�?        async for session in get_db_session():
            # 创建多个标签的测试话�?            tags = ["美食", "旅行", "时尚"]
            
            for i, tag in enumerate(tags):
                test_topic = Topic(
                    topic_id=f"test_topic_tag_{i+1}",
                    topic_name=f"#{tag}测试",
                    topic_tag=tag,
                    category=tag,
                    heat_value=100000 + i * 50000,
                    note_count=5000 + i * 2000
                )
                
                session.add(test_topic)
                
            await session.commit()
            
        # 测试接口
        for tag in ["美食", "旅行", "时尚"]:
            response = await self.client.get(f"/api/topics/tag/{tag}")
            
            # 验证响应
            assert response.status_code == 200, f"按标�?{tag} 获取话题接口响应错误"
            
            data = response.json()
            assert "topics" in data, "响应缺少 topics 字段"
            assert isinstance(data["topics"], list), "topics 字段必须是列�?
            assert len(data["topics"]) > 0, f"标签 {tag} 话题列表不能为空"
            
            # 验证标签匹配
            for topic in data["topics"]:
                assert topic["topic_tag"] == tag, f"话题标签不匹�? {topic['topic_tag']} != {tag}"
                
        logger.info("按标签获取话题接口测试通过")
        
    @pytest.mark.asyncio
    async def test_api_get_topic_trend(self):
        """
        测试获取话题趋势接口
        """
        logger.info("开始测试获取话题趋势接�?)
        
        # 先添加测试数�?        test_topic_id = "test_topic_trend_001"
        
        async for session in get_db_session():
            # 创建测试话题
            test_topic = Topic(
                topic_id=test_topic_id,
                topic_name="#测试趋势",
                topic_tag="测试",
                category="测试",
                heat_value=100000,
                note_count=5000
            )
            
            session.add(test_topic)
            await session.commit()
            
        # 测试接口
        response = await self.client.get(f"/api/topics/{test_topic_id}/trend")
        
        # 验证响应
        assert response.status_code == 200, "获取话题趋势接口响应错误"
        
        data = response.json()
        assert "trend" in data, "响应缺少 trend 字段"
        assert isinstance(data["trend"], list), "trend 字段必须是列�?
        
        logger.info("获取话题趋势接口测试通过")
        
    @pytest.mark.asyncio
    async def test_api_get_stats(self):
        """
        测试获取统计数据接口
        """
        logger.info("开始测试获取统计数据接�?)
        
        # 测试接口
        response = await self.client.get("/api/stats")
        
        # 验证响应
        assert response.status_code == 200, "获取统计数据接口响应错误"
        
        data = response.json()
        assert "total_topics" in data, "响应缺少 total_topics 字段"
        assert "total_categories" in data, "响应缺少 total_categories 字段"
        assert "total_tags" in data, "响应缺少 total_tags 字段"
        assert isinstance(data["total_topics"], int), "total_topics 字段必须是整�?
        assert isinstance(data["total_categories"], int), "total_categories 字段必须是整�?
        assert isinstance(data["total_tags"], int), "total_tags 字段必须是整�?
        
        logger.info("获取统计数据接口测试通过")
        
    @pytest.mark.asyncio
    async def test_api_error_handling(self):
        """
        测试 API 错误处理
        """
        logger.info("开始测�?API 错误处理")
        
        # 测试不存在的接口
        response = await self.client.get("/api/nonexistent")
        assert response.status_code == 404, "不存在的接口响应错误"
        
        # 测试无效的话�?ID
        response = await self.client.get("/api/topics/nonexistent_id")
        assert response.status_code == 404, "无效的话�?ID 响应错误"
        
        # 测试无效的分�?        response = await self.client.get("/api/topics/category/nonexistent_category")
        assert response.status_code == 200, "无效的分类响应错�?
        assert len(response.json()["topics"]) == 0, "无效的分类应返回空列�?
        
        logger.info("API 错误处理测试通过")
        
    @pytest.mark.asyncio
    async def test_api_compatibility(self):
        """
        测试 API 兼容�?        """
        logger.info("开始测�?API 兼容�?)
        
        # 测试所有接口的响应格式
        endpoints = [
            ("/health", "GET", 200),
            ("/api/topics", "GET", 200),
            ("/api/topics/test_topic_001", "GET", 200),
            ("/api/topics/category/美食", "GET", 200),
            ("/api/topics/tag/美食", "GET", 200),
            ("/api/topics/test_topic_001/trend", "GET", 200),
            ("/api/stats", "GET", 200),
        ]
        
        for endpoint, method, expected_status in endpoints:
            response = await self.client.request(method, endpoint)
            assert response.status_code == expected_status, f"接口 {endpoint} 响应错误"
            
            # 验证响应内容类型
            assert response.headers["content-type"] == "application/json", f"接口 {endpoint} 响应内容类型错误"
            
        logger.info("API 兼容性测试通过")
        
    @pytest.mark.asyncio
    async def test_api_performance(self):
        """
        测试 API 性能
        """
        logger.info("开始测�?API 性能")
        
        # 测试并发请求
        tasks = []
        
        for _ in range(10):
            task = asyncio.create_task(self.client.get("/health"))
            tasks.append(task)
            
        responses = await asyncio.gather(*tasks)
        
        # 验证所有响�?        for response in responses:
            assert response.status_code == 200, "并发请求响应错误"
            assert response.json() == {"status": "healthy"}, "并发请求响应内容错误"
            
        logger.info("API 性能测试通过")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
