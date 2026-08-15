from sqlalchemy import Boolean, Integer, String, Text,ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column,relationship

from app.models.base import BaseModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user_models import User


class Project(BaseModel):
    """
    测试项目表

    一个项目对应一个被测试的软件系统，例如：
    ERP、WMS、MES、TestForge
    """

    __tablename__ = "project"

    __table_args__ = (
        UniqueConstraint(
            "id",
            "defect_count",
            name="uq_project_defect_count"
        ),
    )

    name:Mapped[str] = mapped_column(
        String(100),nullable=False,comment="项目名称"
    )

    code:Mapped[str] = mapped_column(String(100),nullable=False,unique=True,index=True,comment="项目编码")

    description:Mapped[str | None] = mapped_column(Text,nullable=True,comment="项目描述")

    status:Mapped[int] = mapped_column(Integer,default=1,nullable=False,comment="项目状态 1启用 0关闭")

    owner_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=False,
        comment="项目负责人ID"
    )

    creator_id:Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=False,
        comment="创建人ID"
    )

    owner:Mapped["User"] = relationship(
        "User",
        foreign_keys=[owner_id]
    )

    creator:Mapped["User"] = relationship(
        "User",
        foreign_keys=[creator_id]
    )

    defect_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="缺陷数量"
    )



class ProjectVersion(BaseModel):
    """
        项目版本表
    """

    __tablename__ = "project_version"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "code",
            name="uq_project_version_project_code"
        ),
    )

    project_id:Mapped[int] = mapped_column(
        Integer,
        ForeignKey("project.id"),
        nullable=False,
        index=True,
        comment="所属项目ID"
    )

    name:Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="版本名称"
    )

    code:Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="版本编码 V 1.0"
    )

    description:Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="版本描述"
    )

    status: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        index=True,
        comment="版本状态 1启用 0关闭",
    )

    project:Mapped["Project"] = relationship(
        "Project",
        foreign_keys=[project_id]
    )