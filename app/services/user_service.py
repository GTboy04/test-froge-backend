
from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.crud.user_dao import UserDao
from app.models.user_models import User
from app.schemas.user_schemas import RegisterRequest, Token, UserResponse


class UserServices:

    async def authenticate(self,username:str,password:str,db:AsyncSession) -> User:
        user_dao = UserDao(db)

        user = await user_dao.get_user_by_username(username)

        if user is None:
            raise ValueError("账号或密码错误")

        if not verify_password(password,user.password_hash):
            raise ValueError("账号或密码错误")

        return user

    async def generate_token(self,user:User):

        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(data={"sub":user.username,"token_version":user.token_version},expires_delta=access_token_expires)

        return Token(access_token=access_token,token_type="bearer",expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES*60)

    async def register(self,register:RegisterRequest,db:AsyncSession) -> User:

        user_dao = UserDao(db)
        username = register.username
        password = register.password
        email = register.email
        confirm_password = register.confirm_password

        if password != confirm_password:
            raise ValueError("密码不一致")
        
        exit_user = await user_dao.get_user_by_username(username=register.username)

        print(exit_user)

        if exit_user is not None:
            raise ValueError(f"用户{username}已存在")

        hs_password = hash_password(password=password)

        user = await user_dao.create_user(User(username=username,password_hash=hs_password,email=email))

        return user

    async def get_users(self,page:int,page_size:int,db:AsyncSession):

        user_dao = UserDao(db)

        list_users,total =  await user_dao.list_users(page,page_size)

        users_response_list = [
            UserResponse(
                id = user.id,
                username = user.username,
                email = user.email,
                nickname = user.nickname,
                phone = user.phone,
                status = user.status
            )

            for user in list_users
        ]

        return users_response_list,total