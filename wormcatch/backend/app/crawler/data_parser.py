"""
模块名称: data_parser.py
模块描述: 话题数据解析器，用于解析小红书热门话题数据
作者: Assistant
创建日期: 2026-02-11
"""

import re
from typing import Dict, List, Optional, Any

from app.core.exceptions import ParseError


class TopicDataParser:
    """
    话题数据解析器类
    
    提供静态方法用于解析和清理话题相关数据
    
    Methods:
        parse_heat_value: 解析热度值
        parse_note_count: 解析笔记数量
        clean_topic_name: 清理话题名称
        extract_topic_tag: 提取话题标签
        extract_category: 提取分类
        validate_topic_data: 验证话题数据
        parse_topic_list: 解析话题列表
    """
    
    # 分类关键词映射
    CATEGORY_MAPPING = {
        "美妆": "美妆护肤",
        "护肤": "美妆护肤",
        "化妆": "美妆护肤",
        "口红": "美妆护肤",
        "眼影": "美妆护肤",
        "穿搭": "穿搭时尚",
        "时尚": "穿搭时尚",
        "服装": "穿搭时尚",
        "搭配": "穿搭时尚",
        "OOTD": "穿搭时尚",
        "美食": "美食探店",
        "探店": "美食探店",
        "餐厅": "美食探店",
        "小吃": "美食探店",
        "旅行": "旅行出游",
        "出游": "旅行出游",
        "旅游": "旅行出游",
        "景点": "旅行出游",
        "家居": "家居生活",
        "生活": "家居生活",
        "装修": "家居生活",
        "家具": "家居生活",
        "健身": "运动健身",
        "运动": "运动健身",
        "瑜伽": "运动健身",
        "跑步": "运动健身",
        "母婴": "母婴育儿",
        "育儿": "母婴育儿",
        "宝宝": "母婴育儿",
        "孕期": "母婴育儿",
        "数码": "数码科技",
        "科技": "数码科技",
        "手机": "数码科技",
        "电脑": "数码科技",
    }
    
    @staticmethod
    def parse_heat_value(text: str) -> int:
        """
        解析热度值
        
        支持多种格式：纯数字、万、亿、k/K、m/M
        
        Args:
            text: 包含热度值的文本
            
        Returns:
            解析后的整数值，解析失败返回 0
            
        Examples:
            >>> TopicDataParser.parse_heat_value("2.8万")
            28000
            >>> TopicDataParser.parse_heat_value("1.5亿")
            150000000
            >>> TopicDataParser.parse_heat_value("156.8K")
            156800
        """
        if not text:
            return 0
        
        try:
            # 去除空格和逗号
            text = text.replace(" ", "").replace(",", "").replace("，", "")
            
            # 匹配数字部分
            match = re.search(r'([\d.]+)', text)
            if not match:
                return 0
            
            number = float(match.group(1))
            
            # 检查单位
            text_lower = text.lower()
            if "亿" in text:
                return int(number * 100000000)
            elif "万" in text:
                return int(number * 10000)
            elif "k" in text_lower:
                return int(number * 1000)
            elif "m" in text_lower:
                return int(number * 1000000)
            else:
                # 纯数字
                return int(number)
                
        except (ValueError, TypeError):
            return 0
    
    @staticmethod
    def parse_note_count(text: str) -> int:
        """
        解析笔记数量
        
        逻辑与 parse_heat_value 相同
        
        Args:
            text: 包含笔记数量的文本
            
        Returns:
            解析后的整数值，解析失败返回 0
        """
        return TopicDataParser.parse_heat_value(text)
    
    @staticmethod
    def clean_topic_name(name: str) -> str:
        """
        清理话题名称
        
        去除首尾空白、特殊字符，压缩连续空格
        
        Args:
            name: 原始话题名称
            
        Returns:
            清理后的话题名称
        """
        if not name:
            return ""
        
        # 去除首尾空白
        name = name.strip()
        
        # 去除特殊字符，保留中文、英文、数字、#号、空格
        name = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9#\s]', '', name)
        
        # 压缩连续空格为单个空格
        name = re.sub(r'\s+', ' ', name)
        
        return name.strip()
    
    @staticmethod
    def extract_topic_tag(text: str) -> Optional[str]:
        """
        提取话题标签
        
        从文本中提取 #话题标签 格式的标签
        
        Args:
            text: 包含话题标签的文本
            
        Returns:
            第一个匹配的话题标签，未找到返回 None
            
        Examples:
            >>> TopicDataParser.extract_topic_tag("这是一个 #美妆护肤 的话题")
            "#美妆护肤"
        """
        if not text:
            return None
        
        # 匹配话题标签：# + 中文/英文/数字
        match = re.search(r'#[\u4e00-\u9fa5a-zA-Z0-9]+', text)
        if match:
            return match.group(0)
        
        return None
    
    @staticmethod
    def extract_category(html_or_url: str) -> str:
        """
        提取分类
        
        根据 HTML 内容或 URL 中的关键词判断分类
        
        Args:
            html_or_url: HTML 内容或 URL 字符串
            
        Returns:
            分类名称，未匹配返回 "其他"
        """
        if not html_or_url:
            return "其他"
        
        # 遍历分类映射
        for keyword, category in TopicDataParser.CATEGORY_MAPPING.items():
            if keyword in html_or_url:
                return category
        
        return "其他"
    
    @staticmethod
    def validate_topic_data(data: Dict[str, Any]) -> bool:
        """
        验证话题数据
        
        检查必需字段和数据格式
        
        Args:
            data: 话题数据字典
            
        Returns:
            验证通过返回 True，否则返回 False
        """
        if not data:
            return False
        
        # 检查必需字段
        if "topic_name" not in data or not data["topic_name"]:
            return False
        
        # 检查 topic_name 是否为非空字符串
        topic_name = data.get("topic_name", "")
        if not isinstance(topic_name, str) or not topic_name.strip():
            return False
        
        # 检查 heat_value 是否为非负整数
        heat_value = data.get("heat_value", 0)
        if not isinstance(heat_value, int) or heat_value < 0:
            return False
        
        # 检查 note_count 是否为非负整数
        note_count = data.get("note_count", 0)
        if not isinstance(note_count, int) or note_count < 0:
            return False
        
        return True
    
    @staticmethod
    def parse_topic_list(raw_content: str, category: str = "其他") -> List[Dict[str, Any]]:
        """
        解析话题列表
        
        从页面内容中提取话题列表
        
        Args:
            raw_content: 原始页面内容（markdown 或 html）
            category: 默认分类
            
        Returns:
            话题列表，每个话题为字典格式
            
        Returns Format:
            [
                {
                    "topic_name": str,
                    "topic_tag": str,
                    "category": str,
                    "heat_value": int,
                    "note_count": int
                },
                ...
            ]
        """
        if not raw_content:
            return []
        
        topics = []
        
        # 尝试匹配话题列表模式
        # 模式1: 话题名称 + 热度值 + 笔记数
        pattern1 = r'([^#\n]+?)\s*#([^\s]+)\s*(\d+(?:\.\d+)?[万亿kKmM]?)\s*(\d+(?:\.\d+)?[万亿kKmM]?笔记)?'
        
        # 模式2: #话题标签 格式
        pattern2 = r'#([\u4e00-\u9fa5a-zA-Z0-9]+)'
        
        matches = re.findall(pattern1, raw_content)
        
        for match in matches:
            try:
                topic_name = TopicDataParser.clean_topic_name(match[0])
                topic_tag = f"#{match[1]}" if match[1] else None
                heat_text = match[2] if len(match) > 2 else "0"
                note_text = match[3] if len(match) > 3 and match[3] else "0"
                
                if not topic_name:
                    continue
                
                heat_value = TopicDataParser.parse_heat_value(heat_text)
                note_count = TopicDataParser.parse_note_count(note_text.replace("笔记", ""))
                
                # 提取分类
                extracted_category = TopicDataParser.extract_category(raw_content)
                if extracted_category != "其他":
                    category = extracted_category
                
                topic_data = {
                    "topic_name": topic_name,
                    "topic_tag": topic_tag,
                    "category": category,
                    "heat_value": heat_value,
                    "note_count": note_count
                }
                
                # 验证数据
                if TopicDataParser.validate_topic_data(topic_data):
                    topics.append(topic_data)
                    
            except Exception:
                continue
        
        # 如果没有匹配到模式1，尝试模式2
        if not topics:
            tags = re.findall(pattern2, raw_content)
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
        
        从页面内容中提取话题趋势数据
        
        Args:
            raw_content: 原始页面内容
            
        Returns:
            趋势数据字典
        """
        if not raw_content:
            return {}
        
        trend_data = {
            "heat_value": 0,
            "note_count": 0,
            "trend_direction": "stable",  # up, down, stable
            "trend_percentage": 0
        }
        
        # 解析热度值
        heat_match = re.search(r'热度[:\s]*([\d.]+[万亿kKmM]?)', raw_content)
        if heat_match:
            trend_data["heat_value"] = TopicDataParser.parse_heat_value(heat_match.group(1))
        
        # 解析笔记数
        note_match = re.search(r'笔记[:\s]*([\d.]+[万亿kKmM]?)', raw_content)
        if note_match:
            trend_data["note_count"] = TopicDataParser.parse_note_count(note_match.group(1))
        
        # 解析趋势方向
        if "↑" in raw_content or "上升" in raw_content or "up" in raw_content.lower():
            trend_data["trend_direction"] = "up"
        elif "↓" in raw_content or "下降" in raw_content or "down" in raw_content.lower():
            trend_data["trend_direction"] = "down"
        
        # 解析趋势百分比
        percent_match = re.search(r'([\d.]+)%', raw_content)
        if percent_match:
            trend_data["trend_percentage"] = float(percent_match.group(1))
        
        return trend_data
