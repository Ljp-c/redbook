import traceback
import logging
from typing import Any, Optional
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

# 配置日志
logger = logging.getLogger(__name__)


class BaseAPIException(Exception):
    """API基础异常类"""
    
    def __init__(
        self,
        message: str = "服务器内部错误",
        code: int = 500,
        status_code: int = 500
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)


class AuthenticationError(BaseAPIException):
    """认证错误"""
    
    def __init__(self, message: str = "认证失败"):
        super().__init__(
            message=message,
            code=401,
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class AuthorizationError(BaseAPIException):
    """授权错误"""
    
    def __init__(self, message: str = "权限不足"):
        super().__init__(
            message=message,
            code=403,
            status_code=status.HTTP_403_FORBIDDEN
        )


class NotFoundError(BaseAPIException):
    """资源不存在错误"""
    
    def __init__(self, message: str = "资源不存在"):
        super().__init__(
            message=message,
            code=404,
            status_code=status.HTTP_404_NOT_FOUND
        )


class ValidationError(BaseAPIException):
    """请求参数验证错误"""
    
    def __init__(self, message: str = "请求参数错误"):
        super().__init__(
            message=message,
            code=422,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )


class RateLimitError(BaseAPIException):
    """限流错误"""
    
    def __init__(self, message: str = "请求过于频繁，请稍后再试"):
        super().__init__(
            message=message,
            code=429,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS
        )


class DatabaseError(BaseAPIException):
    """数据库错误"""
    
    def __init__(self, message: str = "数据库服务暂时不可用"):
        super().__init__(
            message=message,
            code=500,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class BusinessError(BaseAPIException):
    """业务逻辑错误"""
    
    def __init__(self, message: str = "业务错误", code: int = 400):
        super().__init__(
            message=message,
            code=code,
            status_code=code
        )


def create_error_response(
    code: int,
    message: str,
    data: Any = None,
    status_code: int = 500
) -> JSONResponse:
    """创建错误响应"""
    from datetime import datetime
    import uuid
    
    return JSONResponse(
        status_code=status_code,
        content={
            "code": code,
            "message": message,
            "data": data,
            "meta": {
                "server_time": datetime.utcnow().isoformat() + "Z",
                "request_id": str(uuid.uuid4())
            }
        }
    )


def setup_exception_handlers(app: FastAPI):
    """设置全局异常处理器"""
    
    # 处理自定义API异常
    @app.exception_handler(BaseAPIException)
    async def base_api_exception_handler(
        request: Request,
        exc: BaseAPIException
    ):
        return create_error_response(
            code=exc.code,
            message=exc.message,
            status_code=exc.status_code
        )
    
    # 处理请求验证错误
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):
        # 提取验证错误详情
        errors = exc.errors()
        error_messages = []
        
        for error in errors:
            field = ".".join(str(loc) for loc in error.get("loc", []))
            msg = error.get("msg", "")
            error_messages.append(f"{field}: {msg}")
        
        message = "; ".join(error_messages) if error_messages else "请求参数错误"
        
        return create_error_response(
            code=422,
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )
    
    # 处理所有其他异常
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        # 记录错误日志
        error_traceback = traceback.format_exc()
        logger.error(
            f"Unhandled exception: {str(exc)}\n"
            f"Path: {request.url.path}\n"
            f"Traceback: {error_traceback}"
        )
        
        # 返回通用错误响应，不暴露具体错误信息
        return create_error_response(
            code=500,
            message="服务器暂时不可用，请稍后重试",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
