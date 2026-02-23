"""
模块名称: app.main
模块描述: ASGI 应用入口
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import get_settings
from app.api import api_router
from app.database import init_db

logger = logging.getLogger(__name__)

# 获取配置
settings = get_settings()

# 创建 FastAPI 应用
app = FastAPI(
    title=settings.app_name,
    description="小红书热门话题分析平台 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 配置会话中间件
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
)

# 挂载 API 路由
app.include_router(api_router, prefix="/api")

# 健康检查端点
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# 应用启动事件
@app.on_event("startup")
async def startup_event():
    logger.info("应用启动中...")
    
    # 初始化数据库
    await init_db()
    
    logger.info("应用启动完成")

# 应用关闭事件
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("应用关闭中...")
    
    # 清理资源
    logger.info("应用关闭完成")

# ASGI 应用
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )