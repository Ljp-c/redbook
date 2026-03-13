"""
: response.py
: 
? Assistant
: 2026-02-11
"""

from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from fastapi import Response


def format_datetime_cn(dt: datetime) -> str:
    """"""
    return dt.strftime("%Y?m?d?%H:%M:%S")


def create_meta(updated_at: Optional[datetime] = None) -> dict:
    """
    ?
    
    Args:
        updated_at: 
        
    Returns:
        ?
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
    
    
    Args:
        data: 
        message: 
        updated_at: 
        
    Returns:
        ?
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
    
    
    Args:
        code: ?
        message: 
        data: 
        
    Returns:
        ?
    """
    return {
        "code": code,
        "message": message,
        "data": data,
        "meta": create_meta()
    }


def format_heat_value(value: int) -> str:
    """
    ?
    
    Args:
        value: ?
        
    Returns:
         "2.8M"
    """
    if value >= 1000000:
        return f"{value / 1000000:.1f}M"
    elif value >= 1000:
        return f"{value / 1000:.1f}K"
    else:
        return str(value)


def calculate_growth_rate(current: int, previous: int) -> float:
    """
    ?
    
    Args:
        current: ?
        previous: ?
        
    Returns:
        
    """
    if previous == 0:
        return 0.0
    return round(((current - previous) / previous) * 100, 1)
