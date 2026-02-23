"""
模块名称: data_cleaner.py
模块描述: 数据清洗模块，实现文本转数字等格式转换
作者: Assistant
创建日期: 2026-02-18
"""

import re
from typing import Dict, List, Any, Optional, Union

from app.core.exceptions import ParseError


class DataCleaner:
    """
    数据清洗模块类
    
    提供数据清洗和格式转换功能，确保数据类型正确和格式统一
    
    Methods:
        clean_topic_data: 清洗话题数据
        convert_text_to_number: 文本转数字
        normalize_data_types: 规范化数据类型
        batch_clean: 批量清洗数据
    """
    
    # 单位映射
    UNIT_MAPPING = {
        "亿": 100000000,
        "万": 10000,
        "k": 1000,
        "m": 1000000,
        "b": 1000000000
    }
    
    @staticmethod
    def convert_text_to_number(text: str) -> int:
        """
        文本转数字
        
        支持多种格式：纯数字、万、亿、k/K、m/M、b/B
        
        Args:
            text: 包含数值的文本
            
        Returns:
            转换后的整数值，转换失败返回 0
            
        Examples:
            >>> DataCleaner.convert_text_to_number("2.8万")
            28000
            >>> DataCleaner.convert_text_to_number("1.5亿")
            150000000
            >>> DataCleaner.convert_text_to_number("156.8K")
            156800
        """
        if not text:
            return 0
        
        try:
            # 去除空格和逗号
            text = text.replace(" ", "").replace(",", "").replace("，", "").strip()
            
            # 匹配数字部分
            match = re.search(r'([\d.]+)', text)
            if not match:
                return 0
            
            number = float(match.group(1))
            
            # 检查单位
            text_lower = text.lower()
            
            for unit, multiplier in DataCleaner.UNIT_MAPPING.items():
                if unit in text_lower:
                    return int(number * multiplier)
            
            # 纯数字
            return int(number)
            
        except (ValueError, TypeError):
            return 0
    
    @staticmethod
    def normalize_data_types(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        规范化数据类型
        
        确保数值字段为整数/浮点数，字符串字段为字符串类型
        
        Args:
            data: 原始数据字典
            
        Returns:
            规范化后的数据字典
        """
        normalized = {}
        
        for key, value in data.items():
            if key in ["heat_value", "note_count", "trend_percentage"]:
                # 数值字段
                if isinstance(value, str):
                    normalized[key] = DataCleaner.convert_text_to_number(value)
                elif isinstance(value, (int, float)):
                    normalized[key] = int(value) if key in ["heat_value", "note_count"] else float(value)
                else:
                    normalized[key] = 0
            elif key in ["topic_name", "topic_tag", "category", "trend_direction"]:
                # 字符串字段
                normalized[key] = str(value).strip() if value is not None else ""
            elif key in ["record_date", "crawl_time"]:
                # 日期字段
                normalized[key] = value
            else:
                # 其他字段保持原样
                normalized[key] = value
        
        return normalized
    
    @staticmethod
    def clean_topic_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        清洗话题数据
        
        执行完整的数据清洗流程：
        1. 去除无效字符
        2. 转换文本为数字
        3. 规范化数据类型
        4. 填充缺失字段
        
        Args:
            data: 原始话题数据
            
        Returns:
            清洗后的数据
        """
        if not data:
            return {}
        
        # 复制原始数据
        cleaned = data.copy()
        
        # 清洗话题名称
        if "topic_name" in cleaned:
            cleaned["topic_name"] = DataCleaner._clean_text(cleaned["topic_name"])
        
        # 清洗话题标签
        if "topic_tag" in cleaned:
            cleaned["topic_tag"] = DataCleaner._clean_text(cleaned["topic_tag"])
        
        # 清洗分类
        if "category" in cleaned:
            cleaned["category"] = DataCleaner._clean_text(cleaned["category"])
        
        # 规范化数据类型
        cleaned = DataCleaner.normalize_data_types(cleaned)
        
        # 填充缺失字段
        required_fields = ["topic_name", "topic_tag", "category", "heat_value", "note_count"]
        for field in required_fields:
            if field not in cleaned:
                cleaned[field] = "" if field in ["topic_name", "topic_tag", "category"] else 0
        
        return cleaned
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """
        清洗文本
        
        去除首尾空白、特殊字符，压缩连续空格
        
        Args:
            text: 原始文本
            
        Returns:
            清洗后的文本
        """
        if not text:
            return ""
        
        # 去除首尾空白
        text = text.strip()
        
        # 去除特殊字符，保留中文、英文、数字、#号、空格
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9#\s]', '', text)
        
        # 压缩连续空格为单个空格
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    @staticmethod
    def clean_trend_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        清洗趋势数据
        
        Args:
            data: 原始趋势数据
            
        Returns:
            清洗后的趋势数据
        """
        if not data:
            return {}
        
        cleaned = data.copy()
        
        # 规范化数据类型
        cleaned = DataCleaner.normalize_data_types(cleaned)
        
        # 确保趋势方向有效
        if "trend_direction" in cleaned and cleaned["trend_direction"] not in ["up", "down", "stable"]:
            cleaned["trend_direction"] = "stable"
        
        return cleaned
    
    @staticmethod
    def batch_clean(topic_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量清洗数据
        
        Args:
            topic_list: 原始话题列表
            
        Returns:
            清洗后的话题列表
        """
        if not topic_list:
            return []
        
        cleaned_list = []
        
        for topic in topic_list:
            try:
                cleaned = DataCleaner.clean_topic_data(topic)
                cleaned_list.append(cleaned)
            except Exception as e:
                continue
        
        return cleaned_list
    
    @staticmethod
    def validate_cleaned_data(data: Dict[str, Any]) -> bool:
        """
        验证清洗后的数据
        
        Args:
            data: 清洗后的数据
            
        Returns:
            验证通过返回 True，否则返回 False
        """
        if not data:
            return False
        
        # 检查必需字段
        required_fields = ["topic_name", "category", "heat_value", "note_count"]
        for field in required_fields:
            if field not in data:
                return False
        
        # 检查数据类型
        if not isinstance(data["topic_name"], str) or not data["topic_name"].strip():
            return False
        
        if not isinstance(data["category"], str) or not data["category"].strip():
            return False
        
        if not isinstance(data["heat_value"], int) or data["heat_value"] < 0:
            return False
        
        if not isinstance(data["note_count"], int) or data["note_count"] < 0:
            return False
        
        return True


# 全局数据清洗实例
data_cleaner = DataCleaner()


def get_data_cleaner() -> DataCleaner:
    """
    获取全局数据清洗实例
    
    Returns:
        DataCleaner: 全局数据清洗实例
    """
    return data_cleaner