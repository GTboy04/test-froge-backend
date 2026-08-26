from typing import Sequence

from sqlalchemy import delete, func, select
from sqlalchemy.orm import aliased, joinedload, selectinload

from app.crud.base import BaseDao
from app.models.defect_models import Defect, DefectAttachment, DefectBelongEnum, DefectStatusEnum
from app.models.user_models import User
from app.schemas.defect_schemas import CountResponse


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

    async def list_defects(
        self,
          page: int, 
          page_size: int, 
          project_id: int | None, 
          version_id: int | None,
          belong:DefectBelongEnum | None,
          keyword: str | None,
          status:DefectStatusEnum | None
    ) -> tuple[Sequence[Defect], int]:
        # 动态条件

        conditions = [Defect.project_id == project_id]

        if version_id is not None:
            conditions.append(Defect.version_id == version_id)

        if belong is not None:
            conditions.append(Defect.belong == belong)

        if keyword is not None:
            conditions.append(Defect.title.contains(keyword))

        if status is not None:
            conditions.append(Defect.status == status)

        offset = (page - 1) * page_size
        list_stmt = (
            select(Defect)
            .options(
                joinedload(Defect.creator),
                joinedload(Defect.assignee),
                selectinload(Defect.defect_attachements).options(
                    joinedload(DefectAttachment.uploader)
                ),
            )
            .where(*conditions)
            .offset(offset)
            .limit(page_size)
            .order_by(Defect.belong.asc(),Defect.status.asc(),  Defect.version_id.asc(),Defect.created_at.desc())
        )

        count_stmt = (
            select(func.count())
            .select_from(Defect)
            .where(*conditions)
        )

        list_result = await self.db.execute(list_stmt)
        count_result = await self.db.execute(count_stmt)

        return list_result.scalars().all(), count_result.scalar_one()

    async def get_project_defect_count(self, project_id: int) -> CountResponse:
        """
        根据项目Id 查询项目 统计
        """
        total_count_stmt = (
            select(func.count())
            .select_from(Defect)
            .where(Defect.project_id == project_id)
        )

        pending_count_stmt = (
            select(func.count())
            .select_from(Defect)
            .where(
                Defect.project_id == project_id,
                (
                    Defect.status.in_(
                        [
                            DefectStatusEnum.NEW,
                            DefectStatusEnum.ASSIGNED,
                            DefectStatusEnum.PROCESSING,
                        ]
                    )
                ),
            )
        )

        verify_count_stmt = (
            select(func.count())
            .select_from(Defect)
            .where(
                Defect.project_id == project_id,
                Defect.status == DefectStatusEnum.PENDING_VERIFICATION,
            )
        )

        fix_count_stmt = (
            select(func.count())
            .select_from(Defect)
            .where(
                Defect.project_id == project_id, Defect.status == DefectStatusEnum.FIXED
            )
        )

        total_count_result = await self.db.execute(total_count_stmt)
        pending_count_result = await self.db.execute(pending_count_stmt)
        verify_count_result = await self.db.execute(verify_count_stmt)
        fix_count_result = await self.db.execute(fix_count_stmt)

        return CountResponse.model_validate(
            {
                "total_count": total_count_result.scalar_one(),
                "pending_count": pending_count_result.scalar_one(),
                "verify_count": verify_count_result.scalar_one(),
                "fix_count": fix_count_result.scalar_one(),
            }
        )

    # -------------------------------- ATTACHMENTS ------------------------------- #

    async def delete_defect_attachment(self, object_name, bucket_name):
        """
        删除附件
        """
        stmt = delete(DefectAttachment).where(
            DefectAttachment.object_name == object_name,
            DefectAttachment.bucket_name == bucket_name,
        )

        await self.db.execute(stmt)
