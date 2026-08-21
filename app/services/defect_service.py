from typing import Annotated

from fastapi import Depends, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exception import BizEnum, BizException
from app.crud.defect_dao import DefectDao
from app.crud.project_dao import ProjectDao
from app.models.defect_models import Defect, DefectAttachment, DefectBelongEnum, DefectStatusEnum
from app.schemas.defect_schemas import (
    CountResponse,
    DefectAttachments,
    DefectCreateRequest,
    DefectResponse,
)
from app.utils.generate_util import generate_defect_code
from app.utils.minio_utils import generate_object_name, minio_client


class DefectService:
    # ---------------------------------- DEFECT ---------------------------------- #
    async def create_defect(
        self,
        defect_request: DefectCreateRequest,
        db: AsyncSession,
        current_user_id: int,
    ):
        """
        创建bug
        """

        payload = defect_request.model_dump(exclude_unset=True)

        payload.update({"creator_id": current_user_id})

        defect_dao = DefectDao(db)
        project_dao = ProjectDao(db)

        project_prefix = await project_dao.get_project_prefix_by_id(
            project_id=defect_request.project_id
        )

        if project_prefix is None:
            raise BizException(
                BizEnum.PROJECT_NOT_FOUND.code, BizEnum.PROJECT_NOT_FOUND.message
            )

        # 拿自增数字
        defect_count = await project_dao.get_project_defect_count(
            project_id=defect_request.project_id
        )

        # 没有自增数字
        if defect_count is None:
            raise BizException(
                BizEnum.PROJECT_NOT_FOUND.code, BizEnum.PROJECT_NOT_FOUND.message
            )

        # 生成缺陷编号
        defect_code = generate_defect_code(
            project_prefix=project_prefix, count=defect_count
        )

        payload.update({"code": defect_code})

        attachments = payload.pop("defect_attachments", [])

        defect_model = Defect(**payload)

        if attachments is not None:
            attachment_models = [
                DefectAttachment(
                    **attachment,
                    # defect_id=defect.id,
                    uploader_id=current_user_id,
                )
                for attachment in attachments
            ]

            defect_model.defect_attachements.extend(attachment_models)

        defect = await defect_dao.create_defect(defect_model)

        result = await defect_dao.get_defect_info_by_id(defect.id)

        defect_result = DefectResponse.model_validate(result)

        for att in defect_result.attachments:
            att.url = minio_client.get_presigned_url(
                att.object_name, content_type=att.file_type
            )

        return defect_result

    async def list_defects(
        self,
        page: int,
        page_size: int,
        project_id: int | None,
        version_id: int | None,
        belong: DefectBelongEnum | None,
        keyword: str | None,
        status:DefectStatusEnum | None,
        db: AsyncSession,
    ):

        defect_dao = DefectDao(db)

        defects, total = await defect_dao.list_defects(
            page, page_size, project_id, version_id, belong, keyword,status
        )

        results = [DefectResponse.model_validate(defect) for defect in defects]

        for result in results:
            for att in result.attachments:
                att.url = minio_client.get_presigned_url(
                    att.object_name, content_type=att.file_type
                )

        return results, total

    async def update_defect(
        self,
        defect_id: int,
        defect_request: DefectCreateRequest,
        db: AsyncSession,
        current_user_id: int,
    ) -> DefectResponse:

        defect_dao = DefectDao(db)

        defect = await defect_dao.get_defect_info_by_id(defect_id)

        if defect is None:
            raise BizException(
                BizEnum.DEFECT_NOT_FOUND.code, BizEnum.DEFECT_NOT_FOUND.message
            )

        update_data = defect_request.model_dump()

        print(update_data)

        for field, value in update_data.items():
            setattr(defect, field, value)

        try:
            await db.commit()

        except Exception as e:
            await db.rollback()
            raise BizException(
                BizEnum.DEFECT_UPDATE_ERROR.code,
                BizEnum.DEFECT_UPDATE_ERROR.message,
                errors=[str(e)],
            )

        await db.refresh(defect)

        return DefectResponse.model_validate(defect)

    async def get_defect_count(
        self,
        project_id: int,
        db: AsyncSession,
    ) -> CountResponse:

        defect_dao = DefectDao(db)

        return await defect_dao.get_project_defect_count(project_id=project_id)

    # ----------------------------- DEFECT_ATTACHMENT ---------------------------- #
    async def upload_defect_attachment(self, file: UploadFile):
        """
        上传附件
        """

        result = await run_in_threadpool(
            minio_client.upload_file,
            object_name=generate_object_name("defects", file.filename),
            data=file.file,
            length=file.size or 0,
            content_type=file.content_type or "application/octet-stream",
        )

        return DefectAttachments.model_validate(
            {
                "object_name": result.object_name,
                "file_name": file.filename,
                "file_size": file.size,
                "file_type": file.content_type,
                "etag": result.etag,
                "bucket_name": result.bucket_name,
                "url": minio_client.get_presigned_url(
                    result.object_name,
                    content_type=file.content_type or "application/octet-stream",
                ),
            }
        )

    async def delete_defect_attachment(
        self, defect_attachment: DefectAttachments, db: AsyncSession
    ):
        """
        删除附件
        """

        await run_in_threadpool(
            minio_client.delete_file,
            object_name=defect_attachment.object_name,
        )

        defect_dao = DefectDao(db)
        await defect_dao.delete_defect_attachment(
            defect_attachment.object_name, defect_attachment.bucket_name
        )
