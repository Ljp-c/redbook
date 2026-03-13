"""
模块名称: src.api.v1
模块描述: API v1 版本模块
作者: Assistant
创建日期: 2026-02-18
"""

from fastapi import APIRouter
from src.api.v1.endpoints import topics, stats

# 创建 v1 路由器
v1_router = APIRouter()

# 挂载端点
v1_router.include_router(topics.router, prefix="/topics", tags=["topics"])
v1_router.include_router(stats.router, prefix="/stats", tags=["stats"])
