from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import status

from app.crud.project_dao import ProjectDao
from app.models.project_models import Project
from app.schemas.project_schemas import CreateProjectRequest, ProjectResponse, UpdateProjectRequest
from app.core.exception import BizException
from app.utils.generate_util import generate_project_code


class ProjectService:
    async def create_project(
        self, project: CreateProjectRequest, db: AsyncSession, current_user_id: int
    ) -> ProjectResponse:
        """创建项目 service"""

        # 将pydantic 对象转成 dict
        payload = project.model_dump()

        # 更新一下创建project需要的字段
        payload.update({"creator_id": current_user_id})
        payload.update(
            {"code": generate_project_code(payload.pop("code_prefix", "PROJ"))}
        )

        project_dao = ProjectDao(db)

        # 判断一下不能有重名的项目
        existing_project = await project_dao.get_project_by_name_or_code(
            payload.get("name", ""), payload.get("code", "")
        )

        if existing_project:
            raise BizException(code=1001, message="项目已存在")

        project_model = Project(**payload)

        created = await project_dao.create_project(project_model)

        # 处理返回

        project_info = await project_dao.get_project_info_by_id(project_id=created.id)

        if project_info is None:
            raise BizException(
                code=1001,
                message="项目创建异常",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return ProjectResponse(
            id=project_info.id,
            name=project_info.name,
            code=project_info.code,
            description=project_info.description,
            status=project_info.status,
            owner_id=project_info.owner_id,
            creator_id=project_info.creator_id,
            owner_name=project_info.owner.username,
            creator_name=project_info.creator.username,
        )

    async def get_projects(self, db: AsyncSession, page: int, page_size: int):

        project_dao = ProjectDao(db=db)

        projects, total = await project_dao.list_projects(page, page_size)


        project_response_list = [
            ProjectResponse(
                id=project.id,
                name=project.name,
                code=project.code,
                description=project.description,
                status=project.status,
                owner_id=project.owner_id,
                creator_id=project.creator_id,
                owner_name=project.owner_name,
                creator_name=project.creator_name,
            )
            for project in projects
        ]

        return project_response_list, total


    async def update_project(self,prject_id:int,data:UpdateProjectRequest,current_user_id:int,db:AsyncSession):
        project_dao = ProjectDao(db=db)

        project = await project_dao.get_project_by_id(project_id=prject_id,current_user_id=current_user_id)

        if project is None:
            raise BizException(code=1001,message="项目不存在")

        update_data = data.model_dump()

        for field,value in update_data.items():
            setattr(project,field,value)

        try:
            await db.commit()

        except Exception as e:
            await db.rollback()
            raise BizException(code=1001,message="项目更新失败",errors=[str(e)])

        await db.refresh(project)

        project_info = await project_dao.get_project_info_by_id(project_id=project.id)

        if project_info is None:
            raise BizException(
                code=1001,
                message="项目更新异常",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return ProjectResponse(
                        id=project_info.id,
                        name=project.name,
                        code=project.code,
                        description=project.description,
                        status=project.status,
                        owner_id=project.owner_id,
                        creator_id=project.creator_id,
                        owner_name=project.owner.username,
                        creator_name=project.creator.username,
                    )