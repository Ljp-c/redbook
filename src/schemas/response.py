import uuid
from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

T = TypeVar("T")


class ResponseMeta(BaseModel):
    """Response metadata"""
    server_time: str = Field(..., description="Server time (ISO format)")
    updated_at: Optional[str] = Field(None, description="Data update time")
    request_id: str = Field(..., description="Request ID")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class BaseResponse(BaseModel, Generic[T]):
    """Base response model"""
    code: int
    message: str
    data: T
    meta: ResponseMeta
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class StandardResponse(BaseModel, Generic[T]):
    """Standard response model"""
    code: int = Field(200, description="Response code")
    message: str = Field("success", description="Response message")
    data: Optional[T] = Field(None, description="Response data")
    meta: ResponseMeta


def create_response(
    data: Any = None,
    message: str = "success",
    updated_at: Optional[str] = None
) -> StandardResponse:
    """
    Create standard response
    
    Args:
        data: Response data
        message: Response message
        updated_at: Data update time
        
    Returns:
        StandardResponse
    """
    from src.utils.formatters import format_datetime_cn
    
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
