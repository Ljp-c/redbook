from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services import AuthService, TopicService, ExportService


async def get_auth_service(
    db: AsyncSession = Depends(get_db)
) -> AuthService:
    """获取认证服务"""
    return AuthService(db)


async def get_topic_service(
    db: AsyncSession = Depends(get_db)
) -> TopicService:
    """获取话题服务"""
    return TopicService(db)


async def get_export_service(
    db: AsyncSession = Depends(get_db)
) -> ExportService:
    """获取导出服务"""
    return ExportService(db)
