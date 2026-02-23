from datetime import datetime
from fastapi import APIRouter, Depends, status

from app.schemas import (
    UserRegister,
    UserLogin,
    RegisterResponse,
    LoginResponse,
    RegisterData,
    ResponseMeta
)
from app.services import AuthService
from app.api.deps import get_auth_service

router = APIRouter()


def create_response_meta() -> ResponseMeta:
    """创建响应元数据"""
    return ResponseMeta(timestamp=datetime.utcnow())


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_200_OK,
    summary="用户注册"
)
async def register(
    user_data: UserRegister,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    用户注册接口
    
    - **username**: 用户名，3-50字符
    - **email**: 邮箱地址
    - **password**: 密码，至少6位
    """
    result = await auth_service.register(user_data)
    
    return RegisterResponse(
        code=200,
        message="注册成功",
        data=result,
        meta=create_response_meta()
    )


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="用户登录"
)
async def login(
    login_data: UserLogin,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    用户登录接口
    
    - **username**: 用户名
    - **password**: 密码
    
    返回JWT访问令牌，有效期24小时
    """
    result = await auth_service.login(login_data)
    
    return LoginResponse(
        code=200,
        message="登录成功",
        data=result,
        meta=create_response_meta()
    )
