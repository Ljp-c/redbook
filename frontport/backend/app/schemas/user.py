from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime

from app.schemas.response import ResponseMeta, BaseResponse


class UserRegister(BaseModel):
    """用户注册请求"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    password: str = Field(..., min_length=6, description="密码")


class UserLogin(BaseModel):
    """用户登录请求"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserInfo(BaseModel):
    """用户信息"""
    id: int
    username: str
    email: str
    
    class Config:
        from_attributes = True


class TokenData(BaseModel):
    """Token数据"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 86400
    user: UserInfo


class RegisterData(BaseModel):
    """注册响应数据"""
    user_id: int
    username: str


class RegisterResponse(BaseResponse[RegisterData]):
    """注册响应"""
    pass


class LoginResponse(BaseResponse[TokenData]):
    """登录响应"""
    pass
