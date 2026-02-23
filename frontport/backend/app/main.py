import uuid
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import get_settings
from app.database import init_db
from app.core import redis_client
from app.core.exceptions import setup_exception_handlers
from app.api.v1 import api_router

settings = get_settings()


class RequestIDMiddleware(BaseHTTPMiddleware):
    """请求ID中间件 - 为每个请求生成唯一ID"""
    
    async def dispatch(self, request: Request, call_next):
        # 生成请求ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # 继续处理请求
        response = await call_next(request)
        
        # 在响应头中添加请求ID
        response.headers["X-Request-ID"] = request_id
        
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理
    
    启动时:
    - 初始化Redis连接
    - 初始化数据库连接池
    
    关闭时:
    - 释放Redis连接
    """
    # 启动时执行
    await redis_client.connect()
    # 初始化数据库表（可选，生产环境建议使用Alembic迁移）
    # await init_db()
    yield
    # 关闭时执行
    await redis_client.disconnect()


# 创建FastAPI应用
app = FastAPI(
    title="小红书热门话题分析平台 API",
    version="1.0.0",
    description="小红书热门话题分析平台后端API服务",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加请求ID中间件
app.add_middleware(RequestIDMiddleware)

# 注册全局异常处理器
setup_exception_handlers(app)

# 注册API路由
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
