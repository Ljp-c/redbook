from typing import List, Dict, Any
from datetime import datetime, timedelta, date


def format_heat_value(value: int) -> str:
    """格式化热度值
    
    例如: 2800000 -> "2.8M"
          156800 -> "156.8K"
          999 -> "999"
    """
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    elif value >= 1_000:
        return f"{value / 1_000:.1f}K"
    else:
        return str(value)


def format_note_count(value: int) -> str:
    """格式化笔记数量
    
    例如: 156800 -> "156.8K"
          2800000 -> "2.8M"
    """
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    elif value >= 1_000:
        return f"{value / 1_000:.1f}K"
    else:
        return str(value)


def format_growth_rate(rate: float) -> str:
    """格式化增长率
    
    例如: 12.5 -> "+12.5%"
          -5.3 -> "-5.3%"
          0 -> "0.0%"
    """
    if rate > 0:
        return f"+{rate:.1f}%"
    elif rate < 0:
        return f"{rate:.1f}%"
    else:
        return "0.0%"


def format_datetime_cn(dt: datetime) -> str:
    """格式化日期时间为中文格式
    
    例如: 返回 "2024年1月15日 14:30:00"
    """
    if dt is None:
        return ""
    return dt.strftime("%Y年%m月%d日 %H:%M:%S")


def format_date(d: date) -> str:
    """格式化日期
    
    例如: 返回 "2024-01-15"
    """
    if d is None:
        return ""
    if isinstance(d, datetime):
        return d.strftime("%Y-%m-%d")
    return d.strftime("%Y-%m-%d")


def calculate_growth_rate(current: int, previous: int) -> float:
    """计算增长率
    
    Args:
        current: 当前值
        previous: 前值
        
    Returns:
        增长率百分比，如 12.5 表示增长12.5%
    """
    if previous == 0:
        return 0.0
    rate = ((current - previous) / previous) * 100
    return round(rate, 1)


def generate_trend_series(
    trend_data: List[Dict[str, Any]], 
    days: int = 30
) -> List[Dict[str, Any]]:
    """生成趋势数据序列
    
    Args:
        trend_data: 原始趋势数据列表
        days: 需要生成的天数
        
    Returns:
        格式化后的趋势数据列表
    """
    result = []
    
    # 按日期排序
    sorted_data = sorted(trend_data, key=lambda x: x.get('record_date', ''))
    
    # 取最近N天
    recent_data = sorted_data[-days:] if len(sorted_data) > days else sorted_data
    
    for item in recent_data:
        date_obj = item.get('record_date')
        if isinstance(date_obj, datetime):
            date_str = date_obj.strftime('%Y-%m-%d')
        elif isinstance(date_obj, str):
            date_str = date_obj
        else:
            continue
            
        result.append({
            "date": date_str,
            "value": item.get('heat_value', 0)
        })
    
    return result


class DataProcessor:
    """数据处理类"""
    
    @staticmethod
    def calculate_daily_growth(trend_data: List[Dict[str, Any]]) -> float:
        """计算日增长率"""
        if len(trend_data) < 2:
            return 0.0
        
        sorted_data = sorted(trend_data, key=lambda x: x.get('record_date', ''))
        current = sorted_data[-1].get('heat_value', 0)
        previous = sorted_data[-2].get('heat_value', 0)
        
        return calculate_growth_rate(current, previous)
    
    @staticmethod
    def calculate_weekly_growth(trend_data: List[Dict[str, Any]]) -> float:
        """计算周增长率"""
        if len(trend_data) < 8:
            return 0.0
        
        sorted_data = sorted(trend_data, key=lambda x: x.get('record_date', ''))
        current = sorted_data[-1].get('heat_value', 0)
        week_ago = sorted_data[-8].get('heat_value', 0)
        
        return calculate_growth_rate(current, week_ago)


def format_time_range(time_range: str) -> str:
    """格式化时间范围为中文
    
    例如: "7d" -> "近7天"
          "30d" -> "近30天"
          "90d" -> "近90天"
    """
    days_map = {
        "7d": "近7天",
        "30d": "近30天",
        "90d": "近90天"
    }
    return days_map.get(time_range, f"近{time_range}")
