"""
模块名称: auth.py
模块描述: 用户认证 API 路由
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.models import User  # 假设有 User 模型
from app.schemas import RegisterRequest, LoginRequest, LoginResponseData, UserInfo
from app.utils.response import success_response, error_response

router = APIRouter()

# 安全配置
SECRET_KEY = "your-secret-key-here-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24小时

# 密码加密
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Token 验证
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """获取密码哈希"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db_session)
):
    """
    获取当前用户
    
    验证 JWT Token 并返回用户信息
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # 查询用户
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    
    if user is None:
        raise credentials_exception
    
    return user


@router.post("/register")
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """
    用户注册
    
    创建新用户账号
    """
    try:
        # 检查用户名是否已存在
        result = await db.execute(
            select(User).where(User.username == request.username)
        )
        if result.scalar_one_or_none():
            return error_response(400, "用户名已被注册")
        
        # 检查邮箱是否已存在
        result = await db.execute(
            select(User).where(User.email == request.email)
        )
        if result.scalar_one_or_none():
            return error_response(400, "邮箱已被注册")
        
        # 创建新用户
        user = User(
            username=request.username,
            email=request.email,
            hashed_password=get_password_hash(request.password),
            created_at=datetime.utcnow(),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        return success_response(
            data={
                "user_id": user.id,
                "username": user.username,
            },
            message="注册成功"
        )
        
    except Exception as e:
        return error_response(500, f"注册失败: {str(e)}")


@router.post("/login")
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """
    用户登录
    
    验证用户名密码，返回访问令牌
    """
    try:
        # 查询用户
        result = await db.execute(
            select(User).where(User.username == request.username)
        )
        user = result.scalar_one_or_none()
        
        # 验证用户存在且密码正确
        if not user or not verify_password(request.password, user.hashed_password):
            return error_response(401, "用户名或密码错误")
        
        # 创建访问令牌
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username}, expires_delta=access_token_expires
        )
        
        # 构建响应数据
        data = LoginResponseData(
            access_token=access_token,
            token_type="bearer",
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserInfo(
                id=user.id,
                username=user.username,
                email=user.email,
            )
        )
        
        return success_response(
            data=data,
            message="登录成功"
        )
        
    except Exception as e:
        return error_response(500, f"登录失败: {str(e)}")


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    """
    获取当前用户信息
    
    需要有效的访问令牌
    """
    return success_response(
        data=UserInfo(
            id=current_user.id,
            username=current_user.username,
            email=current_user.email,
        )
    )
