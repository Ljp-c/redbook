"""
模块名称: test_frontend_compatibility.py
模块描述: 测试前端功能兼容�?作�? Assistant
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


class TestFrontendCompatibility:
    """
    测试前端功能兼容�?    """
    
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
    async def test_frontend_api_compatibility(self):
        """
        测试前端 API 兼容�?        """
        logger.info("开始测试前�?API 兼容�?)
        
        # 前端常用接口
        frontend_endpoints = [
            ("/api/topics", "GET", 200),
            ("/api/topics/category/美食", "GET", 200),
            ("/api/topics/tag/美食", "GET", 200),
            ("/api/stats", "GET", 200),
        ]
        
        for endpoint, method, expected_status in frontend_endpoints:
            response = await self.client.request(method, endpoint)
            assert response.status_code == expected_status, f"前端接口 {endpoint} 响应错误"
            
            # 验证响应格式
            data = response.json()
            assert isinstance(data, dict), f"前端接口 {endpoint} 响应格式错误"
            
        logger.info("前端 API 兼容性测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_topic_list_format(self):
        """
        测试前端话题列表格式
        """
        logger.info("开始测试前端话题列表格�?)
        
        # 先添加测试数�?        async for session in get_db_session():
            # 创建多个测试话题
            categories = ["美食", "旅行", "时尚", "美妆", "健身"]
            
            for i, category in enumerate(categories):
                test_topic = Topic(
                    topic_id=f"frontend_topic_{i+1}",
                    topic_name=f"#{category}热门",
                    topic_tag=category,
                    category=category,
                    heat_value=100000 + i * 50000,
                    note_count=5000 + i * 2000
                )
                
                session.add(test_topic)
                
            await session.commit()
            
        # 测试话题列表接口
        response = await self.client.get("/api/topics")
        
        # 验证响应格式
        data = response.json()
        assert "topics" in data, "响应缺少 topics 字段"
        assert isinstance(data["topics"], list), "topics 字段必须是列�?
        assert len(data["topics"]) >= 5, "话题列表数量不足"
        
        # 验证每个话题的字段格�?        for topic in data["topics"]:
            assert isinstance(topic["topic_id"], str), "topic_id 必须是字符串"
            assert isinstance(topic["topic_name"], str), "topic_name 必须是字符串"
            assert isinstance(topic["topic_tag"], str), "topic_tag 必须是字符串"
            assert isinstance(topic["category"], str), "category 必须是字符串"
            assert isinstance(topic["heat_value"], int), "heat_value 必须是整�?
            assert isinstance(topic["note_count"], int), "note_count 必须是整�?
            
            # 验证字段值范�?            assert topic["heat_value"] >= 0, "heat_value 必须是非负整�?
            assert topic["note_count"] >= 0, "note_count 必须是非负整�?
            
        logger.info("前端话题列表格式测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_category_format(self):
        """
        测试前端分类格式
        """
        logger.info("开始测试前端分类格�?)
        
        # 测试多个分类
        categories = ["美食", "旅行", "时尚", "美妆", "健身"]
        
        for category in categories:
            # 测试分类接口
            response = await self.client.get(f"/api/topics/category/{category}")
            
            # 验证响应格式
            data = response.json()
            assert "topics" in data, "响应缺少 topics 字段"
            assert isinstance(data["topics"], list), "topics 字段必须是列�?
            
            # 验证分类一致�?            for topic in data["topics"]:
                assert topic["category"] == category, f"话题分类不一�? {topic['category']} != {category}"
                
        logger.info("前端分类格式测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_tag_format(self):
        """
        测试前端标签格式
        """
        logger.info("开始测试前端标签格�?)
        
        # 测试多个标签
        tags = ["美食", "旅行", "时尚", "美妆", "健身"]
        
        for tag in tags:
            # 测试标签接口
            response = await self.client.get(f"/api/topics/tag/{tag}")
            
            # 验证响应格式
            data = response.json()
            assert "topics" in data, "响应缺少 topics 字段"
            assert isinstance(data["topics"], list), "topics 字段必须是列�?
            
            # 验证标签一致�?            for topic in data["topics"]:
                assert topic["topic_tag"] == tag, f"话题标签不一�? {topic['topic_tag']} != {tag}"
                
        logger.info("前端标签格式测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_stats_format(self):
        """
        测试前端统计数据格式
        """
        logger.info("开始测试前端统计数据格�?)
        
        # 测试统计接口
        response = await self.client.get("/api/stats")
        
        # 验证响应格式
        data = response.json()
        assert "total_topics" in data, "响应缺少 total_topics 字段"
        assert "total_categories" in data, "响应缺少 total_categories 字段"
        assert "total_tags" in data, "响应缺少 total_tags 字段"
        
        # 验证字段类型
        assert isinstance(data["total_topics"], int), "total_topics 必须是整�?
        assert isinstance(data["total_categories"], int), "total_categories 必须是整�?
        assert isinstance(data["total_tags"], int), "total_tags 必须是整�?
        
        # 验证字段值范�?        assert data["total_topics"] >= 0, "total_topics 必须是非负整�?
        assert data["total_categories"] >= 0, "total_categories 必须是非负整�?
        assert data["total_tags"] >= 0, "total_tags 必须是非负整�?
        
        logger.info("前端统计数据格式测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_error_handling(self):
        """
        测试前端错误处理
        """
        logger.info("开始测试前端错误处�?)
        
        # 测试无效请求
        invalid_requests = [
            ("/api/topics/nonexistent_id", "GET", 404),
            ("/api/topics/category/nonexistent_category", "GET", 200),
            ("/api/topics/tag/nonexistent_tag", "GET", 200),
        ]
        
        for endpoint, method, expected_status in invalid_requests:
            response = await self.client.request(method, endpoint)
            assert response.status_code == expected_status, f"前端错误处理接口 {endpoint} 响应错误"
            
            # 验证错误响应格式
            if expected_status == 404:
                data = response.json()
                assert "error" in data, "错误响应缺少 error 字段"
                assert isinstance(data["error"], str), "error 字段必须是字符串"
            
        logger.info("前端错误处理测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_performance(self):
        """
        测试前端性能
        """
        logger.info("开始测试前端性能")
        
        # 模拟前端并发请求
        tasks = []
        
        for _ in range(5):
            task = asyncio.create_task(self.client.get("/api/topics"))
            tasks.append(task)
            
        responses = await asyncio.gather(*tasks)
        
        # 验证所有响�?        for response in responses:
            assert response.status_code == 200, "前端并发请求响应错误"
            assert len(response.json()["topics"]) > 0, "前端并发请求响应内容错误"
            
        logger.info("前端性能测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_data_consistency(self):
        """
        测试前端数据一致�?        """
        logger.info("开始测试前端数据一致�?)
        
        # 多次请求同一接口
        responses = []
        
        for _ in range(3):
            response = await self.client.get("/api/topics")
            responses.append(response)
            
        # 验证响应一致�?        topic_ids_list = []
        
        for response in responses:
            data = response.json()
            topic_ids = {topic["topic_id"] for topic in data["topics"]}
            topic_ids_list.append(topic_ids)
            
        # 验证所有响应的话题 ID 一�?        for i in range(1, len(topic_ids_list)):
            assert topic_ids_list[i] == topic_ids_list[0], "前端数据不一�?
            
        logger.info("前端数据一致性测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_empty_state(self):
        """
        测试前端空状�?        """
        logger.info("开始测试前端空状�?)
        
        # 测试不存在的分类
        response = await self.client.get("/api/topics/category/nonexistent_category")
        
        # 验证响应
        assert response.status_code == 200, "前端空状态接口响应错�?
        
        data = response.json()
        assert "topics" in data, "响应缺少 topics 字段"
        assert isinstance(data["topics"], list), "topics 字段必须是列�?
        assert len(data["topics"]) == 0, "不存在的分类应返回空列表"
        
        # 测试不存在的标签
        response = await self.client.get("/api/topics/tag/nonexistent_tag")
        
        # 验证响应
        assert response.status_code == 200, "前端空状态接口响应错�?
        
        data = response.json()
        assert "topics" in data, "响应缺少 topics 字段"
        assert isinstance(data["topics"], list), "topics 字段必须是列�?
        assert len(data["topics"]) == 0, "不存在的标签应返回空列表"
        
        logger.info("前端空状态测试通过")
        
    @pytest.mark.asyncio
    async def test_frontend_pagination(self):
        """
        测试前端分页功能
        """
        logger.info("开始测试前端分页功�?)
        
        # 测试分页接口
        response = await self.client.get("/api/topics?page=1&limit=10")
        
        # 验证响应
        assert response.status_code == 200, "前端分页接口响应错误"
        
        data = response.json()
        assert "topics" in data, "响应缺少 topics 字段"
        assert "pagination" in data, "响应缺少 pagination 字段"
        
        # 验证分页信息
        pagination = data["pagination"]
        assert "page" in pagination, "分页信息缺少 page 字段"
        assert "limit" in pagination, "分页信息缺少 limit 字段"
        assert "total" in pagination, "分页信息缺少 total 字段"
        assert "pages" in pagination, "分页信息缺少 pages 字段"
        
        # 验证分页字段类型
        assert isinstance(pagination["page"], int), "page 字段必须是整�?
        assert isinstance(pagination["limit"], int), "limit 字段必须是整�?
        assert isinstance(pagination["total"], int), "total 字段必须是整�?
        assert isinstance(pagination["pages"], int), "pages 字段必须是整�?
        
        logger.info("前端分页功能测试通过")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
