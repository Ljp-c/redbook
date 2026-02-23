import uuid
from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

T = TypeVar("T")


class ResponseMeta(BaseModel):
    """响应元数据"""
    server_time: str = Field(..., description="服务器时间ISO格式")
    updated_at: Optional[str] = Field(None, description="数据更新时间")
    request_id: str = Field(..., description="请求追踪ID")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class BaseResponse(BaseModel, Generic[T]):
    """基础响应模型"""
    code: int
    message: str
    data: T
    meta: ResponseMeta
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class StandardResponse(BaseModel, Generic[T]):
    """标准响应模型"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="描述信息")
    data: Optional[T] = Field(None, description="业务数据")
    meta: ResponseMeta


def create_response(
    data: Any = None,
    message: str = "success",
    updated_at: Optional[str] = None
) -> StandardResponse:
    """创建标准响应
    
    Args:
        data: 业务数据
        message: 描述信息
        updated_at: 数据更新时间
        
    Returns:
        StandardResponse实例
    """
    from app.utils.formatters import format_datetime_cn
    
    meta = ResponseMeta(
        server_time=datetime.utcnow().isoformat() + "Z",
        updated_at=updated_at,
        request_id=str(uuid.uuid4())
    )
    
    return StandardResponse(
        code=200,
        message=message,
        data=data,
        meta=meta
    )
