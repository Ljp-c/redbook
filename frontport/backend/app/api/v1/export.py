from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Response
from pydantic import BaseModel, Field

from app.schemas import ResponseMeta, BaseResponse
from app.services import ExportService
from app.api.deps import get_export_service
from app.core import get_current_user, redis_client
from app.core.rate_limiter import create_rate_limiter
from app.models import User

router = APIRouter()


def create_response_meta() -> ResponseMeta:
    """创建响应元数据"""
    return ResponseMeta(timestamp=datetime.utcnow())


class ExportParams(BaseModel):
    """导出请求参数"""
    topic_ids: Optional[List[int]] = Field(None, description="指定话题ID列表，空则导出全部")
    time_range: str = Field("30d", description="时间范围")
    format: str = Field("txt", description="导出格式，固定为txt")


class ExportResponseData(BaseModel):
    """导出响应数据"""
    download_url: str
    filename: str
    expires_at: str


# 创建导出限流器（每用户每分钟5次）
export_limiter = create_rate_limiter("EXPORT")


@router.get(
    "/topics",
    summary="导出话题数据"
)
async def export_topics(
    topic_ids: Optional[List[int]] = Query(None, description="指定话题ID列表"),
    time_range: str = Query("30d", description="时间范围: 7d/30d/90d"),
    current_user: User = Depends(get_current_user),
    export_service: ExportService = Depends(get_export_service)
):
    """
    导出话题数据为TXT格式
    
    需要登录认证
    限流: 每用户每分钟最多5次
    
    - **topic_ids**: 指定话题ID列表，空则导出热门前100
    - **time_range**: 时间范围
    - **format**: 固定为txt
    
    返回TXT文件下载
    """
    # 限流检查
    allowed = await export_limiter.check(str(current_user.id))
    if not allowed:
        from app.core.exceptions import RateLimitError
        raise RateLimitError("导出次数超限，请稍后再试")
    
    # 生成TXT内容
    txt_content = await export_service.export_topics_to_txt(
        topic_ids=topic_ids,
        time_range=time_range
    )
    
    filename = f"xhs_topics_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
    
    return Response(
        content=txt_content,
        media_type="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.get(
    "/trends/{topic_id}",
    summary="导出话题趋势数据"
)
async def export_trends(
    topic_id: int,
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    export_service: ExportService = Depends(get_export_service)
):
    """
    导出单个话题的趋势数据CSV
    
    需要登录认证
    
    - **topic_id**: 话题ID
    - **days**: 天数，默认30天
    """
    csv_content = await export_service.export_trends_to_csv(
        topic_id=topic_id,
        days=days
    )
    
    if not csv_content:
        return BaseResponse[dict](
            code=404,
            message="话题不存在",
            data={},
            meta=create_response_meta()
        )
    
    filename = f"trends_{topic_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )
