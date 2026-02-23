from datetime import datetime
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, Path

from app.schemas import (
    TopicQueryParams,
    TopicListResponse,
    CategoryListResponse,
    ResponseMeta,
    BaseResponse
)
from app.services import TopicService
from app.api.deps import get_topic_service
from app.core import get_current_user
from app.models import User

router = APIRouter()


def create_response_meta() -> ResponseMeta:
    """创建响应元数据"""
    return ResponseMeta(timestamp=datetime.utcnow())


@router.get(
    "/hot",
    response_model=TopicListResponse,
    summary="获取热门话题列表"
)
async def get_hot_topics(
    search: Optional[str] = Query(None, description="搜索关键词"),
    category: Optional[str] = Query(None, description="分类筛选"),
    time_range: str = Query("30d", description="时间范围: 7d/30d/90d"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(50, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    topic_service: TopicService = Depends(get_topic_service)
):
    """
    获取热门话题列表
    
    需要登录认证
    
    - **search**: 搜索关键词，支持话题名称和标签模糊搜索
    - **category**: 分类筛选，None或"全部分类"表示不筛选
    - **time_range**: 时间范围，可选 7d/30d/90d
    - **page**: 页码，从1开始
    - **page_size**: 每页数量，最大100
    """
    params = TopicQueryParams(
        search=search,
        category=category,
        time_range=time_range,
        page=page,
        page_size=page_size
    )
    
    result = await topic_service.get_hot_topics(params)
    
    return TopicListResponse(
        code=200,
        message="success",
        data=result,
        meta=create_response_meta()
    )


@router.get(
    "/{topic_id}",
    response_model=BaseResponse[Dict[str, Any]],
    summary="获取话题详情"
)
async def get_topic_detail(
    topic_id: int = Path(..., description="话题ID", ge=1),
    current_user: User = Depends(get_current_user),
    topic_service: TopicService = Depends(get_topic_service)
):
    """
    获取单个话题详情
    
    需要登录认证
    
    - **topic_id**: 话题ID
    
    返回话题完整信息和趋势数据
    """
    result = await topic_service.get_topic_detail(topic_id)
    
    return BaseResponse[Dict[str, Any]](
        code=200,
        message="success",
        data=result,
        meta=create_response_meta()
    )


@router.get(
    "/categories",
    response_model=CategoryListResponse,
    summary="获取分类列表"
)
async def get_categories(
    current_user: User = Depends(get_current_user),
    topic_service: TopicService = Depends(get_topic_service)
):
    """
    获取分类列表
    
    需要登录认证
    
    返回所有分类及其话题数量和总热度
    """
    result = await topic_service.get_categories()
    
    return CategoryListResponse(
        code=200,
        message="success",
        data=result,
        meta=create_response_meta()
    )
