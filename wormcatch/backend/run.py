"""
模块名称: run.py
模块描述: 应用启动脚本
作者: Assistant
创建日期: 2026-02-18
"""

import uvicorn
from app.config import get_settings

# 获取配置
settings = get_settings()

if __name__ == "__main__":
    # 启动应用
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )