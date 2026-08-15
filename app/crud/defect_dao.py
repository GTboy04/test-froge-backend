from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import aliased, joinedload, selectinload

from app.crud.base import BaseDao
from app.models.defect_models import Defect, DefectAttachment
from app.models.user_models import User


class DefectDao(BaseDao):
    # ---------------------------------- DEFECT ---------------------------------- #
    async def create_defect(self, defect: Defect) -> Defect:
        """
        新建缺陷
        """
        return await self.add(obj=defect)

    async def get_defect_info_by_id(self, id: int) -> Defect | None:
        """
        根据缺陷id查出 bug 版本 负责人 创建人等关联信息
        """

        stmt = (
            select(
                Defect,
            )
            .options(
                joinedload(Defect.creator),
                joinedload(Defect.assignee),
                selectinload(Defect.defect_attachements).options(
                    joinedload(DefectAttachment.uploader)
                ),
            )
            .where(Defect.id == id)
        )

        resutl = await self.db.execute(stmt)

        return resutl.scalar_one_or_none()

    async def list_defects(self, page: int, page_size: int, project_id: int) -> tuple[Sequence[Defect], int]:
        offset = (page - 1) * page_size

        list_stmt = (
            select(Defect).options(
                joinedload(Defect.creator),
                joinedload(Defect.assignee),
                selectinload(Defect.defect_attachements).options(
                    joinedload(DefectAttachment.uploader)
                )
            ).where(Defect.project_id == project_id)
            .offset(offset).limit(page_size)
        )

        count_stmt = (
            select(func.count())
            .select_from(Defect)
            .where(Defect.project_id == project_id)
        )

        list_result = await self.db.execute(list_stmt)
        count_result = await self.db.execute(count_stmt)

        return list_result.scalars().all(), count_result.scalar_one()
