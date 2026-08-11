from sqlalchemy import Boolean, Integer, String, Text,ForeignKey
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