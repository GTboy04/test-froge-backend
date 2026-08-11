from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.services.user_service import UserServices
from app.utils.response import pagination_response

router = APIRouter()

@router.get(path="",summary="查询用户")
async def get_users(db:AsyncSession=Depends(get_db),page:int=Query(default=1,ge=1,le=1000),page_size:int = Query(default=10,ge=10,le=1000),current_user=Depends(get_current_user)):

    user_service = UserServices()

    result,total = await user_service.get_users(page,page_size,db)

    return pagination_response(data=result,page=page,page_size=page_size,total=total)