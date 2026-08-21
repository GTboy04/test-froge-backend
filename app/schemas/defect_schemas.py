from datetime import datetime
from zoneinfo import ZoneInfo

from pydantic import Field, field_serializer

from app.models.defect_models import (
    DefectBelongEnum,
    DefectStatusEnum,
    PriorityEnum,
    SerivityEnum,
)
from app.schemas.base_schemas import BaseSchemas
from app.schemas.user_schemas import SimpleUserResponse

SHANGHAI_TZ = ZoneInfo("Asia/Shanghai")

# ----------------------- DEFECT_ATTACHEMENTS_SHCHEMAS ----------------------- #
class DefectAttachments(BaseSchemas):
    """
    上传附件 请求体结构
    """

    object_name: str = Field(default="", description="minio 存储对象名")

    file_name: str = Field(default="", description="文件名")

    file_size: int = Field(default=0, description="文件大小")

    file_type: str = Field(default="", description="文件类型")

    etag: str = Field(default="", description="文件etag")

    bucket_name: str = Field(default="", description="minio存储桶名")

    url:str | None = Field(default=None,description="文件url")


# ------------------------------ DEFECT_SCHEMAS ------------------------------ #
class DefectCreateRequest(BaseSchemas):
    """
    新建缺陷 请求体结构
    """

    project_id: int = Field(default=..., ge=1, description="所属项目ID")

    version_id: int = Field(default=..., ge=1, description="所属版本ID")

    title: str = Field(
        default=..., min_length=1, max_length=200, description="缺陷标题"
    )

    # 自动生成
    # code:str = Field(default="",min_length=1,max_length=100,description="缺陷编码")

    status: DefectStatusEnum = Field(
        DefectStatusEnum.NEW,
        ge=1,
        le=6,
        description="缺陷状态: \n 1新建\n 2已分配\n 3处理中\n 4待验证\n 5已修复\n 6已关闭",
    )

    priority: PriorityEnum = Field(
        ..., ge=0, le=3, description="缺陷优先级:\n P0\n P1\n P2\n P3"
    )

    serivity: SerivityEnum = Field(
        ..., ge=0, le=3, description="缺陷严重程度:\n S0\n S1\n S2\n S3"
    )

    belong: DefectBelongEnum = Field(
        ..., ge=1, le=2, description="缺陷归属:\n 1前端\n 2后端"
    )

    assignee_id: int | None = Field(default=None, ge=1, description="指派人ID")

    description: str = Field(default="", description="缺陷描述")

    reproduce_steps: str = Field(default="", description="复现步骤")

    expect_result: str = Field(default="", description="预期结果")

    actual_result: str = Field(default="", description="实际结果")

    defect_attachments: list[DefectAttachments] | list = Field(
        default_factory=list[DefectAttachments], description="缺陷附件"
    )


class DefectResponse(BaseSchemas):

    """
    缺陷响应体结构
    """

    id:int = Field(default=...,ge=1,description="缺陷ID")

    project_id:int = Field(default=...,ge=1,description="所属项目ID")

    version_id:int = Field(default=...,ge=1,description="所属版本ID")

    title:str = Field(default=...,min_length=1,max_length=200,description="缺陷标题")

    description:str = Field(default="",description="缺陷描述")

    code:str = Field(default=...,min_length=1,max_length=100,description="缺陷编码")

    belong:DefectBelongEnum = Field(default=...,ge=1,le=2,description="缺陷归属:\n 1前端\n 2后端")

    priority:PriorityEnum = Field(default=...,ge=0,le=3,description="缺陷优先级:\n P0\n P1\n P2\n P3")

    serivity:SerivityEnum = Field(default=...,ge=0,le=3,description="缺陷严重程度:\n S0\n S1\n S2\n S3")

    status:DefectStatusEnum = Field(default=...,ge=1,le=6,description="缺陷状态: \n 1新建\n 2已分配\n 3处理中\n 4待验证\n 5已修复\n 6已关闭")

    reproduce_steps:str | None = Field(default=None,description="复现步骤")

    expect_result:str | None = Field(default=None,description="预期结果")

    actual_result:str|None = Field(default=None,description="实际结果")

    # creator_id:int = Field(default=...,ge=1,description="创建人ID")

    # creator_name:str = Field(default="",description="创建人")

    creator:SimpleUserResponse = Field(default_factory=SimpleUserResponse,description="创建人")

    assignee:SimpleUserResponse = Field(default_factory=SimpleUserResponse,description="指派人")

    # assignee_id:int = Field(default=...,ge=1,description="指派人ID")

    # assignee_name:str = Field(default="",description="指派人")

    created_at:datetime = Field(default=...,description="创建时间")

    updated_at:datetime = Field(default=...,description="更新时间")

    attachments:list[DefectAttachments] = Field(default_factory=list[DefectAttachments],description="缺陷附件",validation_alias="defect_attachements")

    @field_serializer("created_at","updated_at")
    def serialize_date_time(self, value: datetime) -> str:
        return value.astimezone(SHANGHAI_TZ).strftime("%Y-%m-%d %H:%M:%S")

    
class CountResponse(BaseSchemas):

    total_count:int = Field(default=...,ge=0,description="缺陷总数")

    pending_count:int = Field(default=...,ge=0,description="待处理缺陷数")

    verify_count:int = Field(default=...,ge=0,description="待验证缺陷数")

    fix_count:int = Field(default=...,ge=0,description="已解决缺陷数")