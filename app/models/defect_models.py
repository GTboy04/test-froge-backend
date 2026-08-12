from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel
from typing import TYPE_CHECKING

from sqlalchemy import String

from enum import IntEnum


if TYPE_CHECKING:
    from app.models.project_models import ProjectVersion,Project
    from app.models.user_models import User



# ------------------------------------ 枚举 ------------------------------------ #

class DefectBelongEnum(IntEnum):

    """
        缺陷归属
    """
    FRONTEND = 1
    BACKEND = 2


class DefectStatusEnum(IntEnum):

    """
        缺陷状态
    """
    NEW = 1
    ASSIGNED = 2
    PROCESSING = 3
    PENDING_VERIFICATION = 4
    FIXED = 5
    CLOSED = 6

class PriorityEnum(IntEnum):

    """
        优先级
    """
    P0 = 0
    P1 = 1
    P2 = 2
    P3 = 3

class ServerityEnum(IntEnum):

    """
        严重程度
    """
    S0 = 0
    S1 = 1
    S2 = 2
    S3 = 3

# ------------------------------------ 模型 ------------------------------------ #

class Defect(BaseModel):
    """
        缺陷管理表
        一个项目对应多个缺陷
    """

    __tablename__ = "defect"

    project_id:Mapped[int] = mapped_column(
        Integer,
        ForeignKey("project.id"),
        nullable=False,
        index=True,
        comment="所属项目ID"
    )

    version_id:Mapped[int | None] =  mapped_column(
        Integer,
        ForeignKey("project_version.id"),
        nullable=True,
        index=True,
        comment="所属版本ID"
    )


    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="缺陷标题"
    )

    description:Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="缺陷描述"
    )

    # 由项目前缀+版本前缀+缺陷编号 自动填入
    code:Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="缺陷编号"
    )


    belong:Mapped[DefectBelongEnum] = mapped_column(
        Integer,
        nullable=False,
        comment="缺陷归属 前端/后端"
    )

    reproduce_steps:Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="复现步骤"
    )

    expect_result:Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="预期结果"
    )

    actual_result:Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="实际结果"
    )


    status:Mapped[DefectStatusEnum] = mapped_column(
        Integer,
        default=DefectStatusEnum.NEW,
        nullable=True,
        comment="缺陷状态 新建/已分配/处理中/待验证/已修复/已关闭"
    )

    priority:Mapped[PriorityEnum] = mapped_column(
        Integer,
        nullable=True,
        comment="优先级"
    )

    serivity:Mapped[ServerityEnum] = mapped_column(
        Integer,
        nullable=True,
        comment="严重程度"
    )


    project:Mapped["Project"] = relationship(
        "Project",
        foreign_keys=[project_id]
    )

    version:Mapped["ProjectVersion"] = relationship(
        "ProjectVersion",
        foreign_keys=[version_id]
    )


    creator_id:Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=False,
        index=True,
        comment="创建人ID"
    )

    creator:Mapped["User"] = relationship(
        "User",
        foreign_keys=[creator_id]
    )

    assignee_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=True,
        index=True,
        comment="负责人ID",
    )

    assignee: Mapped["User"] = relationship(
        "User",
        foreign_keys=[assignee_id]
    )


class DefectAttachment(BaseModel):
    """
        缺陷附件表
    """

    __tablename__ = "defect_attachment"

    defect_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("defect.id"),
        nullable=False,
        index=True,
        comment="缺陷ID",
    )

    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="原始文件名称",
    )

    file_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        comment="文件存储路径",
    )

    file_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="文件访问地址",
    )

    file_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="文件MIME类型",
    )

    file_size: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        comment="文件大小，单位Byte",
    )

    uploader_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=False,
        comment="上传人ID",
    )

    defect: Mapped["Defect"] = relationship(
        "Defect",
        foreign_keys=[defect_id]
    )

    uploader: Mapped["User"] = relationship(
        "User",
        foreign_keys=[uploader_id]
    )


class DefectHistory(BaseModel):
    """
    缺陷变更历史表
    """

    __tablename__ = "defect_history"

    defect_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("defect.id"),
        nullable=False,
        index=True,
        comment="缺陷ID",
    )

    operator_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=False,
        index=True,
        comment="操作人ID",
    )

    field_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="变更字段",
    )

    old_value: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="修改前的值",
    )

    new_value: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="修改后的值",
    )

    remark: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="变更备注",
    )

    defect: Mapped["Defect"] = relationship(
        "Defect",
        foreign_keys=[defect_id]
    )

    operator: Mapped["User"] = relationship(
        "User",
        foreign_keys=[operator_id]
    )

class DefectComment(BaseModel):
    """
        缺陷评论表
    """

    __tablename__ = "defect_comment"

    defect_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("defect.id"),
        nullable=False,
        index=True,
        comment="缺陷ID",
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=False,
        index=True,
        comment="评论用户ID",
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="评论内容",
    )

    defect: Mapped["Defect"] = relationship(
        "Defect",
        foreign_keys=[defect_id]
    )

    user: Mapped["User"] = relationship(
        "User",
        foreign_keys=[user_id]
    )