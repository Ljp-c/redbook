from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import User
from app.schemas import UserRegister, UserLogin, RegisterData, TokenData, UserInfo
from app.core import hash_password, verify_password, create_access_token
from app.core.exceptions import BusinessError, AuthenticationError, AuthorizationError


class AuthService:
    """认证服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def register(self, user_data: UserRegister) -> RegisterData:
        """用户注册
        
        Args:
            user_data: 注册数据
            
        Returns:
            注册响应数据
            
        Raises:
            BusinessError: 用户名或邮箱已存在
        """
        # 检查用户名是否已存在
        result = await self.db.execute(
            select(User).where(User.username == user_data.username)
        )
        if result.scalar_one_or_none():
            raise BusinessError("用户名已被注册", status_code=400)
        
        # 检查邮箱是否已存在
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        if result.scalar_one_or_none():
            raise BusinessError("邮箱已被注册", status_code=400)
        
        # 创建用户
        hashed_password = hash_password(user_data.password)
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=hashed_password,
            is_active=True
        )
        
        self.db.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)
        
        return RegisterData(
            user_id=new_user.id,
            username=new_user.username
        )
    
    async def login(self, login_data: UserLogin) -> TokenData:
        """用户登录
        
        Args:
            login_data: 登录数据
            
        Returns:
            Token数据
            
        Raises:
            AuthenticationError: 用户名或密码错误
            AuthorizationError: 账号已被禁用
        """
        # 查询用户
        result = await self.db.execute(
            select(User).where(User.username == login_data.username)
        )
        user = result.scalar_one_or_none()
        
        # 用户不存在
        if user is None:
            raise AuthenticationError("用户名或密码错误")
        
        # 验证密码
        if not verify_password(login_data.password, user.password_hash):
            raise AuthenticationError("用户名或密码错误")
        
        # 检查账号状态
        if not user.is_active:
            raise AuthorizationError("账号已被禁用")
        
        # 生成Token
        access_token = create_access_token(user.id, user.username)
        
        return TokenData(
            access_token=access_token,
            token_type="bearer",
            expires_in=86400,
            user=UserInfo(
                id=user.id,
                username=user.username,
                email=user.email
            )
        )
