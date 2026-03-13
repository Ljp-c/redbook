"""
模块名称: data_cleaner.py
模块描述: 数据清理工具
作者: Assistant
创建日期: 2026-02-18
"""

import re
from typing import Dict, List, Any, Optional

from src.core.exceptions import ParseError


class DataCleaner:
    """
    数据清理工具类
    
    清理和标准化爬取的数据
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
        将文本转换为数字
        
        支持中文单位：亿/万 和 英文单位：k/K/m/M/b/B
        
        Args:
            text: 文本
            
        Returns:
            数字值，解析失败返回 0
        """
        if not text:
            return 0
        
        try:
            text = str(text).replace(" ", "").replace(",", "").strip()
            
            match = re.search(r'([\d.]+)', text)
            if not match:
                return 0
            
            number = float(match.group(1))
            text_lower = text.lower()
            
            for unit, multiplier in DataCleaner.UNIT_MAPPING.items():
                if unit in text_lower:
                    return int(number * multiplier)
            
            return int(number)
            
        except (ValueError, TypeError):
            return 0
    
    @staticmethod
    def normalize_data_types(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        标准化数据类型
        
        将字符串转换为数字类型
        
        Args:
            data: 原始数据
            
        Returns:
            标准化后的数据
        """
        normalized = {}
        
        for key, value in data.items():
            if key in ["heat_value", "note_count", "trend_percentage"]:
                if isinstance(value, str):
                    normalized[key] = DataCleaner.convert_text_to_number(value)
                elif isinstance(value, (int, float)):
                    normalized[key] = int(value) if key in ["heat_value", "note_count"] else float(value)
                else:
                    normalized[key] = 0
            elif key in ["topic_name", "topic_tag", "category", "trend_direction"]:
                normalized[key] = str(value).strip() if value is not None else ""
            else:
                normalized[key] = value
        
        return normalized
    
    @staticmethod
    def clean_topic_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        清理话题数据
        
        Args:
            data: 原始数据
            
        Returns:
            清理后的数据
        """
        if not data:
            return {}
        
        cleaned = data.copy()
        
        if "topic_name" in cleaned:
            cleaned["topic_name"] = DataCleaner._clean_text(cleaned["topic_name"])
        
        if "topic_tag" in cleaned:
            cleaned["topic_tag"] = DataCleaner._clean_text(cleaned["topic_tag"])
        
        if "category" in cleaned:
            cleaned["category"] = DataCleaner._clean_text(cleaned["category"])
        
        cleaned = DataCleaner.normalize_data_types(cleaned)
        
        required_fields = ["topic_name", "topic_tag", "category", "heat_value", "note_count"]
        for field in required_fields:
            if field not in cleaned:
                cleaned[field] = "" if field in ["topic_name", "topic_tag", "category"] else 0
        
        return cleaned
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """
        清理文本
        
        Args:
            text: 原始文本
            
        Returns:
            清理后的文本
        """
        if not text:
            return ""
        
        text = str(text).strip()
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9#\s]', '', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    @staticmethod
    def batch_clean(topic_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量清理
        
        Args:
            topic_list: 话题列表
            
        Returns:
            清理后的列表
        """
        if not topic_list:
            return []
        
        cleaned_list = []
        
        for topic in topic_list:
            try:
                cleaned = DataCleaner.clean_topic_data(topic)
                cleaned_list.append(cleaned)
            except Exception:
                continue
        
        return cleaned_list


# 全局实例
data_cleaner = DataCleaner()


def get_data_cleaner() -> DataCleaner:
    """
    获取数据清理器
    """
    return data_cleaner
