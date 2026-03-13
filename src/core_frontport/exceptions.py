import traceback
import logging
from typing import Any, Optional
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

# 
logger = logging.getLogger(__name__)


class BaseAPIException(Exception):
    """API?""
    
    def __init__(
        self,
        message: str = "?,
        code: int = 500,
        status_code: int = 500
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)


class AuthenticationError(BaseAPIException):
    """"""
    
    def __init__(self, message: str = ""):
        super().__init__(
            message=message,
            code=401,
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class AuthorizationError(BaseAPIException):
    """"""
    
    def __init__(self, message: str = ""):
        super().__init__(
            message=message,
            code=403,
            status_code=status.HTTP_403_FORBIDDEN
        )


class NotFoundError(BaseAPIException):
    """?""
    
    def __init__(self, message: str = "?):
        super().__init__(
            message=message,
            code=404,
            status_code=status.HTTP_404_NOT_FOUND
        )


class ValidationError(BaseAPIException):
    """"""
    
    def __init__(self, message: str = ""):
        super().__init__(
            message=message,
            code=422,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )


class RateLimitError(BaseAPIException):
    """"""
    
    def __init__(self, message: str = ""):
        super().__init__(
            message=message,
            code=429,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS
        )


class DatabaseError(BaseAPIException):
    """?""
    
    def __init__(self, message: str = ""):
        super().__init__(
            message=message,
            code=500,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class BusinessError(BaseAPIException):
    """"""
    
    def __init__(self, message: str = "", code: int = 400):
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
    """"""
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
    """?""
    
    # API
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
    
    # 
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):
        # 
        errors = exc.errors()
        error_messages = []
        
        for error in errors:
            field = ".".join(str(loc) for loc in error.get("loc", []))
            msg = error.get("msg", "")
            error_messages.append(f"{field}: {msg}")
        
        message = "; ".join(error_messages) if error_messages else ""
        
        return create_error_response(
            code=422,
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )
    
    # ?
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        # 
        error_traceback = traceback.format_exc()
        logger.error(
            f"Unhandled exception: {str(exc)}\n"
            f"Path: {request.url.path}\n"
            f"Traceback: {error_traceback}"
        )
        
        # 
        return create_error_response(
            code=500,
            message="",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
