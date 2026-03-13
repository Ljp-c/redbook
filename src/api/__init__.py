"""
模块名称: src.api
模块描述: API 路由模块
作者: Assistant
创建日期: 2026-02-18
"""

from fastapi import APIRouter
from src.api.v1.endpoints import topics, stats
from src.api import auth

# 创建 API 路由器
api_router = APIRouter()

# 挂载 v1 版本路由
api_router.include_router(auth.router, prefix="/v1/auth", tags=["auth"])
api_router.include_router(topics.router, prefix="/v1/topics", tags=["topics"])
api_router.include_router(stats.router, prefix="/v1/stats", tags=["stats"])
