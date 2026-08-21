from typing import Annotated

from fastapi import APIRouter, Depends, Query, UploadFile
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.defect_models import DefectBelongEnum, DefectStatusEnum
from app.models.user_models import User
from app.schemas.defect_schemas import (
    CountResponse,
    DefectAttachments,
    DefectCreateRequest,
    DefectResponse,
)
from app.schemas.response import DataResponse
from app.services.defect_service import DefectService
from app.utils.response import pagination_response, success_response

router = APIRouter()


@router.post(
    "/attachments",
    summary="上传缺陷附件",
    response_model=DataResponse[DefectAttachments],
)
async def upload_defect_attachment(file: UploadFile):
    """
    上传缺陷附件

        file:UploadFile
    """
    defect_service = DefectService()

    result = await defect_service.upload_defect_attachment(file=file)

    return success_response(result)


@router.delete("/attachments", summary="删除缺陷附件")
async def delete_defect_attachment(
    defect_attachment: DefectAttachments, db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    删除缺陷附件
    """
    defect_service = DefectService()

    result = await defect_service.delete_defect_attachment(
        defect_attachment=defect_attachment, db=db
    )

    return success_response(result)


@router.post("", summary="新建bug", response_model=DataResponse[DefectResponse])
async def create_defect(
    defect_request: DefectCreateRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    新建bug
    """
    defect_service = DefectService()

    result = await defect_service.create_defect(
        defect_request=defect_request, db=db, current_user_id=current_user.id
    )

    return success_response(result)


@router.get("", summary="查询缺陷", response_model=DataResponse[DefectResponse])
async def list_defects(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1, description="当前页码"),
    page_size: int = Query(default=10, ge=10, le=1000, description="每页数量"),
    project_id: int | None = Query(default=None, ge=1, description="项目id"),
    version_id: int | None = Query(default=None, ge=1, description="版本id"),
    belong: DefectBelongEnum | None = Query(
        default=None, ge=1, le=2, description="缺陷归属:\n 1前端\n 2后端"
    ),
    keyword: str | None = Query(default=None, description="关键字"),
    status:Annotated[DefectStatusEnum | None,Query(ge=1,le=6,description="缺陷状态: \n 1新建\n 2已分配\n 3处理中\n 4待验证\n 5已修复\n 6已关闭")] = None,
):
    """
    分页查询bug 按项目区分 版本组合

    Args:
        project_id (int, optional): 项目id. Defaults to None.

        version_id (int, optional): 版本id. Defaults to None.
    """
    defect_service = DefectService()

    result, total = await defect_service.list_defects(
        db=db,
        page=page,
        page_size=page_size,
        project_id=project_id,
        version_id=version_id,
        belong=belong,
        keyword=keyword,
        status=status
    )

    return pagination_response(data=result, page=page, page_size=page_size, total=total)


@router.get("/defect_count", summary="统计", response_model=DataResponse[CountResponse])
async def get_defect_count(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    project_id: int = Query(..., ge=1),
) -> JSONResponse:
    """
    统计：缺陷总数, 待处理, 待验证, 已解决
    """

    defect_service = DefectService()

    result = await defect_service.get_defect_count(db=db, project_id=project_id)

    return success_response(result)


@router.put("/{defect_id}", summary="更新缺陷")
async def update_defect(
    defect_id: int,
    defect_request: DefectCreateRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):

    defect_service = DefectService()

    result = await defect_service.update_defect(
        defect_id=defect_id,
        defect_request=defect_request,
        db=db,
        current_user_id=current_user.id,
    )

    return success_response(result)
