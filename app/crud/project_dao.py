
from collections.abc import Sequence
from typing import Any

from sqlalchemy import func, or_, outerjoin, select, update
from sqlalchemy.orm import joinedload,aliased

from app.crud.base import BaseDao
from app.models.project_models import Project, ProjectVersion
from app.models.user_models import User


class ProjectDao(BaseDao):


    # ---------------------------------- PROJECT --------------------------------- #
    async def create_project(self,project:Project)-> Project :
        """
        创建项目
        """
        return await self.add(project)

    async def get_project_info_by_id(self,project_id:int) -> Project | None:
        """
        根据id查寻项目信息 关联 负责人 创建人
        """
        stmt = select(Project).options(
            joinedload(Project.creator),
            joinedload(Project.owner)
        ).where(Project.id == project_id)
        
        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    async def get_project_by_name_or_code(self,project_name:str,project_code:str) -> Project | None:
        """
        根据 项目名称 或者 项目编号 查项目
        """
        stmt = select(Project).where(or_(Project.name == project_name,Project.code == project_code))
        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    async def list_projects(self,page:int,page_size:int) -> tuple[Sequence[Any], int]:
        offset = (page - 1) * page_size

        Creator = aliased(User)
        Owner = aliased(User)

        list_stmt = (
                    select(
                        Project.id,
                        Project.name,
                        Project.code,
                        Project.description,
                        Project.status,
                        Project.owner_id,
                        Project.creator_id,
                        Creator.username.label("creator_name"),
                        Owner.username.label("owner_name")
                        )
                     .outerjoin(
                     Creator,
                     Project.creator_id == Creator.id,
                     )
                     .outerjoin(
                         Owner,
                        Project.owner_id == Owner.id
                         )
                     .offset(offset=offset).limit(page_size).order_by(Project.updated_at.desc()))

        count_stmt = select(func.count()).select_from(Project)

        list_result = await self.db.execute(list_stmt)
        count_result = await self.db.execute(count_stmt)

        return list_result.mappings().all(),count_result.scalar_one()

    async def get_project_by_id(self,project_id:int) -> Project | None:
        """
        根据项目Id查询项目 
        """
        stmt = select(Project).where(Project.id == project_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_project_prefix_by_id(self,project_id:int) -> str | None:
        """
        根据项目Id 查询项目前缀
        """
        stmt = select(Project.code).where(Project.id == project_id)
        result = await self.db.execute(stmt)
        project_code = result.scalar_one_or_none()
        if project_code is None:
            return None
        return project_code.split("-")[0]


    async def get_project_defect_count(self,project_id:int) -> int | None:
        """
        根据项目Id 查询项目缺陷数量
        """
        stmt = update(Project).where(Project.id == project_id).values(defect_count=Project.defect_count + 1).returning(Project.defect_count)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
# ------------------------------ PROJECT_VERSION ----------------------------- #

    async def get_project_version_by_code(self,code:str,project_id:int) -> ProjectVersion | None:
        """
        根据项目版本编号 查询版本
        """
        stmt = select(ProjectVersion).where(ProjectVersion.code == code,ProjectVersion.project_id == project_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_project_version(self,data:ProjectVersion) -> ProjectVersion:
        return await self.add(data)

    async def list_project_versions(self,page:int,page_size:int,project_id:int):
        """
        分页查询 项目版本
        """
        offset = (page-1)*page_size

        list_stmt = (
            select(ProjectVersion)
            .where(
                ProjectVersion.project_id == project_id
            ).offset(offset=offset).limit(page_size).order_by(ProjectVersion.created_at.desc())
        )

        count_stmt = (
            select(func.count())
            .select_from(ProjectVersion)
            .where(
                ProjectVersion.project_id == project_id
            )
        )

        list_results = await self.db.execute(list_stmt)
        count_results = await self.db.execute(count_stmt)

        return list_results.scalars().all(),count_results.scalar_one()