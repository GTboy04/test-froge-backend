from fastapi import APIRouter,Depends, Query
from app.models.user_models import User
from app.utils.response import success_response,pagination_response
from app.schemas.project_schemas import CreateProjectRequest, UpdateProjectRequest
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.api.deps import get_current_user

from app.services.project_service import ProjectService

router = APIRouter()

@router.post("",summary="创建项目")
async def create_project(project_request:CreateProjectRequest,db:AsyncSession=Depends(get_db),current_user=Depends(get_current_user)):

    project_service = ProjectService()

    result = await project_service.create_project(project=project_request,db=db,current_user_id=current_user.id)

    return success_response(data=result)

@router.get("",summary="查询项目")
async def get_projects(db:AsyncSession=Depends(get_db),current_user:User = Depends(get_current_user),
                       page:int=Query(default=1,ge=1,description="当前页码"),
                       page_size:int = Query(default=1,ge=1,le=1000,description="每页数量")):
    
    project_service = ProjectService()

    result,total =  await project_service.get_projects(db=db,page=page,page_size=page_size)


    return pagination_response(data=result,page=page,page_size=page_size,total=total)

@router.put("/{project_id}",summary="更新项目")
async def update_prject(project_id:int,data:UpdateProjectRequest,db:AsyncSession=Depends(get_db),current_user:User = Depends(get_current_user)):
    project_service = ProjectService()
    result = await project_service.update_project(prject_id=project_id,data=data,current_user_id=current_user.id,db=db)

    return success_response(data=result)

