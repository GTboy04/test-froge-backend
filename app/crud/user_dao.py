

from sqlalchemy import func, select
from app.crud.base import BaseDao
from app.models.user_models import User


class UserDao(BaseDao):

    async def get_user_by_username(self,username:str) -> User | None:
        """
        根据用户名获取User
        """
        stmt = select(User).where(User.username == username)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self,user:User) -> User:
        """
        创建用户
        """
        await self.add(obj=user)
        return user

    async def get_user_by_id(self,id:int) -> User | None:
        """
        根据用户id获得User
        """
        stmt = select(User).where(User.id == id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_users(self,page:int ,page_size:int):
        """
        获取用户列表
        """
        offset = (page-1)*page_size

        list_stmt = select(User).offset(offset).limit(page_size)
        count_stmt = select(func.count()).select_from(User)

        list_result = await self.db.execute(list_stmt)
        count_result = await self.db.execute(count_stmt)

        return list_result.scalars().all(),count_result.scalar_one()