"""
模块名称: app.api
模块描述: API 路由模块
作者: Assistant
创建日期: 2026-02-18
"""

from fastapi import APIRouter
from app.api.v1.endpoints import topics, stats

# 创建 API 路由器
api_router = APIRouter()

# 挂载 v1 路由
api_router.include_router(topics.router, prefix="/topics", tags=["topics"])
api_router.include_router(stats.router, prefix="/stats", tags=["stats"])