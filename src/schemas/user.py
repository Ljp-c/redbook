from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime

from src.schemas.response import ResponseMeta, BaseResponse


class UserRegister(BaseModel):
    """User register request"""
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    email: EmailStr = Field(..., description="Email")
    password: str = Field(..., min_length=6, description="Password")


class UserLogin(BaseModel):
    """User login request"""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


class UserInfo(BaseModel):
    """User info"""
    id: int
    username: str
    email: str
    
    class Config:
        from_attributes = True


class TokenData(BaseModel):
    """Token data"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 86400
    user: UserInfo


class RegisterData(BaseModel):
    """Register response data"""
    user_id: int
    username: str


class RegisterResponse(BaseResponse[RegisterData]):
    """Register response"""
    pass


class LoginResponse(BaseResponse[TokenData]):
    """Login response"""
    pass
