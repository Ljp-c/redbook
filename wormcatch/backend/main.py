"""
模块名称: main.py
模块描述: FastAPI 主应用入口
作者: Assistant
创建日期: 2026-02-11
"""

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import crawler, topics, stats, auth
from app.config import get_settings
from app.database import init_db, close_db
from app.scheduler import get_scheduler

# 加载配置
settings = get_settings()

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    
    启动时初始化数据库和调度器，关闭时清理资源
    """
    # 启动
    logger.info("正在初始化应用...")
    await init_db()
    
    # 启动调度器
    scheduler = get_scheduler()
    await scheduler.start()
    logger.info("应用初始化完成")
    
    yield
    
    # 关闭
    logger.info("正在关闭应用...")
    await close_db()
    
    # 停止调度器
    await scheduler.stop()
    logger.info("应用已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="小红书热门话题分析平台",
    description="小红书热门话题爬取与分析平台 API",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI 地址
    redoc_url="/redoc",  # ReDoc 地址
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# 配置 CORS（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制为具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(crawler.router, prefix="/api/crawler", tags=["爬虫任务"])
app.include_router(topics.router, prefix="/api/topics", tags=["话题管理"])
app.include_router(stats.router, prefix="/api/stats", tags=["数据统计"])
app.include_router(auth.router, prefix="/api/auth", tags=["用户认证"])


@app.get("/")
async def root():
    """
    根路径 - API 信息
    """
    return {
        "name": "小红书热门话题分析平台",
        "version": "1.0.0",
        "docs": "/docs",
        "api": "/api",
    }


@app.get("/api/health")
async def health_check():
    """
    健康检查
    """
    return {
        "status": "healthy",
        "message": "小红书热门话题分析平台 API 运行正常"
    }


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
        log_level="info",
    )
