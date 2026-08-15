from sqlalchemy.ext.asyncio import AsyncSession


class BaseDao:

    def __init__(self,db:AsyncSession) -> None:
        self.db = db

    async def add(self,obj):# -> Any:
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj
