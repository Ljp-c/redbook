from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, BackgroundTasks
from pydantic import BaseModel, Field

from app.schemas import ResponseMeta, BaseResponse
from app.core import get_current_user
from app.core.rate_limiter import create_rate_limiter
from app.core.exceptions import RateLimitError
from app.models import User

router = APIRouter()


def create_response_meta() -> ResponseMeta:
    """创建响应元数据"""
    return ResponseMeta(timestamp=datetime.utcnow())


class CrawlStartRequest(BaseModel):
    """启动爬虫请求"""
    category: Optional[str] = Field(None, description="指定分类，None表示全部")


class CrawlTaskInfo(BaseModel):
    """爬虫任务信息"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    start_time: str = Field(..., description="开始时间ISO格式")
    estimated_duration: str = Field(..., description="预计耗时")


class CrawlStatus(BaseModel):
    """爬虫状态"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="状态: pending/running/success/failed")
    start_time: Optional[str] = Field(None, description="开始时间")
    end_time: Optional[str] = Field(None, description="结束时间")
    topics_count: Optional[int] = Field(None, description="爬取话题数量")
    error_message: Optional[str] = Field(None, description="错误信息")


# 创建爬虫限流器（每用户每小时3次）
crawl_limiter = create_rate_limiter("CRAWL")


@router.post(
    "/start",
    response_model=BaseResponse[CrawlTaskInfo],
    summary="手动触发爬取"
)
async def start_crawl(
    request: CrawlStartRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    """
    手动触发爬虫任务
    
    需要登录认证
    限流: 每用户每小时最多3次
    
    - **category**: 指定分类，None表示全部
    """
    # 限流检查
    allowed = await crawl_limiter.check(str(current_user.id))
    if not allowed:
        raise RateLimitError("爬取次数超限，请稍后再试")
    
    # 生成任务ID
    import time
    task_id = f"crawl_{int(time.time())}"
    
    # TODO: 实际项目中应该调用crawler模块的trigger_manual_crawl函数
    # 这里简化处理，直接返回任务信息
    
    data = CrawlTaskInfo(
        task_id=task_id,
        status="running",
        start_time=datetime.utcnow().isoformat() + "Z",
        estimated_duration="约2分钟"
    )
    
    return BaseResponse[CrawlTaskInfo](
        code=200,
        message="爬取任务已启动",
        data=data,
        meta=create_response_meta()
    )


@router.get(
    "/status/{task_id}",
    response_model=BaseResponse[CrawlStatus],
    summary="查询爬取状态"
)
async def get_crawl_status(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    查询爬取任务状态
    
    需要登录认证
    
    - **task_id**: 任务ID
    """
    # TODO: 实际项目中应该查询crawl_logs表
    # 这里简化处理，返回模拟数据
    
    data = CrawlStatus(
        task_id=task_id,
        status="success",
        start_time=datetime.utcnow().isoformat() + "Z",
        end_time=datetime.utcnow().isoformat() + "Z",
        topics_count=150,
        error_message=None
    )
    
    return BaseResponse[CrawlStatus](
        code=200,
        message="success",
        data=data,
        meta=create_response_meta()
    )


@router.get(
    "/status",
    response_model=BaseResponse[dict],
    summary="获取爬虫整体状态"
)
async def get_overall_crawl_status(
    current_user: User = Depends(get_current_user)
):
    """
    获取爬虫整体运行状态
    
    需要登录认证
    
    返回爬虫是否运行、上次爬取时间、下次计划时间等信息
    """
    # TODO: 实现实际的爬虫状态查询
    data = {
        "is_running": False,
        "last_crawl_time": None,
        "next_crawl_time": None,
        "total_topics": 0,
        "today_topics": 0
    }
    
    return BaseResponse[dict](
        code=200,
        message="success",
        data=data,
        meta=create_response_meta()
    )
