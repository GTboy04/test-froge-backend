from typing import Annotated

from fastapi import APIRouter, Depends, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db

from app.schemas.defect_schemas import DefectAttachments, DefectCreateRequest, DefectResponse
from app.schemas.response import DataResponse
from app.services.defect_service import DefectService
from app.utils.response import pagination_response, success_response
from app.models.user_models import User




router = APIRouter()


@router.post("/attachments",summary="上传缺陷附件", response_model=DataResponse[DefectAttachments])
async def upload_defect_attachment(file:UploadFile):
    """
    上传缺陷附件

        file:UploadFile
    """
    defect_service = DefectService()

    result = await defect_service.upload_defect_attachment(file=file)

    return success_response(result)

@router.post("",summary="新建bug",response_model=DataResponse[DefectResponse])
async def create_defect(defect_request:DefectCreateRequest,db:Annotated[AsyncSession,Depends(get_db)],current_user:Annotated[User,Depends(get_current_user)]):
    """
        新建bug
    """
    defect_service = DefectService()

    result = await defect_service.create_defect(defect_request=defect_request,db=db,current_user_id=current_user.id) 


    return success_response(result)


@router.get("",summary="查询缺陷",response_model=DataResponse[DefectResponse])
async def list_defects(
    db:Annotated[AsyncSession,Depends(get_db)],
    current_user:Annotated[User,Depends(get_current_user)],
    page:int=Query(default=1,ge=1,description="当前页码"),
    page_size:int = Query(default=10,ge=10,le=1000,description="每页数量"),
    project_id:int = Query(default=None,ge=1,description="项目id"),
    
    ):
    """
    分页查询bug 按项目区分
    """
    defect_service = DefectService()

    result,total = await defect_service.list_defects(db=db,page=page,page_size=page_size,project_id=project_id)

    return pagination_response(data=result,page=page,page_size=page_size,total=total)