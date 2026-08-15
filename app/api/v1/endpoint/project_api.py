
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user_models import User
from app.schemas.project_schemas import (
    CreateProjectRequest,
    CreateProjectVersionRquest,
    ProjectVersionResponse,
    UpdateProjectRequest,
)
from app.schemas.response import DataResponse, PageResponse
from app.services.project_service import ProjectService
from app.utils.response import pagination_response, success_response

router = APIRouter()

# ---------------------------------- PROJECT --------------------------------- #
@router.post("",summary="创建项目")
async def create_project(project_request:CreateProjectRequest,db:AsyncSession=Depends(get_db),current_user=Depends(get_current_user)):

    project_service = ProjectService()

    result = await project_service.create_project(project=project_request,db=db,current_user_id=current_user.id)

    return success_response(data=result)

@router.get("",summary="查询项目")
async def get_projects(db:AsyncSession=Depends(get_db),current_user:User = Depends(get_current_user),
                       page:int=Query(default=1,ge=1,description="当前页码"),
                       page_size:int = Query(default=1,ge=1,le=1000,description="每页数量")):

    """
    分页获取项目
    """
    project_service = ProjectService()

    result,total =  await project_service.get_projects(db=db,page=page,page_size=page_size)


    return pagination_response(data=result,page=page,page_size=page_size,total=total)

@router.put("/{project_id}",summary="更新项目")
async def update_prject(project_id:int,data:UpdateProjectRequest,db:AsyncSession=Depends(get_db),current_user:User = Depends(get_current_user)) -> JSONResponse:
    """
    全量更新
    """
    project_service = ProjectService()
    result = await project_service.update_project(prject_id=project_id,data=data,current_user_id=current_user.id,db=db)

    return success_response(data=result)


# ------------------------------ PRJECT_VERSION ------------------------------ #
@router.post("/version",summary="项目版本")
async def create_project_version(project_version_request:CreateProjectVersionRquest,db:AsyncSession=Depends(get_db),current_user:User = Depends(get_current_user)):
    """
    创建项目版本
    """

    project_service = ProjectService()

    result = await project_service.create_project_version(data=project_version_request,db=db)

    return success_response(data=result)


@router.get("/version",summary="查询项目版本",response_model=PageResponse[ProjectVersionResponse])
async def list_project_version(
    db:AsyncSession=Depends(get_db),
    current_user:User = Depends(get_current_user),
    page:int = Query(default=1,ge=1,description="当前页码"),
    page_size:int = Query(default=10,ge=10,le=1000,description="每页数量"),
    project_id:int = Query(default=None,ge=1,description="项目id"),
                               ):

    project_service = ProjectService()

    result,total = await project_service.list_project_versions(db=db,page=page,page_size=page_size,project_id=project_id)

    return pagination_response(data=result,page=page,page_size=page_size,total=total)