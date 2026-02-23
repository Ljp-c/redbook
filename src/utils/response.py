"""
模块名称: response.py
模块描述: 统一响应格式工具函数
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from fastapi import Response


def format_datetime_cn(dt: datetime) -> str:
    """格式化日期时间为中文格式"""
    return dt.strftime("%Y年%m月%d日 %H:%M:%S")


def create_meta(updated_at: Optional[datetime] = None) -> dict:
    """
    创建响应元信息
    
    Args:
        updated_at: 更新时间
        
    Returns:
        元信息字典
    """
    now = datetime.utcnow()
    meta = {
        "server_time": now.isoformat() + "Z",
        "request_id": str(uuid4()),
    }
    
    if updated_at:
        meta["updated_at"] = format_datetime_cn(updated_at)
    
    return meta


def success_response(
    data: Any = None,
    message: str = "success",
    updated_at: Optional[datetime] = None
) -> dict:
    """
    创建成功响应
    
    Args:
        data: 响应数据
        message: 消息
        updated_at: 更新时间
        
    Returns:
        统一格式的响应字典
    """
    return {
        "code": 200,
        "message": message,
        "data": data,
        "meta": create_meta(updated_at)
    }


def error_response(
    code: int,
    message: str,
    data: Any = None
) -> dict:
    """
    创建错误响应
    
    Args:
        code: 错误码
        message: 错误消息
        data: 错误数据
        
    Returns:
        统一格式的错误响应字典
    """
    return {
        "code": code,
        "message": message,
        "data": data,
        "meta": create_meta()
    }


def format_heat_value(value: int) -> str:
    """
    格式化热度值
    
    Args:
        value: 原始热度值
        
    Returns:
        格式化后的字符串，如 "2.8M"
    """
    if value >= 1000000:
        return f"{value / 1000000:.1f}M"
    elif value >= 1000:
        return f"{value / 1000:.1f}K"
    else:
        return str(value)


def calculate_growth_rate(current: int, previous: int) -> float:
    """
    计算增长率
    
    Args:
        current: 当前值
        previous: 前值
        
    Returns:
        增长率百分比
    """
    if previous == 0:
        return 0.0
    return round(((current - previous) / previous) * 100, 1)
