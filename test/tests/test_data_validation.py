"""
模块名称: test_data_validation.py
模块描述: 测试数据验证逻辑
作�? Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import pytest
from typing import Dict, Any

from src.data_cleaner import DataCleaner
from src.utils import convert_heat_value, convert_note_count
from src.database import Topic, TopicTrend

logger = logging.getLogger(__name__)


class TestDataValidation:
    """
    测试数据验证逻辑
    """
    
    def setup_class(self):
        """
        测试类初始化
        """
        self.data_cleaner = DataCleaner()
        logger.info("测试类初始化完成")
        
    def teardown_class(self):
        """
        测试类清�?        """
        logger.info("测试类清理完�?)
        
    def test_heat_value_conversion(self):
        """
        测试热度值转�?        """
        logger.info("开始测试热度值转�?)
        
        test_cases = [
            ("100", 100),
            ("1000", 1000),
            ("1�?, 10000),
            ("1.2�?, 12000),
            ("10�?, 100000),
            ("100�?, 1000000),
            ("1000�?, 10000000),
            ("1�?, 100000000),
            ("1.5�?, 150000000),
            ("10�?, 1000000000),
        ]
        
        for input_value, expected in test_cases:
            result = convert_heat_value(input_value)
            assert result == expected, f"转换 {input_value} 失败: 预期 {expected}, 实际 {result}"
            
        logger.info("热度值转换测试通过")
        
    def test_note_count_conversion(self):
        """
        测试笔记数量转换
        """
        logger.info("开始测试笔记数量转�?)
        
        test_cases = [
            ("100", 100),
            ("1000", 1000),
            ("1�?, 10000),
            ("1.2�?, 12000),
            ("10�?, 100000),
            ("100�?, 1000000),
            ("1000�?, 10000000),
            ("1�?, 100000000),
            ("1.5�?, 150000000),
            ("10�?, 1000000000),
        ]
        
        for input_value, expected in test_cases:
            result = convert_note_count(input_value)
            assert result == expected, f"转换 {input_value} 失败: 预期 {expected}, 实际 {result}"
            
        logger.info("笔记数量转换测试通过")
        
    def test_data_cleaning(self):
        """
        测试数据清理
        """
        logger.info("开始测试数据清�?)
        
        # 测试数据
        raw_data = {
            "topic_id": "123456",
            "topic_name": "#美食分享",
            "topic_tag": "美食",
            "category": "美食",
            "heat_value": "10�?,
            "note_count": "5000",
            "extra_field": "不需要的字段"
        }
        
        # 清理数据
        cleaned_data = self.data_cleaner.clean_topic_data(raw_data)
        
        # 验证清理结果
        assert "topic_id" in cleaned_data, "topic_id 字段缺失"
        assert "topic_name" in cleaned_data, "topic_name 字段缺失"
        assert "topic_tag" in cleaned_data, "topic_tag 字段缺失"
        assert "category" in cleaned_data, "category 字段缺失"
        assert "heat_value" in cleaned_data, "heat_value 字段缺失"
        assert "note_count" in cleaned_data, "note_count 字段缺失"
        assert "extra_field" not in cleaned_data, "多余字段未被清理"
        
        # 验证转换结果
        assert cleaned_data["heat_value"] == 100000, "热度值转换错�?
        assert cleaned_data["note_count"] == 5000, "笔记数量转换错误"
        
        logger.info("数据清理测试通过")
        
    def test_data_validation(self):
        """
        测试数据验证
        """
        logger.info("开始测试数据验�?)
        
        # 有效数据
        valid_data = {
            "topic_id": "123456",
            "topic_name": "#美食分享",
            "topic_tag": "美食",
            "category": "美食",
            "heat_value": 100000,
            "note_count": 5000
        }
        
        # 验证有效数据
        assert self.data_cleaner.validate_topic_data(valid_data), "有效数据验证失败"
        
        # 无效数据 - 缺少字段
        invalid_data1 = {
            "topic_id": "123456",
            "topic_name": "#美食分享",
            "topic_tag": "美食",
            "category": "美食",
            "heat_value": 100000
        }
        
        assert not self.data_cleaner.validate_topic_data(invalid_data1), "缺少字段的数据验证通过"
        
        # 无效数据 - 类型错误
        invalid_data2 = {
            "topic_id": "123456",
            "topic_name": "#美食分享",
            "topic_tag": "美食",
            "category": "美食",
            "heat_value": "10�?,
            "note_count": 5000
        }
        
        assert not self.data_cleaner.validate_topic_data(invalid_data2), "类型错误的数据验证通过"
        
        logger.info("数据验证测试通过")
        
    def test_topic_model_validation(self):
        """
        测试话题模型验证
        """
        logger.info("开始测试话题模型验�?)
        
        # 创建话题对象
        topic = Topic(
            topic_id="123456",
            topic_name="#美食分享",
            topic_tag="美食",
            category="美食",
            heat_value=100000,
            note_count=5000
        )
        
        # 验证模型字段
        assert topic.topic_id == "123456", "topic_id 字段不匹�?
        assert topic.topic_name == "#美食分享", "topic_name 字段不匹�?
        assert topic.topic_tag == "美食", "topic_tag 字段不匹�?
        assert topic.category == "美食", "category 字段不匹�?
        assert topic.heat_value == 100000, "heat_value 字段不匹�?
        assert topic.note_count == 5000, "note_count 字段不匹�?
        
        logger.info("话题模型验证测试通过")
        
    def test_topic_trend_model_validation(self):
        """
        测试话题趋势模型验证
        """
        logger.info("开始测试话题趋势模型验�?)
        
        # 创建话题趋势对象
        trend = TopicTrend(
            topic_id="123456",
            heat_value=100000,
            note_count=5000,
            timestamp=1234567890
        )
        
        # 验证模型字段
        assert trend.topic_id == "123456", "topic_id 字段不匹�?
        assert trend.heat_value == 100000, "heat_value 字段不匹�?
        assert trend.note_count == 5000, "note_count 字段不匹�?
        assert trend.timestamp == 1234567890, "timestamp 字段不匹�?
        
        logger.info("话题趋势模型验证测试通过")
        
    def test_batch_data_cleaning(self):
        """
        测试批量数据清理
        """
        logger.info("开始测试批量数据清�?)
        
        # 测试数据
        raw_data_list = [
            {
                "topic_id": "123456",
                "topic_name": "#美食分享",
                "topic_tag": "美食",
                "category": "美食",
                "heat_value": "10�?,
                "note_count": "5000"
            },
            {
                "topic_id": "789012",
                "topic_name": "#旅行攻略",
                "topic_tag": "旅行",
                "category": "旅行",
                "heat_value": "5�?,
                "note_count": "2000"
            }
        ]
        
        # 批量清理
        cleaned_data_list = self.data_cleaner.batch_clean_topic_data(raw_data_list)
        
        # 验证清理结果
        assert len(cleaned_data_list) == 2, "批量清理结果数量错误"
        
        for cleaned_data in cleaned_data_list:
            assert "topic_id" in cleaned_data, "topic_id 字段缺失"
            assert "heat_value" in cleaned_data, "heat_value 字段缺失"
            assert "note_count" in cleaned_data, "note_count 字段缺失"
            assert isinstance(cleaned_data["heat_value"], int), "heat_value 类型错误"
            assert isinstance(cleaned_data["note_count"], int), "note_count 类型错误"
            
        logger.info("批量数据清理测试通过")
        
    def test_data_normalization(self):
        """
        测试数据归一�?        """
        logger.info("开始测试数据归一�?)
        
        # 测试数据
        raw_data = {
            "topic_id": " 123456 ",
            "topic_name": "  #美食分享  ",
            "topic_tag": " 美食 ",
            "category": " 美食 ",
            "heat_value": "10�?,
            "note_count": "5000"
        }
        
        # 清理数据
        cleaned_data = self.data_cleaner.clean_topic_data(raw_data)
        
        # 验证归一化结�?        assert cleaned_data["topic_id"] == "123456", "topic_id 未被正确归一�?
        assert cleaned_data["topic_name"] == "#美食分享", "topic_name 未被正确归一�?
        assert cleaned_data["topic_tag"] == "美食", "topic_tag 未被正确归一�?
        assert cleaned_data["category"] == "美食", "category 未被正确归一�?
        
        logger.info("数据归一化测试通过")
        
    def test_error_handling(self):
        """
        测试错误处理
        """
        logger.info("开始测试错误处�?)
        
        # 测试无效的热度�?        invalid_heat_values = ["abc", "100abc", "100.5.6�?, ""]
        
        for invalid_value in invalid_heat_values:
            with pytest.raises(ValueError):
                convert_heat_value(invalid_value)
                
        # 测试无效的笔记数�?        invalid_note_counts = ["abc", "100abc", "100.5.6�?, ""]
        
        for invalid_value in invalid_note_counts:
            with pytest.raises(ValueError):
                convert_note_count(invalid_value)
                
        logger.info("错误处理测试通过")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
