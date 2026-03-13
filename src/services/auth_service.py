from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.models import User
from src.schemas import UserRegister, UserLogin, RegisterData, TokenData, UserInfo
from src.core import hash_password, verify_password, create_access_token
from src.core.exceptions import BusinessError, AuthenticationError, AuthorizationError


class AuthService:
    """"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def register(self, user_data: UserRegister) -> RegisterData:
        """
        
        Args:
            user_data: 
            
        Returns:
            
            
        Raises:
            BusinessError: ?
        """
        # ?
        result = await self.db.execute(
            select(User).where(User.username == user_data.username)
        )
        if result.scalar_one_or_none():
            raise BusinessError("?, status_code=400)
        
        # 
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        if result.scalar_one_or_none():
            raise BusinessError("", status_code=400)
        
        # 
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
        """
        
        Args:
            login_data: 
            
        Returns:
            Token
            
        Raises:
            AuthenticationError: 
            AuthorizationError: 
        """
        # 
        result = await self.db.execute(
            select(User).where(User.username == login_data.username)
        )
        user = result.scalar_one_or_none()
        
        # ?
        if user is None:
            raise AuthenticationError("")
        
        # 
        if not verify_password(login_data.password, user.password_hash):
            raise AuthenticationError("")
        
        # ?
        if not user.is_active:
            raise AuthorizationError("")
        
        # Token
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
