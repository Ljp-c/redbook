"""
模块名称: data_parser.py
模块描述: 数据解析器
作者: Assistant
创建日期: 2026-02-11
"""

import re
from typing import Dict, List, Optional, Any

from src.core.exceptions import ParseError


class TopicDataParser:
    """
    话题数据解析器
    
    解析小红书话题数据
    """
    
    # 分类映射
    CATEGORY_MAPPING = {
        "美妆": "美妆",
        "穿搭": "穿搭",
        "美食": "美食",
        "旅行": "旅行",
        "家居": "家居",
        "运动": "运动",
        "母婴": "母婴",
        "科技": "科技",
    }
    
    @staticmethod
    def parse_heat_value(text: str) -> int:
        """
        解析热度值
        
        支持中文单位：亿/万 和 英文单位：k/K/m/M
        
        Args:
            text: 热度文本
            
        Returns:
            热度数值，解析失败返回 0
        """
        if not text:
            return 0
        
        try:
            # 清理文本
            text = str(text).replace(" ", "").replace(",", "").replace("亿", "Y").replace("万", "W")
            
            # 提取数字
            match = re.search(r'([\d.]+)', text)
            if not match:
                return 0
            
            number = float(match.group(1))
            
            # 处理单位
            text_lower = text.lower()
            if "Y" in text or "亿" in str(text):
                return int(number * 100000000)
            elif "W" in text or "万" in str(text):
                return int(number * 10000)
            elif "k" in text_lower:
                return int(number * 1000)
            elif "m" in text_lower:
                return int(number * 1000000)
            else:
                return int(number)
                
        except (ValueError, TypeError):
            return 0
    
    @staticmethod
    def parse_note_count(text: str) -> int:
        """
        解析笔记数
        
        委托给 parse_heat_value 方法
        
        Args:
            text: 笔记数文本
            
        Returns:
            笔记数值，解析失败返回 0
        """
        return TopicDataParser.parse_heat_value(text)
    
    @staticmethod
    def clean_topic_name(name: str) -> str:
        """
        清理话题名称
        
        移除特殊字符，保留中文、英文、数字和#
        
        Args:
            name: 话题名称
            
        Returns:
            清理后的名称
        """
        if not name:
            return ""
        
        name = str(name).strip()
        name = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9#\s]', '', name)
        name = re.sub(r'\s+', ' ', name)
        
        return name.strip()
    
    @staticmethod
    def extract_topic_tag(text: str) -> Optional[str]:
        """
        提取话题标签
        
        从文本中提取 # 开头的标签
        
        Args:
            text: 文本内容
            
        Returns:
            标签字符串，未找到返回 None
        """
        if not text:
            return None
        
        match = re.search(r'#[\u4e00-\u9fa5a-zA-Z0-9]+', str(text))
        if match:
            return match.group(0)
        
        return None
    
    @staticmethod
    def extract_category(html_or_url: str) -> str:
        """
        提取分类
        
        从 HTML 或 URL 中提取分类信息
        
        Args:
            html_or_url: HTML 或 URL 内容
            
        Returns:
            分类名称，未找到返回空字符串
        """
        if not html_or_url:
            return ""
        
        for keyword, category in TopicDataParser.CATEGORY_MAPPING.items():
            if keyword in str(html_or_url):
                return category
        
        return ""
    
    @staticmethod
    def validate_topic_data(data: Dict[str, Any]) -> bool:
        """
        验证话题数据
        
        检查必要字段是否存在且有效
        
        Args:
            data: 话题数据字典
            
        Returns:
            验证通过返回 True，否则返回 False
        """
        if not data:
            return False
        
        if "topic_name" not in data or not data["topic_name"]:
            return False
        
        topic_name = data.get("topic_name", "")
        if not isinstance(topic_name, str) or not topic_name.strip():
            return False
        
        heat_value = data.get("heat_value", 0)
        if not isinstance(heat_value, int) or heat_value < 0:
            return False
        
        note_count = data.get("note_count", 0)
        if not isinstance(note_count, int) or note_count < 0:
            return False
        
        return True
    
    @staticmethod
    def parse_topic_list(raw_content: str, category: str = "") -> List[Dict[str, Any]]:
        """
        解析话题列表
        
        从原始内容中解析话题列表
        
        Args:
            raw_content: 原始内容
            category: 默认分类
            
        Returns:
            话题数据列表
        """
        if not raw_content:
            return []
        
        topics = []
        
        # 尝试提取标签
        pattern = r'#([\u4e00-\u9fa5a-zA-Z0-9]+)'
        tags = re.findall(pattern, str(raw_content))
        
        for tag in tags:
            topic_data = {
                "topic_name": tag,
                "topic_tag": f"#{tag}",
                "category": category,
                "heat_value": 0,
                "note_count": 0
            }
            
            if TopicDataParser.validate_topic_data(topic_data):
                topics.append(topic_data)
        
        return topics
    
    @staticmethod
    def parse_trend_data(raw_content: str) -> Dict[str, Any]:
        """
        解析趋势数据
        
        Args:
            raw_content: 原始内容
            
        Returns:
            趋势数据字典
        """
        if not raw_content:
            return {}
        
        trend_data = {
            "heat_value": 0,
            "note_count": 0,
            "trend_direction": "stable",
            "trend_percentage": 0
        }
        
        return trend_data
